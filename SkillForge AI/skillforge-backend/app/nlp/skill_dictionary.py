"""In-memory skill dictionary built at startup (SRDS 5.6.2).

Holds every dictionary skill, a normalized name/alias -> skill_id index, and (once an EmbeddingService
is attached) one pre-computed embedding per skill from "name: description".
Used by the resume skill extractor/normalizer (Phase 3), skill gap (Phase 4) and learning path (Phase 5).
"""

from dataclasses import dataclass

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Skill, SkillAlias, SkillPrerequisite
from app.nlp.embedding_service import EmbeddingService
from app.nlp.skill_normalizer import normalize_text


@dataclass(frozen=True)
class DictSkill:
    skill_id: str
    name: str
    category: str
    description: str
    topics: tuple[str, ...]
    case_sensitive: bool = False

    @property
    def embedding_text(self) -> str:
        return f"{self.name}: {self.description}" if self.description else self.name


def _typo_distance(a: str, b: str, limit: int) -> int:
    """Edit distance counting a swap of two neighbouring letters as one typo (optimal string alignment).
    Stops early once every path is over `limit`."""
    prev2: list[int] | None = None
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if prev2 is not None and i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                cur[j] = min(cur[j], prev2[j - 2] + 1)
        if min(cur) > limit and min(prev) > limit:  # a later swap can only build on these two rows
            return limit + 1
        prev2, prev = prev, cur
    return prev[-1]


@dataclass(frozen=True)
class SkillTerm:
    """One matchable surface form (a skill name or alias) for the resume extractor."""

    text: str
    skill_id: str
    case_sensitive: bool


class SkillDictionary:
    def __init__(
        self,
        skills: list[DictSkill],
        aliases: dict[str, str],
        prerequisites: dict[str, list[str]] | None = None,
    ) -> None:
        self.skills: dict[str, DictSkill] = {s.skill_id: s for s in skills}
        self._order: list[str] = [s.skill_id for s in skills]
        self.prerequisites: dict[str, list[str]] = prerequisites or {}
        self._index: dict[str, str] = {}
        self._terms: list[SkillTerm] = []
        for s in skills:
            self._index[normalize_text(s.name)] = s.skill_id
            self._terms.append(SkillTerm(s.name, s.skill_id, s.case_sensitive))
        for alias, skill_id in aliases.items():
            if skill_id in self.skills:
                self._index.setdefault(normalize_text(alias), skill_id)
                self._terms.append(SkillTerm(alias, skill_id, False))
        self.embeddings: np.ndarray | None = None
        # One vector per surface form (name or alias) for matching unknown resume terms: short phrases compare
        # much better against names ("Postgres DB" vs "PostgreSQL" = 0.89) than against descriptions (0.62).
        self.term_embeddings: np.ndarray | None = None
        self._term_skill_ids: list[str] = [t.skill_id for t in self._terms]
        self._row: dict[str, int] = {sid: i for i, sid in enumerate(self._order)}

    # ---------- construction ----------

    @classmethod
    def from_db(cls, db: Session) -> "SkillDictionary":
        skills = [
            DictSkill(s.skill_id, s.name, s.category, s.description or "", tuple(s.topics or []), bool(s.case_sensitive))
            for s in db.scalars(select(Skill).order_by(Skill.skill_id))
        ]
        aliases = {a.alias_text: a.skill_id for a in db.scalars(select(SkillAlias))}
        prerequisites: dict[str, list[str]] = {}
        for p in db.scalars(select(SkillPrerequisite)):
            prerequisites.setdefault(p.skill_id, []).append(p.prerequisite_skill_id)
        return cls(skills, aliases, prerequisites)

    @classmethod
    def from_seed(cls, data) -> "SkillDictionary":
        """Build straight from app.seed.SeedData (no database), e.g. for tests."""
        skills = [
            DictSkill(s["skill_id"], s["name"], s["category"], s.get("description", ""),
                      tuple(s.get("topics", [])), bool(s.get("case_sensitive", False)))
            for s in sorted(data.skills, key=lambda s: s["skill_id"])
        ]
        aliases = {a: s["skill_id"] for s in data.skills for a in s.get("aliases", [])}
        prerequisites = {p["skill_id"]: list(p["requires"]) for p in data.prerequisites}
        return cls(skills, aliases, prerequisites)

    def attach_embeddings(self, service: EmbeddingService) -> None:
        """Pre-compute one unit vector per skill ("name: description") and one per name/alias."""
        self.embeddings = service.encode_cached([self.skills[sid].embedding_text for sid in self._order])
        self.term_embeddings = service.encode_cached([t.text for t in self._terms])

    def best_term_match(self, query_vector: np.ndarray) -> tuple[DictSkill, float] | None:
        """Closest dictionary skill to a unit query vector, comparing against every name and alias."""
        if self.term_embeddings is None or len(self._terms) == 0:
            return None
        scores = self.term_embeddings @ query_vector
        best = int(np.argmax(scores))
        return self.skills[self._term_skill_ids[best]], float(scores[best])

    # ---------- lookups ----------

    def __len__(self) -> int:
        return len(self.skills)

    def get(self, skill_id: str) -> DictSkill | None:
        return self.skills.get(skill_id)

    def lookup(self, text: str) -> DictSkill | None:
        """Exact match on a normalized name or alias (case-insensitive), else None."""
        skill_id = self._index.get(normalize_text(text))
        return self.skills.get(skill_id) if skill_id else None

    def terms(self) -> list[SkillTerm]:
        return list(self._terms)

    def closest_spelling(self, term: str) -> DictSkill | None:
        """Phase E7: the skill whose name or alias is one typo away from `term` ("pyhton" -> Python,
        "javascipt" -> JavaScript; two typos allowed for words of 9+ letters). Short words (< 6 letters: reach/React, flash/Flask) and
        case-sensitive names (Go, R, Swift…) are never matched this way: too many everyday words are that close."""
        word = normalize_text(term)
        if len(word) < 6:
            return None
        limit = 2 if len(word) >= 9 else 1
        best: tuple[int, int, DictSkill] | None = None
        for t in self._terms:
            if t.case_sensitive or self.skills[t.skill_id].case_sensitive:
                continue
            other = normalize_text(t.text)
            if len(other) < 6 or abs(len(other) - len(word)) > limit:
                continue
            d = _typo_distance(word, other, limit)
            if d <= limit and (best is None or (d, len(other)) < best[:2]):
                best = (d, len(other), self.skills[t.skill_id])
        return best[2] if best else None

    def vector(self, skill_id: str) -> np.ndarray | None:
        if self.embeddings is None or skill_id not in self._row:
            return None
        return self.embeddings[self._row[skill_id]]

    def most_similar(self, query_vector: np.ndarray, top_k: int = 5) -> list[tuple[DictSkill, float]]:
        """Dictionary skills closest to a unit query vector, best first."""
        if self.embeddings is None or len(self._order) == 0:
            return []
        scores = self.embeddings @ query_vector
        top = np.argsort(-scores)[:top_k]
        return [(self.skills[self._order[i]], float(scores[i])) for i in top]
