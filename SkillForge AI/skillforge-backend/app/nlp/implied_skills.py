"""Skills a resume shows through what the person did, without naming them (added 2026-12-04).

"Built dashboards for the sales team" never says "Data Visualization", but that is the skill. Each rule below links
a phrase to one general skill (a concept, method or soft skill), never to a specific tool: "built dashboards" does not
tell us whether it was Power BI, Tableau or Excel, so guessing a tool would be making it up.

Every match is only a suggestion: the user sees 'Your resume mentions "built dashboards". That usually means Data
Visualization.' and keeps or removes it (FR-15). Negated phrases ("never led a team") are left out like any other
mention. Only resume analysis uses these rules; job posts and pasted job descriptions do not.
Team: review this list with the seed data (data/seed/REVIEW.md, "Implied skills").
"""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ImpliedRule:
    skill_id: str
    pattern: re.Pattern[str]


def _rule(skill_id: str, pattern: str) -> ImpliedRule:
    return ImpliedRule(skill_id, re.compile(pattern, re.I))


# Verbs for "made something" used in several rules.
_MADE = r"(?:built|build|building|created|create|creating|designed|design|designing|developed|develop|developing|made|making)"

IMPLIED_RULES: tuple[ImpliedRule, ...] = (
    _rule("sk_data_visualization", rf"\b{_MADE}\s+(?:[\w'-]+\s+){{0,3}}(?:dashboards?|charts|graphs|visuali[sz]ations?)\b"),
    _rule("sk_data_visualization", r"\b(?:visuali[sz]ed|visuali[sz]ing)\s+(?:the\s+)?(?:data|results|trends|sales|metrics)\b"),
    _rule("sk_machine_learning", r"\b(?:trained|train|training|fine[- ]?tuned)\s+(?:[\w'-]+\s+){0,3}(?:models?|classifiers?|regressors?)\b"),
    _rule("sk_machine_learning", rf"\b{_MADE}\s+(?:[\w'-]+\s+){{0,3}}(?:prediction|predictive|classification|recommendation)\s+(?:models?|systems?|engines?)\b"),
    _rule("sk_nlp", r"\b(?:sentiment analysis|text classification|named entity recognition|chatbots?)\b"),
    _rule("sk_computer_vision", r"\b(?:object detection|image classification|face recognition|facial recognition|image segmentation)\b"),
    _rule("sk_time_series", r"\b(?:forecast(?:ed|ing)?)\s+(?:[\w'-]+\s+){0,2}(?:sales|demand|prices|revenue|traffic|usage)\b"),
    _rule("sk_data_cleaning", r"\b(?:cleaned|cleaning|cleansed|cleansing|preprocessed|preprocessing)\s+(?:[\w'-]+\s+){0,3}(?:data\s+sources?|datasets?|data|records)\b"),
    _rule("sk_eda", r"\b(?:explored|exploring)\s+(?:[\w'-]+\s+){0,2}(?:data|datasets?)\b"),
    _rule("sk_etl", rf"\b{_MADE}\s+(?:[\w'-]+\s+){{0,3}}data\s+pipelines?\b"),
    _rule("sk_database_design", rf"\b{_MADE}\s+(?:[\w'-]+\s+){{0,3}}(?:database schemas?|database|schemas?|data models?)\b"),
    _rule("sk_rest_api", rf"\b{_MADE}\s+(?:[\w'-]+\s+){{0,3}}(?:apis?\s+endpoints|apis?|endpoints|back-?end services?)\b"),
    _rule("sk_responsive_design", r"\b(?:mobile[- ]friendly|works? (?:well )?on (?:phones|mobile)|responsive (?:website|web ?site|pages?|layouts?|ui))\b"),
    _rule("sk_ci_cd", r"\b(?:automated|automating|set up|setting up)\s+(?:[\w'-]+\s+){0,3}(?:deployments?|builds|releases|testing)\b"),
    _rule("sk_ux_design", rf"\b{_MADE}\s+(?:[\w'-]+\s+){{0,3}}(?:wireframes?|mock-?ups|prototypes|user interfaces?)\b"),
    _rule("sk_leadership", r"\b(?:led|leading|lead|managed|managing|supervised|mentored|mentoring)\s+(?:a\s+)?(?:team|group|squad)\b"),
    _rule("sk_leadership", r"\b(?:team lead|team leader|led a team of \d+(?:\s+[\w'-]+)?|president of|captain of)\b"),
    _rule("sk_leadership", r"\b(?:mentored|coached|trained)\s+(?:\d+\s+)?(?:[\w'-]+\s+){0,2}(?:students|juniors|interns|members|developers|engineers|colleagues|people)\b"),
    _rule("sk_teamwork", r"\b(?:worked|working|collaborated|collaborating)\s+(?:closely\s+)?(?:with|in|as part of)\s+(?:a\s+)?(?:team|teams|designers|developers|colleagues)\b"),
    _rule("sk_presentation", r"\b(?:presented|presenting|gave (?:a\s+)?(?:talks?|presentations?))\s+(?:[\w'-]+\s+){0,3}(?:to|at)\b"),
    _rule("sk_technical_writing", r"\b(?:wrote|writing|written|authored)\s+(?:the\s+)?(?:[\w'-]+\s+){0,2}(?:documentation|user (?:guides?|manuals?)|technical (?:reports?|docs))\b"),
    _rule("sk_agile", r"\b(?:sprints?|stand-?ups|sprint planning|retrospectives)\b"),
    _rule("sk_project_management", r"\b(?:managed|managing|planned|coordinated|coordinating)\s+(?:the\s+)?(?:[\w'-]+\s+){0,2}(?:projects?|timelines?|deadlines|deliver(?:y|ies))\b"),
    _rule("sk_problem_solving", r"\b(?:troubleshot|troubleshooting|debugged|debugging|diagnosed|resolved)\s+(?:[\w'-]+\s+){0,3}(?:issues|problems|bugs|errors|faults)\b"),
    _rule("sk_communication", r"\b(?:communicated|explained|liaised|reported)\s+(?:[\w'-]+\s+){0,3}(?:to|with)\s+(?:the\s+)?(?:clients?|customers?|stakeholders|management|users)\b"),
)
