"""Write data/jobs/sample_job_posts.json: SYNTHETIC job posts made for testing SkillForge (plan Phases E2, F3c).

These are not real job adverts and not market evidence. Companies are made up. The file uses the same
source-neutral format a real dataset would be converted to, so it can be replaced later by changing data only.

How the posts are made (deterministic: the same file every run, random seed below):
- 29 role families (every SkillForge career), 60 to 130 posts each (POSTS_PER_ROLE, different on purpose so job
  demand differs between careers; the numbers are invented), plus some posts for titles SkillForge doesn't cover
  (they stay unmapped) and ~2% re-posted duplicates (the loader removes them).
- Phase F3c: posts read like real adverts: company line, about the role, what you will do, requirements with an
  experience line and a degree line, nice to have, work setup (on-site / hybrid / remote), benefits, how to apply.
  Every post has an `experience` field ("Fresh graduates welcome", "1 to 3 years", "5+ years", "Internship") that
  matches its level and the years written in its requirements.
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
    "role_fullstack_developer": 130, "role_backend_engineer": 125, "role_frontend_architect": 110,
    "role_qa_engineer": 105, "role_wordpress_developer": 100, "role_data_analyst": 95, "role_mobile_developer": 92,
    "role_cloud_devops": 90, "role_it_support": 88, "role_fullstack_ai": 86, "role_android_developer": 84,
    "role_ai_engineer": 82, "role_bi_analyst": 80, "role_ui_ux_designer": 78, "role_cloud_engineer": 76,
    "role_ml_engineer": 74, "role_data_scientist": 72, "role_data_engineer": 70, "role_network_engineer": 69,
    "role_cybersecurity_analyst": 66, "role_ios_developer": 65, "role_database_administrator": 64,
    "role_product_manager": 63, "role_game_developer": 62, "role_mlops_engineer": 61, "role_devsecops_engineer": 61,
    "role_technical_writer": 60, "role_blockchain_developer": 60, "role_embedded_engineer": 60,
}

# skill name -> (chance a post mentions it, trend). trend t: chance at the start of the year x (1 - t/2),
# at the end x (1 + t/2). Positive = asked for more often lately.
ROLES: dict[str, dict] = {
    "role_fullstack_ai": {
        "titles": ["Full-Stack AI Engineer", "AI Application Developer", "Full Stack Developer (AI Products)",
                   "AI Software Engineer"],
        "team": "AI products", "degree": "cs",
        "about": "You will build web products with AI features inside, from the interface to the APIs and the model calls.",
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
        "team": "machine learning", "degree": "data",
        "about": "You will train, evaluate and deploy the machine learning models behind our product.",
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
        "titles": ["DevOps Engineer", "Platform Engineer", "Site Reliability Engineer", "Build and Release Engineer"],
        "team": "platform", "degree": "cs",
        "about": "You will automate how our software is built, tested and released, and keep it running smoothly.",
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
        "team": "data science", "degree": "data",
        "about": "You will answer business questions with data, build predictive models and explain the results simply.",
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
        "titles": ["Frontend Developer", "Front-End Developer", "React Developer", "Frontend Engineer", "UI Engineer"],
        "team": "web", "degree": "cs",
        "about": "You will build the screens of our web app that customers see and use every day.",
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
        "team": "backend", "degree": "cs",
        "about": "You will design and build the APIs and services behind our apps.",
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
        "titles": ["Mobile App Developer", "Flutter Developer", "React Native Developer", "Mobile Developer"],
        "team": "mobile", "degree": "cs",
        "about": "You will build our Android and iOS apps from one codebase with Flutter or React Native.",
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
        "titles": ["Data Analyst", "Reporting Analyst", "Business Data Analyst", "Data Analyst (Operations)"],
        "team": "analytics", "degree": "data",
        "about": "You will find trends in our sales and customer data and explain them to managers.",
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
                   "Security Operations Analyst"],
        "team": "security", "degree": "cs",
        "about": "You will watch our systems for attacks, investigate incidents and help teams fix weaknesses.",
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
        "team": "data platform", "degree": "data",
        "about": "You will build and run the pipelines that bring data into our warehouse.",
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

NEW_ROLE_SPECS = {
    "role_fullstack_developer": {
        "titles": ["Full Stack Developer", "MERN Stack Developer", "Full Stack Web Developer", "Full Stack Engineer"],
        "team": "product engineering", "degree": "cs",
        "about": "You will build features end to end, from the screens our customers use to the APIs and database behind them.",
        "skills": {"JavaScript": (0.9, 0), "React": (0.8, 0), "Node.js": (0.75, 0), "Express.js": (0.55, 0),
                   "REST APIs": (0.7, 0), "Git": (0.6, 0), "HTML": (0.55, 0), "CSS": (0.55, 0), "TypeScript": (0.45, 0.4),
                   "MongoDB": (0.4, 0), "PostgreSQL": (0.35, 0.2), "MySQL": (0.25, -0.2), "Next.js": (0.3, 0.5),
                   "Authentication and Authorization": (0.3, 0), "Docker": (0.3, 0), "Jest": (0.2, 0), "AWS": (0.2, 0),
                   "Tailwind CSS": (0.25, 0.4)},
        "duties": ["Build new features across the frontend and backend.", "Design REST APIs and the database tables behind them.",
                   "Fix bugs reported by customers and the support team.", "Write tests for the code you ship.",
                   "Take part in code reviews and sprint planning.", "Deploy and monitor your changes in production."],
    },
    "role_ai_engineer": {
        "titles": ["AI Engineer", "LLM Engineer", "Generative AI Engineer", "LLM Application Developer", "AI Developer"],
        "team": "AI", "degree": "cs",
        "about": "You will build product features on large language models: assistants, document search and agents that use our tools.",
        "skills": {"Python": (0.9, 0), "Large Language Models": (0.85, 0.3), "Prompt Engineering": (0.6, 0),
                   "Retrieval-Augmented Generation": (0.6, 0.6), "REST APIs": (0.5, 0), "FastAPI": (0.45, 0.2),
                   "Vector Databases": (0.4, 0.4), "LangChain": (0.4, 0), "AI Agents": (0.35, 1.2), "LLM Evaluation": (0.3, 0.8),
                   "Hugging Face Transformers": (0.35, 0), "Git": (0.4, 0), "Docker": (0.3, 0), "Model Fine-tuning": (0.2, 0),
                   "Model Context Protocol": (0.15, 1.5), "AWS": (0.2, 0), "Communication": (0.25, 0)},
        "duties": ["Build chat and search features on top of large language models.", "Connect models to our data with retrieval (RAG).",
                   "Design prompts and tool calls, and test them on real cases.", "Measure answer quality, speed and cost, and improve them.",
                   "Ship your work as reliable APIs the product team can use.", "Keep up with new models and share what is useful."],
    },
    "role_mlops_engineer": {
        "titles": ["MLOps Engineer", "ML Platform Engineer", "Machine Learning Operations Engineer"],
        "team": "ML platform", "degree": "cs",
        "about": "You will make it easy and safe to train, deploy and monitor machine learning models in production.",
        "skills": {"Python": (0.9, 0), "MLOps": (0.75, 0.2), "Docker": (0.75, 0), "Kubernetes": (0.6, 0.2), "CI/CD": (0.6, 0),
                   "Machine Learning": (0.55, 0), "Model Serving": (0.5, 0.3), "MLflow": (0.4, 0), "Model Monitoring": (0.35, 0.5),
                   "Apache Airflow": (0.35, 0), "AWS": (0.45, 0), "Linux": (0.45, 0), "Git": (0.45, 0), "Terraform": (0.3, 0),
                   "Prometheus": (0.25, 0), "Google Cloud": (0.2, 0)},
        "duties": ["Build pipelines that train, test and release models automatically.", "Deploy models as fast, reliable services.",
                   "Set up monitoring for model quality and data drift.", "Help data scientists move experiments into production.",
                   "Keep the ML platform secure and its costs under control."],
    },
    "role_bi_analyst": {
        "titles": ["BI Analyst", "Business Intelligence Analyst", "Power BI Developer", "BI Developer"],
        "team": "business intelligence", "degree": "data",
        "about": "You will turn our company data into dashboards and reports that managers use to make decisions every week.",
        "skills": {"SQL": (0.9, 0), "Power BI": (0.8, 0.2), "Excel": (0.65, -0.1), "Data Visualization": (0.6, 0),
                   "Data Modeling": (0.5, 0), "Data Cleaning": (0.45, 0), "Tableau": (0.35, 0), "Data Warehousing": (0.35, 0),
                   "ETL Pipelines": (0.3, 0), "Statistics": (0.25, 0), "Microsoft SQL Server": (0.3, 0), "Python": (0.25, 0.3),
                   "Communication": (0.45, 0), "Presentation Skills": (0.35, 0)},
        "duties": ["Build and maintain Power BI dashboards for sales, finance and operations.", "Write SQL to prepare clean, reliable data.",
                   "Design data models so reports agree with each other.", "Meet managers to understand the numbers they need.",
                   "Document how every measure is calculated."],
    },
    "role_cloud_engineer": {
        "titles": ["Cloud Engineer", "AWS Cloud Engineer", "Azure Cloud Engineer", "Cloud Administrator", "Cloud Support Engineer"],
        "team": "cloud infrastructure", "degree": "cs",
        "about": "You will set up and run our systems in the cloud: servers, networks, storage and access, mostly as code.",
        "skills": {"AWS": (0.7, 0), "Microsoft Azure": (0.45, 0.2), "Linux": (0.75, 0), "Computer Networking": (0.6, 0),
                   "Cloud Networking": (0.5, 0), "Terraform": (0.5, 0.3), "Cloud Security": (0.45, 0.3), "Docker": (0.4, 0),
                   "Bash Scripting": (0.4, 0), "Python": (0.35, 0), "Serverless": (0.3, 0.3), "Cloud Architecture": (0.3, 0),
                   "Kubernetes": (0.25, 0), "Google Cloud": (0.2, 0), "Ansible": (0.2, -0.3), "Backup and Recovery": (0.25, 0)},
        "duties": ["Build and manage cloud servers, networks and storage.", "Write infrastructure as code and keep it in Git.",
                   "Set up access rules, backups and monitoring.", "Help teams move older systems to the cloud.",
                   "Track cloud costs and find savings."],
    },
    "role_devsecops_engineer": {
        "titles": ["DevSecOps Engineer", "Application Security Engineer", "Security Automation Engineer"],
        "team": "security engineering", "degree": "cs",
        "about": "You will build security checks into the way our software is built and shipped, so problems are caught before release.",
        "skills": {"CI/CD": (0.8, 0), "Docker": (0.65, 0), "Linux": (0.6, 0), "Security Testing in CI/CD": (0.6, 0.4),
                   "Web Application Security": (0.55, 0), "Cloud Security": (0.5, 0.3), "Kubernetes": (0.45, 0),
                   "Container Security": (0.4, 0.4), "Secrets Management": (0.35, 0), "GitHub Actions": (0.35, 0.3),
                   "Terraform": (0.3, 0), "Python": (0.4, 0), "Penetration Testing": (0.25, 0), "AWS": (0.3, 0), "Bash Scripting": (0.25, 0)},
        "duties": ["Add code, dependency and container scanning to our pipelines.", "Help developers fix security findings quickly.",
                   "Review cloud and Kubernetes settings for risky defaults.", "Manage secrets and access for build systems.",
                   "Write short security guides for the engineering team."],
    },
    "role_network_engineer": {
        "titles": ["Network Engineer", "Network Support Engineer", "NOC Engineer", "Network Administrator"],
        "team": "network", "degree": "network",
        "about": "You will keep our office and data-centre networks fast, safe and available.",
        "skills": {"Computer Networking": (0.9, 0), "Routing and Switching": (0.75, 0), "Firewalls and VPNs": (0.6, 0),
                   "Network Security": (0.55, 0), "Wireless Networking": (0.45, 0), "Linux": (0.35, 0), "Windows Server": (0.35, 0),
                   "Cloud Networking": (0.25, 0.5), "Python": (0.2, 0.4), "Bash Scripting": (0.15, 0), "PowerShell": (0.2, 0),
                   "Problem Solving": (0.35, 0), "Communication": (0.3, 0)},
        "duties": ["Configure and maintain routers, switches and firewalls.", "Monitor the network and fix outages quickly.",
                   "Set up VPNs for branch offices and remote staff.", "Plan Wi-Fi coverage for new offices.",
                   "Keep network diagrams and documentation up to date."],
    },
    "role_it_support": {
        "titles": ["IT Support Officer", "Help Desk Technician", "System Administrator", "IT Support Engineer", "Desktop Support Engineer"],
        "team": "IT", "degree": "it",
        "about": "You will help our staff with their computers and accounts, and look after the servers and systems we run on.",
        "skills": {"IT Support and Troubleshooting": (0.85, 0), "Windows Server": (0.55, 0), "Active Directory": (0.55, 0),
                   "Microsoft 365 Administration": (0.5, 0.3), "Computer Networking": (0.6, 0), "Communication": (0.6, 0),
                   "Linux": (0.3, 0), "PowerShell": (0.3, 0), "Virtualization": (0.25, 0), "Backup and Recovery": (0.35, 0),
                   "Problem Solving": (0.4, 0), "Microsoft Azure": (0.15, 0.6), "Network Security": (0.15, 0)},
        "duties": ["Solve staff computer, printer and account problems in person and remotely.", "Create and manage user accounts and email.",
                   "Install and update laptops, software and servers.", "Run and test backups.",
                   "Keep an inventory of IT equipment and licences."],
    },
    "role_database_administrator": {
        "titles": ["Database Administrator", "Junior DBA", "Database Engineer", "SQL Developer"],
        "team": "data platform", "degree": "cs",
        "about": "You will keep our databases fast, safe and backed up, and help developers write good queries.",
        "skills": {"SQL": (0.9, 0), "Database Design": (0.55, 0), "Query Optimization": (0.55, 0), "Backup and Recovery": (0.55, 0),
                   "PostgreSQL": (0.5, 0.2), "MySQL": (0.45, 0), "Microsoft SQL Server": (0.4, 0), "Oracle Database": (0.3, -0.2),
                   "Database Replication and High Availability": (0.35, 0), "Linux": (0.4, 0), "Bash Scripting": (0.25, 0),
                   "MongoDB": (0.2, 0), "AWS": (0.2, 0.3), "Python": (0.2, 0)},
        "duties": ["Install, upgrade and tune our production databases.", "Plan and test backups and restores.",
                   "Find slow queries and make them fast.", "Manage user access and database security.",
                   "Set up replication so the databases stay available."],
    },
    "role_qa_engineer": {
        "titles": ["SQA Engineer", "QA Engineer", "Software Tester", "Test Automation Engineer", "QA Automation Engineer"],
        "team": "quality assurance", "degree": "cs",
        "about": "You will make sure our apps work before customers see them, by hand and with automated tests.",
        "skills": {"Manual Testing": (0.8, 0), "Test Automation": (0.6, 0.3), "API Testing": (0.5, 0.2), "SQL": (0.45, 0),
                   "Agile and Scrum": (0.5, 0), "Selenium": (0.4, -0.2), "Playwright": (0.3, 0.6), "Postman": (0.4, 0),
                   "JavaScript": (0.3, 0), "Python": (0.3, 0), "Performance Testing": (0.25, 0), "Cypress": (0.2, 0.2),
                   "JMeter": (0.2, 0), "CI/CD": (0.2, 0), "Git": (0.3, 0), "Communication": (0.35, 0)},
        "duties": ["Write test cases from requirements and user stories.", "Test new features and report bugs clearly.",
                   "Automate regression tests for the web app and APIs.", "Run tests before every release and sign off.",
                   "Work with developers to reproduce and fix issues."],
    },
    "role_android_developer": {
        "titles": ["Android Developer", "Android Engineer", "Kotlin Developer"],
        "team": "Android", "degree": "cs",
        "about": "You will build and improve our Android app used by thousands of people every day.",
        "skills": {"Kotlin": (0.85, 0.2), "Android Development": (0.85, 0), "Jetpack Compose": (0.5, 0.6), "REST APIs": (0.6, 0),
                   "Git": (0.5, 0), "Java": (0.35, -0.4), "Firebase": (0.4, 0), "SQLite": (0.25, 0),
                   "Object-Oriented Programming": (0.3, 0), "UI/UX Design": (0.2, 0), "Flutter": (0.15, 0), "CI/CD": (0.15, 0)},
        "duties": ["Build new screens and features for our Android app.", "Connect the app to our backend APIs.",
                   "Fix crashes and make the app fast on low-end phones.", "Write tests and review code.",
                   "Publish releases to the Play Store."],
    },
    "role_ios_developer": {
        "titles": ["iOS Developer", "iOS Engineer", "Swift Developer"],
        "team": "iOS", "degree": "cs",
        "about": "You will build and improve our iPhone app with a small, friendly mobile team.",
        "skills": {"Swift": (0.9, 0), "iOS Development": (0.85, 0), "SwiftUI": (0.5, 0.6), "REST APIs": (0.6, 0), "Git": (0.5, 0),
                   "Firebase": (0.35, 0), "Object-Oriented Programming": (0.3, 0), "UI/UX Design": (0.25, 0), "Figma": (0.2, 0),
                   "Flutter": (0.12, 0), "React Native": (0.12, 0), "CI/CD": (0.15, 0)},
        "duties": ["Build new screens and features for our iOS app.", "Connect the app to our backend APIs.",
                   "Fix crashes and keep the app smooth.", "Write tests and review code.", "Publish releases to the App Store."],
    },
    "role_game_developer": {
        "titles": ["Game Developer", "Unity Developer", "Game Programmer", "Unreal Developer"],
        "team": "game", "degree": "cs",
        "about": "You will program gameplay, menus and effects for our mobile and PC games.",
        "skills": {"Unity": (0.75, 0), "C#": (0.75, 0), "Game Development": (0.6, 0), "Object-Oriented Programming": (0.45, 0),
                   "Game Math": (0.45, 0), "Git": (0.4, 0), "Unreal Engine": (0.25, 0.3), "C++": (0.25, 0),
                   "Data Structures and Algorithms": (0.3, 0), "Blender": (0.2, 0), "Linear Algebra": (0.15, 0), "UI/UX Design": (0.15, 0)},
        "duties": ["Program player movement, game rules and levels.", "Build menus, shops and other in-game screens.",
                   "Find and fix bugs and performance problems.", "Work with artists to bring assets into the game.",
                   "Test new features on phones and PCs."],
    },
    "role_ui_ux_designer": {
        "titles": ["UI/UX Designer", "Product Designer", "UX Designer", "UI Designer"],
        "team": "design", "degree": "design",
        "about": "You will design how our app looks and works, from first sketches to tested, ready-to-build screens.",
        "skills": {"UI/UX Design": (0.85, 0), "Figma": (0.85, 0.2), "Wireframing and Prototyping": (0.65, 0),
                   "User Research": (0.5, 0), "Visual Design": (0.5, 0), "Usability Testing": (0.35, 0), "Design Systems": (0.35, 0.3),
                   "Responsive Design": (0.3, 0), "Web Accessibility": (0.25, 0.3), "Adobe XD": (0.2, -0.6),
                   "Communication": (0.45, 0), "HTML": (0.15, 0), "CSS": (0.15, 0), "Presentation Skills": (0.25, 0)},
        "duties": ["Talk to users and turn what you learn into designs.", "Sketch flows and build clickable prototypes in Figma.",
                   "Test designs with real users and improve them.", "Keep our design system tidy and up to date.",
                   "Work closely with developers until each feature ships."],
    },
    "role_product_manager": {
        "titles": ["Associate Product Manager", "Product Manager", "Product Owner", "Junior Product Owner"],
        "team": "product", "degree": "product",
        "about": "You will decide what our team builds next and why, working with customers, designers and developers.",
        "skills": {"Product Discovery": (0.55, 0.2), "User Stories and Requirements": (0.7, 0), "Product Roadmapping": (0.5, 0),
                   "Agile and Scrum": (0.65, 0), "Communication": (0.75, 0), "Stakeholder Management": (0.5, 0),
                   "Product Analytics": (0.4, 0.3), "A/B Testing": (0.25, 0), "User Research": (0.3, 0), "SQL": (0.25, 0.2),
                   "Wireframing and Prototyping": (0.2, 0), "Presentation Skills": (0.35, 0), "Figma": (0.15, 0),
                   "Data Visualization": (0.15, 0), "Project Management": (0.2, 0)},
        "duties": ["Talk to customers to understand their problems.", "Write clear user stories with acceptance criteria.",
                   "Keep the roadmap and backlog in order and explain the priorities.", "Run sprint planning with the team.",
                   "Check results with data after every release."],
    },
    "role_technical_writer": {
        "titles": ["Technical Writer", "Documentation Specialist", "Technical Content Writer"],
        "team": "documentation", "degree": "writing",
        "about": "You will write the guides, API references and help pages that explain our software clearly.",
        "skills": {"Technical Writing": (0.9, 0), "API Documentation": (0.55, 0.2), "Markdown": (0.5, 0), "Editing and Proofreading": (0.5, 0),
                   "Communication": (0.6, 0), "Git": (0.35, 0.2), "Docs as Code": (0.3, 0.4), "REST APIs": (0.3, 0), "HTML": (0.25, 0),
                   "Python": (0.15, 0), "Agile and Scrum": (0.2, 0), "JavaScript": (0.12, 0), "UI/UX Design": (0.12, 0)},
        "duties": ["Write and update user guides and help articles.", "Document our APIs with clear examples.",
                   "Interview developers to understand new features.", "Edit other teams' documents for clarity.",
                   "Keep the documentation site organised and searchable."],
    },
    "role_blockchain_developer": {
        "titles": ["Blockchain Developer", "Smart Contract Developer", "Solidity Developer", "Web3 Developer"],
        "team": "blockchain", "degree": "cs",
        "about": "You will write and test smart contracts and the apps that use them.",
        "skills": {"Blockchain": (0.8, 0), "Solidity": (0.75, 0), "Smart Contracts": (0.7, 0), "JavaScript": (0.5, 0),
                   "Cryptography": (0.35, 0), "Git": (0.45, 0), "Hardhat": (0.35, 0.3), "TypeScript": (0.35, 0.3), "Node.js": (0.35, 0),
                   "React": (0.3, 0), "Web Application Security": (0.25, 0), "Rust": (0.15, 0.6), "Go": (0.1, 0), "Jest": (0.12, 0)},
        "duties": ["Write, test and deploy smart contracts.", "Review contracts for security problems before launch.",
                   "Build the web pages and scripts that talk to our contracts.", "Keep gas costs low.",
                   "Document how each contract works."],
    },
    "role_wordpress_developer": {
        "titles": ["WordPress Developer", "Shopify Developer", "WordPress and Shopify Developer", "WooCommerce Developer"],
        "team": "web", "degree": "web",
        "about": "You will build and customise websites and online shops for our local and international clients.",
        "skills": {"WordPress": (0.7, 0), "HTML": (0.65, 0), "CSS": (0.65, 0), "JavaScript": (0.5, 0), "PHP": (0.5, -0.2),
                   "Shopify": (0.45, 0.4), "WooCommerce": (0.4, 0), "Liquid": (0.25, 0.4), "MySQL": (0.3, 0),
                   "Responsive Design": (0.45, 0), "SEO Basics": (0.4, 0), "Web Performance": (0.25, 0), "Git": (0.2, 0),
                   "Figma": (0.2, 0), "Communication": (0.35, 0)},
        "duties": ["Build client websites from Figma designs.", "Customise themes and plugins.",
                   "Set up online shops with payments and shipping.", "Make sites fast and easy to find on search engines.",
                   "Update and fix existing client sites."],
    },
    "role_embedded_engineer": {
        "titles": ["Embedded Engineer", "Firmware Engineer", "IoT Developer", "Embedded Systems Engineer"],
        "team": "hardware", "degree": "ee",
        "about": "You will write the firmware inside our devices and connect them to our cloud platform.",
        "skills": {"Embedded Systems": (0.8, 0), "C": (0.85, 0), "Microcontroller Programming": (0.65, 0),
                   "Serial Protocols (UART, SPI, I2C)": (0.5, 0), "Electronics Basics": (0.5, 0), "C++": (0.35, 0),
                   "Real-Time Operating Systems": (0.35, 0), "Internet of Things (IoT)": (0.35, 0.4), "Arduino": (0.25, 0),
                   "Raspberry Pi": (0.25, 0), "Linux": (0.3, 0), "Python": (0.3, 0), "MQTT": (0.2, 0.4), "Git": (0.25, 0), "AWS": (0.12, 0)},
        "duties": ["Write and test firmware for our sensor boards.", "Connect devices to our cloud over Wi-Fi and cellular.",
                   "Read datasheets and bring up new chips and sensors.", "Debug hardware and software together in the lab.",
                   "Keep power use low so batteries last longer."],
    },
}

NEW_TITLE_SKILLS = {
    "MERN Stack Developer": ["MongoDB", "Express.js", "React", "Node.js"], "LLM Engineer": ["Large Language Models"],
    "LLM Application Developer": ["Large Language Models"], "AWS Cloud Engineer": ["AWS"], "Azure Cloud Engineer": ["Microsoft Azure"],
    "Power BI Developer": ["Power BI"], "Test Automation Engineer": ["Test Automation"], "QA Automation Engineer": ["Test Automation"],
    "Kotlin Developer": ["Kotlin"], "Swift Developer": ["Swift"], "Unity Developer": ["Unity"], "Unreal Developer": ["Unreal Engine"],
    "Solidity Developer": ["Solidity"], "Smart Contract Developer": ["Smart Contracts"], "WordPress Developer": ["WordPress"],
    "Shopify Developer": ["Shopify"], "WooCommerce Developer": ["WooCommerce"], "Firmware Engineer": ["Microcontroller Programming"],
    "IoT Developer": ["Internet of Things (IoT)"], "SQL Developer": ["SQL"],
}

ROLES.update(NEW_ROLE_SPECS)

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
TITLE_SKILLS.update(NEW_TITLE_SKILLS)
MIN_SKILLS = 3

# Titles SkillForge doesn't cover: kept in the data (as in a real feed) and counted as unmapped by the loader.
OTHER_POSTS = [
    ("Sales Engineer", {"Communication": (0.7, 0), "Presentation Skills": (0.6, 0)},
     ["Run product demos for new customers.", "Answer technical questions during sales calls."]),
    ("Technical Support Specialist", {"Communication": (0.6, 0), "Linux": (0.3, 0), "Computer Networking": (0.3, 0)},
     ["Help customers solve problems by phone and email.", "Write help articles for common questions."]),
    ("IT Project Coordinator", {"Project Management": (0.7, 0), "Agile and Scrum": (0.5, 0), "Excel": (0.4, 0)},
     ["Track project plans and deadlines.", "Run weekly status meetings."]),
    ("Digital Marketing Executive", {"SEO Basics": (0.4, 0), "Communication": (0.6, 0)},
     ["Plan social media and email campaigns.", "Report on campaign results every month."]),
    ("Accountant", {"Excel": (0.8, 0)}, ["Prepare monthly accounts and reconciliations.", "Work with auditors each year."]),
    ("HR Officer", {"Communication": (0.7, 0)}, ["Run hiring for open roles.", "Keep staff records up to date."]),
    ("Content Writer", {"Communication": (0.6, 0)}, ["Write blog posts and social media content.", "Edit copy from the marketing team."]),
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
# Level of a post: the word in front of the title, and the experience it asks for.
LEVELS = [("Intern", 0.10), ("Junior", 0.25), ("Associate", 0.10), ("", 0.35), ("Senior", 0.20)]
EXPERIENCE = {
    "Intern": [("Internship (3 to 6 months)", None)],
    "Junior": [("Fresh graduates welcome", None), ("0 to 1 years", None), ("0 to 2 years", None), ("1 to 2 years", 1)],
    "Associate": [("Fresh graduates welcome", None), ("0 to 2 years", None), ("1 to 2 years", 1)],
    "": [("1 to 3 years", 1), ("2 to 4 years", 2), ("2+ years", 2), ("3+ years", 3)],
    "Senior": [("4+ years", 4), ("5+ years", 5), ("4 to 6 years", 4)],
}
LEVEL_WORDS = ("Intern", "Junior", "Associate", "Senior", "Trainee")
DEGREES = {
    "cs": "A degree in Computer Science, Software Engineering or a related field (or equivalent experience)",
    "data": "A degree in Computer Science, Statistics, Mathematics or a related field",
    "design": "A degree in design, HCI or a related field, or a strong portfolio",
    "product": "A degree in Computer Science, Business or a related field",
    "writing": "A degree in English, Mass Communication, Computer Science or a related field",
    "ee": "A degree in Electrical, Electronics or Computer Engineering",
    "it": "A degree or diploma in IT, Computer Science or a related field",
    "network": "A degree in Computer Science, Telecom or Electrical Engineering",
    "web": "A degree in Computer Science or IT, or a portfolio of live websites",
}
KIND_WORK = {
    "software company": "building business software for clients in Pakistan and abroad",
    "fintech startup": "making payments and savings simple for millions of people",
    "e-commerce company": "running one of the fastest-growing online stores in the country",
    "health-tech startup": "connecting patients with doctors and labs online",
    "logistics company": "moving parcels across Pakistan every day",
    "telecom company": "serving mobile and broadband customers nationwide",
    "edtech startup": "helping students learn online",
    "consulting firm": "delivering technology projects for banks, retailers and government",
    "SaaS company": "selling cloud software to small businesses worldwide",
    "media company": "publishing news and video to a large online audience",
}
KINDS = list(KIND_WORK)
SETUPS = [("On-site", 0.45), ("Hybrid (3 days a week in the office)", 0.4), ("Hybrid (2 days a week in the office)", 0.15)]
BENEFITS = ["health insurance", "flexible hours", "a yearly learning budget", "paid certifications", "annual bonus",
            "provident fund", "laptop allowance", "paid time off", "mentorship from senior engineers", "lunch and transport"]
APPLY = ["Apply with your CV through our careers page.", "Send your CV and a short note about a project you are proud of.",
         "Apply with your CV and a link to your GitHub or portfolio.", "Apply through our careers page; shortlisted people get a short test."]

REQUIRED = [
    "{y}+ years of experience with {s}",
    "Strong knowledge of {s}",
    "Hands-on experience with {s}",
    "Good understanding of {s}",
    "Practical experience with {s} in a real project",
    "Comfortable working with {s} every day",
]
REQUIRED_JUNIOR = ["Good understanding of {s}", "Basic knowledge of {s} (university or personal projects count)",
                   "Some hands-on practice with {s}", "Familiar with {s}"]
REQUIRED_PAIR = ["Hands-on experience with {a} and {b}", "Solid skills in {a} and {b}"]
REQUIRED_HEADINGS = ["Requirements:", "Skills and experience:", "What you bring:", "Must have:"]
NICE = [
    "Exposure to {s}",
    "Familiarity with {s}",
    "Any experience with {s} is a plus",
    "{s} knowledge is a bonus",
    "Some experience with {s}",
]
NICE_HEADINGS = ["Nice to have:", "Preferred:", "Bonus points for:"]
SOFT_SKILLS = {"Communication": "communication", "Presentation Skills": "presentation", "Problem Solving": "problem solving",
               "Teamwork": "teamwork", "Leadership": "leadership", "Critical Thinking": "critical thinking",
               "Time Management": "time management"}
SOFT_LINES = ["Good {l} skills", "Strong {l} skills", "Excellent {l} skills"]


def _line(rng, templates, name, aliases, **extra):
    """One requirement line; soft skills get their own wording."""
    if name in SOFT_SKILLS:
        return "- " + rng.choice(SOFT_LINES).format(l=SOFT_SKILLS[name])
    return "- " + rng.choice(templates).format(s=_surface(rng, name, aliases), **extra)


def _article(word: str) -> str:
    return "an" if word[:1].lower() in "aeiou" else "a"


def _weighted(rng: random.Random, options: list[tuple[str, float]]) -> str:
    return rng.choices([o for o, _ in options], weights=[w for _, w in options])[0]


def _date(rng: random.Random) -> date:
    days = (END - START).days
    # slightly more posts later in the year (sqrt pushes towards the end)
    return START + timedelta(days=int(days * rng.random() ** 0.8))


ACRONYMS = {"ui/ux", "qa", "api", "apis", "ui", "ux", "sql", "aws", "seo", "ai", "ml", "ci", "cd", "iot", "llm", "llms",
            "rest", "etl", "bi", "gcp", "nlp", "css", "html", "vpn", "sast", "dast", "rtos", "uart", "spi"}


def _surface(rng: random.Random, name: str, aliases: dict[str, list[str]]) -> str:
    """The skill as a post would write it: usually the name, sometimes a readable alias."""
    options = [a for a in aliases.get(name, []) if len(a) > 2 and a.isascii() and not any(ch.isdigit() for ch in a)]
    if options and rng.random() < 0.3:
        alias = rng.choice(options)
        if not alias.islower():
            return alias
        if len(alias) <= 4:
            return alias.upper()  # "k8s" -> "K8S" reads oddly, but "aks" -> "AKS", "etl" -> "ETL" are right
        words = alias.split()
        return " ".join(w.upper() if w in ACRONYMS else w.capitalize() for w in words)
    return name


# Monthly salary in PKR (invented for the sample data, Phase F5): a range per level, scaled per career.
SALARY_BY_LEVEL = {"Intern": (15_000, 45_000), "Junior": (60_000, 160_000), "Associate": (70_000, 170_000),
                   "": (150_000, 380_000), "Senior": (350_000, 750_000)}
SALARY_SCALE = {"role_ai_engineer": 1.25, "role_ml_engineer": 1.2, "role_mlops_engineer": 1.2, "role_fullstack_ai": 1.2,
                "role_devsecops_engineer": 1.15, "role_cloud_engineer": 1.1, "role_cloud_devops": 1.1,
                "role_data_scientist": 1.1, "role_blockchain_developer": 1.15, "role_product_manager": 1.1,
                "role_it_support": 0.7, "role_qa_engineer": 0.85, "role_wordpress_developer": 0.8,
                "role_technical_writer": 0.8, "role_network_engineer": 0.9, "role_game_developer": 0.9}
SALARY_SHOWN = 0.7  # the rest say "Competitive", as many real adverts do


def _salary(rng, level, role_id):
    """(min, max) PKR a month, rounded to 5,000, or None when the post doesn't give one."""
    if rng.random() > SALARY_SHOWN:
        return None
    low, high = SALARY_BY_LEVEL[level]
    scale = SALARY_SCALE.get(role_id, 1.0) * rng.uniform(0.9, 1.1)
    start = low + (high - low) * rng.uniform(0.0, 0.45)
    end = start * rng.uniform(1.25, 1.6)
    step = 5_000
    lo, hi = int(start * scale / step) * step, int(min(end, high * 1.1) * scale / step) * step
    return (lo, max(hi, lo + step))


def _post(rng, title, skills_spec, duties, team, aliases, companies, number, about="", degree="", role_id=""):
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
    # Level: a title that already has one ("Junior DBA") keeps it, otherwise one is drawn for role posts.
    own = next((w for w in LEVEL_WORDS if title.split()[0] == w), None)
    level = ("Junior" if own == "Trainee" else own) if own else (_weighted(rng, LEVELS) if team else "")
    # "Full Stack Developer Intern", "Junior Data Analyst" (interns are named after the title, as in real adverts)
    full_title = title if own or not level else f"{title} Intern" if level == "Intern" else f"{level} {title}"
    experience, min_years = rng.choice(EXPERIENCE[level])
    kind = rng.choice(KINDS)
    setup = "Remote" if location == "Remote" else _weighted(rng, SETUPS)
    city = "" if location == "Remote" else f" in {location}"

    lines = [f"{company} is {_article(kind)} {kind}{city}, {KIND_WORK[kind]}.", ""]
    if about:
        lines += ["About the role:", f"We are looking for {_article(full_title)} {full_title} to join our {team} team. {about}", ""]
    else:
        lines += [f"We are hiring {_article(full_title)} {full_title}.", ""]
    lines += ["What you will do:", *[f"- {d}" for d in rng.sample(duties, k=min(len(duties), rng.randint(3, 5)))]]
    if must or team:
        lines += ["", rng.choice(REQUIRED_HEADINGS) if team else "Requirements:"]
        if team:
            lines.append(f"- Experience: {experience}")
            if degree:
                lines.append(f"- {DEGREES[degree]}")
        i = 0
        while i < len(must):
            if i + 1 < len(must) and rng.random() < 0.3 and must[i] not in SOFT_SKILLS and must[i + 1] not in SOFT_SKILLS:
                a, b = _surface(rng, must[i], aliases), _surface(rng, must[i + 1], aliases)
                lines.append("- " + rng.choice(REQUIRED_PAIR).format(a=a, b=b))
                i += 2
                continue
            if min_years is None:  # interns and fresh graduates: no "N+ years" lines
                lines.append(_line(rng, REQUIRED_JUNIOR, must[i], aliases))
            else:
                lines.append(_line(rng, REQUIRED, must[i], aliases, y=rng.randint(1, min_years)))
            i += 1
    if nice:
        lines += ["", rng.choice(NICE_HEADINGS)]
        lines += [_line(rng, NICE, s, aliases) for s in nice]
    salary = _salary(rng, level, role_id) if team else None
    pay = (f"Salary: PKR {salary[0]:,} to {salary[1]:,} a month." if salary else "Salary: Competitive.")
    if level == "Intern":
        pay = pay.replace("Salary:", "Stipend:")
    lines += ["", f"Work setup: {setup}{'' if setup == 'Remote' else f', {location}'}.", pay,
              f"We offer {', '.join(rng.sample(BENEFITS, 3))}.", rng.choice(APPLY)]
    post = {
        "external_id": f"sjp_{number:04d}",
        "title": full_title,
        "company": company,
        "location": location,
        "posted_at": posted.isoformat(),
        "description": "\n".join(lines),
    }
    if team:
        post["experience"] = experience
        post["work_setup"] = "Hybrid" if setup.startswith("Hybrid") else setup
        post["job_type"] = "Internship" if level == "Intern" else "Full-time"
        post["salary_min"], post["salary_max"] = salary if salary else (None, None)
    return post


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
                               aliases, companies, len(posts) + 1, spec["about"], spec["degree"], role_id))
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
            "collected_at": "2026-12-06",
            "notes": "Test data only. Not evidence about the real job market.",
        },
        "posts": posts,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(posts)} posts to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
