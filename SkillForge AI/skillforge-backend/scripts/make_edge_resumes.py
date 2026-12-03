"""Generate the edge-case resumes in tests/fixtures/edge_resumes/ (plan Phase E7) and their expected results.

The expected results (expected.json) were written together with the resumes, BEFORE the analyzer was run on them,
so a failure is a real failure and not an expectation moved to fit the result. All people and companies are made up
(NFR-S14).

Each case:  file, what it tests, expected HTTP status, skills that must be found, skills that must NOT be found,
and skills that may be found or flagged for review (misspellings: never silently turned into something else).

Usage (from skillforge-backend/):  .\\.venv\\Scripts\\python.exe scripts\\make_edge_resumes.py
Check them against the running backend:  .\\.venv\\Scripts\\python.exe scripts\\check_edge_resumes.py
"""

import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "edge_resumes"

CONTACT = "{email} | +92 300 0009999 | github.com/{handle}-example"

CASES = [
    {
        "file": "two_column.pdf",
        "tests": "Two-column layout: skills on the left, experience on the right (lines side by side in the PDF)",
        "status": 200,
        "must_have": ["Python", "Docker", "PostgreSQL", "Git", "FastAPI"],
        "must_not_have": [],
    },
    {
        "file": "skills_table.docx",
        "tests": "Skills written in a three-column Word table",
        "status": 200,
        "must_have": ["Django", "Flask", "PostgreSQL", "Redis", "Git", "Linux"],
        "must_not_have": [],
    },
    {
        "file": "unusual_headings.pdf",
        "tests": "Unusual headings: Toolbox, Where I've worked, Things I built",
        "status": 200,
        "must_have": ["Kubernetes", "Terraform", "AWS", "Ansible"],
        "must_not_have": [],
    },
    {
        "file": "no_headings.pdf",
        "tests": "No headings at all, only paragraphs",
        "status": 200,
        "must_have": ["React", "Node.js", "MongoDB", "TypeScript"],
        "must_not_have": [],
    },
    {
        "file": "very_short.pdf",
        "tests": "Very short: one line with a name and a job title",
        "status": 422,
        "must_have": [],
        "must_not_have": [],
    },
    {
        "file": "six_pages.pdf",
        "tests": "Six pages long; skills on the first, fourth and last page; must finish within 30 s (NFR-P03)",
        "status": 200,
        "must_have": ["Python", "Kotlin", "Rust"],
        "must_not_have": [],
        "max_seconds": 30,
    },
    {
        "file": "image_only.pdf",
        "tests": "Image only: shapes, no text layer (like a scan)",
        "status": 422,
        "must_have": [],
        "must_not_have": [],
    },
    {
        "file": "misspellings.pdf",
        "tests": "Misspelled skills: Pyhton, ReactJS, Javascipt, Postgress, Dokcer",
        "status": 200,
        "must_have": ["React"],
        "must_not_have": [],
        # found as the right skill, or flagged with that skill as the suggestion, or left out; never another skill
        "found_or_flagged": ["Python", "JavaScript", "PostgreSQL", "Docker"],
        "max_skills": 5,
    },
    {
        "file": "negations.pdf",
        "tests": "Negations: no experience with Java, currently learning Docker, would like to learn Kubernetes",
        "status": 200,
        "must_have": ["Python", "Git", "SQL"],
        "must_not_have": ["Java", "Docker", "Kubernetes"],
    },
    {
        "file": "everyday_words.pdf",
        "tests": "Everyday words that are also skill names: go, R&D, swift, spring, rest",
        "status": 200,
        "must_have": ["Excel", "Communication"],
        "must_not_have": ["Go", "R", "Swift", "Spring Boot", "REST APIs"],
    },
    {
        "file": "non_tech.pdf",
        "tests": "Non-technical resume (accountant)",
        "status": 200,
        "must_have": ["Excel", "Communication"],
        "must_not_have": ["Python", "SQL", "Java", "JavaScript", "Machine Learning"],
    },
    {
        "file": "mixed_urdu.docx",
        "tests": "Mixed English and Urdu text",
        "status": 200,
        "must_have": ["Python", "SQL", "Django"],
        "must_not_have": [],
    },
    {
        "file": "grouped_tools.pdf",
        "tests": "Tools that used to be grouped under another tool: Vite, Keras, Cypress, Grafana",
        "status": 200,
        "must_have": ["Vite", "Keras", "Cypress", "Grafana"],
        "must_not_have": ["Webpack", "TensorFlow", "Playwright", "Prometheus"],
    },
]


# ---------- PDF helpers ----------

def _pdf(path: Path):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    return canvas.Canvas(str(path), pagesize=A4), A4


def _wrap(text: str, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


def simple_pdf(path: Path, name: str, contact: str, blocks: list[tuple[str | None, list[str]]], width: int = 95) -> None:
    """Heading (or None) + lines, flowing over as many pages as needed."""
    c, (w, h) = _pdf(path)
    y = h - 60

    def line(text, font="Helvetica", size=10, gap=15):
        nonlocal y
        if y < 60:
            c.showPage()
            y = h - 60
        c.setFont(font, size)
        c.drawString(50, y, text)
        y -= gap

    line(name, "Helvetica-Bold", 16, 20)
    if contact:
        line(contact, size=9, gap=22)
    for heading, rows in blocks:
        if heading:
            line(heading.upper(), "Helvetica-Bold", 12, 18)
        for row in rows:
            for chunk in _wrap(row, width):
                line(chunk)
        y -= 8
    c.save()


EXPERIENCE_FILLER = [
    "• Worked with a small team to plan, build and test features every two weeks.",
    "• Wrote clear documentation and helped new team members get started.",
    "• Fixed bugs reported by users and kept the issue list short.",
]


def make_two_column(path: Path) -> None:
    c, (w, h) = _pdf(path)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, h - 60, "Hamza Tariq")
    c.setFont("Helvetica", 9)
    c.drawString(50, h - 78, CONTACT.format(email="hamza.tariq@example.com", handle="hamza"))
    left = ["SKILLS", "Python", "Docker", "PostgreSQL", "Git", "", "EDUCATION", "BS Software Engineering",
            "Eastbrook University", "2021 - 2025"]
    right = ["EXPERIENCE", "Backend Intern - Nova Systems (Jun 2024 - Aug 2024)",
             "• Built REST APIs with FastAPI for an inventory tool.", "• Wrote tests and fixed 30 bugs.",
             "Lab Assistant - Eastbrook University (2023 - 2024)", "• Helped 50 students in programming labs.",
             "", "PROJECTS", "Library App - a small web app for a school library.",
             "• Used by 3 teachers to track 800 books."]
    y = h - 110
    for i in range(max(len(left), len(right))):
        for x, col in ((50, left), (230, right)):
            if i < len(col) and col[i]:
                bold = col[i].isupper()
                c.setFont("Helvetica-Bold" if bold else "Helvetica", 11 if bold else 10)
                c.drawString(x, y, col[i])
        y -= 16
    c.save()


def make_skills_table(path: Path) -> None:
    import docx

    d = docx.Document()
    d.add_paragraph("Mariam Javed")
    d.add_paragraph(CONTACT.format(email="mariam.javed@example.com", handle="mariam"))
    d.add_heading("Summary", level=2)
    d.add_paragraph("Backend developer who likes building reliable web services and clean databases.")
    d.add_heading("Skills", level=2)
    t = d.add_table(rows=1, cols=3)
    t.rows[0].cells[0].text, t.rows[0].cells[1].text, t.rows[0].cells[2].text = "Area", "Tools", "Years"
    for row in [("Backend", "Django, Flask", "2"), ("Databases", "PostgreSQL, Redis", "2"), ("Tools", "Git, Linux", "3")]:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = v
    d.add_heading("Experience", level=2)
    d.add_paragraph("Junior Backend Developer, Cedar Apps (Jul 2024 - Present)")
    for b in ["Built and maintained 12 API endpoints used by a mobile app.", "Cut slow queries from 2 s to 300 ms."]:
        d.add_paragraph(b, style="List Bullet")
    d.add_heading("Education", level=2)
    d.add_paragraph("BS Computer Science, Hillview University, 2020 - 2024")
    d.save(str(path))


def make_mixed_urdu(path: Path) -> None:
    import docx

    d = docx.Document()
    d.add_paragraph("Usman Ali")
    d.add_paragraph(CONTACT.format(email="usman.ali@example.com", handle="usman"))
    d.add_heading("Summary", level=2)
    d.add_paragraph("Software developer from Lahore. میں ایک سافٹ ویئر ڈویلپر ہوں اور ویب ایپس بناتا ہوں۔")
    d.add_heading("Skills", level=2)
    d.add_paragraph("Python, SQL, Django")
    d.add_paragraph("مہارتیں: پائتھن، ڈیٹا بیس")
    d.add_heading("Experience", level=2)
    d.add_paragraph("Web Developer, Green Valley Traders (2023 - Present)")
    d.add_paragraph("Built an order tracking website for 20 shops. دکانوں کے لیے آرڈر ٹریکنگ ویب سائٹ بنائی۔", style="List Bullet")
    d.add_heading("Education", level=2)
    d.add_paragraph("BS Information Technology, Riverbank College, 2019 - 2023")
    d.save(str(path))


def make_image_only(path: Path) -> None:
    c, (w, h) = _pdf(path)
    c.setFillGray(0.8)
    for i in range(32):
        c.rect(50, h - 80 - i * 22, 470 - (i % 4) * 50, 12, fill=1, stroke=0)
    c.save()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    make_two_column(OUT / "two_column.pdf")
    make_skills_table(OUT / "skills_table.docx")
    simple_pdf(OUT / "unusual_headings.pdf", "Zainab Qureshi", CONTACT.format(email="zainab.q@example.com", handle="zainab"), [
        ("Toolbox", ["Kubernetes, Terraform, AWS, Ansible"]),
        ("Where I've worked", ["Cloud Support Intern - Skyline Hosting (Jan 2025 - Jun 2025)",
                               "• Kept 40 customer servers patched and monitored.", *EXPERIENCE_FILLER]),
        ("Things I built", ["Home Lab - a small cluster of three old laptops running my own services.",
                            "• Automated the setup so a new machine joins in ten minutes."]),
        ("Learning", ["BS Computer Science, Northgate University, 2021 - 2025"]),
    ])
    simple_pdf(OUT / "no_headings.pdf", "Fatima Noor", CONTACT.format(email="fatima.noor@example.com", handle="fatima"), [
        (None, ["I build web apps with React and Node.js and keep the data in MongoDB. Last year I worked as a "
                "frontend intern at Brightwave Studio (Jun 2024 - Sep 2024), where I moved an old JavaScript code "
                "base to TypeScript and added 25 unit tests.",
                "Before that I finished a BS in Computer Science at Lakeview University (2020 - 2024). My final "
                "project was a booking site for a sports club used by 150 members.",
                "I enjoy working in small teams, writing clear notes for others, and learning a new tool each month."]),
    ])
    simple_pdf(OUT / "very_short.pdf", "Sara Ahmed", "", [(None, ["Python developer."])])
    pages = []
    for n in range(1, 7):
        rows = [f"Role {n} - Example Company {n} (20{14 + n} - 20{15 + n})", *EXPERIENCE_FILLER * 5]
        if n == 1:
            rows.insert(1, "• Built data scripts in Python for the finance team.")
        if n == 4:
            rows.insert(1, "• Built an Android app in Kotlin for field staff.")
        if n == 6:
            rows.insert(1, "• Rewrote a slow service in Rust, cutting memory use by half.")
        pages.append(("Experience" if n == 1 else None, rows))
    simple_pdf(OUT / "six_pages.pdf", "Imran Sheikh", CONTACT.format(email="imran.sheikh@example.com", handle="imran"),
               pages + [("Education", ["BS Computer Science, Old Town University, 2010 - 2014"])])
    make_image_only(OUT / "image_only.pdf")
    simple_pdf(OUT / "misspellings.pdf", "Ahmed Raza", CONTACT.format(email="ahmed.raza@example.com", handle="ahmedr"), [
        ("Skills", ["Pyhton, ReactJS, Javascipt, Postgress, Dokcer"]),
        ("Experience", ["Junior Developer - Kite Labs (2024 - Present)", *EXPERIENCE_FILLER]),
        ("Education", ["BS Computer Science, Southfield University, 2020 - 2024"]),
    ])
    simple_pdf(OUT / "negations.pdf", "Hira Khan", CONTACT.format(email="hira.khan@example.com", handle="hira"), [
        ("Summary", ["Data-minded graduate. I have no experience with Java. Currently learning Docker. "
                     "I would like to learn Kubernetes next year."]),
        ("Skills", ["Python, Git, SQL"]),
        ("Experience", ["Data Intern - Bluefin Analytics (2024)", "• Wrote SQL reports for 3 teams.", *EXPERIENCE_FILLER]),
        ("Education", ["BS Statistics, Westfield University, 2020 - 2024"]),
    ])
    simple_pdf(OUT / "everyday_words.pdf", "Bilal Akhtar", CONTACT.format(email="bilal.akhtar@example.com", handle="bilala"), [
        ("Experience", ["Operations Assistant - Fresh Basket Foods (2022 - 2025)",
                        "• I had to go to client sites every week to check stock.",
                        "• Worked closely with the R&D team on new packaging.",
                        "• Ensured swift delivery of orders during the busy spring season.",
                        "• Helped the rest of the team plan weekly schedules."]),
        ("Skills", ["Excel, Communication"]),
        ("Education", ["BBA, Central Commerce College, 2018 - 2022"]),
    ])
    simple_pdf(OUT / "non_tech.pdf", "Ayesha Siddiqa", CONTACT.format(email="ayesha.s@example.com", handle="ayeshas"), [
        ("Summary", ["Accountant with four years of experience in small and medium businesses."]),
        ("Skills", ["Bookkeeping, QuickBooks, Excel, Financial reporting, Communication"]),
        ("Experience", ["Accountant - Harbor Traders (2021 - Present)", "• Closed the monthly books for 3 companies.",
                        "• Prepared tax files and payroll for 45 staff."]),
        ("Education", ["B.Com, City Commerce College, 2016 - 2020"]),
    ])
    make_mixed_urdu(OUT / "mixed_urdu.docx")
    simple_pdf(OUT / "grouped_tools.pdf", "Daniyal Iqbal", CONTACT.format(email="daniyal.i@example.com", handle="daniyal"), [
        ("Skills", ["Vite, Keras, Cypress, Grafana"]),
        ("Experience", ["Developer - Harbor Light Software (2023 - Present)", *EXPERIENCE_FILLER]),
        ("Education", ["BS Software Engineering, Northfield University, 2019 - 2023"]),
    ])
    (OUT / "expected.json").write_text(json.dumps(CASES, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for f in sorted(OUT.iterdir()):
        print(f"{f.name:22s} {f.stat().st_size:>8,d} bytes")


if __name__ == "__main__":
    main()
