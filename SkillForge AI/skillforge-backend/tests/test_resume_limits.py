"""2026-12-04: the four limits from HANDOFF section 5, fixed.

1. short typos (4-5 letters) in the Skills section are suggested for review
2. skills shown only through what the person did ("built dashboards") are suggested as a general skill
3. Urdu skill names and headings are recognised
4. sturdier section headings (numbered, spaced out, more everyday names) and skill lists without a Skills heading
"""

from pathlib import Path

import pytest

from app.config import SCORING
from app.nlp.implied_skills import IMPLIED_RULES
from app.nlp.skill_dictionary import _EVERYDAY_WORDS, SkillDictionary
from app.nlp.skill_extractor import Candidate
from app.nlp.skill_normalizer import IMPLIED_CONFIDENCE, normalize_candidates
from app.seed import load_seed_files
from app.services.resume_analyzer.sections import heading_of, split_sections

SEED = Path(__file__).resolve().parents[1] / "data" / "seed"


@pytest.fixture(scope="module")
def seed_dictionary():
    return SkillDictionary.from_seed(load_seed_files(SEED))


# ---------- 1. short typos ----------

@pytest.mark.parametrize("word, expected", [
    ("pyton", "sk_python"), ("djano", "sk_django"), ("flsk", "sk_flask"), ("reatc", "sk_react"),
    ("kotln", "sk_kotlin"), ("ecxel", "sk_excel"), ("dockr", "sk_docker"),
    # 4-letter names are too close to everyday words: "area" is not "aria" (Web Accessibility), "gitt" is left alone
    ("area", None), ("gitt", None), ("note", None),
    # everyday words, other first letter, case-sensitive names: never
    ("reach", None), ("flash", None), ("rest", None), ("test", None), ("spark", None), ("swfit", None),
    ("lava", None), ("pyt", None),
])
def test_short_typos(word, expected, seed_dictionary):
    found = seed_dictionary.closest_spelling(word)
    assert (found.skill_id if found else None) == expected


def test_everyday_words_are_not_skill_names(seed_dictionary):
    """A word in the everyday list that is also a skill name would be pointless (exact names never get here)."""
    assert not [w for w in _EVERYDAY_WORDS if seed_dictionary.lookup(w)]


def test_short_typo_is_a_suggestion(skill_dictionary, embedding_service):
    [result] = normalize_candidates([Candidate("Djano", "skills")], skill_dictionary, embedding_service, SCORING)
    assert result.skill_id == "sk_django" and result.confirmed is False
    assert result.flagged_reason == 'Your resume says "Djano". Did you mean Django?'


# ---------- 2. implied skills ----------

def test_every_implied_rule_points_to_a_real_skill(seed_dictionary):
    assert all(seed_dictionary.get(rule.skill_id) for rule in IMPLIED_RULES)


@pytest.mark.parametrize("sentence, skill_id", [
    ("Made weekly sales charts for the regional managers.", "sk_data_visualization"),
    ("Trained a classification model on 20,000 support tickets.", "sk_machine_learning"),
    ("Led a team of 4 students in the final year project.", "sk_leadership"),
    ("Designed the database schema for the hostel booking app.", "sk_database_design"),
    ("Cleaned and merged customer data from three branches.", "sk_data_cleaning"),
    ("Presented the results to the department every month.", "sk_presentation"),
    ("Worked closely with designers on the checkout flow.", "sk_teamwork"),
    ("Automated the deployment of the web app.", "sk_ci_cd"),
    ("Built REST-style endpoints for the mobile team.", "sk_rest_api"),
])
def test_phrases_suggest_a_general_skill(sentence, skill_id, skill_extractor):
    cands = skill_extractor.extract({"experience": sentence}, implied=True)
    implied = [c for c in cands if c.implied]
    assert [c.skill_id for c in implied] == [skill_id]


def test_implied_skills_only_when_asked(skill_extractor):
    """Job posts and pasted job descriptions call extract() without implied=True."""
    cands = skill_extractor.extract({"experience": "Made sales charts for the managers."})
    assert not [c for c in cands if c.implied]


def test_negated_phrase_is_left_out(skill_extractor):
    skipped: list[Candidate] = []
    cands = skill_extractor.extract({"summary": "I have never led a team, but I enjoy pairing."}, skipped=skipped,
                                    implied=True)
    assert not [c for c in cands if c.skill_id == "sk_leadership"]
    assert any(c.skill_id == "sk_leadership" for c in skipped)


def test_named_skill_is_not_also_implied(skill_extractor):
    """If the same section already names Data Visualization, the phrase adds nothing."""
    cands = skill_extractor.extract({"experience": "Made sales charts (data visualization in Power BI)."}, implied=True)
    assert not [c for c in cands if c.implied and c.skill_id == "sk_data_visualization"]


def test_no_tool_is_guessed(skill_extractor):
    """'Made sales charts' suggests Data Visualization, never Power BI, Tableau or Excel."""
    cands = skill_extractor.extract({"experience": "Made sales charts for the managers."}, implied=True)
    assert {c.skill_id for c in cands} == {"sk_data_visualization"}


def test_implied_skill_is_flagged_for_review(skill_dictionary, embedding_service):
    cand = Candidate("made sales charts", "experience", "sk_data_visualization", implied=True)
    [result] = normalize_candidates([cand], skill_dictionary, embedding_service, SCORING)
    assert result.confirmed is False and result.confidence == IMPLIED_CONFIDENCE
    assert result.flagged_reason == 'Your resume mentions "made sales charts". That usually means Data Visualization.'


def test_a_real_mention_beats_an_implied_one(skill_dictionary, embedding_service):
    cands = [Candidate("made charts", "experience", "sk_data_visualization", implied=True),
             Candidate("Data Visualization", "skills", "sk_data_visualization")]
    [result] = normalize_candidates(cands, skill_dictionary, embedding_service, SCORING)
    assert result.confirmed is True and result.flagged_reason is None


# ---------- 3. Urdu ----------

def test_urdu_skill_names(skill_extractor):
    cands = skill_extractor.extract({"skills": "پائتھن، جاوا اسکرپٹ، ایکسل", "summary": "ٹیم ورک اور قیادت"})
    assert {c.skill_id for c in cands} >= {"sk_python", "sk_javascript", "sk_excel", "sk_teamwork", "sk_leadership"}


def test_urdu_headings():
    assert heading_of("مہارتیں: پائتھن، ڈیٹا بیس") == ("skills", "پائتھن، ڈیٹا بیس")
    sections = split_sections("Usman Ali\nتعلیم\nBS IT, 2023\nتجربہ\nWeb developer\nمہارتیں\nPython")
    assert sections.get("education") == "BS IT, 2023" and sections.get("skills") == "Python"
    assert sections.get("experience") == "Web developer"


# ---------- 4. sections ----------

@pytest.mark.parametrize("line, section", [
    ("1. Skills", "skills"), ("IV. Projects", "projects"), ("2) Education", "education"),
    ("S K I L L S", "skills"), ("W O R K  E X P E R I E N C E", "experience"), ("Skills section", "skills"),
    ("Toolbox", "skills"), ("What I know", "skills"), ("Where I’ve worked", "experience"),
    ("Things I built", "projects"), ("Who I am", "summary"),
])
def test_more_heading_shapes(line, section):
    assert heading_of(line) == (section, "")


@pytest.mark.parametrize("line", [
    "Python, Java", "Languages: Python, Java", "I built a website with Python and Django.",
    "Lahore, Pakistan", "Software developer at Green Valley Traders",
])
def test_ordinary_lines_are_not_headings(line):
    assert heading_of(line) is None


def test_skill_list_without_a_skills_heading(skill_extractor):
    """No Skills heading: a list line still gets its unknown items checked ("Grafna" -> leftover for the normalizer),
    while a normal sentence doesn't."""
    text = "Ayesha Khan, Lahore\nPython, Docker, Kubernetes, Grafna\nI used Python and Docker for a class project."
    cands = skill_extractor.extract({}, header=text)
    assert "Grafna" in [c.text for c in cands if c.skill_id is None]
    assert not [c for c in cands if c.skill_id is None and "class project" in c.text]


def test_skill_list_lines_ignored_when_a_skills_section_exists(skill_extractor):
    cands = skill_extractor.extract({"skills": "Python", "experience": "Python, Docker, Kubernetes, Grafna"})
    assert "Grafna" not in [c.text for c in cands]
