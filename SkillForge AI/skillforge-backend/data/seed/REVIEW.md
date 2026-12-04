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
