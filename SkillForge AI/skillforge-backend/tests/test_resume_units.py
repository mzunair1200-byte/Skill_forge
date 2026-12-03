"""Phase 3 unit tests: validator (Table 5.16), text extraction, sections, normalizer, ATS score, entries."""

import io
import zipfile

import pytest

from app.config import SCORING
from app.nlp.skill_extractor import Candidate
from app.nlp.skill_normalizer import clean_term, normalize_candidates
from app.services.resume_analyzer import entries
from app.services.resume_analyzer.ats_scorer import score_resume
from app.services.resume_analyzer.sections import heading_of, split_sections
from app.services.resume_analyzer.text_extractor import ExtractedDoc, _clean_lines, _drop_repeated_lines, extract
from app.services.resume_analyzer.validator import UploadRejected, validate_upload
from tests.conftest import FIXTURES

MB = 1024 * 1024


def _read(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


# ---------- Table 5.16 validator ----------

def test_rule1_wrong_extension_is_415():
    with pytest.raises(UploadRejected) as err:
        validate_upload("resume.txt", b"hello", 5 * MB)
    assert err.value.status_code == 415


def test_rule1_fake_pdf_signature_is_415():
    with pytest.raises(UploadRejected) as err:
        validate_upload("not_really.pdf", _read("not_really.pdf"), 5 * MB)
    assert err.value.status_code == 415


def test_rule1_fake_docx_is_415():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("hello.txt", "not a word document")
    with pytest.raises(UploadRejected) as err:
        validate_upload("resume.docx", buf.getvalue(), 5 * MB)
    assert err.value.status_code == 415


def test_rule2_too_large_is_413():
    with pytest.raises(UploadRejected) as err:
        validate_upload("resume.pdf", b"%PDF-1.4" + b"0" * (5 * MB), 5 * MB)
    assert err.value.status_code == 413


def test_rule3_corrupt_pdf_is_422():
    with pytest.raises(UploadRejected) as err:
        validate_upload("resume.pdf", b"%PDF-1.4\nthis is not really a pdf body", 5 * MB)
    assert err.value.status_code == 422


def test_rule3_password_protected_pdf_is_422():
    import pymupdf

    doc = pymupdf.open()
    doc.new_page().insert_text((72, 72), "secret resume")
    data = doc.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, owner_pw="owner", user_pw="user")
    with pytest.raises(UploadRejected) as err:
        validate_upload("resume.pdf", data, 5 * MB)
    assert err.value.status_code == 422
    assert "password" in err.value.message


def test_rule5_valid_files_pass():
    assert validate_upload("Strong.PDF", _read("strong.pdf"), 5 * MB) == "pdf"
    assert validate_upload("strong.docx", _read("strong.docx"), 5 * MB) == "docx"


# ---------- text extraction ----------

def test_pdf_extraction_drops_repeated_footer_and_keeps_lines():
    doc = extract("pdf", _read("strong.pdf"))
    assert len(doc.pages) == 2
    assert "Ayesha Rahman - Resume" not in doc.text  # footer on every page
    assert doc.text.startswith("Ayesha Rahman")
    assert "SKILLS\n" in doc.text


def test_docx_extraction_reads_tables_and_bullets():
    doc = extract("docx", _read("strong.docx"))
    assert "Programming | Python, R, SQL" in doc.text
    assert "• Built a weekly sales dashboard" in doc.text


def test_cleanup_joins_hyphenated_words_and_removes_page_numbers():
    pages = [_clean_lines("Built scal-\nable services\nPage 1 of 2"), _clean_lines("More text\n2")]
    cleaned = _drop_repeated_lines(pages)
    assert cleaned[0] == ["Built scalable services"]
    assert cleaned[1] == ["More text"]


# ---------- sections ----------

def test_heading_detection():
    assert heading_of("WORK EXPERIENCE") == ("experience", "")
    assert heading_of("Technical Skills:") == ("skills", "")
    assert heading_of("Skills: Python, Java") == ("skills", "Python, Java")
    assert heading_of("Languages: Python, Java") is None  # a label inside Skills, not a new section
    assert heading_of("Built an experience-tracking app for 200 users") is None


def test_split_sections():
    s = split_sections("Jane Doe\njane@example.com\nSUMMARY\nHello\nSkills: Python\nGo, SQL\nEducation\nBS CS")
    assert s.header == "Jane Doe\njane@example.com"
    assert s.headings == ["summary", "skills", "education"]
    assert s.get("skills") == "Python\nGo, SQL"


# ---------- extractor + normalizer (real models) ----------

@pytest.mark.parametrize("text, expected", [
    ("ReactJS", "sk_react"),
    ("Postgres", "sk_postgresql"),
    ("Python 3.11", "sk_python"),
    ("k8s", "sk_kubernetes"),
    ("Neural nets", "sk_deep_learning"),  # not in the dictionary: mapped by embedding similarity
])
def test_normalizer_maps_terms(text, expected, skill_dictionary, embedding_service):
    [result] = normalize_candidates([Candidate(text, "skills")], skill_dictionary, embedding_service, SCORING)
    assert result.skill_id == expected
    assert result.confirmed is True
    assert result.original_name == text


def test_normalizer_flags_borderline_and_drops_unrelated(skill_dictionary, embedding_service):
    results = normalize_candidates(
        [Candidate("Cloud deployment", "skills"), Candidate("Cooking", "skills")],
        skill_dictionary, embedding_service, SCORING,
    )
    assert len(results) == 1  # "Cooking" dropped
    flagged = results[0]
    assert flagged.confirmed is False
    assert SCORING.T_FLAG_MIN <= flagged.confidence < SCORING.T_SKILL_MATCH
    assert flagged.flagged_reason.startswith('Your resume says "Cloud deployment". We think this might be')


@pytest.mark.parametrize("word, expected", [
    ("pyhton", "sk_python"), ("javascipt", "sk_javascript"), ("dokcer", "sk_docker"), ("kuberentes", "sk_kubernetes"),
    ("reach", None), ("flash", None), ("report", None), ("design", None), ("swfit", None),
])
def test_closest_spelling(word, expected, seed_data):
    """Phase E7: one typo away from a name/alias; short and case-sensitive names are never matched by spelling."""
    from app.nlp.skill_dictionary import SkillDictionary

    found = SkillDictionary.from_seed(seed_data).closest_spelling(word)
    assert (found.skill_id if found else None) == expected


def test_normalizer_flags_typos_as_the_right_skill(skill_dictionary, embedding_service):
    """'Javascipt' used to be suggested as Java (closer in meaning); now it is 'Did you mean JavaScript?'."""
    [result] = normalize_candidates([Candidate("Javascipt", "skills")], skill_dictionary, embedding_service, SCORING)
    assert result.skill_id == "sk_javascript" and result.confirmed is False
    assert result.flagged_reason == 'Your resume says "Javascipt". Did you mean JavaScript?'


def test_clean_term():
    assert clean_term("  Python 3.11 ") == "python"
    assert clean_term("(Docker)") == "docker"
    assert clean_term("C++") == "c++"
    assert clean_term("Node.js") == "node.js"


def test_case_sensitive_names_only_in_skills_section(skill_extractor):
    in_skills = skill_extractor.find_exact("Python, Go, C, R", "skills")
    assert {c.skill_id for c in in_skills} >= {"sk_python", "sk_go", "sk_c", "sk_r"}
    in_experience = skill_extractor.find_exact("Go-to-market plan; grade C; built in Python", "experience")
    assert {c.skill_id for c in in_experience} == {"sk_python"}


def test_longest_match_wins(skill_extractor):
    ids = [c.skill_id for c in skill_extractor.find_exact("C++ and C# and Spring Boot", "skills")]
    assert "sk_cpp" in ids and "sk_csharp" in ids and "sk_spring_boot" in ids
    assert "sk_c" not in ids


# ---------- negation / intent (Phase E1) ----------

@pytest.mark.parametrize("sentence", [
    "No experience with Java.",
    "I have no prior experience in Java",
    "Not familiar with Java yet.",
    "Unfamiliar with Java",
    "Never used Java",
    "Currently learning Java",
    "Planning to learn Java next semester.",
    "I want to learn Java",
    "Would like to learn Java and Spring.",
    "Eager to learn Java",
    "Interested in learning Java",
    "Learning: Java",
    "No experience with Python, C#, or Java",
])
def test_negated_mentions_are_left_out(sentence, skill_extractor):
    ids = {c.skill_id for c in skill_extractor.find_exact(sentence, "experience")}
    assert "sk_java" not in ids, sentence


@pytest.mark.parametrize("sentence", [
    "Experience with Java and Spring Boot.",
    "Built a REST API in Java.",
    "Machine Learning: Java",  # a skills-table label, not "learning"
    "No experience required. Built tools in Java.",  # negation is in the previous sentence
    "No Docker experience but strong in Java",  # contrast word ends the negated part
    "Currently learning Docker; shipped three apps in Java",
    "Knowledge of Java",
])
def test_normal_mentions_still_match(sentence, skill_extractor):
    ids = {c.skill_id for c in skill_extractor.find_exact(sentence, "experience")}
    assert "sk_java" in ids, sentence


def test_negated_skills_section_lines_are_skipped_and_reported(skill_extractor):
    skipped: list = []
    cands = skill_extractor.extract(
        {"skills": "Languages: Python, SQL\nCurrently learning: Docker, Kubernetes, Rustacean tooling"},
        skipped=skipped,
    )
    ids = {c.skill_id for c in cands if c.skill_id}
    assert {"sk_python", "sk_sql"} <= ids
    assert "sk_docker" not in ids and "sk_kubernetes" not in ids
    assert not any(c.skill_id is None and "Rustacean" in c.text for c in cands)  # leftover on a learning line
    assert {c.text for c in skipped} >= {"Docker", "Kubernetes", "Rustacean tooling"}


def test_skills_section_leftovers_skip_partial_matches(skill_extractor):
    cands = skill_extractor.extract({"skills": "Data and AI: Postgres DB, Web scraping\nProgramming | Python"})
    leftovers = [c.text for c in cands if c.skill_id is None]
    assert leftovers == ["Web scraping"]  # "DB" belongs to Postgres; "Programming", "Data", "AI" are labels


# ---------- ATS scorer ----------

def _score(name: str, skill_extractor, skill_dictionary, embedding_service):
    doc = extract(name.rsplit(".", 1)[1], _read(name))
    sections = split_sections(doc.text)
    found = normalize_candidates(skill_extractor.extract(sections.by_name, sections.header),
                                 skill_dictionary, embedding_service, SCORING)
    return score_resume(doc, sections, sum(f.confirmed for f in found), SCORING)


def test_strong_resume_scores_higher_than_weak(skill_extractor, skill_dictionary, embedding_service):
    strong = _score("strong.pdf", skill_extractor, skill_dictionary, embedding_service)
    weak = _score("weak.pdf", skill_extractor, skill_dictionary, embedding_service)
    assert strong.total > weak.total
    assert strong.total >= 80 and weak.total <= 40
    for result in (strong, weak):
        assert set(result.criteria) == set(SCORING.ATS_WEIGHTS)
        assert all(0 <= v <= 100 for v in result.criteria.values())
        assert 0 <= result.total <= 100
    assert weak.suggestions and all(s["severity"] in ("high", "medium") for s in weak.suggestions)
    assert {s["criterion"] for s in weak.suggestions} >= {"section_availability", "contact_information"}


def test_suggestion_names_failed_checks():
    doc = ExtractedDoc("pdf", "Jane Doe\nI like computers.", ["Jane Doe\nI like computers."])
    result = score_resume(doc, split_sections(doc.text), 0, SCORING)
    contact = next(s for s in result.suggestions if s["criterion"] == "contact_information")
    assert "email" in contact["message"] and "phone" in contact["message"]
    assert "full name" not in contact["message"]  # the first line is a name, so that check passed


# ---------- entries ----------

def test_parse_education_and_experience():
    edu = entries.parse_education("BS Computer Science - Northfield University\nSep 2021 - Jun 2025 | CGPA 3.6/4.0")
    assert (edu[0].degree, edu[0].field, edu[0].institution) == ("BS", "Computer Science", "Northfield University")
    assert (edu[0].start_year, edu[0].end_year) == (2021, 2025)

    exp = entries.parse_experience(
        "Data Analyst Intern, Greenleaf Retail (Jan 2025 - Present)\n• Built dashboards\n"
        "Teaching Assistant - Northfield University (Sep 2023 - May 2024)\n• Ran labs"
    )
    assert [(e.title, e.organization, e.type) for e in exp] == [
        ("Data Analyst Intern", "Greenleaf Retail", "internship"),
        ("Teaching Assistant", "Northfield University", "job"),
    ]
    assert (exp[0].start_date, exp[0].end_date) == ("Jan 2025", None)
    assert exp[1].end_date == "May 2024"
    assert exp[0].description == "Built dashboards"
