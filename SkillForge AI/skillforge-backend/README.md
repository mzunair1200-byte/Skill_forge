# SkillForge AI — Backend (FastAPI)

Work in progress. Build plan: `../plan.md`.

## Setup (Windows, Python 3.14)

```powershell
cd "SkillForge AI\skillforge-backend"
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m spacy download en_core_web_sm
.\.venv\Scripts\python.exe scripts\check_models.py
```

The first run of `check_models.py` downloads the `all-MiniLM-L6-v2` embedding model (~90 MB) into the Hugging Face cache.
