"""Generate the fictional test resumes in tests/fixtures/resumes/ (NFR-S14: no real people's data).

  strong.pdf     well-structured 2-page resume (headings, contact, bullets, dates, numbers, many skills)
  weak.pdf       one paragraph, no headings, no contact details
  strong.docx    Word resume with list bullets and a skills table
  scanned.pdf    a page that is only a picture with a caption (almost no extractable text)
  not_really.pdf a plain text file renamed to .pdf
(The oversized file is generated inside the test.)

Usage (from skillforge-backend/):  .\\.venv\\Scripts\\python.exe scripts\\make_sample_resumes.py
"""

from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "resumes"

STRONG = {
    "name": "Ayesha Rahman",
    "contact": "ayesha.rahman@example.com | +92 300 0001234 | linkedin.com/in/ayesha-rahman-example | github.com/ayesha-example",
    "sections": [
        ("Summary", [
            "Final-year computer science student who builds full-stack web apps with Python and React. "
            "Interested in applied machine learning and clean, well-tested APIs.",
        ]),
        ("Skills", [
            "Languages: Python, TypeScript, JavaScript, SQL, Java",
            "Frameworks: FastAPI, React.js, Next.js, Django, Vue composition API",
            "Data and AI: Pandas, NumPy, scikit-learn, Postgres DB, Neural nets",
            "Tools: Docker, Git, GitHub Actions, Linux",
            "Other: REST APIs, Agile, Technical writing",
        ]),
        ("Experience", [
            "Software Engineering Intern - Brightpath Labs (Jun 2024 - Aug 2024)",
            "• Built 6 REST API endpoints in FastAPI for an internal reporting tool used by 40 staff.",
            "• Cut report generation time by 35% by adding PostgreSQL indexes and caching.",
            "• Wrote pytest tests that raised coverage from 52% to 81%.",
            "Teaching Assistant - Northfield University (Sep 2023 - May 2024)",
            "• Ran weekly lab sessions on data structures for 60 students.",
            "• Created 12 practice problems in Python with automated grading.",
        ]),
        ("Projects", [
            "SkillMatch - Job skill tracker | github.com/ayesha-example/skillmatch",
            "• React and TypeScript frontend with a FastAPI backend and PostgreSQL database.",
            "• Deployed with Docker on a Linux server; handles 200 daily users.",
            "Crop Yield Predictor (Jan 2024 - Apr 2024)",
            "• Trained scikit-learn regression models on 10,000 rows of farm data with Pandas and NumPy.",
            "• Improved prediction error by 18% with feature engineering.",
        ]),
        ("Education", [
            "BS Computer Science - Northfield University",
            "Sep 2021 - Jun 2025 | CGPA 3.6/4.0",
            "Intermediate (Pre-Engineering) - Lakeside College",
            "2019 - 2021",
        ]),
        ("Certifications", [
            "Machine Learning Crash Course (Google), 2024",
            "Docker Foundations (online course), 2023",
        ]),
    ],
}

WEAK_TEXT = (
    "I am a hard working student looking for a job in software. I know some python and html and I have done a few "
    "projects in university. I am a quick learner and team player and I can work under pressure and I am very "
    "motivated to learn new things every day and I like computers and technology very much since childhood. "
    "I want to grow my career in a good company where I can use my skills and learn from senior people and "
    "contribute to the success of the organization with my dedication and honesty and my good communication."
)

DOCX_PERSON = {
    "name": "Bilal Siddiqui",
    "contact": "bilal.siddiqui@example.com · +92 321 0005678 · github.com/bilal-example",
    "summary": "Data science graduate who turns messy data into clear dashboards and simple predictive models.",
    "skills": [("Programming", "Python, R, SQL"), ("Analysis", "Pandas, Statistics, A/B testing, Excel"),
               ("Visualization", "Tableau, Matplotlib, Power BI"), ("Machine learning", "scikit-learn, XGBoost")],
    "experience": [
        ("Data Analyst Intern, Greenleaf Retail", "Jan 2025 - Present", [
            "Built a weekly sales dashboard in Tableau used by 15 store managers.",
            "Cleaned and merged 3 data sources with Pandas, removing 8% duplicate records.",
            "Ran an A/B test on email campaigns that lifted click-through by 12%.",
        ]),
    ],
    "projects": [
        ("Customer Churn Model", [
            "Trained a scikit-learn logistic regression on 5,000 customers with 0.81 AUC.",
            "Explained the top churn drivers to non-technical stakeholders.",
        ]),
    ],
    "education": ["BS Data Science, Riverside Institute of Technology", "2021 - 2025"],
}


def make_strong_pdf(path: Path) -> None:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4
    y = height - 60

    def footer() -> None:
        c.setFont("Helvetica", 8)
        c.drawString(50, 30, "Ayesha Rahman - Resume")  # repeated on every page: the extractor should drop it

    def line(text: str, font: str = "Helvetica", size: int = 10, gap: int = 15) -> None:
        nonlocal y
        if y < 70:
            footer()
            c.showPage()
            y = height - 60
        c.setFont(font, size)
        c.drawString(50, y, text)
        y -= gap

    line(STRONG["name"], "Helvetica-Bold", 18, 22)
    line(STRONG["contact"], size=9, gap=24)
    for heading, rows in STRONG["sections"]:
        line(heading.upper(), "Helvetica-Bold", 12, 18)
        for row in rows:
            for chunk in _wrap(row, 95):
                line(chunk)
        y -= 8
    # A second page with more detail so the document is long enough and has two pages.
    y = 0
    line("Achievements", "Helvetica-Bold", 12, 18)
    for text in [
        "• Winner, university coding competition 2023 (team of 3, 45 teams).",
        "• Led a 4-person team in a 48-hour hackathon building a health appointment app with React and FastAPI.",
        "• Mentored 10 first-year students in Python programming during spring 2024.",
        "• Wrote 5 technical blog posts on REST API design and testing with pytest.",
        "• Volunteered as a workshop helper teaching Git and GitHub basics to 30 students.",
        "• Presented the final-year project plan to a panel of 4 faculty members.",
    ]:
        for chunk in _wrap(text, 95):
            line(chunk)
    footer()
    c.save()


def make_weak_pdf(path: Path) -> None:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(path), pagesize=A4)
    y = A4[1] - 60
    c.setFont("Helvetica", 10)
    for chunk in _wrap(WEAK_TEXT, 100):
        c.drawString(50, y, chunk)
        y -= 14
    c.save()


def make_scanned_pdf(path: Path) -> None:
    """Simulates a scanned page: shapes only, plus a tiny caption."""
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFillGray(0.85)
    for i in range(30):
        c.rect(50, A4[1] - 80 - i * 22, 480 - (i % 5) * 40, 12, fill=1, stroke=0)
    c.setFillGray(0)
    c.setFont("Helvetica", 8)
    c.drawString(50, 40, "Scanned page 1")
    c.save()


def make_docx(path: Path) -> None:
    import docx

    p = DOCX_PERSON
    d = docx.Document()
    d.add_paragraph(p["name"])
    d.add_paragraph(p["contact"])
    d.add_heading("Professional Summary", level=2)
    d.add_paragraph(p["summary"])
    d.add_heading("Skills", level=2)
    table = d.add_table(rows=0, cols=2)
    for label, values in p["skills"]:
        row = table.add_row().cells
        row[0].text, row[1].text = label, values
    d.add_heading("Experience", level=2)
    for title, dates, bullets in p["experience"]:
        d.add_paragraph(f"{title} ({dates})")
        for b in bullets:
            d.add_paragraph(b, style="List Bullet")
    d.add_heading("Projects", level=2)
    for title, bullets in p["projects"]:
        d.add_paragraph(title)
        for b in bullets:
            d.add_paragraph(b, style="List Bullet")
    d.add_heading("Education", level=2)
    for row in p["education"]:
        d.add_paragraph(row)
    d.save(str(path))


def _wrap(text: str, width: int) -> list[str]:
    words, lines, current = text.split(), [], ""
    for word in words:
        if len(current) + len(word) + 1 > width:
            lines.append(current)
            current = "  " + word if current.startswith("•") else word
        else:
            current = f"{current} {word}".strip() if current else word
    if current:
        lines.append(current)
    return lines


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    make_strong_pdf(OUT / "strong.pdf")
    make_weak_pdf(OUT / "weak.pdf")
    make_scanned_pdf(OUT / "scanned.pdf")
    make_docx(OUT / "strong.docx")
    (OUT / "not_really.pdf").write_text("This is a plain text file pretending to be a PDF.\n", encoding="utf-8")
    for f in sorted(OUT.iterdir()):
        print(f"{f.name:16s} {f.stat().st_size:>7,d} bytes")


if __name__ == "__main__":
    main()
