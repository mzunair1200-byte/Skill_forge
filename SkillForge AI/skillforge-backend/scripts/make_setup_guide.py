"""Build "SkillForge AI/SETUP_GUIDE.pdf": step-by-step setup and test guide for a teammate's Windows laptop.

Usage (from skillforge-backend/):  .\\.venv\\Scripts\\python.exe scripts\\make_setup_guide.py
Uses only the PDF's built-in fonts, so avoid characters they lack (arrows, check marks, >=).
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, XPreformatted,
)

OUT = Path(__file__).resolve().parents[2] / "SETUP_GUIDE.pdf"
REPO = "https://github.com/mzunair1200-byte/Skill_forge"

INK = colors.HexColor("#18181b")
MUTED = colors.HexColor("#52525b")
LINE = colors.HexColor("#e4e4e7")
SOFT = colors.HexColor("#f4f4f5")
ACCENT = colors.HexColor("#27272a")
WARN_BG = colors.HexColor("#fffbeb")
WARN_LINE = colors.HexColor("#f59e0b")

base = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("title", parent=base["Title"], fontName="Helvetica-Bold", fontSize=24, leading=29,
                            textColor=INK, alignment=TA_LEFT, spaceAfter=4),
    "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=11.5, leading=16, textColor=MUTED,
                               spaceAfter=14),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=INK, spaceBefore=16,
                         spaceAfter=7, keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=INK, spaceBefore=10,
                         spaceAfter=4, keepWithNext=1),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14.5, textColor=INK, spaceAfter=6),
    "small": ParagraphStyle("small", fontName="Helvetica", fontSize=8.8, leading=12, textColor=MUTED, spaceAfter=4),
    "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=10, leading=14.5, textColor=INK, leftIndent=14,
                             bulletIndent=3, spaceAfter=3),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=8.6, leading=11.6, textColor=INK),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=9, leading=12, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Helvetica-Bold", fontSize=9, leading=12, textColor=INK),
}


def p(text, style="body"):
    return Paragraph(text, S[style])


def bullets(items):
    return [Paragraph(i, S["bullet"], bulletText="•") for i in items]


def code(text):
    """Grey box with monospaced commands (copy them line by line)."""
    box = Table([[XPreformatted(text.strip("\n"), S["code"])]], colWidths=[170 * mm])
    box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SOFT),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return KeepTogether([box, Spacer(1, 7)])


def note(text, warn=False):
    box = Table([[Paragraph(text, S["body"])]], colWidths=[170 * mm])
    box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), WARN_BG if warn else SOFT),
        ("LINEBEFORE", (0, 0), (0, -1), 3, WARN_LINE if warn else ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return KeepTogether([box, Spacer(1, 8)])


def table(rows, widths, header=True):
    data = [[Paragraph(str(c), S["cellb" if (header and r == 0) else "cell"]) for c in row]
            for r, row in enumerate(rows)]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1 if header else 0)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.5, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), SOFT))
    t.setStyle(TableStyle(style))
    return KeepTogether([t, Spacer(1, 8)])


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 12 * mm, "SkillForge AI - Setup and test guide")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(LINE)
    canvas.line(20 * mm, 16 * mm, 190 * mm, 16 * mm)
    canvas.restoreState()


def build() -> None:
    story = []
    story += [
        p("SkillForge AI", "title"),
        p("Setup and test guide for a Windows laptop: from nothing installed to a working app in about 45 minutes "
          "(most of it is downloads).", "subtitle"),
        note("<b>What you will have at the end:</b> the SkillForge website running on your laptop at "
             "<b>http://localhost:5173</b>, talking to the SkillForge AI server at <b>http://127.0.0.1:8001</b>. "
             "You can upload a resume, get an ATS score, review the skills found, see your skill gaps for a career "
             "and get a learning plan with free resources."),
        p("Contents", "h2"),
    ]
    story += bullets([
        "1. Install the tools (Git, Python, Node.js)",
        "2. Get the code (ZIP file or GitHub)",
        "3. Set up the backend (AI server) - first time only",
        "4. Start the backend",
        "5. Set up and start the frontend (website)",
        "6. Test the app step by step",
        "7. Starting it again on another day",
        "8. Running the automated tests (optional)",
        "9. Troubleshooting",
    ])

    # 1. Tools
    story += [p("1. Install the tools", "h1"),
              p("Install these once. Keep the default options unless the table says otherwise."),
              table([
                  ["Tool", "Version", "Where to get it", "Important"],
                  ["Git", "any recent", "git-scm.com/download/win", "Default options are fine."],
                  ["Python", "3.14 (tested) or 3.12", "python.org/downloads",
                   "Tick <b>Add python.exe to PATH</b> and keep <b>py launcher</b> selected."],
                  ["Node.js", "22 LTS or newer", "nodejs.org", "Use the LTS installer. npm comes with it."],
                  ["VS Code (optional)", "any", "code.visualstudio.com", "Handy for opening the project folder."],
              ], [32, 32, 45, 61]),
              p("You also need about <b>3 GB</b> of free disk space and an internet connection for the first setup. "
                "No graphics card is needed."),
              p("Check the installs: open <b>PowerShell</b> (Start menu, type PowerShell) and run:"),
              code("git --version\npy --version\nnode -v\nnpm -v"),
              p("Each command should print a version number. If one says it is not recognised, re-run that installer "
                "and close and reopen PowerShell.", "small")]

    # 2. Code
    story += [p("2. Get the code", "h1"),
              p("Use <b>one</b> of the two options. Either way you end up with a folder called <b>Skill_forge</b> in "
                "your Documents, and every later step is the same."),
              p("Option A - from the ZIP file Zunair sent you", "h2"),
              *bullets([
                  "Save <b>SkillForge_AI.zip</b> to your <b>Documents</b> folder.",
                  "Right-click it, choose <b>Extract All...</b>, set the destination to your <b>Documents</b> folder "
                  "(remove anything Windows adds after <b>Documents</b>) and click <b>Extract</b>.",
                  "You should now have <b>Documents\\Skill_forge</b> containing <b>README.md</b> and the "
                  "<b>SkillForge AI</b> folder. If you got <b>Documents\\SkillForge_AI\\Skill_forge</b> instead, that "
                  "is fine: use that path wherever this guide says Documents\\Skill_forge.",
              ]),
              p("Then open PowerShell and go into the folder:"),
              code("cd $HOME\\Documents\\Skill_forge"),
              note("The ZIP has only the project files. It does <b>not</b> contain the Python environment "
                   "(.venv), node_modules, the database or the .env file: those are created on your laptop in "
                   "steps 3-5, because they depend on the computer. Do not copy them from someone else's laptop.",
                   warn=True),
              p("Option B - with Git (gets updates later with git pull)", "h2"),
              p(f"The project is at <b>{REPO}</b>. Ask Zunair to add your GitHub account as a collaborator if the "
                "repository is private. Then, in PowerShell:"),
              code("cd $HOME\\Documents\n"
                   f"git clone {REPO}.git\n"
                   "cd Skill_forge"),
              p("GitHub's <b>Code - Download ZIP</b> button also works (like option A), but the folder is then called "
                "<b>Skill_forge-main</b>: rename it to <b>Skill_forge</b>.", "small"),
              p("Everything below happens inside this <b>Skill_forge</b> folder. Note that the project folder is called "
                "<b>SkillForge AI</b> (with a space), so paths are always written in quotes.")]

    # 3. Backend setup
    story += [p("3. Set up the backend (first time only)", "h1"),
              p("The backend is the Python server with the AI models. Run these commands in PowerShell, one block "
                "at a time, from the <b>Skill_forge</b> folder."),
              p("3.1 Create a Python environment", "h2"),
              code('cd "SkillForge AI\\skillforge-backend"\npy -3.14 -m venv .venv'),
              p("If you installed Python 3.12 instead, use <b>py -3.12</b>. This creates a private <b>.venv</b> "
                "folder for the project's packages.", "small"),
              p("3.2 Install the packages (10-20 minutes)", "h2"),
              code(".\\.venv\\Scripts\\python.exe -m pip install --upgrade pip\n"
                   ".\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt"),
              p("This downloads about 1-2 GB (FastAPI, PyTorch, spaCy, Sentence Transformers, PDF and Word readers). "
                "Wait until the prompt comes back. A few yellow warnings are normal; red <b>ERROR</b> lines are not "
                "(see Troubleshooting).", "small"),
              p("3.3 Download the language models", "h2"),
              code(".\\.venv\\Scripts\\python.exe -m spacy download en_core_web_sm\n"
                   ".\\.venv\\Scripts\\python.exe scripts\\check_models.py"),
              p("The second command downloads the embedding model (about 90 MB) and checks both models. It should end "
                "with two similarity numbers and <b>OK</b>, for example:", "small"),
              code("cosine(PostgreSQL, MySQL)    = 0.547\ncosine(PostgreSQL, Painting) = 0.072\nOK"),
              p("3.4 Create and fill the database", "h2"),
              code(".\\.venv\\Scripts\\python.exe scripts\\seed_db.py"),
              p("Expected output (it creates <b>skillforge.db</b> with the skill dictionary, careers and learning "
                "resources):", "small"),
              code("Seeded 156 skills, 495 aliases, 113 prerequisite links, 10 roles (137 role skills),\n"
                   "181 resources (217 resource-skill links)."),
              p("3.5 Load the sample job posts", "h2"),
              code(".\\.venv\\Scripts\\python.exe scripts\\load_job_posts.py"),
              p("Takes about 2 minutes. These are <b>sample (synthetic) job posts made for testing</b>, not real "
                "adverts. The skill gap uses them to rank your missing skills. It ends with a summary like "
                "<b>stored: 955</b>, <b>mapped to a role: 920</b> and the note that this is sample data.", "small")]

    # 4. Start backend
    story += [p("4. Start the backend", "h1"),
              p("Still in the <b>skillforge-backend</b> folder:"),
              code(".\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --port 8001"),
              *bullets([
                  "<b>Leave this window open.</b> Closing it stops the server.",
                  "The server answers after a few seconds (<b>Application startup complete</b>). The AI models then "
                  "load in the background for about <b>1 minute</b>; until then resume analysis, skill gaps and the "
                  "learning plan say <b>still starting up</b>.",
                  "Check it in a browser: <b>http://127.0.0.1:8001/api/health</b> shows <b>models_status: loading</b>, "
                  "then <b>ready</b> with <b>models_loaded: true</b>.",
              ])]

    # 5. Frontend
    story += [p("5. Set up and start the frontend (website)", "h1"),
              p("Open a <b>second PowerShell window</b> (the backend keeps running in the first one) and go to the "
                "project folder again:"),
              code("cd $HOME\\Documents\\Skill_forge\n"
                   "cd \"SkillForge AI\\skillforge-frontend\"\n"
                   "copy .env.example .env\n"
                   "npm install\n"
                   "npm run dev"),
              *bullets([
                  "<b>copy .env.example .env</b> and <b>npm install</b> are first-time only. npm install takes a few "
                  "minutes.",
                  "<b>npm run dev</b> prints the address, usually <b>http://localhost:5173</b>. If that port is busy it "
                  "uses 5174 - that works too.",
                  "Leave this window open as well.",
              ]),
              note("If PowerShell says <b>running scripts is disabled on this system</b> when you run npm, use "
                   "<b>npm.cmd</b> instead of <b>npm</b> (for example <b>npm.cmd install</b>), or run once: "
                   "<b>Set-ExecutionPolicy -Scope CurrentUser RemoteSigned</b>.", warn=True)]

    # 6. Test
    story += [p("6. Test the app step by step", "h1"),
              p("Open the address from step 5 in Chrome or Edge, then:"),
              table([
                  ["#", "Do this", "What you should see"],
                  ["1", "Look at the top bar. If the <b>Example data</b> switch is on, turn it <b>off</b>.",
                   "The page reloads. Example data must be off, otherwise nothing goes to the server."],
                  ["2", "Open <b>Resume</b>. Upload a PDF or Word resume and press <b>Analyze</b>. To test with a "
                        "made-up resume use <b>SkillForge AI\\skillforge-backend\\tests\\fixtures\\resumes\\"
                        "strong.pdf</b>.",
                   "After 1-2 seconds: a score out of 100, five criteria bars, suggestions, and the skills found "
                   "(about 26 for strong.pdf)."],
                  ["3", "Open <b>Skills</b>. Keep, edit or remove skills; add one by hand.",
                   "Changes are saved. Education, experience and projects from the resume are listed."],
                  ["4", "Open <b>Skill gaps</b> and pick a career.",
                   "A match % and a table: <b>You have it / Partly there / Missing</b>, with priorities."],
                  ["5", "Open <b>Careers</b>. Choose a career.",
                   "A note says this page shows <b>example data</b> (this module is not built yet). Choosing a career "
                   "still works and takes you to the learning plan."],
                  ["6", "Open <b>Learning plan</b>.",
                   "Ordered steps for the chosen career, each with a reason, a time estimate and 1-3 free resources. "
                   "Some steps say <b>Learn this first</b> (prerequisites)."],
                  ["7", "Open <b>Portfolio</b> and <b>Job market</b>.", "Example data with the same note."],
                  ["8", "Optional: on <b>Skills</b>, use <b>Delete my data</b>.", "Your profile is deleted and a new "
                   "empty one starts."],
              ], [8, 78, 84]),
              p("Other sample files to try: <b>weak.pdf</b> (low score, many suggestions), <b>strong.docx</b> (Word), "
                "<b>scanned.pdf</b> (rejected: too little readable text), <b>not_really.pdf</b> (rejected: not a real "
                "PDF). They are fictional people.", "small"),
              note("<b>Please note what you find:</b> wrong skills, missing skills, odd scores, broken links in the "
                   "learning plan, confusing text, errors. Screenshots help. Also see "
                   "<b>SkillForge AI\\HANDOFF.md</b> and <b>skillforge-backend\\data\\seed\\REVIEW.md</b> - the "
                   "learning resource links still need a person to check them.")]

    # 7. Daily start
    story += [p("7. Starting it again on another day", "h1"),
              p("After the first setup you only need two windows:"),
              p("Window 1 - backend", "h2"),
              code("cd \"$HOME\\Documents\\Skill_forge\\SkillForge AI\\skillforge-backend\"\n"
                   ".\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --port 8001"),
              p("Window 2 - frontend", "h2"),
              code("cd \"$HOME\\Documents\\Skill_forge\\SkillForge AI\\skillforge-frontend\"\n"
                   "npm run dev"),
              p("To get the latest version of the code first:", "h2"),
              p("<b>If you used the ZIP (option A):</b> stop both servers (Ctrl+C), extract the new ZIP to the same "
                "Documents folder and choose <b>Replace the files in the destination</b>. Your .venv, node_modules and "
                "database are kept because the ZIP doesn't contain them. Then run the commands below, skipping "
                "<b>git pull</b>.", "small"),
              p("<b>If you used Git (option B):</b> run all of these:", "small"),
              code("cd $HOME\\Documents\\Skill_forge\n"
                   "git pull\n"
                   "cd \"SkillForge AI\\skillforge-backend\"\n"
                   ".\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\n"
                   ".\\.venv\\Scripts\\python.exe scripts\\seed_db.py\n"
                   ".\\.venv\\Scripts\\python.exe scripts\\load_job_posts.py\n"
                   "cd ..\\skillforge-frontend\n"
                   "npm install"),
              p("If a pull changes the database tables and the server shows errors, delete "
                "<b>skillforge-backend\\skillforge.db</b> and run <b>seed_db.py</b> and <b>load_job_posts.py</b> again (your test profiles are "
                "lost, which is fine).", "small")]

    # 8. Tests
    story += [p("8. Running the automated tests (optional)", "h1"),
              code('cd "SkillForge AI\\skillforge-backend"\n.\\.venv\\Scripts\\python.exe -m pytest -q'),
              p("97 tests, about 3 minutes. The last line should say <b>97 passed</b>. They use a temporary database, "
                "so your own data is not touched.")]

    # 9. Troubleshooting
    story += [p("9. Troubleshooting", "h1"),
              table([
                  ["Problem", "What to do"],
                  ["The website says <b>Could not reach the SkillForge server</b>",
                   "The backend is not running or not ready. Check window 1 and open "
                   "http://127.0.0.1:8001/api/health. Then refresh the page (Ctrl+F5)."],
                  ["<b>The resume analyzer is still starting up</b>",
                   "The models are loading. Wait a minute and try again."],
                  ["The pages show sample data and uploads do nothing",
                   "Turn off the <b>Example data</b> switch in the top bar. Check that the frontend <b>.env</b> file "
                   "exists (step 5) and says VITE_USE_MOCK=false."],
                  ["<b>py</b> is not recognised",
                   "Python was installed without the launcher. Re-run the Python installer, choose Modify and tick "
                   "py launcher and Add to PATH. Then reopen PowerShell."],
                  ["pip install shows ERROR for torch, spacy or another package",
                   "Use Python 3.12 instead: install it from python.org, delete the .venv folder, and repeat step 3 "
                   "with py -3.12."],
                  ["<b>Port 8001</b> is already in use",
                   "Start the backend with --port 8002 and change VITE_API_BASE_URL in the frontend .env to "
                   "http://localhost:8002/api, then restart npm run dev."],
                  ["npm: running scripts is disabled", "Use npm.cmd instead of npm (see the note in step 5)."],
                  ["A resume is rejected", "Only PDF and Word (.docx) up to 5 MB. Scanned images of text cannot be "
                   "read; use a text-based PDF, or add your skills by hand on the Skills page."],
                  ["The first start is very slow", "Normal: Windows antivirus checks the new AI library files. Later "
                   "starts are faster: the website works after a few seconds and the AI features about a minute later."],
              ], [62, 108]),
              p("More detail: <b>SkillForge AI\\skillforge-backend\\README.md</b> (all settings and the API) and the "
                "project map <b>CLAUDE.md</b> in the repository root.", "small")]

    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=18 * mm, bottomMargin=22 * mm,
                            title="SkillForge AI - Setup and test guide", author="SkillForge AI team")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
