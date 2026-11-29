"""Resource relevance (SRDS Algorithm 5.4, FR-47..51).

A resource can be assessed only if it has a title plus at least one of description, topics or skills.
  covered = 1 if the resource lists the skill, else the best similarity between the skill and the resource's
            listed skills (0 if it lists none)
  text    = cosine(skill "name: description", resource "title. description"), clipped to [0, 1]
  topic   = |resource topics ∩ skill topics| / |skill topics|   (0 if the skill has no topics)
  relevance = c1 * covered + c2 * text + c3 * topic
Resources below RELEVANCE_THRESHOLD are dropped; the best MAX_RESOURCES are kept.
"""

from dataclasses import dataclass

import numpy as np

from app.config import ScoringConfig
from app.nlp.embedding_service import EmbeddingService
from app.nlp.skill_dictionary import SkillDictionary


@dataclass(frozen=True)
class Resource:
    resource_id: str
    title: str
    description: str
    url: str
    resource_type: str
    source: str
    topics: tuple[str, ...]
    skills: tuple[str, ...]
    estimated_hours: float | None

    @property
    def assessable(self) -> bool:
        return bool(self.title.strip()) and bool(self.description.strip() or self.topics or self.skills)

    @property
    def text(self) -> str:
        return f"{self.title}. {self.description}".strip()


@dataclass
class ScoredResource:
    resource: Resource
    relevance: float
    covered: float
    text: float
    topic: float


class RelevanceScorer:
    CANDIDATES_BY_TEXT = 10

    def __init__(
        self,
        resources: list[Resource],
        dictionary: SkillDictionary,
        embeddings: EmbeddingService,
        config: ScoringConfig,
    ) -> None:
        self.dictionary = dictionary
        self.config = config
        self.resources = [r for r in resources if r.assessable]
        self._vectors = embeddings.encode_cached([r.text for r in self.resources])
        self._by_skill: dict[str, list[int]] = {}
        for i, r in enumerate(self.resources):
            for s in r.skills:
                self._by_skill.setdefault(s, []).append(i)

    def score(self, skill_id: str, index: int) -> ScoredResource:
        res = self.resources[index]
        skill = self.dictionary.get(skill_id)
        skill_vec = self.dictionary.vector(skill_id)
        c1, c2, c3 = self.config.RELEVANCE_WEIGHTS

        if skill_id in res.skills:
            covered = 1.0
        else:
            sims = [float(skill_vec @ v) for s in res.skills if skill_vec is not None and (v := self.dictionary.vector(s)) is not None]
            covered = float(np.clip(max(sims, default=0.0), 0.0, 1.0))
        text = float(np.clip(self._vectors[index] @ skill_vec, 0.0, 1.0)) if skill_vec is not None else 0.0
        skill_topics = set(skill.topics) if skill else set()
        topic = len(skill_topics & set(res.topics)) / len(skill_topics) if skill_topics else 0.0
        relevance = c1 * covered + c2 * text + c3 * topic
        return ScoredResource(res, round(relevance, 4), round(covered, 4), round(text, 4), round(topic, 4))

    def candidates(self, skill_id: str) -> list[int]:
        """Resources that list the skill, plus the CANDIDATES_BY_TEXT others closest by text."""
        tagged = list(self._by_skill.get(skill_id, []))
        skill_vec = self.dictionary.vector(skill_id)
        others: list[int] = []
        if skill_vec is not None and len(self.resources):
            order = np.argsort(-(self._vectors @ skill_vec))
            others = [int(i) for i in order if int(i) not in tagged][: self.CANDIDATES_BY_TEXT]
        return tagged + others

    def best_for(self, skill_id: str) -> list[ScoredResource]:
        """Relevant resources for a skill, best first (at most MAX_RESOURCES, all >= RELEVANCE_THRESHOLD)."""
        scored = [self.score(skill_id, i) for i in self.candidates(skill_id)]
        kept = [s for s in scored if s.relevance >= self.config.RELEVANCE_THRESHOLD]
        kept.sort(key=lambda s: (-s.relevance, s.resource.title))
        return kept[: self.config.MAX_RESOURCES]
