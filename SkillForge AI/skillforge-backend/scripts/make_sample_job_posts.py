"""Write data/jobs/sample_job_posts.json: SYNTHETIC job posts made for testing SkillForge (plan Phase E2).

These are not real job adverts and not market evidence. Companies are made up. The file uses the same
source-neutral format a real dataset would be converted to, so it can be replaced later by changing data only.

How the posts are made (deterministic: the same file every run, random seed below):
- 10 role families (the 5 current roles + the 5 planned in Phase E4), 65 to 125 posts each (POSTS_PER_ROLE,
  different on purpose so job demand differs between careers), plus some posts for
  titles SkillForge doesn't cover (they stay unmapped) and ~2% re-posted duplicates (the loader removes them).
- Every role family has a list of skills with the chance (0-1) that a post mentions it, and for some a trend
  (posts later in the 12 months mention it more or less often), so frequencies and trends are not all flat.
- Skills are written with their dictionary name or one of its aliases ("Postgres", "K8s") like real posts.
- Dates spread over 12 months, slightly more posts in later months. Locations: Pakistan cities + Remote.

Run:  .\\.venv\\Scripts\\python.exe scripts\\make_sample_job_posts.py
"""

import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SEED = 20261202
OUT = ROOT / "data" / "jobs" / "sample_job_posts.json"
START = date(2025, 12, 1)
END = date(2026, 11, 30)
# Posts per role family. They differ on purpose so the job-demand factor in career recommendations
# (role posts / most role posts) can be seen working. The numbers are invented, not real market shares.
# (Until 2026-12-03 every role had 92 posts, so demand added the same points to every career.)
POSTS_PER_ROLE = {
    "role_fullstack_ai": 105,
    "role_ml_engineer": 90,
    "role_cloud_devops": 115,
    "role_data_scientist": 80,
    "role_frontend_architect": 100,
    "role_backend_engineer": 125,
    "role_mobile_developer": 70,
    "role_data_analyst": 95,
    "role_cybersecurity_analyst": 65,
    "role_data_engineer": 85,
}

# skill name -> (chance a post mentions it, trend). trend t: chance at the start of the year x (1 - t/2),
# at the end x (1 + t/2). Positive = asked for more often lately.
ROLES: dict[str, dict] = {
    "role_fullstack_ai": {
        "titles": ["Full-Stack AI Engineer", "AI Application Developer", "Full Stack Developer (AI Products)",
                   "Generative AI Engineer", "AI Software Engineer"],
        "team": "AI products",
        "skills": {
            "Python": (0.85, 0), "TypeScript": (0.7, 0.2), "React": (0.8, 0), "FastAPI": (0.55, 0.3),
            "REST APIs": (0.6, 0), "PostgreSQL": (0.5, 0), "Large Language Models": (0.75, 0.5),
            "Docker": (0.5, 0), "Git": (0.45, 0), "Vector Databases": (0.4, 0.6),
            "Retrieval-Augmented Generation": (0.45, 0.8), "Prompt Engineering": (0.45, 0.2),
            "LangChain": (0.35, 0.2), "AWS": (0.3, 0), "CI/CD": (0.25, 0), "Node.js": (0.3, 0),
            "Next.js": (0.25, 0.4), "Model Context Protocol": (0.14, 1.6), "Communication": (0.3, 0),
        },
        "duties": [
            "Build features that use large language models inside our web product.",
            "Design and ship APIs that the frontend and mobile apps use.",
            "Turn prototypes from the research team into reliable production features.",
            "Measure answer quality and cost, and improve both.",
            "Work with designers on simple, clear user flows.",
            "Review code and help keep the codebase clean.",
        ],
    },
    "role_ml_engineer": {
        "titles": ["Machine Learning Engineer", "ML Engineer", "Deep Learning Engineer", "AI/ML Engineer",
                   "Computer Vision Engineer"],
        "team": "machine learning",
        "skills": {
            "Python": (0.95, 0), "Machine Learning": (0.85, 0), "Deep Learning": (0.65, 0),
            "PyTorch": (0.65, 0.2), "TensorFlow": (0.4, -0.4), "Scikit-learn": (0.6, 0), "NumPy": (0.5, 0),
            "Model Evaluation": (0.35, 0), "Pandas": (0.55, 0), "MLOps": (0.4, 0.4), "Docker": (0.45, 0),
            "SQL": (0.4, 0), "Linear Algebra": (0.25, 0), "Kubernetes": (0.25, 0), "MLflow": (0.25, 0),
            "AWS": (0.3, 0), "Computer Vision": (0.25, 0), "Natural Language Processing": (0.3, 0),
            "Large Language Models": (0.3, 0.6), "Git": (0.35, 0),
        },
        "duties": [
            "Train, evaluate and improve models for our core product.",
            "Build data and training pipelines that others can rerun.",
            "Deploy models as services and watch how they behave in production.",
            "Work with data scientists to move experiments into production.",
            "Write clear reports on model results for the wider team.",
        ],
    },
    "role_cloud_devops": {
        "titles": ["DevOps Engineer", "Cloud Engineer", "Platform Engineer", "Site Reliability Engineer",
                   "Cloud DevOps Engineer"],
        "team": "platform",
        "skills": {
            "Linux": (0.85, 0), "Docker": (0.85, 0), "Kubernetes": (0.75, 0.2), "Terraform": (0.6, 0.3),
            "CI/CD": (0.75, 0), "AWS": (0.7, 0), "Git": (0.6, 0), "Bash Scripting": (0.55, 0),
            "GitHub Actions": (0.4, 0.4), "Prometheus": (0.4, 0), "Computer Networking": (0.35, 0),
            "Python": (0.45, 0), "Helm": (0.3, 0), "Ansible": (0.3, -0.3), "Microsoft Azure": (0.35, 0),
            "Google Cloud": (0.25, 0), "Nginx": (0.3, 0),
        },
        "duties": [
            "Run and improve the cloud platform our services live on.",
            "Automate builds, tests and releases for every team.",
            "Set up monitoring and alerts, and take part in an on-call rota.",
            "Keep costs under control and the platform secure.",
            "Help developers ship faster with good tooling and docs.",
        ],
    },
    "role_data_scientist": {
        "titles": ["Data Scientist", "Applied Data Scientist", "Data Science Associate", "Product Data Scientist"],
        "team": "data science",
        "skills": {
            "Python": (0.9, 0), "Statistics": (0.75, 0), "Pandas": (0.7, 0), "SQL": (0.75, 0),
            "Machine Learning": (0.8, 0), "Data Visualization": (0.55, 0), "NumPy": (0.5, 0),
            "Scikit-learn": (0.55, 0), "Probability": (0.3, 0), "Feature Engineering": (0.35, 0),
            "Matplotlib": (0.35, 0), "Data Cleaning": (0.35, 0), "Tableau": (0.3, 0), "A/B Testing": (0.3, 0.2),
            "Deep Learning": (0.3, 0), "R": (0.35, -0.3), "Jupyter Notebooks": (0.3, 0), "Power BI": (0.2, 0),
            "Communication": (0.45, 0), "Large Language Models": (0.15, 0.8),
        },
        "duties": [
            "Answer business questions with data and explain the results simply.",
            "Build and test predictive models with the product team.",
            "Design experiments and read their results carefully.",
            "Create dashboards that managers use every week.",
            "Clean and combine data from several systems.",
        ],
    },
    "role_frontend_architect": {
        "titles": ["Frontend Engineer", "Front-End Developer", "React Developer", "Frontend Architect", "UI Engineer"],
        "team": "web",
        "skills": {
            "HTML": (0.75, 0), "CSS": (0.75, 0), "JavaScript": (0.85, 0), "TypeScript": (0.75, 0.2),
            "React": (0.85, 0), "Web Accessibility": (0.35, 0.3), "Web Performance": (0.35, 0),
            "Redux": (0.4, -0.3), "Design Systems": (0.3, 0), "Next.js": (0.45, 0.4), "Jest": (0.4, 0),
            "Responsive Design": (0.45, 0), "Playwright": (0.2, 0.5), "Webpack": (0.25, -0.4), "Figma": (0.35, 0),
            "Tailwind CSS": (0.4, 0.4), "Git": (0.45, 0), "REST APIs": (0.4, 0), "jQuery": (0.08, -0.8),
        },
        "duties": [
            "Build fast, accessible screens for our web app.",
            "Turn designs into reusable components.",
            "Improve page speed and fix layout bugs across browsers.",
            "Work closely with backend developers on the data each screen needs.",
            "Review pull requests and mentor junior developers.",
        ],
    },
    "role_backend_engineer": {
        "titles": ["Backend Engineer", "Backend Developer", "Python Backend Developer", "Node.js Developer",
                   "Java Backend Engineer", "API Developer"],
        "team": "backend",
        "skills": {
            "Python": (0.5, 0), "Java": (0.35, -0.2), "Node.js": (0.45, 0), "Go": (0.15, 0.4),
            "REST APIs": (0.8, 0), "SQL": (0.6, 0), "PostgreSQL": (0.5, 0.2), "MySQL": (0.3, -0.2),
            "MongoDB": (0.3, 0), "Redis": (0.35, 0), "Docker": (0.55, 0), "Git": (0.55, 0),
            "Microservices": (0.45, 0), "Django": (0.3, 0), "FastAPI": (0.3, 0.4), "Spring Boot": (0.3, 0),
            "Express.js": (0.3, 0), "GraphQL": (0.2, 0), "System Design": (0.3, 0),
            "Data Structures and Algorithms": (0.3, 0), "Kubernetes": (0.2, 0), "AWS": (0.35, 0),
            "CI/CD": (0.3, 0), "Pytest": (0.15, 0), "Communication": (0.3, 0),
        },
        "duties": [
            "Design and build the APIs behind our apps.",
            "Model data and write efficient database queries.",
            "Make services reliable, observable and easy to deploy.",
            "Write automated tests and keep them green.",
            "Take part in design reviews and on-call.",
        ],
    },
    "role_mobile_developer": {
        "titles": ["Mobile App Developer", "Flutter Developer", "Android Developer", "iOS Developer",
                   "React Native Developer"],
        "team": "mobile",
        "skills": {
            "Flutter": (0.5, 0.3), "Kotlin": (0.45, 0.2), "Android Development": (0.55, 0), "Swift": (0.35, 0),
            "iOS Development": (0.4, 0), "React Native": (0.35, 0), "Firebase": (0.5, 0), "REST APIs": (0.6, 0),
            "Git": (0.5, 0), "UI/UX Design": (0.25, 0), "Figma": (0.25, 0), "Java": (0.2, -0.4),
            "TypeScript": (0.15, 0), "CI/CD": (0.2, 0), "Communication": (0.3, 0),
        },
        "duties": [
            "Build and release features for our Android and iOS apps.",
            "Connect the apps to our backend APIs.",
            "Fix crashes and keep the apps smooth on low-end phones.",
            "Work with designers on simple, clear screens.",
            "Publish updates to the app stores.",
        ],
    },
    "role_data_analyst": {
        "titles": ["Data Analyst", "Business Intelligence Analyst", "BI Analyst", "Reporting Analyst",
                   "Business Data Analyst"],
        "team": "analytics",
        "skills": {
            "SQL": (0.9, 0), "Excel": (0.8, -0.1), "Power BI": (0.6, 0.3), "Tableau": (0.45, 0),
            "Python": (0.5, 0.3), "Data Visualization": (0.6, 0), "Statistics": (0.45, 0),
            "Data Cleaning": (0.4, 0), "Pandas": (0.3, 0.2), "R": (0.15, 0), "Communication": (0.55, 0),
            "Presentation Skills": (0.35, 0), "Exploratory Data Analysis": (0.3, 0), "A/B Testing": (0.15, 0),
            "Microsoft SQL Server": (0.2, 0),
        },
        "duties": [
            "Build and maintain weekly reports and dashboards.",
            "Find trends in sales and customer data and explain them.",
            "Check data quality and fix problems at the source.",
            "Answer questions from managers quickly and clearly.",
            "Document how each report is calculated.",
        ],
    },
    "role_cybersecurity_analyst": {
        "titles": ["Cybersecurity Analyst", "Security Analyst", "Information Security Analyst", "SOC Analyst",
                   "Application Security Engineer"],
        "team": "security",
        "skills": {
            "Network Security": (0.75, 0), "Linux": (0.6, 0), "Computer Networking": (0.65, 0),
            "Web Application Security": (0.45, 0), "Penetration Testing": (0.4, 0), "Cloud Security": (0.35, 0.4),
            "Cryptography": (0.25, 0), "Authentication and Authorization": (0.3, 0), "Python": (0.4, 0),
            "Bash Scripting": (0.3, 0), "PowerShell": (0.25, 0), "AWS": (0.2, 0), "Microsoft Azure": (0.25, 0),
            "Communication": (0.35, 0), "Technical Writing": (0.25, 0),
        },
        "duties": [
            "Watch alerts and investigate possible security incidents.",
            "Test our applications and networks for weaknesses.",
            "Help teams fix security findings and follow good practice.",
            "Write clear incident reports and security guides.",
            "Keep up with new threats and share what matters.",
        ],
    },
    "role_data_engineer": {
        "titles": ["Data Engineer", "Big Data Engineer", "ETL Developer", "Analytics Engineer", "Data Pipeline Engineer"],
        "team": "data platform",
        "skills": {
            "SQL": (0.9, 0), "Python": (0.85, 0), "ETL Pipelines": (0.75, 0), "Apache Spark": (0.55, 0),
            "Apache Airflow": (0.5, 0.2), "Apache Kafka": (0.4, 0), "Data Warehousing": (0.55, 0),
            "PostgreSQL": (0.35, 0), "AWS": (0.45, 0), "Google Cloud": (0.3, 0), "Microsoft Azure": (0.25, 0),
            "Docker": (0.35, 0), "Hadoop": (0.2, -0.5), "Database Design": (0.35, 0), "Git": (0.4, 0),
            "Linux": (0.25, 0), "Pandas": (0.3, 0), "CI/CD": (0.2, 0),
        },
        "duties": [
            "Build and run the pipelines that move data into our warehouse.",
            "Model data so analysts can query it easily.",
            "Monitor pipeline health and fix failures quickly.",
            "Work with analysts and data scientists on new data sources.",
            "Keep data secure and well documented.",
        ],
    },
}

# Titles that name a skill always ask for it ("Flutter Developer" without Flutter would be odd).
TITLE_SKILLS = {
    "Flutter Developer": ["Flutter"], "Android Developer": ["Android Development", "Kotlin"],
    "iOS Developer": ["iOS Development", "Swift"], "React Native Developer": ["React Native"],
    "Python Backend Developer": ["Python"], "Node.js Developer": ["Node.js"], "Java Backend Engineer": ["Java"],
    "React Developer": ["React"], "Computer Vision Engineer": ["Computer Vision"],
    "Deep Learning Engineer": ["Deep Learning"], "Generative AI Engineer": ["Large Language Models"],
    "Big Data Engineer": ["Apache Spark"], "ETL Developer": ["ETL Pipelines"],
    "Business Intelligence Analyst": ["Power BI"], "BI Analyst": ["Power BI"],
    "Application Security Engineer": ["Web Application Security"],
}
MIN_SKILLS = 3

# Titles SkillForge doesn't cover: kept in the data (as in a real feed) and counted as unmapped by the loader.
OTHER_POSTS = [
    ("Sales Engineer", {"Communication": (0.7, 0), "Presentation Skills": (0.6, 0)},
     ["Run product demos for new customers.", "Answer technical questions during sales calls."]),
    ("Technical Support Specialist", {"Communication": (0.6, 0), "Linux": (0.3, 0), "Computer Networking": (0.3, 0)},
     ["Help customers solve problems by phone and email.", "Write help articles for common questions."]),
    ("IT Project Coordinator", {"Project Management": (0.7, 0), "Agile and Scrum": (0.5, 0), "Excel": (0.4, 0)},
     ["Track project plans and deadlines.", "Run weekly status meetings."]),
    ("Network Administrator", {"Computer Networking": (0.8, 0), "Linux": (0.5, 0), "PowerShell": (0.3, 0)},
     ["Keep the office network and servers running.", "Manage user accounts and backups."]),
    ("Product Manager", {"Communication": (0.6, 0), "Agile and Scrum": (0.5, 0), "Leadership": (0.4, 0)},
     ["Decide what the team builds next and why.", "Talk to users and turn feedback into plans."]),
    ("Graphic Designer", {}, ["Design social media posts, banners and print material.",
                              "Work with the marketing team on campaigns."]),
    ("Office Administrator", {}, ["Manage the front desk, supplies and visitor schedule.",
                                  "Support the finance team with invoices and filing."]),
]
OTHER_COUNT = 35
DUPLICATE_SHARE = 0.02

PREFIXES = ["Margalla", "Indigo Kite", "Ravi Bridge", "Chenab", "Karakoram", "Saffron Peak", "Bluepine", "Cedar Loop",
            "Lantern", "Orbitwise", "Quillstone", "Falconridge", "Monsoon", "Junipera", "Silverline Byte",
            "Harborlight", "Pinecrest", "Copperleaf", "Northgate Pixel", "Tealfield", "Brightmoss", "Shalimar Code",
            "Deosai", "Swat Valley", "Clifton Byte", "Faisal Grid", "Gulberg Bits", "Kohsar", "Rohtas", "Hunza Cloud"]
SUFFIXES = ["Labs", "Software", "Digital", "Systems", "Technologies", "Analytics", "Solutions", "Studio", "Works"]
KINDS = ["software company", "fintech startup", "e-commerce company", "health-tech startup", "logistics company",
         "telecom company", "edtech startup", "consulting firm", "SaaS company", "media company"]
LOCATIONS = [("Islamabad", 0.16), ("Rawalpindi", 0.07), ("Lahore", 0.25), ("Karachi", 0.22), ("Remote", 0.18),
             ("Peshawar", 0.04), ("Faisalabad", 0.03), ("Multan", 0.03), ("Hyderabad", 0.02)]
LEVELS = [("", 0.45), ("Junior ", 0.2), ("Senior ", 0.2), ("Associate ", 0.08), ("Intern ", 0.07)]
BENEFITS = ["health insurance", "flexible hours", "a yearly learning budget", "hybrid work", "paid certifications",
            "annual bonus", "provident fund", "laptop allowance", "paid time off", "mentorship from senior engineers"]

REQUIRED = [
    "{y}+ years of experience with {s}",
    "Strong knowledge of {s}",
    "Hands-on experience with {s}",
    "Good understanding of {s}",
    "Practical experience with {s} in a real project",
    "Comfortable working with {s} every day",
]
REQUIRED_PAIR = ["Hands-on experience with {a} and {b}", "Solid skills in {a} and {b}"]
NICE = [
    "Exposure to {s}",
    "Familiarity with {s}",
    "Any experience with {s} is a plus",
    "{s} knowledge is a bonus",
    "Some experience with {s}",
]
NICE_HEADINGS = ["Nice to have:", "Preferred:", "Bonus points for:"]


def _weighted(rng: random.Random, options: list[tuple[str, float]]) -> str:
    return rng.choices([o for o, _ in options], weights=[w for _, w in options])[0]


def _date(rng: random.Random) -> date:
    days = (END - START).days
    # slightly more posts later in the year (sqrt pushes towards the end)
    return START + timedelta(days=int(days * rng.random() ** 0.8))


def _surface(rng: random.Random, name: str, aliases: dict[str, list[str]]) -> str:
    """The skill as a post would write it: usually the name, sometimes a readable alias."""
    options = [a for a in aliases.get(name, []) if len(a) > 2 and not any(ch.isdigit() for ch in a)]
    if options and rng.random() < 0.3:
        alias = rng.choice(options)
        if not alias.islower():
            return alias
        if len(alias) <= 4:
            return alias.upper()  # "k8s" -> "K8S" reads oddly, but "aks" -> "AKS", "etl" -> "ETL" are right
        return alias.title() if " " in alias else alias.capitalize()
    return name


def _post(rng, title, skills_spec, duties, team, aliases, companies, number):
    posted = _date(rng)
    progress = (posted - START).days / (END - START).days  # 0 at the start of the year, 1 at the end
    chosen = []
    for name, (chance, trend) in skills_spec.items():
        p = chance * (1 + trend * (progress - 0.5))
        if rng.random() < max(0.0, min(0.98, p)):
            chosen.append((name, chance))
    picked = {n for n, _ in chosen}
    for name in TITLE_SKILLS.get(title, []):
        if name not in picked:
            chosen.append((name, 1.0))
            picked.add(name)
    if team:  # a role post names at least MIN_SKILLS skills: add the most common ones it missed
        for name, (chance, _) in sorted(skills_spec.items(), key=lambda kv: -kv[1][0]):
            if len(chosen) >= MIN_SKILLS:
                break
            if name not in picked:
                chosen.append((name, chance))
                picked.add(name)
    rng.shuffle(chosen)
    must = [n for n, c in chosen if c >= 0.45]
    nice = [n for n, c in chosen if c < 0.45]
    company = rng.choice(companies)
    location = _weighted(rng, LOCATIONS)
    level = _weighted(rng, LEVELS) if team else ""
    full_title = f"{level}{title}".strip()

    where = "This is a fully remote role." if location == "Remote" else f"The role is based in our {location} office."
    lines = [
        f"{company} is a {rng.choice(KINDS)}. We are hiring a {full_title} to join our {team or 'growing'} team. {where}",
        "",
        "What you will do:",
        *[f"- {d}" for d in rng.sample(duties, k=min(len(duties), rng.randint(2, 4)))],
    ]
    if must:
        lines += ["", "Requirements:"]
        i = 0
        while i < len(must):
            if i + 1 < len(must) and rng.random() < 0.3:
                a, b = _surface(rng, must[i], aliases), _surface(rng, must[i + 1], aliases)
                lines.append("- " + rng.choice(REQUIRED_PAIR).format(a=a, b=b))
                i += 2
            else:
                s = _surface(rng, must[i], aliases)
                years = 1 if level.strip() in ("Junior", "Associate", "Intern") else rng.randint(2, 4)
                lines.append("- " + rng.choice(REQUIRED).format(s=s, y=years))
                i += 1
    if nice:
        lines += ["", rng.choice(NICE_HEADINGS)]
        lines += ["- " + rng.choice(NICE).format(s=_surface(rng, s, aliases)) for s in nice]
    lines += ["", f"We offer {', '.join(rng.sample(BENEFITS, 3))}."]
    return {
        "external_id": f"sjp_{number:04d}",
        "title": full_title,
        "company": company,
        "location": location,
        "posted_at": posted.isoformat(),
        "description": "\n".join(lines),
    }


def main() -> None:
    rng = random.Random(SEED)
    seed_skills = json.loads((ROOT / "data" / "seed" / "skills.json").read_text(encoding="utf-8"))
    seed_skills = seed_skills["skills"] if isinstance(seed_skills, dict) else seed_skills
    names = {s["name"] for s in seed_skills}
    aliases = {s["name"]: s.get("aliases", []) for s in seed_skills}
    for spec in list(ROLES.values()) + [{"skills": s} for _, s, _ in OTHER_POSTS]:
        unknown = set(spec["skills"]) - names
        if unknown:
            raise SystemExit(f"Not in the skill dictionary: {sorted(unknown)}")

    companies = sorted({f"{p} {s}" for p in PREFIXES for s in rng.sample(SUFFIXES, 2)})
    posts = []
    if set(POSTS_PER_ROLE) != set(ROLES):
        raise SystemExit("POSTS_PER_ROLE must list exactly the roles in ROLES")
    for role_id, spec in ROLES.items():
        for _ in range(POSTS_PER_ROLE[role_id]):
            posts.append(_post(rng, rng.choice(spec["titles"]), spec["skills"], spec["duties"], spec["team"],
                               aliases, companies, len(posts) + 1))
    for _ in range(OTHER_COUNT):
        title, skills, duties = rng.choice(OTHER_POSTS)
        posts.append(_post(rng, title, skills, duties, "", aliases, companies, len(posts) + 1))
    # Re-posted adverts: same company, title and text a few days later (the loader must drop them).
    for original in rng.sample(posts, int(len(posts) * DUPLICATE_SHARE)):
        again = dict(original)
        again["external_id"] = f"sjp_{len(posts) + 1:04d}"
        again["posted_at"] = min(END, date.fromisoformat(original["posted_at"]) + timedelta(days=rng.randint(3, 20))).isoformat()
        posts.append(again)
    posts.sort(key=lambda p: (p["posted_at"], p["external_id"]))

    data = {
        "source": {
            "source_id": "src_sample_jobs_v1",
            "name": "SkillForge sample job posts (synthetic)",
            "type": "synthetic",
            "licence_note": "Written for the SkillForge project by a script (scripts/make_sample_job_posts.py). "
                            "Not real job adverts; companies are made up. Free to use within the project.",
            "collected_at": "2026-12-02",
            "notes": "Test data only. Not evidence about the real job market.",
        },
        "posts": posts,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(posts)} posts to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
