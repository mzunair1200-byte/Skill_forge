# Seed data review (team checklist)

Drafted by Claude on 2026-11-29. **A person must check every item before any demo** (plan.md §0).

## 1. Learning resource links

125 resources. Every URL was requested automatically on 2026-11-29: all returned HTTP 200 except the three marked ⚠, which block automated requests (HTTP 403) and must be opened in a browser.
For each link: open it, confirm it is free, still online, in English, and actually teaches the skill. Tick the box, or fix/remove the entry in `resources.json`. Hours (`estimated_hours`) are rough guesses — adjust them too.

### A/B Testing (`sk_ab_testing`)
- [ ] [A/B Testing by Google (Udacity)](https://www.udacity.com/course/ab-testing--ud257) — course, Udacity, ~20 h
- [ ] [Trustworthy Online Controlled Experiments](https://experimentguide.com/) — book, Kohavi, Tang, Xu, ~25 h

### Ansible (`sk_ansible`)
- [ ] [Getting started with Ansible](https://docs.ansible.com/projects/ansible/latest/getting_started/index.html) — documentation, Ansible (Red Hat), ~3 h
- [ ] [Ansible Playbook Guide](https://docs.ansible.com/projects/ansible/latest/playbook_guide/index.html) — documentation, Ansible (Red Hat), ~5 h

### AWS (`sk_aws`)
- [ ] [Getting Started with AWS](https://aws.amazon.com/getting-started/) — tutorial, Amazon Web Services, ~10 h
- [ ] [Overview of Amazon Web Services](https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html) — documentation, Amazon Web Services, ~4 h
- [ ] [AWS Skill Builder](https://skillbuilder.aws/) — course, Amazon Web Services, ~8 h

### Bash Scripting (`sk_bash`)
- [ ] [GNU Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.html) — documentation, GNU, ~6 h
- [ ] [LinuxCommand.org: Learning the Shell and Writing Shell Scripts](https://linuxcommand.org/) — tutorial, LinuxCommand.org, ~8 h

### CI/CD (`sk_ci_cd`)
- [ ] [Continuous Integration (Martin Fowler)](https://martinfowler.com/articles/continuousIntegration.html) — documentation, martinfowler.com, ~2 h
- [ ] [What is CI/CD?](https://about.gitlab.com/topics/ci-cd/) — tutorial, GitLab, ~1 h

### Computer Networking (`sk_networking`)
- [ ] [Cloudflare Learning Center](https://www.cloudflare.com/learning/) — tutorial, Cloudflare, ~6 h
- [ ] [Khan Academy: Computers and the Internet](https://www.khanacademy.org/computing/computers-and-internet) — course, Khan Academy, ~8 h

### CSS (`sk_css`)
- [ ] [MDN: CSS styling basics](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics) — tutorial, MDN Web Docs, ~12 h
- [ ] [Learn CSS](https://web.dev/learn/css) — course, web.dev (Google), ~12 h — also tagged: Responsive Design

### Data Cleaning (`sk_data_cleaning`)
- [ ] [Kaggle Learn: Data Cleaning](https://www.kaggle.com/learn/data-cleaning) — course, Kaggle, ~4 h
- [ ] [pandas: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html) — documentation, pandas, ~2 h — also tagged: Pandas

### Data Visualization (`sk_data_visualization`)
- [ ] [Kaggle Learn: Data Visualization](https://www.kaggle.com/learn/data-visualization) — course, Kaggle, ~4 h — also tagged: Matplotlib
- [ ] [Fundamentals of Data Visualization](https://clauswilke.com/dataviz/) — book, Claus O. Wilke, ~15 h

### Deep Learning (`sk_deep_learning`)
- [ ] [Practical Deep Learning for Coders](https://course.fast.ai/) — course, fast.ai, ~40 h — also tagged: PyTorch
- [ ] [Dive into Deep Learning](https://d2l.ai/) — book, d2l.ai, ~60 h
- [ ] [Deep Learning (Goodfellow, Bengio, Courville)](https://www.deeplearningbook.org/) — book, MIT Press, ~80 h — also tagged: Linear Algebra

### Design Systems (`sk_design_systems`)
- [ ] [Intro to Storybook](https://storybook.js.org/tutorials/intro-to-storybook/) — tutorial, Storybook, ~6 h
- [ ] [Material Design 3](https://m3.material.io/) — documentation, Google Material Design, ~4 h

### Docker (`sk_docker`)
- [ ] [Docker: Get Started](https://docs.docker.com/learn/) — documentation, Docker, ~6 h
- [ ] [Docker Workshop](https://docs.docker.com/learn/paths/get-started-with-docker-containers/) — tutorial, Docker, ~5 h

### FastAPI (`sk_fastapi`)
- [ ] [FastAPI Tutorial - User Guide](https://fastapi.tiangolo.com/tutorial/) — documentation, FastAPI, ~12 h
- [ ] [FastAPI Learn: Python Types and Async](https://fastapi.tiangolo.com/learn/) — documentation, FastAPI, ~3 h

### Feature Engineering (`sk_feature_engineering`)
- [ ] [Kaggle Learn: Feature Engineering](https://www.kaggle.com/learn/feature-engineering) — course, Kaggle, ~5 h
- [ ] [scikit-learn: Preprocessing data](https://scikit-learn.org/stable/modules/preprocessing.html) — documentation, scikit-learn, ~3 h — also tagged: Scikit-learn

### Figma (`sk_figma`)
- [ ] [Figma Learn: Help Center](https://help.figma.com/hc/en-us) — documentation, Figma, ~6 h
- [ ] [Figma (official YouTube channel)](https://www.youtube.com/@Figma) — tutorial, YouTube (Figma), ~5 h

### Git (`sk_git`)
- [ ] [Pro Git (book)](https://git-scm.com/book/en/v2) — book, git-scm.com, ~15 h
- [ ] [Learn Git Branching](https://learngitbranching.js.org/) — tutorial, learngitbranching.js.org, ~4 h
- [ ] [GitHub: Hello World](https://docs.github.com/en/get-started/using-github/hello-world) — tutorial, GitHub Docs, ~1 h

### GitHub Actions (`sk_github_actions`)
- [ ] [GitHub Actions Documentation](https://docs.github.com/en/actions) — documentation, GitHub Docs, ~6 h — also tagged: CI/CD
- [ ] [Quickstart for GitHub Actions](https://docs.github.com/en/actions/get-started/quickstart) — tutorial, GitHub Docs, ~1 h

### Helm (`sk_helm`)
- [ ] [Helm Quickstart Guide](https://helm.sh/docs/intro/quickstart/) — documentation, Helm, ~1 h
- [ ] [Helm Chart Template Guide](https://helm.sh/docs/chart_template_guide/getting_started/) — documentation, Helm, ~4 h

### HTML (`sk_html`)
- [ ] [MDN: Structuring content with HTML](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content) — tutorial, MDN Web Docs, ~10 h
- [ ] [Learn HTML](https://web.dev/learn/html) — course, web.dev (Google), ~8 h

### JavaScript (`sk_javascript`)
- [ ] [The Modern JavaScript Tutorial](https://javascript.info/) — tutorial, javascript.info, ~40 h
- [ ] [MDN: JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide) — documentation, MDN Web Docs, ~15 h

### Jest (`sk_jest`)
- [ ] [Jest: Getting Started](https://jestjs.io/docs/getting-started) — documentation, Jest, ~4 h
- [ ] [React Testing Library Introduction](https://testing-library.com/docs/react-testing-library/intro/) — documentation, Testing Library, ~3 h

### Kubernetes (`sk_kubernetes`)
- [ ] [Learn Kubernetes Basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/) — tutorial, Kubernetes, ~4 h
- [ ] [Kubernetes Concepts Overview](https://kubernetes.io/docs/concepts/overview/) — documentation, Kubernetes, ~6 h

### LangChain (`sk_langchain`)
- [ ] [LangChain Documentation](https://docs.langchain.com/oss/python/langchain/overview) — documentation, LangChain, ~8 h

### Large Language Models (`sk_llms`)
- [ ] [Hugging Face LLM Course](https://huggingface.co/learn/llm-course/chapter1/1) — course, Hugging Face, ~20 h — also tagged: Hugging Face Transformers
- [ ] [Intro to Large Language Models (video)](https://www.youtube.com/watch?v=zjkBMFhNj_g) — tutorial, YouTube (Andrej Karpathy), ~1 h

### Linear Algebra (`sk_linear_algebra`)
- [ ] [MIT 18.06 Linear Algebra](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/) — course, MIT OpenCourseWare, ~40 h
- [ ] [Khan Academy: Linear Algebra](https://www.khanacademy.org/math/linear-algebra) — course, Khan Academy, ~20 h
- [ ] [Essence of Linear Algebra](https://www.3blue1brown.com/topics/linear-algebra) — tutorial, 3Blue1Brown, ~4 h

### Linux (`sk_linux`)
- [ ] [The Missing Semester of Your CS Education](https://missing.csail.mit.edu/) — course, MIT CSAIL, ~12 h — also tagged: Bash Scripting, Git
- [ ] [The Linux command line for beginners](https://ubuntu.com/tutorials/command-line-for-beginners) — tutorial, Ubuntu, ~2 h
- [ ] [Linux Journey](https://labex.io/linuxjourney) — tutorial, Linux Journey (LabEx), ~15 h

### Machine Learning (`sk_machine_learning`)
- [ ] [Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) — course, Google for Developers, ~15 h — also tagged: Model Evaluation
- [ ] [Kaggle Learn: Intro to Machine Learning](https://www.kaggle.com/learn/intro-to-machine-learning) — course, Kaggle, ~3 h
- [ ] [Stanford CS229: Machine Learning](https://cs229.stanford.edu/) — course, Stanford University, ~60 h

### Matplotlib (`sk_matplotlib`)
- [ ] [Matplotlib Quick Start Guide](https://matplotlib.org/stable/users/explain/quick_start.html) — documentation, Matplotlib, ~2 h
- [ ] [Matplotlib Tutorials](https://matplotlib.org/stable/tutorials/index.html) — documentation, Matplotlib, ~5 h

### MLflow (`sk_mlflow`)
- [ ] [MLflow Documentation](https://mlflow.org/docs/latest/index.html) — documentation, MLflow, ~5 h

### MLOps (`sk_mlops`)
- [ ] [Made With ML](https://madewithml.com/) — course, Made With ML, ~30 h
- [ ] [MLOps Zoomcamp](https://github.com/DataTalksClub/mlops-zoomcamp) — course, DataTalks.Club, ~40 h — also tagged: MLflow
- [ ] [ml-ops.org](https://ml-ops.org/) — documentation, ml-ops.org, ~3 h

### Model Evaluation (`sk_model_evaluation`)
- [ ] [scikit-learn: Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html) — documentation, scikit-learn, ~3 h
- [ ] [scikit-learn: Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) — documentation, scikit-learn, ~2 h

### Next.js (`sk_nextjs`)
- [ ] [Learn Next.js](https://nextjs.org/learn) — course, Vercel / Next.js, ~10 h
- [ ] [Next.js Documentation](https://nextjs.org/docs) — documentation, Vercel / Next.js, ~8 h

### NumPy (`sk_numpy`)
- [ ] [NumPy: the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html) — documentation, NumPy, ~3 h
- [ ] [NumPy Learn](https://numpy.org/learn/) — documentation, NumPy, ~4 h

### Pandas (`sk_pandas`)
- [ ] [pandas: Getting started tutorials](https://pandas.pydata.org/docs/getting_started/intro_tutorials/index.html) — documentation, pandas, ~5 h
- [ ] [Kaggle Learn: Pandas](https://www.kaggle.com/learn/pandas) — course, Kaggle, ~4 h

### Playwright (`sk_playwright`)
- [ ] [Playwright: Installation and First Test](https://playwright.dev/docs/intro) — documentation, Playwright, ~3 h
- [ ] [Playwright: Writing Tests](https://playwright.dev/docs/writing-tests) — documentation, Playwright, ~3 h

### PostgreSQL (`sk_postgresql`)
- [ ] [PostgreSQL Tutorial (official)](https://www.postgresql.org/docs/current/tutorial.html) — documentation, PostgreSQL, ~6 h
- [ ] [PostgreSQL Tutorial](https://neon.com/postgresql/tutorial) — tutorial, Neon, ~12 h

### Probability (`sk_probability`)
- [ ] [Harvard Stat 110: Probability](https://projects.iq.harvard.edu/stat110/home) — course, Harvard University, ~50 h ⚠ 403 to scripts, check in a browser
- [ ] [Seeing Theory](https://seeing-theory.brown.edu/) — tutorial, Brown University, ~3 h — also tagged: Statistics

### Prometheus (`sk_prometheus`)
- [ ] [Prometheus Overview](https://prometheus.io/docs/introduction/overview/) — documentation, Prometheus, ~1 h
- [ ] [Prometheus: Getting started](https://prometheus.io/docs/prometheus/latest/getting_started/) — tutorial, Prometheus, ~3 h
- [ ] [Grafana Tutorials](https://grafana.com/tutorials/) — tutorial, Grafana Labs, ~4 h

### Prompt Engineering (`sk_prompt_engineering`)
- [ ] [Prompt Engineering Guide](https://www.promptingguide.ai/) — documentation, DAIR.AI, ~6 h
- [ ] [Learn Prompting](https://learnprompting.org/docs/introduction) — course, Learn Prompting, ~6 h

### Python (`sk_python`)
- [ ] [The Python Tutorial](https://docs.python.org/3/tutorial/) — documentation, Python.org, ~12 h
- [ ] [CS50's Introduction to Programming with Python](https://cs50.harvard.edu/python/) — course, Harvard CS50, ~40 h
- [ ] [Python for Everybody](https://www.py4e.com/) — course, University of Michigan (py4e), ~30 h

### PyTorch (`sk_pytorch`)
- [ ] [PyTorch: Learn the Basics](https://docs.pytorch.org/tutorials/beginner/basics/intro.html) — tutorial, PyTorch, ~6 h
- [ ] [Zero to Mastery Learn PyTorch for Deep Learning](https://www.learnpytorch.io/) — book, learnpytorch.io, ~30 h

### React (`sk_react`)
- [ ] [React: Quick Start and Learn](https://react.dev/learn) — documentation, react.dev, ~15 h
- [ ] [React Tutorial: Tic-Tac-Toe](https://react.dev/learn/tutorial-tic-tac-toe) — project, react.dev, ~3 h
- [ ] [React: Managing State](https://react.dev/learn/managing-state) — documentation, react.dev, ~4 h — also tagged: Redux

### Redux (`sk_redux`)
- [ ] [Redux Essentials Tutorial](https://redux.js.org/tutorials/essentials/part-1-overview-concepts) — tutorial, Redux, ~8 h
- [ ] [Redux Toolkit: Getting Started](https://redux.js.org/toolkit/introduction/getting-started) — documentation, Redux, ~2 h

### Responsive Design (`sk_responsive_design`)
- [ ] [Learn Responsive Design](https://web.dev/learn/design) — course, web.dev (Google), ~8 h

### REST APIs (`sk_rest_api`)
- [ ] [MDN: An overview of HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview) — documentation, MDN Web Docs, ~2 h — also tagged: Computer Networking
- [ ] [Web API design best practices](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design) — documentation, Microsoft Learn, ~3 h
- [ ] [REST API Tutorial](https://restfulapi.net/) — tutorial, restfulapi.net, ~4 h

### Retrieval-Augmented Generation (`sk_rag`)
- [ ] [Advanced RAG on Hugging Face documentation](https://huggingface.co/learn/cookbook/en/advanced_rag) — tutorial, Hugging Face Cookbook, ~4 h — also tagged: LangChain
- [ ] [LlamaIndex: Introduction to RAG](https://developers.llamaindex.ai/python/framework/understanding/rag/) — documentation, LlamaIndex, ~2 h

### Scikit-learn (`sk_scikit_learn`)
- [ ] [scikit-learn: Getting Started](https://scikit-learn.org/stable/getting_started.html) — documentation, scikit-learn, ~2 h
- [ ] [Machine learning in Python with scikit-learn (MOOC)](https://inria.github.io/scikit-learn-mooc/) — course, Inria, ~30 h — also tagged: Model Evaluation

### SQL (`sk_sql`)
- [ ] [SQLBolt: Interactive SQL Lessons](https://sqlbolt.com/) — tutorial, SQLBolt, ~6 h
- [ ] [Intro to SQL: Querying and managing data](https://www.khanacademy.org/computing/computer-programming/sql) — course, Khan Academy, ~10 h
- [ ] [Kaggle Learn: Intro to SQL](https://www.kaggle.com/learn/intro-to-sql) — course, Kaggle, ~3 h

### Statistics (`sk_statistics`)
- [ ] [Khan Academy: Statistics and Probability](https://www.khanacademy.org/math/statistics-probability) — course, Khan Academy, ~40 h — also tagged: Probability
- [ ] [OpenIntro Statistics](https://www.openintro.org/book/os/) — book, OpenIntro, ~40 h
- [ ] [Think Stats](https://greenteapress.com/wp/think-stats-3e/) — book, Green Tea Press, ~20 h

### Tableau (`sk_tableau`)
- [ ] [Get Started with Tableau Desktop](https://help.tableau.com/current/guides/get-started-tutorial/en-us/get-started-tutorial-home.htm) — tutorial, Tableau, ~4 h
- [ ] [Tableau Free Training Videos](https://www.tableau.com/learn/training) — course, Tableau, ~8 h ⚠ 403 to scripts, check in a browser

### Terraform (`sk_terraform`)
- [ ] [Terraform Tutorials](https://developer.hashicorp.com/terraform/tutorials) — tutorial, HashiCorp, ~8 h
- [ ] [What is Terraform?](https://developer.hashicorp.com/terraform/intro) — documentation, HashiCorp, ~1 h

### TypeScript (`sk_typescript`)
- [ ] [The TypeScript Handbook](https://www.typescriptlang.org/docs/handbook/intro.html) — documentation, TypeScript, ~12 h
- [ ] [Using TypeScript with React](https://react.dev/learn/typescript) — documentation, react.dev, ~2 h — also tagged: React

### Vector Databases (`sk_vector_databases`)
- [ ] [What is a Vector Database?](https://www.pinecone.io/learn/vector-database/) — tutorial, Pinecone, ~2 h
- [ ] [Qdrant Documentation: Overview](https://qdrant.tech/documentation/overview/) — documentation, Qdrant, ~4 h
- [ ] [Sentence Transformers Documentation](https://sbert.net/) — documentation, SBERT, ~4 h — also tagged: Retrieval-Augmented Generation

### Web Accessibility (`sk_web_accessibility`)
- [ ] [Learn Accessibility](https://web.dev/learn/accessibility) — course, web.dev (Google), ~8 h
- [ ] [Introduction to Web Accessibility](https://www.w3.org/WAI/fundamentals/accessibility-intro/) — documentation, W3C WAI, ~2 h ⚠ 403 to scripts, check in a browser
- [ ] [MDN: Accessibility](https://developer.mozilla.org/en-US/docs/Web/Accessibility) — documentation, MDN Web Docs, ~6 h

### Web Performance (`sk_web_performance`)
- [ ] [Learn Performance](https://web.dev/learn/performance) — course, web.dev (Google), ~8 h
- [ ] [Web Vitals](https://web.dev/articles/vitals) — documentation, web.dev (Google), ~2 h
- [ ] [MDN: Web performance](https://developer.mozilla.org/en-US/docs/Web/Performance) — documentation, MDN Web Docs, ~5 h

### Webpack (`sk_webpack`)
- [ ] [Webpack Concepts](https://webpack.js.org/concepts/) — documentation, webpack, ~4 h
- [ ] [Vite Guide](https://vite.dev/guide/) — documentation, Vite, ~3 h

## 2. Roles (`roles.json`)

- [ ] Each role's skill list and its required / preferred / bonus levels look right to the team. Titles, categories and descriptions are copied from the frontend's `MOCK_CAREER_ROLES`.

## 3. Prerequisites (`prerequisites.json`)

- [ ] The "learn X before Y" links look sensible (e.g. Python before FastAPI, Statistics + Linear Algebra before Machine Learning, Docker before Kubernetes). The learning plan adds missing prerequisites automatically, so too many links make plans long.

## 4. Skill dictionary (`skills.json`) — decisions to confirm

- [ ] 156 skills, 10 categories. Descriptions are used for the AI similarity match, so they should describe the skill in plain words.
- [ ] **Close tools are grouped under one skill as aliases**, so a resume that says the related tool counts as having the skill. Check these are acceptable:
  - Webpack ← vite, rollup
  - Playwright ← cypress, selenium
  - Jest ← vitest, react testing library
  - Matplotlib ← seaborn
  - Prometheus ← grafana, opentelemetry, datadog
  - Git ← github, gitlab, bitbucket
  - TensorFlow ← keras
  - CI/CD ← jenkins, gitlab ci
  - Terraform ← pulumi, cloudformation, opentofu
  - Vector Databases ← embeddings, pinecone, qdrant, chroma, faiss
  - LangChain ← llamaindex, langgraph
  - Large Language Models ← generative ai, chatgpt, openai api
  - Redux ← state management
  - AWS ← ec2, s3, lambda
  - MongoDB ← nosql
  - Figma ← adobe xd, wireframing
  - Excel ← google sheets
- [ ] **Removed on purpose (Phase 3)** because they are everyday words that caused false matches in resumes: spring (the season matched Spring Boot), cv (means résumé), rest, dash, render, sketch, charts, monitoring, documentation, tf, dl, spark, hive, chef, puppet. Check no other alias is an everyday word.
- [ ] **Case-sensitive names**: C, Go, R, Swift only match resume text with exactly that capitalisation (so "go to market" is not the Go language).

## Sign-off

Reviewed by: ______________________   Date: __________

## Phase E4 additions (2026-12-02)

Drafted by Claude for the Career Recommendation Engine. Same rules as above: a person checks every item.

### New career roles (`roles.json`)

- [ ] **Backend Engineer** (`role_backend_engineer`, Software Engineering): required Python, SQL, REST APIs, PostgreSQL, Git, Docker; preferred FastAPI, Microservices, Redis, System Design, Linux; bonus AWS, CI/CD, Kubernetes. Are these the right skills and levels?
- [ ] **Mobile App Developer** (`role_mobile_developer`, Mobile Development): required Flutter, Android Development, Kotlin, REST APIs, Git; preferred Firebase, iOS Development, Swift, React Native, UI/UX Design; bonus Figma, CI/CD. Are these the right skills and levels?
- [ ] **Data Analyst** (`role_data_analyst`, Data & Analytics): required SQL, Excel, Data Visualization, Statistics, Power BI, Data Cleaning; preferred Python, Pandas, Tableau, Exploratory Data Analysis; bonus A/B Testing, R. Are these the right skills and levels?
- [ ] **Cybersecurity Analyst** (`role_cybersecurity_analyst`, Security): required Network Security, Computer Networking, Linux, Web Application Security, Authentication and Authorization; preferred Penetration Testing, Cloud Security, Cryptography, Python, Bash Scripting; bonus PowerShell, AWS. Are these the right skills and levels?
- [ ] **Data Engineer** (`role_data_engineer`, Data & Analytics): required SQL, Python, ETL Pipelines, Data Warehousing, Apache Spark, Apache Airflow; preferred Apache Kafka, PostgreSQL, Database Design, AWS, Docker; bonus Git, Linux. Are these the right skills and levels?

New prerequisite links: Penetration Testing needs Computer Networking + Linux; Network Security needs Computer Networking; ETL Pipelines needs SQL + Python; Data Warehousing needs SQL; Apache Airflow needs Python; Database Design needs SQL.

### New learning resources (56; every URL returned HTTP 200 on 2026-12-02; redirected ones were updated to their new address)

#### Android Development (`sk_android`)
- [ ] [Android Basics with Compose](https://developer.android.com/courses/android-basics-compose/course) — course, Android Developers, ~40 h (also: Kotlin)
- [ ] [Android developer guides](https://developer.android.com/guide) — documentation, Android Developers, ~12 h

#### Apache Airflow (`sk_airflow`)
- [ ] [Airflow tutorial: Fundamental concepts](https://airflow.apache.org/docs/apache-airflow/stable/tutorial/fundamentals.html) — tutorial, Apache Airflow, ~3 h
- [ ] [Astronomer Academy](https://academy.astronomer.io/) — course, Astronomer, ~10 h

#### Apache Kafka (`sk_kafka`)
- [ ] [Apache Kafka Quickstart](https://kafka.apache.org/quickstart) — documentation, Apache Kafka, ~2 h
- [ ] [Kafka 101 (Confluent Developer)](https://developer.confluent.io/courses/apache-kafka/events/) — course, Confluent, ~3 h

#### Apache Spark (`sk_spark`)
- [ ] [Spark Quick Start](https://spark.apache.org/docs/latest/quick-start.html) — documentation, Apache Spark, ~3 h
- [ ] [PySpark: Getting started](https://spark.apache.org/docs/latest/api/python/getting_started/index.html) — documentation, Apache Spark, ~5 h

#### Authentication and Authorization (`sk_auth`)
- [ ] [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) — documentation, OWASP, ~2 h
- [ ] [OAuth 2.0 Simplified](https://www.oauth.com/) — book, oauth.com (Aaron Parecki), ~6 h

#### Cloud Security (`sk_cloud_security`)
- [ ] [AWS Well-Architected: Security pillar](https://docs.aws.amazon.com/wellarchitected/latest/framework/security.html) — documentation, Amazon Web Services, ~5 h
- [ ] [Describe the concepts of security, compliance and identity](https://learn.microsoft.com/en-us/training/paths/describe-concepts-of-security-compliance-identity/) — course, Microsoft Learn, ~4 h (also: Authentication and Authorization)

#### Cryptography (`sk_cryptography`)
- [ ] [Crypto 101](https://www.crypto101.io/) — book, Crypto 101 (lvh), ~15 h
- [ ] [Cryptography I (Stanford, Coursera)](https://www.coursera.org/learn/crypto) — course, Stanford University (Coursera), ~25 h

#### Data Warehousing (`sk_data_warehousing`)
- [ ] [Kimball dimensional modeling techniques](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/) — documentation, Kimball Group, ~8 h (also: Database Design)
- [ ] [BigQuery overview](https://docs.cloud.google.com/bigquery/docs/introduction) — documentation, Google Cloud, ~2 h

#### Database Design (`sk_database_design`)
- [ ] [Database design basics](https://support.microsoft.com/en-us/access/database-design-basics) — documentation, Microsoft, ~2 h
- [ ] [CMU 15-445/645: Database Systems](https://15445.courses.cs.cmu.edu/) — course, Carnegie Mellon University, ~40 h

#### ETL Pipelines (`sk_etl`)
- [ ] [Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp) — course, DataTalks.Club, ~60 h (also: Data Warehousing, Apache Spark, Apache Kafka)
- [ ] [dbt Learn: Fundamentals](https://learn.getdbt.com/catalog) — course, dbt Labs, ~5 h (also: Data Warehousing)

#### Excel (`sk_excel`)
- [ ] [Excel Foundations (GCFGlobal / LearnFree)](https://www.learnfree.org/series/excel-foundations) — course, GCFGlobal, ~12 h
- [ ] [Excel help and learning](https://support.microsoft.com/en-us/excel/) — course, Microsoft, ~8 h

#### Exploratory Data Analysis (`sk_eda`)
- [ ] [R for Data Science: Exploratory data analysis](https://r4ds.hadley.nz/EDA.html) — book, R for Data Science (Wickham et al.), ~4 h (also: R)
- [ ] [NIST handbook: Exploratory Data Analysis](https://www.itl.nist.gov/div898/handbook/eda/eda.htm) — book, NIST, ~6 h

#### Firebase (`sk_firebase`)
- [ ] [Firebase documentation](https://firebase.google.com/docs) — documentation, Firebase (Google), ~8 h
- [ ] [Get to know Firebase for Flutter](https://firebase.google.com/codelabs/firebase-get-to-know-flutter) — tutorial, Firebase (Google), ~3 h (also: Flutter)

#### Flutter (`sk_flutter`)
- [ ] [Your first Flutter app (codelab)](https://codelabs.developers.google.com/codelabs/flutter-codelab-first) — tutorial, Google Codelabs, ~4 h
- [ ] [Flutter documentation](https://docs.flutter.dev/) — documentation, Flutter, ~15 h

#### iOS Development (`sk_ios`)
- [ ] [SwiftUI tutorials](https://developer.apple.com/tutorials/swiftui) — tutorial, Apple Developer, ~10 h (also: Swift)
- [ ] [Develop in Swift tutorials](https://developer.apple.com/tutorials/develop-in-swift) — course, Apple Developer, ~20 h (also: Swift)

#### Kotlin (`sk_kotlin`)
- [ ] [A tour of Kotlin](https://kotlinlang.org/docs/kotlin-tour-welcome.html) — tutorial, Kotlin (JetBrains), ~6 h
- [ ] [Kotlin Koans](https://play.kotlinlang.org/koans/overview) — project, Kotlin (JetBrains), ~6 h

#### Microservices (`sk_microservices`)
- [ ] [Microservice Architecture patterns](https://microservices.io/patterns/) — documentation, microservices.io, ~8 h
- [ ] [Microservices (Martin Fowler)](https://martinfowler.com/articles/microservices.html) — documentation, martinfowler.com, ~2 h

#### Network Security (`sk_network_security`)
- [ ] [TryHackMe: Pre Security path](https://tryhackme.com/path/outline/presecurity) — course, TryHackMe, ~20 h (also: Computer Networking)
- [ ] [Professor Messer: Security+ course](https://www.professormesser.com/security-plus/sy0-701/sy0-701-video/sy0-701-comptia-security-plus-course/) — course, Professor Messer, ~30 h (also: Cryptography)

#### Penetration Testing (`sk_penetration_testing`)
- [ ] [OverTheWire: Bandit](https://overthewire.org/wargames/bandit/) — project, OverTheWire, ~10 h (also: Linux)
- [ ] [OWASP Web Security Testing Guide](https://owasp.org/projects/web-security-testing-guide) — documentation, OWASP, ~15 h

#### Power BI (`sk_power_bi`)
- [ ] [Get started with Power BI Desktop](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-getting-started) — tutorial, Microsoft Learn, ~3 h
- [ ] [Power BI training (Microsoft Learn)](https://learn.microsoft.com/en-us/training/powerplatform/power-bi) — course, Microsoft Learn, ~20 h

#### PowerShell (`sk_powershell`)
- [ ] [PowerShell 101](https://learn.microsoft.com/en-us/powershell/scripting/learn/ps101/00-introduction) — tutorial, Microsoft Learn, ~6 h
- [ ] [PowerShell documentation](https://learn.microsoft.com/en-us/powershell/scripting/overview) — documentation, Microsoft Learn, ~1 h

#### R (`sk_r`)
- [ ] [R for Data Science (2e)](https://r4ds.hadley.nz/) — book, R for Data Science (Wickham et al.), ~30 h
- [ ] [An Introduction to R](https://cran.r-project.org/doc/manuals/r-release/R-intro.html) — documentation, CRAN (R Project), ~10 h

#### React Native (`sk_react_native`)
- [ ] [React Native: Get started](https://reactnative.dev/docs/getting-started) — documentation, React Native (Meta), ~10 h
- [ ] [Expo tutorial](https://docs.expo.dev/tutorial/introduction/) — tutorial, Expo, ~5 h

#### Redis (`sk_redis`)
- [ ] [Redis: Get started](https://redis.io/docs/latest/get-started/) — documentation, Redis, ~4 h
- [ ] [Redis University](https://university.redis.io/) — course, Redis, ~10 h

#### Swift (`sk_swift`)
- [ ] [The Swift Programming Language](https://docs.swift.org/swift-book/) — book, Swift.org, ~15 h

#### System Design (`sk_system_design`)
- [ ] [The System Design Primer](https://github.com/donnemartin/system-design-primer) — book, GitHub (donnemartin), ~20 h
- [ ] [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) — documentation, Amazon Web Services, ~6 h (also: AWS)

#### UI/UX Design (`sk_ux_design`)
- [ ] [10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/) — documentation, Nielsen Norman Group, ~2 h
- [ ] [Laws of UX](https://lawsofux.com/) — documentation, Laws of UX (Jon Yablonski), ~3 h
- [ ] [Material Design 3](https://m3.material.io/) — documentation, Google, ~6 h

#### Web Application Security (`sk_web_security`)
- [ ] [OWASP Top 10](https://owasp.org/projects/top-ten) — documentation, OWASP, ~4 h
- [ ] [PortSwigger Web Security Academy](https://portswigger.net/web-security) — course, PortSwigger, ~40 h (also: Penetration Testing)

## Phase E7 changes (2026-12-03)

Rule from now on: an alias is another spelling of the skill (reactjs, k8s) or a member of a family the skill names
(pinecone → Vector Databases, jira → Project Management). A **different tool** must not be an alias of another tool:
the app showed "Webpack" for a resume that said "Vite". Found by the edge-case resume set (HANDOFF.md section 6).

### New skills (were aliases of another tool)

- [ ] **Vite** (frontend), was under Webpack
- [ ] **Vitest** (frontend), was under Jest
- [ ] **Cypress** (frontend), was under Playwright
- [ ] **Selenium** (frontend), was under Playwright
- [ ] **Keras** (ai_ml), was under TensorFlow
- [ ] **Seaborn** (data), was under Matplotlib
- [ ] **NLTK** (ai_ml), was under spaCy
- [ ] **LlamaIndex** (ai_ml), was under LangChain
- [ ] **Grafana** (devops), was under Prometheus
- [ ] **RabbitMQ** (backend), was under Celery
- [ ] **Netlify** (cloud), was under Vercel
- [ ] **Heroku** (cloud), was under Vercel
- [ ] **MariaDB** (data), was under MySQL
- [ ] **Adobe XD** (other), was under Figma
- [ ] **LightGBM** (ai_ml), was under XGBoost

None of them is a role skill, so careers don't ask for them; a user who has one gets "partly there" for the close
role skill through embedding similarity (Vite → Webpack 0.68, Cypress → Playwright 0.66, Keras → PyTorch 0.66).

### Aliases dropped (no own skill; the term is now matched by meaning or left out)

- [ ] rollup (Webpack); react testing library, testing library (Jest); catboost (XGBoost); weights & biases, wandb
  (MLflow); datadog, opentelemetry (Prometheus); apache http server (Nginx); pulumi, cloudformation (Terraform);
  nosql (MongoDB); state management (Redux)

Totals after Phase E7: 171 skills, 477 aliases.


## 2026-12-04: Urdu names and implied skills

### Urdu names (a native speaker must check the spelling)

36 Urdu aliases were added to `skills.json` so an Urdu resume line like "مہارتیں: پائتھن، ایکسل" finds Python and
Excel. Tick each line once the spelling is checked; fix or remove any word people wouldn't actually write.

- [ ] Python: پائتھن، پائیتھن، پائیتھون
- [ ] Java: جاوا · JavaScript: جاوا اسکرپٹ، جاوااسکرپٹ، جاوا سکرپٹ
- [ ] HTML: ایچ ٹی ایم ایل · CSS: سی ایس ایس · React: ری ایکٹ · SQL: ایس کیو ایل
- [ ] Excel: ایکسل، مائیکروسافٹ ایکسل · Linux: لینکس · Docker: ڈوکر، ڈاکر · Git: گٹ ہب، گِٹ
- [ ] Machine Learning: مشین لرننگ · Deep Learning: ڈیپ لرننگ · Statistics: شماریات
- [ ] Communication: ابلاغ، مواصلات، مواصلاتی مہارتیں، بات چیت کی مہارت
- [ ] Teamwork: ٹیم ورک، ٹیم میں کام · Leadership: قیادت
- [ ] Problem Solving: مسائل حل کرنا، مسئلہ حل کرنا · Critical Thinking: تنقیدی سوچ
- [ ] Time Management: وقت کا انتظام · Project Management: پراجیکٹ مینجمنٹ، منصوبہ بندی کا انتظام
- [ ] Presentation Skills: پریزنٹیشن · Web Application Security: ویب سیکیورٹی
- [ ] Urdu headings in `app/services/resume_analyzer/sections.py`: مہارتیں، تکنیکی مہارتیں، تجربہ، کام کا تجربہ،
  پیشہ ورانہ تجربہ، تعلیم، تعلیمی قابلیت، منصوبے، پراجیکٹس، خلاصہ، تعارف، سرٹیفیکیٹس

### Implied skills (`app/nlp/implied_skills.py`)

25 phrase rules suggest a general skill from what the person did ("made sales charts" → Data Visualization, "led a
team of 4" → Leadership). They are always shown as "needs your review", never added on their own, and never name a
specific tool. Check that each rule only fires on phrases that really show the skill.

- [ ] Rules reviewed by the team

Totals after 2026-12-04: 171 skills, 513 aliases.

## Phase F3b: 29 careers (2026-12-06)

Drafted by Claude from the teammate's list (roadmap.sh career names, our own skill lists and resources). Please check each career: are the skills and levels right for a **first job in Pakistan**, are the first-job titles real, is the time to job-ready fair? Tick when checked.

### Renamed careers (ids kept)

- [ ] `role_frontend_architect`: Frontend Systems Architect → **Frontend Developer**, with entry-level skills (design systems / Webpack / web performance no longer required).
- [ ] `role_cloud_devops`: Cloud DevOps / Platform Engineer → **DevOps Engineer** (Cloud Engineer is now separate).
- [ ] `role_cybersecurity_analyst`: description now names penetration testing, encryption and access control.

### Career facts for every career

Each career now has first-job titles, months to job-ready, related careers (easy switches) and where it leads (`roles.json`: `first_job_titles`, `months_to_job_ready`, `related_roles`, `leads_to`).

- [ ] **Full-Stack AI Engineer** (`role_fullstack_ai`): required Python, TypeScript, React, FastAPI, REST APIs, PostgreSQL, Large Language Models; preferred Docker, Git, Vector Databases, Retrieval-Augmented Generation, Prompt Engineering; bonus LangChain, AWS, CI/CD. First jobs: Junior AI Developer, Associate Software Engineer (AI), Junior Full Stack Developer (AI products). Job-ready in 9 to 15 months. Leads to: Senior Full-Stack Engineer, AI Engineering Lead, Solutions Architect. Related: AI Engineer, Full Stack Developer, Backend Engineer.
- [ ] **Machine Learning Engineer** (`role_ml_engineer`): required Python, Machine Learning, Deep Learning, PyTorch, Scikit-learn, NumPy, Model Evaluation; preferred Pandas, MLOps, Docker, SQL, Linear Algebra; bonus Kubernetes, MLflow, AWS. First jobs: Junior Machine Learning Engineer, Associate ML Engineer, AI/ML Intern. Job-ready in 9 to 15 months. Leads to: Senior ML Engineer, ML Team Lead, Applied Scientist. Related: Data Scientist, MLOps Engineer, AI Engineer.
- [ ] **DevOps Engineer** (`role_cloud_devops`): required Linux, Docker, Kubernetes, Terraform, CI/CD, AWS, Git; preferred Bash Scripting, GitHub Actions, Prometheus, Computer Networking, Python; bonus Helm, Ansible. First jobs: Junior DevOps Engineer, Associate DevOps Engineer, Build and Release Engineer. Job-ready in 6 to 12 months. Leads to: Senior DevOps Engineer, Site Reliability Engineer, Platform Engineering Lead. Related: Cloud Engineer, DevSecOps Engineer, MLOps Engineer.
- [ ] **Data Scientist** (`role_data_scientist`): required Python, Statistics, Pandas, SQL, Machine Learning, Data Visualization, NumPy; preferred Scikit-learn, Probability, Feature Engineering, Matplotlib, Data Cleaning; bonus Tableau, A/B Testing, Deep Learning. First jobs: Junior Data Scientist, Associate Data Scientist, Data Science Intern. Job-ready in 9 to 15 months. Leads to: Senior Data Scientist, Lead Data Scientist, Head of Data. Related: Data Analyst, Machine Learning Engineer, BI Analyst.
- [ ] **Frontend Developer** (`role_frontend_architect`): required HTML, CSS, JavaScript, React, Responsive Design, Git; preferred TypeScript, Web Accessibility, REST APIs, Tailwind CSS, Next.js, Jest; bonus Figma, Web Performance, Redux. First jobs: Junior Frontend Developer, React Developer, Associate Software Engineer (Frontend). Job-ready in 4 to 9 months. Leads to: Senior Frontend Engineer, Frontend Architect, Engineering Manager. Related: Full Stack Developer, UI/UX Designer, WordPress / Shopify Developer.
- [ ] **Backend Engineer** (`role_backend_engineer`): required Python, SQL, REST APIs, PostgreSQL, Git, Docker; preferred FastAPI, Microservices, Redis, System Design, Linux; bonus AWS, CI/CD, Kubernetes. First jobs: Junior Backend Developer, Associate Software Engineer, Python Developer. Job-ready in 6 to 12 months. Leads to: Senior Backend Engineer, Software Architect, Engineering Manager. Related: Full Stack Developer, DevOps Engineer, Database Administrator.
- [ ] **Mobile App Developer** (`role_mobile_developer`): required Flutter, Android Development, Kotlin, REST APIs, Git; preferred Firebase, iOS Development, Swift, React Native, UI/UX Design; bonus Figma, CI/CD. First jobs: Junior Flutter Developer, Junior Mobile App Developer, React Native Developer. Job-ready in 6 to 10 months. Leads to: Senior Mobile Engineer, Mobile Team Lead, Mobile Architect. Related: Android Developer, iOS Developer, Frontend Developer.
- [ ] **Data Analyst** (`role_data_analyst`): required SQL, Excel, Data Visualization, Statistics, Power BI, Data Cleaning; preferred Python, Pandas, Tableau, Exploratory Data Analysis; bonus A/B Testing, R. First jobs: Junior Data Analyst, Reporting Analyst, Data Analyst Intern. Job-ready in 4 to 8 months. Leads to: Senior Data Analyst, Analytics Manager, Data Scientist. Related: BI Analyst, Data Scientist, Data Engineer.
- [ ] **Cybersecurity Analyst** (`role_cybersecurity_analyst`): required Network Security, Computer Networking, Linux, Web Application Security, Authentication and Authorization; preferred Penetration Testing, Cloud Security, Cryptography, Python, Bash Scripting; bonus PowerShell, AWS. First jobs: SOC Analyst (Tier 1), Junior Security Analyst, Information Security Associate. Job-ready in 9 to 15 months. Leads to: Senior Security Analyst, Security Engineer, Security Operations Manager. Related: Network Engineer, DevSecOps Engineer, IT Support / System Administrator.
- [ ] **Data Engineer** (`role_data_engineer`): required SQL, Python, ETL Pipelines, Data Warehousing, Apache Spark, Apache Airflow; preferred Apache Kafka, PostgreSQL, Database Design, AWS, Docker; bonus Git, Linux. First jobs: Junior Data Engineer, ETL Developer, Associate Data Engineer. Job-ready in 8 to 14 months. Leads to: Senior Data Engineer, Data Architect, Data Platform Lead. Related: Data Analyst, Database Administrator, MLOps Engineer.
- [ ] **Full Stack Developer** (`role_fullstack_developer`, new): required JavaScript, HTML, CSS, React, Node.js, Express.js, REST APIs, Git; preferred TypeScript, PostgreSQL, MongoDB, Authentication and Authorization, Next.js; bonus Docker, Jest. First jobs: Junior Full Stack Developer, MERN Stack Developer, Associate Software Engineer. Job-ready in 6 to 12 months. Leads to: Senior Full Stack Engineer, Tech Lead, Engineering Manager. Related: Frontend Developer, Backend Engineer, Full-Stack AI Engineer.
- [ ] **AI Engineer** (`role_ai_engineer`, new): required Python, Large Language Models, Prompt Engineering, Retrieval-Augmented Generation, REST APIs, FastAPI; preferred Vector Databases, LangChain, AI Agents, LLM Evaluation, Hugging Face Transformers, Git; bonus Model Fine-tuning, Model Context Protocol, Docker. First jobs: Junior AI Engineer, LLM Application Developer, AI Developer Intern. Job-ready in 6 to 12 months. Leads to: Senior AI Engineer, AI Architect, Head of AI. Related: Full-Stack AI Engineer, Machine Learning Engineer, MLOps Engineer.
- [ ] **MLOps Engineer** (`role_mlops_engineer`, new): required Python, Machine Learning, MLOps, Docker, CI/CD, Model Serving, Git; preferred MLflow, Kubernetes, Model Monitoring, Apache Airflow, AWS, Linux; bonus Terraform, Prometheus. First jobs: Junior MLOps Engineer, Junior ML Platform Engineer, Associate DevOps Engineer (ML). Job-ready in 10 to 16 months. Leads to: Senior MLOps Engineer, ML Platform Lead, ML Infrastructure Architect. Related: Machine Learning Engineer, DevOps Engineer, AI Engineer.
- [ ] **BI Analyst** (`role_bi_analyst`, new): required SQL, Power BI, Excel, Data Visualization, Data Modeling, Data Cleaning; preferred Tableau, Data Warehousing, ETL Pipelines, Statistics, Communication, Presentation Skills; bonus Python, Microsoft SQL Server. First jobs: Junior BI Analyst, Power BI Developer, Reporting Analyst. Job-ready in 4 to 8 months. Leads to: Senior BI Analyst, BI Architect, Analytics Manager. Related: Data Analyst, Data Engineer, Product Manager.
- [ ] **Cloud Engineer** (`role_cloud_engineer`, new): required AWS, Linux, Computer Networking, Cloud Networking, Cloud Security, Terraform; preferred Microsoft Azure, Cloud Architecture, Serverless, Docker, Bash Scripting, Python; bonus Google Cloud, Kubernetes, Ansible. First jobs: Junior Cloud Engineer, Cloud Support Associate, Associate Cloud Administrator. Job-ready in 6 to 12 months. Leads to: Senior Cloud Engineer, Cloud Architect, Head of Infrastructure. Related: DevOps Engineer, DevSecOps Engineer, Network Engineer.
- [ ] **DevSecOps Engineer** (`role_devsecops_engineer`, new): required CI/CD, Docker, Linux, Security Testing in CI/CD, Web Application Security, Cloud Security; preferred Kubernetes, Container Security, Secrets Management, GitHub Actions, Terraform, Python; bonus Penetration Testing, AWS, Bash Scripting. First jobs: Junior DevSecOps Engineer, Application Security Associate, Junior DevOps Engineer (Security). Job-ready in 12 to 18 months. Leads to: Senior DevSecOps Engineer, Security Architect, Head of Application Security. Related: DevOps Engineer, Cybersecurity Analyst, Cloud Engineer.
- [ ] **Network Engineer** (`role_network_engineer`, new): required Computer Networking, Routing and Switching, Firewalls and VPNs, Network Security, Wireless Networking; preferred Linux, Windows Server, Cloud Networking, Python, Problem Solving; bonus Bash Scripting, PowerShell, AWS. First jobs: Junior Network Engineer, Network Support Engineer, NOC Engineer. Job-ready in 6 to 12 months. Leads to: Senior Network Engineer, Network Architect, IT Infrastructure Manager. Related: IT Support / System Administrator, Cybersecurity Analyst, Cloud Engineer.
- [ ] **IT Support / System Administrator** (`role_it_support`, new): required IT Support and Troubleshooting, Windows Server, Active Directory, Computer Networking, Microsoft 365 Administration, Communication; preferred Linux, PowerShell, Virtualization, Backup and Recovery, Problem Solving; bonus Bash Scripting, Microsoft Azure, Network Security. First jobs: IT Support Officer, Help Desk Technician, Junior System Administrator. Job-ready in 3 to 6 months. Leads to: System Administrator, IT Manager, Infrastructure Engineer. Related: Network Engineer, Cloud Engineer, Cybersecurity Analyst.
- [ ] **Database Administrator** (`role_database_administrator`, new): required SQL, Database Design, Query Optimization, Backup and Recovery, PostgreSQL, MySQL; preferred Microsoft SQL Server, Oracle Database, Database Replication and High Availability, Linux, Bash Scripting; bonus MongoDB, AWS, Python. First jobs: Junior Database Administrator, Database Support Engineer, SQL Developer. Job-ready in 6 to 12 months. Leads to: Senior DBA, Database Architect, Data Platform Manager. Related: Data Engineer, Backend Engineer, IT Support / System Administrator.
- [ ] **QA / SQA Engineer** (`role_qa_engineer`, new): required Manual Testing, Test Automation, API Testing, SQL, Agile and Scrum; preferred Selenium, Playwright, Postman, JavaScript, Python, Performance Testing; bonus Cypress, JMeter, CI/CD, Git. First jobs: SQA Engineer, Junior QA Engineer, Associate Test Engineer. Job-ready in 3 to 8 months. Leads to: Senior QA Engineer, QA Automation Lead, QA Manager. Related: Full Stack Developer, Backend Engineer, DevOps Engineer.
- [ ] **Android Developer** (`role_android_developer`, new): required Kotlin, Android Development, Jetpack Compose, REST APIs, Git; preferred Java, Firebase, SQLite, Object-Oriented Programming, UI/UX Design; bonus Flutter, CI/CD. First jobs: Junior Android Developer, Associate Android Engineer, Android Developer Intern. Job-ready in 6 to 10 months. Leads to: Senior Android Engineer, Mobile Team Lead, Mobile Architect. Related: Mobile App Developer, iOS Developer, Backend Engineer.
- [ ] **iOS Developer** (`role_ios_developer`, new): required Swift, iOS Development, SwiftUI, REST APIs, Git; preferred Firebase, Object-Oriented Programming, UI/UX Design, Figma; bonus Flutter, React Native, CI/CD. First jobs: Junior iOS Developer, Associate iOS Engineer, iOS Developer Intern. Job-ready in 6 to 10 months. Leads to: Senior iOS Engineer, Mobile Team Lead, Mobile Architect. Related: Mobile App Developer, Android Developer, UI/UX Designer.
- [ ] **Game Developer** (`role_game_developer`, new): required Game Development, Unity, C#, Object-Oriented Programming, Game Math, Git; preferred Unreal Engine, C++, Linear Algebra, Data Structures and Algorithms, Blender; bonus Python, UI/UX Design. First jobs: Junior Game Developer, Unity Developer, Junior Game Programmer. Job-ready in 8 to 14 months. Leads to: Senior Game Developer, Lead Game Programmer, Technical Director. Related: Mobile App Developer, UI/UX Designer, Full Stack Developer.
- [ ] **UI/UX Designer** (`role_ui_ux_designer`, new): required UI/UX Design, Figma, Wireframing and Prototyping, User Research, Visual Design; preferred Usability Testing, Design Systems, Responsive Design, Web Accessibility, Adobe XD, Communication; bonus HTML, CSS, Presentation Skills. First jobs: Junior UI/UX Designer, Junior Product Designer, UX Design Intern. Job-ready in 4 to 9 months. Leads to: Senior Product Designer, Design Lead, Head of Design. Related: Frontend Developer, Product Manager, Technical Writer.
- [ ] **Product Manager** (`role_product_manager`, new): required Product Discovery, User Stories and Requirements, Product Roadmapping, Agile and Scrum, Communication, Stakeholder Management; preferred Product Analytics, A/B Testing, User Research, Wireframing and Prototyping, Presentation Skills, SQL; bonus Figma, Data Visualization, Project Management. First jobs: Associate Product Manager, Junior Product Owner, Business Analyst. Job-ready in 6 to 12 months. Leads to: Senior Product Manager, Group Product Manager, Head of Product. Related: UI/UX Designer, BI Analyst, QA / SQA Engineer.
- [ ] **Technical Writer** (`role_technical_writer`, new): required Technical Writing, API Documentation, Markdown, Editing and Proofreading, Communication; preferred Git, Docs as Code, REST APIs, HTML, Python; bonus Agile and Scrum, JavaScript, UI/UX Design. First jobs: Junior Technical Writer, Documentation Specialist, Software Content Developer. Job-ready in 3 to 6 months. Leads to: Senior Technical Writer, Documentation Lead, Developer Advocate. Related: UI/UX Designer, Product Manager, QA / SQA Engineer.
- [ ] **Blockchain Developer** (`role_blockchain_developer`, new): required Blockchain, Solidity, Smart Contracts, JavaScript, Cryptography, Git; preferred Hardhat, TypeScript, Node.js, React, Web Application Security; bonus Rust, Go, Jest. First jobs: Junior Blockchain Developer, Junior Smart Contract Developer, Web3 Developer. Job-ready in 9 to 15 months. Leads to: Senior Blockchain Engineer, Smart Contract Auditor, Blockchain Architect. Related: Full Stack Developer, Backend Engineer, Cybersecurity Analyst.
- [ ] **WordPress / Shopify Developer** (`role_wordpress_developer`, new): required WordPress, HTML, CSS, JavaScript, PHP, Shopify; preferred WooCommerce, Liquid, MySQL, Responsive Design, SEO Basics, Web Performance; bonus Git, Figma, Communication. First jobs: WordPress Developer, Shopify Developer, Junior Web Developer. Job-ready in 3 to 6 months. Leads to: Senior WordPress Developer, E-commerce Consultant, Web Agency Owner. Related: Frontend Developer, Full Stack Developer, UI/UX Designer.
- [ ] **Embedded / IoT Engineer** (`role_embedded_engineer`, new): required Embedded Systems, C, Microcontroller Programming, Electronics Basics, Serial Protocols (UART, SPI, I2C); preferred C++, Real-Time Operating Systems, Arduino, Raspberry Pi, Internet of Things (IoT), Linux, Python; bonus MQTT, Git, AWS. First jobs: Junior Embedded Engineer, Junior Firmware Engineer, IoT Developer. Job-ready in 9 to 15 months. Leads to: Senior Embedded Engineer, Embedded Systems Architect, Hardware Engineering Lead. Related: Network Engineer, Backend Engineer, Cloud Engineer.

### New skills (60)

- [ ] **AI Agents** (`sk_ai_agents`, ai_ml): LLM programs that plan steps and call tools or APIs to finish a task. Aliases: llm agents, agentic ai, ai agent, autonomous agents, tool calling, function calling, multi-agent systems.
- [ ] **Model Serving** (`sk_model_serving`, ai_ml): Putting a trained model behind an API so apps can use it, and scaling it. Aliases: model deployment, deploying models, ml model deployment, inference serving.
- [ ] **Model Monitoring** (`sk_model_monitoring`, ai_ml): Watching models in production for drift, errors and falling accuracy. Aliases: ml monitoring, model drift, data drift, drift detection.
- [ ] **Data Modeling** (`sk_data_modeling`, data): Designing tables and relationships for reporting: facts, dimensions, star schemas. Aliases: dimensional modeling, dimensional modelling, star schema, data modelling, snowflake schema.
- [ ] **Query Optimization** (`sk_query_optimization`, data): Making slow database queries fast with indexes, query plans and rewrites. Aliases: query tuning, sql tuning, sql performance tuning, query performance, database performance tuning.
- [ ] **Database Replication and High Availability** (`sk_db_replication`, data): Copies of a database on several servers so it keeps running when one fails. Aliases: database replication, high availability, database clustering, failover.
- [ ] **Cloud Networking** (`sk_cloud_networking`, cloud): Virtual networks in the cloud: VPCs, subnets, routing, load balancers and private links. Aliases: vpc, virtual private cloud, cloud networks, subnets, load balancers.
- [ ] **Backup and Recovery** (`sk_backup_recovery`, devops): Planning, taking and testing backups so systems and data can be restored after a failure. Aliases: disaster recovery, data backup, backups, backup and restore.
- [ ] **Routing and Switching** (`sk_routing_switching`, devops): Configuring routers and switches: VLANs, routing protocols and how traffic moves between networks. Aliases: vlans, vlan, ospf, bgp, routing protocols, routers and switches, cisco ios.
- [ ] **Wireless Networking** (`sk_wireless`, devops): Planning and running Wi-Fi networks: access points, coverage, security and troubleshooting. Aliases: wifi, wi-fi, wlan, wireless networks.
- [ ] **Windows Server** (`sk_windows_server`, devops): Installing and running Microsoft's server operating system: roles, file shares, DNS and DHCP. Aliases: windows server 2019, windows server 2022, windows server administration, windows servers.
- [ ] **Active Directory** (`sk_active_directory`, devops): Managing users, computers and permissions in a Windows domain, including group policy. Aliases: ad ds, active directory domain services, group policy, gpo.
- [ ] **Microsoft 365 Administration** (`sk_m365`, devops): Running a company's Microsoft 365: user accounts, licences, email (Exchange Online) and Teams. Aliases: microsoft 365, office 365, o365, exchange online, m365.
- [ ] **Virtualization** (`sk_virtualization`, devops): Running several virtual machines on one physical server with a hypervisor. Aliases: virtual machines, virtualisation, hypervisors, hypervisor.
- [ ] **IT Support and Troubleshooting** (`sk_it_support`, devops): Helping staff with computer, account, printer and network problems and fixing them step by step. Aliases: help desk, helpdesk, technical support, desktop support, it helpdesk, hardware troubleshooting, it support.
- [ ] **Security Testing in CI/CD** (`sk_security_testing_ci`, security): Automatic security scans of code and dependencies on every change (SAST, DAST, dependency scanning). Aliases: sast, dast, static application security testing, dynamic application security testing, dependency scanning, security scanning, software composition analysis.
- [ ] **Container Security** (`sk_container_security`, security): Keeping container images and clusters safe: image scanning, least privilege and safe defaults. Aliases: container scanning, image scanning, docker security, kubernetes security.
- [ ] **Secrets Management** (`sk_secrets_management`, security): Storing and handing out passwords, keys and tokens safely instead of in code. Aliases: secret management, managing secrets.
- [ ] **Firewalls and VPNs** (`sk_firewalls_vpn`, security): Configuring firewall rules and VPN tunnels that control and protect network traffic. Aliases: firewalls, firewall, vpn, vpns, ipsec, firewall configuration.
- [ ] **WordPress** (`sk_wordpress`, frontend): Building and customising websites with WordPress themes, plugins and the block editor. Aliases: wordpress development, wordpress themes, wordpress plugins.
- [ ] **WooCommerce** (`sk_woocommerce`, frontend): The WordPress plugin for online shops: products, payments, shipping and orders. Aliases: woo commerce.
- [ ] **Shopify** (`sk_shopify`, frontend): Building and customising online stores on Shopify: themes, apps and store settings. Aliases: shopify development, shopify themes, shopify plus.
- [ ] **Liquid** (`sk_liquid`, frontend, case-sensitive): Shopify's template language for theme pages. Aliases: shopify liquid, liquid templates.
- [ ] **SEO Basics** (`sk_seo`, frontend): Making pages easy for search engines to find and rank: titles, structure, speed and content. Aliases: seo, search engine optimization, search engine optimisation, on-page seo, technical seo.
- [ ] **Solidity** (`sk_solidity`, backend): The main language for writing smart contracts on Ethereum. Aliases: solidity language.
- [ ] **Smart Contracts** (`sk_smart_contracts`, backend): Programs stored on a blockchain that run exactly as written; designing, testing and securing them. Aliases: smart contract, smart contract development.
- [ ] **Hardhat** (`sk_hardhat`, backend, case-sensitive): Development environment for compiling, testing and deploying Ethereum smart contracts. Aliases: hardhat framework.
- [ ] **Manual Testing** (`sk_manual_testing`, other): Writing test cases and testing software by hand: functional, regression and exploratory testing, bug reports. Aliases: software testing, test cases, test case design, functional testing, regression testing, sqa, manual qa.
- [ ] **Test Automation** (`sk_test_automation`, other): Writing code that tests an app automatically and runs on every change. Aliases: automation testing, automated testing, test automation frameworks, qa automation.
- [ ] **API Testing** (`sk_api_testing`, other): Checking that APIs return the right data, status codes and errors. Aliases: rest api testing, api tests.
- [ ] **Postman** (`sk_postman`, other): Tool for sending API requests, organising them in collections and writing API tests. Aliases: postman api.
- [ ] **Performance Testing** (`sk_performance_testing`, other): Measuring how an app behaves under load: response times, limits and bottlenecks. Aliases: load testing, stress testing, performance tests.
- [ ] **JMeter** (`sk_jmeter`, other): Apache's open-source tool for load and performance testing. Aliases: apache jmeter.
- [ ] **Jetpack Compose** (`sk_jetpack_compose`, mobile): Android's modern toolkit for building screens in Kotlin code. Aliases: compose ui, android compose.
- [ ] **SwiftUI** (`sk_swiftui`, mobile): Apple's framework for building app screens in Swift code. Aliases: swift ui.
- [ ] **Unity** (`sk_unity`, other, case-sensitive): Game engine for 2D, 3D and mobile games, scripted in C#. Aliases: unity3d, unity engine, unity 3d.
- [ ] **Unreal Engine** (`sk_unreal`, other): Game engine for high-end 3D games, scripted in C++ and Blueprints. Aliases: unreal, ue5, ue4.
- [ ] **Game Math** (`sk_game_math`, other): Vectors, matrices and physics used to move, rotate and collide objects in games. Aliases: 3d math, vector math, game physics, 3d mathematics.
- [ ] **Blender** (`sk_blender`, other, case-sensitive): Free 3D tool for modelling, animating and preparing game assets. Aliases: blender 3d.
- [ ] **Wireframing and Prototyping** (`sk_wireframing`, other): Sketching screens and building clickable prototypes to test ideas before they are built. Aliases: wireframing, prototyping, wireframes, mockups, low-fidelity prototypes.
- [ ] **User Research** (`sk_user_research`, other): Learning what users need through interviews, surveys and observation. Aliases: ux research, user interviews, usability research, user research methods.
- [ ] **Usability Testing** (`sk_usability_testing`, other): Watching real people use a design or app to find where they get stuck. Aliases: user testing, usability tests, usability studies.
- [ ] **Visual Design** (`sk_visual_design`, other): Typography, colour, spacing and layout that make screens clear and pleasant. Aliases: typography, colour theory, color theory.
- [ ] **Microcontroller Programming** (`sk_microcontrollers`, other): Writing firmware for small chips (AVR, STM32, ESP32) that read sensors and drive hardware. Aliases: microcontrollers, microcontroller, embedded c, stm32, avr, firmware development.
- [ ] **Arduino** (`sk_arduino`, other): Beginner-friendly microcontroller boards and the tools to program them. Aliases: arduino uno.
- [ ] **Raspberry Pi** (`sk_raspberry_pi`, other): Small Linux computers used for IoT gateways, prototypes and projects. Aliases: rpi, raspberry pi 4.
- [ ] **Internet of Things (IoT)** (`sk_iot`, other): Connecting devices and sensors to networks and the cloud to collect and act on data. Aliases: iot, internet of things, iot devices.
- [ ] **Real-Time Operating Systems** (`sk_rtos`, other): Small operating systems (such as FreeRTOS) that run tasks on microcontrollers on time. Aliases: rtos, freertos, real time operating systems.
- [ ] **Electronics Basics** (`sk_electronics`, other): Circuits, voltage, sensors and reading datasheets: what embedded code controls. Aliases: circuit design, digital electronics, analog electronics, electronic circuits.
- [ ] **Serial Protocols (UART, SPI, I2C)** (`sk_serial_protocols`, other): How chips and sensors talk to each other over UART, SPI, I2C and CAN. Aliases: uart, spi, i2c, can bus, serial communication.
- [ ] **MQTT** (`sk_mqtt`, other): Light messaging protocol IoT devices use to send data to servers. Aliases: mqtt protocol.
- [ ] **Product Discovery** (`sk_product_discovery`, soft_skills): Finding out which problems are worth solving before building: interviews, evidence, small tests. Aliases: customer discovery, problem discovery, discovery interviews.
- [ ] **User Stories and Requirements** (`sk_user_stories`, soft_skills): Writing clear requirements and user stories with acceptance criteria that a team can build from. Aliases: user stories, requirements gathering, product requirements, acceptance criteria.
- [ ] **Product Roadmapping** (`sk_roadmapping`, soft_skills): Deciding what to build next and in what order, and explaining why. Aliases: product roadmap, roadmapping, roadmaps, feature prioritization, feature prioritisation.
- [ ] **Stakeholder Management** (`sk_stakeholder_mgmt`, soft_skills): Keeping managers, clients and teams informed and agreed on goals and trade-offs. Aliases: stakeholder communication, managing stakeholders.
- [ ] **Product Analytics** (`sk_product_analytics`, data): Measuring how people use a product: funnels, retention, cohorts and the right metrics. Aliases: product metrics, funnel analysis, cohort analysis, retention analysis.
- [ ] **Editing and Proofreading** (`sk_editing`, soft_skills): Making text correct, short and consistent: grammar, style guides and clear structure. Aliases: proofreading, copy editing, copyediting, content editing.
- [ ] **API Documentation** (`sk_api_documentation`, other): Writing API references, examples and guides, often from an OpenAPI description. Aliases: api docs, api reference documentation, openapi documentation, swagger documentation.
- [ ] **Markdown** (`sk_markdown`, other): Simple text format used for READMEs and documentation sites. Aliases: markdown syntax.
- [ ] **Docs as Code** (`sk_docs_as_code`, other): Writing documentation with developer tools: Markdown files in Git, reviews and automatic builds. Aliases: documentation as code, docs-as-code.

### Aliases moved to the new skills (an alias is a spelling, never another tool)

- Game Development: unity, unreal engine → now matched by their own skills.
- Blockchain: solidity, smart contracts → now matched by their own skills.
- Embedded Systems: arduino, raspberry pi, iot, microcontrollers → now matched by their own skills.
- Figma: wireframing, prototyping → now matched by their own skills.
- Android Development: jetpack compose → now matched by their own skills.
- iOS Development: swiftui → now matched by their own skills.
- Database Design: data modeling, data modelling → now matched by their own skills.
- MLOps: model serving, model deployment → now matched by their own skills.
- Model Context Protocol: ai agents, tool calling, function calling → now matched by their own skills.
- Cloud Security: secrets management → now matched by their own skills.
- Network Security: firewalls, vpn → now matched by their own skills.

### New prerequisite links

Solidity needs Blockchain; Smart Contracts needs Solidity; Hardhat needs Smart Contracts, JavaScript; Unity needs C#; Unreal Engine needs C++; Game Math needs Linear Algebra; Jetpack Compose needs Kotlin; SwiftUI needs Swift; WordPress needs HTML, CSS; WooCommerce needs WordPress; Shopify needs HTML, CSS; Liquid needs HTML; SEO Basics needs HTML; Active Directory needs Windows Server; Routing and Switching needs Computer Networking; Firewalls and VPNs needs Computer Networking; Wireless Networking needs Computer Networking; Cloud Networking needs Computer Networking; Query Optimization needs SQL, Database Design; Database Replication and High Availability needs Database Design; Data Modeling needs SQL; Model Serving needs Machine Learning, Docker; Model Monitoring needs Model Serving; AI Agents needs Large Language Models, Prompt Engineering; Security Testing in CI/CD needs CI/CD, Web Application Security; Container Security needs Docker; Secrets Management needs CI/CD; Test Automation needs Manual Testing; API Testing needs REST APIs; Postman needs API Testing; JMeter needs Performance Testing; Usability Testing needs User Research; Microcontroller Programming needs C, Electronics Basics; Real-Time Operating Systems needs Microcontroller Programming; Serial Protocols (UART, SPI, I2C) needs Microcontroller Programming; Internet of Things (IoT) needs Microcontroller Programming; MQTT needs Internet of Things (IoT); Product Roadmapping needs Product Discovery; API Documentation needs Technical Writing, REST APIs; Docs as Code needs Markdown, Git.

### New learning resources (183; every URL requested automatically on 2026-12-06)

Moved pages were updated to their new address. These refuse automated requests (HTTP 403), **open them by hand**: `lr_adobe_xd_get_started`, `lr_adobe_xd_tutorials`, `lr_blender_tutorials`, `lr_moz_seo_guide`, `lr_mysql_replication`, `lr_mysql_tutorial`, `lr_rpi_getting_started`.

- [ ] **AI Agents**: [Building effective agents](https://www.anthropic.com/research/building-effective-agents) (documentation, Anthropic, ~1 h); [Hugging Face Agents Course](https://huggingface.co/learn/agents-course/unit0/introduction) (course, Hugging Face, ~20 h)
- [ ] **API Documentation**: [Documenting APIs: a guide for technical writers](https://idratherbewriting.com/learnapidoc/) (course, I'd Rather Be Writing (Tom Johnson), ~20 h); [Learn OpenAPI](https://learn.openapis.org/) (documentation, OpenAPI Initiative, ~3 h)
- [ ] **API Testing**: [Playwright: API testing](https://playwright.dev/docs/api-testing) (documentation, Playwright, ~2 h)
- [ ] **Active Directory**: [Active Directory Domain Services overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview) (documentation, Microsoft Learn, ~2 h); [Introduction to AD DS (training module)](https://learn.microsoft.com/en-us/training/modules/introduction-to-ad-ds/) (course, Microsoft Learn, ~3 h) (also: Windows Server)
- [ ] **Adobe XD**: [Adobe XD: get started](https://helpx.adobe.com/xd/get-started.html) (documentation, Adobe, ~3 h) **403, check by hand**; [Adobe XD tutorials](https://helpx.adobe.com/xd/tutorials.html) (tutorial, Adobe, ~5 h) **403, check by hand**
- [ ] **Agile and Scrum**: [Atlassian Agile Coach](https://www.atlassian.com/agile) (tutorial, Atlassian, ~4 h); [The Scrum Guide](https://scrumguides.org/scrum-guide.html) (documentation, Scrum.org / Scrum Inc., ~1 h)
- [ ] **Arduino**: [Getting started with Arduino](https://docs.arduino.cc/learn/starting-guide/getting-started-arduino/) (documentation, Arduino, ~3 h); [Arduino built-in examples](https://docs.arduino.cc/built-in-examples/) (tutorial, Arduino, ~8 h)
- [ ] **Backup and Recovery**: [What is Azure Backup?](https://learn.microsoft.com/en-us/azure/backup/backup-overview) (documentation, Microsoft Learn, ~1 h); [PostgreSQL: Backup and Restore](https://www.postgresql.org/docs/current/backup.html) (documentation, PostgreSQL, ~3 h)
- [ ] **Blender**: [Blender Manual: getting started](https://docs.blender.org/manual/en/latest/getting_started/index.html) (documentation, Blender Foundation, ~4 h); [Blender tutorials](https://www.blender.org/support/tutorials/) (tutorial, Blender Foundation, ~10 h) **403, check by hand**
- [ ] **Blockchain**: [Intro to Ethereum](https://ethereum.org/developers/docs/intro-to-ethereum/) (documentation, ethereum.org, ~2 h); [Bitcoin: A Peer-to-Peer Electronic Cash System](https://bitcoin.org/bitcoin.pdf) (book, bitcoin.org, ~1 h)
- [ ] **C**: [Learn C](https://www.learn-c.org/) (tutorial, learn-c.org, ~10 h); [C reference (cppreference)](https://en.cppreference.com/c) (documentation, cppreference.com, ~4 h)
- [ ] **C#**: [A tour of the C# language](https://learn.microsoft.com/en-us/dotnet/csharp/tour-of-csharp/) (documentation, Microsoft Learn, ~3 h); [Learn C# (.NET)](https://dotnet.microsoft.com/en-us/learn/csharp) (course, Microsoft (.NET), ~10 h)
- [ ] **C++**: [LearnCpp.com](https://www.learncpp.com/) (tutorial, learncpp.com, ~40 h); [C++ reference (cppreference)](https://en.cppreference.com/cpp) (documentation, cppreference.com, ~4 h)
- [ ] **Cloud Architecture**: [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) (documentation, Amazon Web Services, ~4 h); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/) (documentation, Microsoft Learn, ~6 h)
- [ ] **Cloud Networking**: [What is Amazon VPC?](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html) (documentation, Amazon Web Services, ~2 h); [What is Azure Virtual Network?](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-networks-overview) (documentation, Microsoft Learn, ~1 h)
- [ ] **Communication**: [Improving Communication Skills (Wharton)](https://www.coursera.org/learn/wharton-communication-skills) (course, Coursera (Wharton), ~8 h)
- [ ] **Container Security**: [OWASP Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html) (documentation, OWASP, ~1 h); [Kubernetes security concepts](https://kubernetes.io/docs/concepts/security/) (documentation, Kubernetes, ~3 h)
- [ ] **Cypress**: [Learn Cypress](https://learn.cypress.io/) (course, Cypress, ~8 h); [Cypress: write your first end-to-end test](https://docs.cypress.io/app/end-to-end-testing/writing-your-first-end-to-end-test) (tutorial, Cypress, ~1 h)
- [ ] **Data Modeling**: [Understand star schema and the importance for Power BI](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema) (documentation, Microsoft Learn, ~2 h); [Kimball dimensional modeling techniques](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/) (documentation, Kimball Group, ~3 h)
- [ ] **Data Structures and Algorithms**: [Algorithms (Khan Academy)](https://www.khanacademy.org/computing/computer-science/algorithms) (course, Khan Academy, ~15 h); [MIT 6.006 Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/) (course, MIT OpenCourseWare, ~40 h)
- [ ] **Database Replication and High Availability**: [PostgreSQL: High Availability, Load Balancing, and Replication](https://www.postgresql.org/docs/current/high-availability.html) (documentation, PostgreSQL, ~3 h); [MySQL Replication](https://dev.mysql.com/doc/refman/8.0/en/replication.html) (documentation, MySQL (Oracle), ~3 h) **403, check by hand**
- [ ] **Docs as Code**: [Docs as Code (Write the Docs)](https://www.writethedocs.org/guide/docs-as-code/) (documentation, Write the Docs, ~1 h); [MkDocs: getting started](https://www.mkdocs.org/getting-started/) (tutorial, MkDocs, ~2 h)
- [ ] **Editing and Proofreading**: [Google developer documentation style guide](https://developers.google.com/style) (documentation, Google for Developers, ~3 h); [Microsoft Writing Style Guide](https://learn.microsoft.com/en-us/style-guide/welcome/) (documentation, Microsoft Learn, ~3 h)
- [ ] **Electronics Basics**: [What is electricity?](https://learn.sparkfun.com/tutorials/what-is-electricity) (tutorial, SparkFun, ~1 h); [Electrical engineering (Khan Academy)](https://www.khanacademy.org/science/electrical-engineering) (course, Khan Academy, ~20 h)
- [ ] **Embedded Systems**: [Embedded Systems: Introduction to ARM Cortex-M (free e-book)](https://users.ece.utexas.edu/~valvano/Volume1/E-Book/) (book, University of Texas at Austin, ~30 h) (also: Microcontroller Programming); [Introduction to the Internet of Things and Embedded Systems](https://www.coursera.org/learn/iot) (course, Coursera (UC Irvine), ~10 h) (also: Internet of Things (IoT))
- [ ] **Express.js**: [Express web framework (Node.js/JavaScript)](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/Express_Nodejs) (course, MDN Web Docs, ~15 h) (also: Node.js); [Express: Hello world and routing](https://expressjs.com/en/starter/hello-world/) (tutorial, Express, ~1 h)
- [ ] **Firewalls and VPNs**: [What is a firewall?](https://www.cloudflare.com/learning/security/what-is-a-firewall/) (documentation, Cloudflare Learning Center, ~1 h); [What is a VPN?](https://www.cloudflare.com/learning/access-management/what-is-a-vpn/) (documentation, Cloudflare Learning Center, ~1 h)
- [ ] **Game Development**: [Game Programming Patterns](https://gameprogrammingpatterns.com/) (book, Robert Nystrom, ~15 h)
- [ ] **Game Math**: [3D Math Primer for Graphics and Game Development](https://gamemath.com/book/) (book, Dunn & Parberry, ~20 h); [Vectors and spaces (Khan Academy)](https://www.khanacademy.org/math/linear-algebra/vectors-and-spaces) (course, Khan Academy, ~8 h)
- [ ] **Go**: [A Tour of Go](https://go.dev/tour/) (tutorial, go.dev, ~6 h); [Effective Go](https://go.dev/doc/effective_go) (documentation, go.dev, ~3 h)
- [ ] **Google Cloud**: [Get started with Google Cloud](https://docs.cloud.google.com/docs/get-started) (documentation, Google Cloud, ~2 h); [Google Cloud Skills Boost](https://www.skills.google/) (course, Google Cloud, ~10 h)
- [ ] **Hardhat**: [Hardhat tutorial](https://hardhat.org/docs/tutorial) (tutorial, Hardhat, ~3 h) (also: Smart Contracts); [Hardhat documentation](https://hardhat.org/docs/getting-started) (documentation, Hardhat, ~3 h)
- [ ] **IT Support and Troubleshooting**: [Google IT Support Professional Certificate](https://www.coursera.org/professional-certificates/google-it-support) (course, Coursera (Google), ~80 h); [Windows client troubleshooting documentation](https://learn.microsoft.com/en-us/troubleshoot/windows-client/welcome-windows-client) (documentation, Microsoft Learn, ~4 h)
- [ ] **Internet of Things (IoT)**: [What is the Internet of Things?](https://aws.amazon.com/what-is/iot/) (documentation, Amazon Web Services, ~1 h)
- [ ] **JMeter**: [JMeter: getting started](https://jmeter.apache.org/usermanual/get-started.html) (documentation, Apache JMeter, ~2 h); [JMeter: building a web test plan](https://jmeter.apache.org/usermanual/build-web-test-plan.html) (tutorial, Apache JMeter, ~2 h) (also: Performance Testing)
- [ ] **Java**: [Learn Java (dev.java)](https://dev.java/learn/) (tutorial, Oracle (dev.java), ~20 h) (also: Object-Oriented Programming); [The Java Tutorials](https://docs.oracle.com/javase/tutorial/) (tutorial, Oracle, ~30 h)
- [ ] **Jetpack Compose**: [Jetpack Compose tutorial](https://developer.android.com/develop/ui/compose/tutorial) (tutorial, Android Developers, ~3 h); [Jetpack Compose for Android Developers](https://developer.android.com/courses/jetpack-compose/course) (course, Android Developers, ~15 h)
- [ ] **LLM Evaluation**: [Create strong empirical evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) (documentation, Anthropic, ~2 h); [Evaluating model performance (evals)](https://developers.openai.com/api/docs/guides/evals) (documentation, OpenAI, ~2 h)
- [ ] **Liquid**: [Liquid reference (Shopify)](https://shopify.dev/docs/api/liquid) (documentation, Shopify, ~3 h); [Liquid template language](https://shopify.github.io/liquid/) (documentation, Shopify (open source), ~2 h)
- [ ] **MQTT**: [MQTT: getting started](https://mqtt.org/getting-started/) (documentation, mqtt.org, ~1 h); [MQTT Essentials](https://www.hivemq.com/mqtt/) (tutorial, HiveMQ, ~3 h)
- [ ] **Manual Testing**: [ISTQB Certified Tester Foundation Level](https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/) (documentation, ISTQB, ~20 h); [Manual testing tutorial](https://www.guru99.com/manual-testing.html) (tutorial, Guru99, ~3 h)
- [ ] **Markdown**: [Markdown Guide: basic syntax](https://www.markdownguide.org/basic-syntax/) (documentation, Markdown Guide, ~1 h); [Basic writing and formatting syntax on GitHub](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax) (documentation, GitHub Docs, ~1 h)
- [ ] **Microcontroller Programming**: [ESP-IDF: get started (ESP32)](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/get-started/index.html) (tutorial, Espressif, ~4 h) (also: Internet of Things (IoT))
- [ ] **Microsoft 365 Administration**: [About the Microsoft 365 admin center](https://learn.microsoft.com/en-us/microsoft-365/admin/admin-overview/admin-center-overview) (documentation, Microsoft Learn, ~2 h); [Exchange Online documentation](https://learn.microsoft.com/en-us/exchange/exchange-online) (documentation, Microsoft Learn, ~3 h)
- [ ] **Microsoft Azure**: [Azure Fundamentals: describe cloud concepts](https://learn.microsoft.com/en-us/training/paths/microsoft-azure-fundamentals-describe-cloud-concepts/) (course, Microsoft Learn, ~4 h); [Azure for developers](https://learn.microsoft.com/en-us/azure/developer/) (documentation, Microsoft Learn, ~4 h)
- [ ] **Microsoft SQL Server**: [SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/) (documentation, Microsoft Learn, ~4 h); [Get started querying with Transact-SQL](https://learn.microsoft.com/en-us/training/paths/get-started-querying-with-transact-sql/) (course, Microsoft Learn, ~8 h)
- [ ] **Model Context Protocol**: [Model Context Protocol: introduction](https://modelcontextprotocol.io/docs/getting-started/intro) (documentation, Model Context Protocol, ~2 h); [Build an MCP server](https://modelcontextprotocol.io/docs/develop/build-server) (tutorial, Model Context Protocol, ~2 h)
- [ ] **Model Fine-tuning**: [Fine-tune a pretrained model](https://huggingface.co/docs/transformers/training) (documentation, Hugging Face, ~3 h) (also: Hugging Face Transformers); [LLM Course: fine-tuning a model](https://huggingface.co/learn/llm-course/chapter3/1) (course, Hugging Face, ~6 h)
- [ ] **Model Monitoring**: [Evidently documentation](https://docs.evidentlyai.com/introduction) (documentation, Evidently AI, ~3 h)
- [ ] **Model Serving**: [Ray Serve documentation](https://docs.ray.io/en/latest/serve/index.html) (documentation, Ray (Anyscale), ~3 h); [TensorFlow Serving](https://www.tensorflow.org/tfx/guide/serving) (documentation, TensorFlow, ~2 h); [MLOps Zoomcamp](https://github.com/DataTalksClub/mlops-zoomcamp) (course, DataTalks.Club, ~40 h) (also: Model Monitoring)
- [ ] **MongoDB**: [MongoDB University](https://learn.mongodb.com/) (course, MongoDB, ~10 h); [MongoDB CRUD operations](https://www.mongodb.com/docs/manual/crud/) (documentation, MongoDB, ~2 h)
- [ ] **MySQL**: [MySQL tutorial (reference manual)](https://dev.mysql.com/doc/refman/8.0/en/tutorial.html) (tutorial, MySQL (Oracle), ~3 h) **403, check by hand**; [MySQL Tutorial](https://www.mysqltutorial.org/) (tutorial, mysqltutorial.org, ~10 h)
- [ ] **Node.js**: [Introduction to Node.js](https://nodejs.org/learn/getting-started/introduction-to-nodejs) (documentation, Node.js, ~3 h)
- [ ] **Object-Oriented Programming**: [Python tutorial: Classes](https://docs.python.org/3/tutorial/classes.html) (documentation, Python.org, ~2 h)
- [ ] **Oracle Database**: [Oracle Database Concepts](https://docs.oracle.com/en/database/oracle/oracle-database/26/cncpt/) (documentation, Oracle, ~6 h); [Oracle SQL learning resources](https://www.oracle.com/database/technologies/appdev/sql.html) (tutorial, Oracle, ~4 h)
- [ ] **PHP**: [PHP: A simple tutorial](https://www.php.net/manual/en/tutorial.php) (tutorial, PHP.net, ~2 h); [PHP: The Right Way](https://phptherightway.com/) (book, PHP The Right Way, ~6 h)
- [ ] **Performance Testing**: [Grafana k6 documentation](https://grafana.com/docs/k6/latest/) (documentation, Grafana Labs, ~3 h)
- [ ] **Postman**: [Postman learning center: overview](https://learning.postman.com/docs/getting-started/overview/) (documentation, Postman, ~2 h); [Postman: write test scripts](https://learning.postman.com/docs/tests-and-scripts/write-scripts/test-scripts/) (documentation, Postman, ~2 h) (also: API Testing)
- [ ] **Presentation Skills**: [How to make a great presentation (TED)](https://www.ted.com/playlists/574/best_talks_on_presentation_skills) (tutorial, TED, ~2 h); [speaking.io](https://speaking.io/) (tutorial, Zach Holman, ~2 h)
- [ ] **Problem Solving**: [Exercism](https://exercism.org/) (project, Exercism, ~20 h); [HackerRank problem solving practice](https://www.hackerrank.com/domains/algorithms) (project, HackerRank, ~20 h)
- [ ] **Product Analytics**: [What is product analytics?](https://docs.mixpanel.com/guides/strategic-playbooks/guide-to-product-analytics/intro) (documentation, Mixpanel, ~1 h); [What is product analytics? (ProductPlan)](https://www.productplan.com/glossary/product-analytics/) (documentation, ProductPlan, ~1 h)
- [ ] **Product Discovery**: [What is product discovery?](https://www.productplan.com/glossary/product-discovery/) (documentation, ProductPlan, ~1 h); [Product discovery (Atlassian)](https://www.atlassian.com/agile/product-management/discovery) (documentation, Atlassian, ~1 h)
- [ ] **Product Roadmapping**: [What is a product roadmap?](https://www.productplan.com/learn/what-is-a-product-roadmap/) (documentation, ProductPlan, ~1 h); [Product roadmaps (Atlassian)](https://www.atlassian.com/agile/product-management/product-roadmaps) (documentation, Atlassian, ~1 h)
- [ ] **Project Management**: [Google Project Management Certificate](https://www.coursera.org/professional-certificates/google-project-management) (course, Coursera (Google), ~100 h); [What is project management?](https://www.pmi.org/about/what-is-project-management) (documentation, Project Management Institute, ~1 h)
- [ ] **Query Optimization**: [Use The Index, Luke!](https://use-the-index-luke.com/) (book, Markus Winand, ~10 h); [PostgreSQL: Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) (documentation, PostgreSQL, ~2 h)
- [ ] **Raspberry Pi**: [Raspberry Pi: getting started](https://www.raspberrypi.com/documentation/computers/getting-started.html) (documentation, Raspberry Pi, ~2 h) **403, check by hand**; [Raspberry Pi projects](https://projects.raspberrypi.org/en) (project, Raspberry Pi Foundation, ~10 h) (also: Electronics Basics)
- [ ] **Real-Time Operating Systems**: [Mastering the FreeRTOS Real Time Kernel](https://www.freertos.org/Documentation/02-Kernel/07-Books-and-manual/01-RTOS_book) (book, FreeRTOS, ~15 h); [Zephyr Project: introduction](https://docs.zephyrproject.org/latest/introduction/index.html) (documentation, Zephyr Project, ~2 h)
- [ ] **Routing and Switching**: [What is routing?](https://www.cloudflare.com/learning/network-layer/what-is-routing/) (documentation, Cloudflare Learning Center, ~1 h); [CCNA: Introduction to Networks](https://www.netacad.com/courses/ccna-introduction-networks) (course, Cisco Networking Academy, ~70 h)
- [ ] **Rust**: [The Rust Programming Language](https://doc.rust-lang.org/book/) (book, Rust project, ~30 h); [Rust by Example](https://doc.rust-lang.org/rust-by-example/) (tutorial, Rust project, ~10 h)
- [ ] **SEO Basics**: [SEO Starter Guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide) (documentation, Google Search Central, ~2 h); [The Beginner's Guide to SEO](https://moz.com/beginners-guide-to-seo) (tutorial, Moz, ~4 h) **403, check by hand**
- [ ] **SQLite**: [SQLite in 5 minutes or less](https://www.sqlite.org/quickstart.html) (documentation, SQLite, ~1 h); [SQLite Tutorial](https://www.sqlitetutorial.net/) (tutorial, sqlitetutorial.net, ~6 h)
- [ ] **Secrets Management**: [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) (documentation, OWASP, ~1 h); [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) (documentation, GitHub Docs, ~1 h)
- [ ] **Security Testing in CI/CD**: [OWASP DevSecOps Guideline](https://owasp.org/projects/devsecops-guideline) (documentation, OWASP, ~3 h); [About code scanning](https://docs.github.com/en/code-security/concepts/code-scanning/code-scanning) (documentation, GitHub Docs, ~1 h)
- [ ] **Selenium**: [Selenium documentation](https://www.selenium.dev/documentation/) (documentation, Selenium, ~4 h); [Write your first Selenium script](https://www.selenium.dev/documentation/webdriver/getting_started/first_script/) (tutorial, Selenium, ~1 h)
- [ ] **Serial Protocols (UART, SPI, I2C)**: [Serial communication](https://learn.sparkfun.com/tutorials/serial-communication) (tutorial, SparkFun, ~1 h); [I2C](https://learn.sparkfun.com/tutorials/i2c) (tutorial, SparkFun, ~1 h); [Serial Peripheral Interface (SPI)](https://learn.sparkfun.com/tutorials/serial-peripheral-interface-spi) (tutorial, SparkFun, ~1 h)
- [ ] **Serverless**: [What is AWS Lambda?](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html) (documentation, Amazon Web Services, ~2 h); [Azure Functions overview](https://learn.microsoft.com/en-us/azure/azure-functions/functions-overview) (documentation, Microsoft Learn, ~1 h)
- [ ] **Shopify**: [Shopify themes (developer docs)](https://shopify.dev/docs/storefronts/themes) (documentation, Shopify, ~4 h); [Intro to Shopify (Help Center)](https://help.shopify.com/en/manual/intro-to-shopify) (documentation, Shopify, ~3 h)
- [ ] **Smart Contracts**: [Introduction to smart contracts](https://ethereum.org/developers/docs/smart-contracts/) (documentation, ethereum.org, ~2 h)
- [ ] **Solidity**: [Solidity documentation](https://docs.soliditylang.org/en/latest/) (documentation, Solidity, ~6 h); [CryptoZombies](https://cryptozombies.io/) (course, CryptoZombies, ~10 h) (also: Smart Contracts)
- [ ] **Stakeholder Management**: [What is stakeholder management? (ProductPlan)](https://www.productplan.com/glossary/stakeholder-management/) (documentation, ProductPlan, ~1 h); [Stakeholder analysis (Mind Tools)](https://www.mindtools.com/aol0rms/stakeholder-analysis) (documentation, Mind Tools, ~1 h)
- [ ] **SwiftUI**: [SwiftUI tutorials](https://developer.apple.com/tutorials/swiftui) (tutorial, Apple Developer, ~6 h); [SwiftUI documentation](https://developer.apple.com/documentation/swiftui) (documentation, Apple Developer, ~4 h)
- [ ] **Tailwind CSS**: [Tailwind CSS: get started with Vite](https://tailwindcss.com/docs/installation/using-vite) (documentation, Tailwind CSS, ~1 h); [Styling with utility classes](https://tailwindcss.com/docs/styling-with-utility-classes) (documentation, Tailwind CSS, ~2 h)
- [ ] **Technical Writing**: [Technical Writing One (Google)](https://developers.google.com/tech-writing/one) (course, Google for Developers, ~3 h) (also: Communication); [Technical Writing Two (Google)](https://developers.google.com/tech-writing/two) (course, Google for Developers, ~3 h)
- [ ] **Test Automation**: [Selenium test practices](https://www.selenium.dev/documentation/test_practices/) (documentation, Selenium, ~2 h); [Playwright: writing tests](https://playwright.dev/docs/writing-tests) (tutorial, Playwright, ~2 h)
- [ ] **Unity**: [Unity Essentials](https://learn.unity.com/pathway/unity-essentials) (course, Unity Learn, ~10 h) (also: Game Development); [Unity Manual](https://docs.unity.com/en-us/engine/6000.6/manual) (documentation, Unity, ~6 h)
- [ ] **Unreal Engine**: [Unreal Engine documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-documentation) (documentation, Epic Games, ~6 h); [Unreal Engine learning library](https://dev.epicgames.com/community/unreal-engine/learning) (tutorial, Epic Games, ~10 h)
- [ ] **Usability Testing**: [Usability Testing 101](https://www.nngroup.com/articles/usability-testing-101/) (documentation, Nielsen Norman Group, ~1 h); [Usability testing (Interaction Design Foundation)](https://ixdf.org/literature/topics/usability-testing) (documentation, Interaction Design Foundation, ~1 h)
- [ ] **User Research**: [When to use which user-experience research methods](https://www.nngroup.com/articles/which-ux-research-methods/) (documentation, Nielsen Norman Group, ~1 h); [User research (Interaction Design Foundation)](https://ixdf.org/literature/topics/user-research) (documentation, Interaction Design Foundation, ~1 h)
- [ ] **User Stories and Requirements**: [User stories with examples and a template](https://www.atlassian.com/agile/project-management/user-stories) (documentation, Atlassian, ~1 h); [User stories (Mountain Goat Software)](https://www.mountaingoatsoftware.com/agile/user-stories) (documentation, Mountain Goat Software, ~1 h)
- [ ] **Virtualization**: [What is virtualization?](https://www.redhat.com/en/topics/virtualization/what-is-virtualization) (documentation, Red Hat, ~1 h); [Hyper-V overview](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/overview) (documentation, Microsoft Learn, ~2 h)
- [ ] **Visual Design**: [Visual design (Interaction Design Foundation)](https://ixdf.org/literature/topics/visual-design) (documentation, Interaction Design Foundation, ~1 h); [Material Design 3: foundations and styles](https://m3.material.io/foundations) (documentation, Google (Material Design), ~3 h)
- [ ] **Windows Server**: [Get started with Windows Server](https://learn.microsoft.com/en-us/windows-server/get-started/overview) (documentation, Microsoft Learn, ~2 h)
- [ ] **Wireframing and Prototyping**: [Guide to prototyping in Figma](https://help.figma.com/hc/en-us/articles/360040314193-Guide-to-prototyping-in-Figma) (documentation, Figma, ~1 h); [UX prototypes: low fidelity vs. high fidelity](https://www.nngroup.com/articles/ux-prototype-hi-lo-fidelity/) (documentation, Nielsen Norman Group, ~1 h)
- [ ] **Wireless Networking**: [What is a wireless network? (Fortinet)](https://www.fortinet.com/resources/cyberglossary/wireless-network) (documentation, Fortinet, ~1 h); [Networking Basics (Cisco Networking Academy)](https://www.netacad.com/courses/networking-basics) (documentation, Cisco Networking Academy, ~1 h)
- [ ] **WooCommerce**: [WooCommerce documentation](https://woocommerce.com/documentation/woocommerce/) (documentation, WooCommerce, ~3 h); [WooCommerce developer docs](https://developer.woocommerce.com/docs/) (documentation, WooCommerce, ~3 h)
- [ ] **WordPress**: [Learn WordPress](https://learn.wordpress.org/) (course, WordPress.org, ~10 h); [WordPress Theme Handbook](https://developer.wordpress.org/themes/) (documentation, WordPress.org, ~4 h)
