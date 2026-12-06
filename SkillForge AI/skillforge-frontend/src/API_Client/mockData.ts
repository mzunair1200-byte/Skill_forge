import {
  Profile,
  ProfileEducation,
  ProfileExperience,
  ProfileProject,
  ProfileSkill,
  AtsResult,
  AnalysisStage,
  CareerRole,
  SkillGapReport,
  JobPostDetail,
  AdminOverview,
  AdminAccount,
  RecommendationRun,
  CareerRecommendation,
  LearningPath,
  PortfolioGuidance,
  MarketOverviewData,
  MarketTrendPoint,
  MarketLocationData,
} from './types';

export const MOCK_PROFILE: Profile = {
  profile_id: 'prof_demo_01',
  academic_background: 'Bachelor of Science in Computer Science (Final Year)',
  career_goal: 'Full-Stack AI Application Engineer',
  interests: ['Machine Learning', 'Cloud Architecture', 'Modern Web UIs', 'Distributed Systems'],
  created_at: new Date(Date.now() - 7 * 86400000).toISOString(),
  updated_at: new Date().toISOString(),
};

export const MOCK_EDUCATION: ProfileEducation[] = [
  {
    education_id: 'edu_1',
    profile_id: 'prof_demo_01',
    institution: 'COMSATS University Islamabad',
    degree: 'BS',
    field: 'Computer Science',
    start_year: 2021,
    end_year: 2025,
  },
];

export const MOCK_EXPERIENCE: ProfileExperience[] = [
  {
    experience_id: 'exp_1',
    profile_id: 'prof_demo_01',
    title: 'Software Engineering Intern',
    organization: 'Apex Solutions',
    type: 'internship',
    start_date: '2024-06-01',
    end_date: '2024-09-01',
    description: 'Designed and deployed REST APIs with FastAPI and integrated PostgreSQL data layers. Built responsive dashboards using React and Vite.',
  },
];

export const MOCK_PROJECTS: ProfileProject[] = [
  {
    project_id: 'proj_1',
    profile_id: 'prof_demo_01',
    title: 'SkillForge AI Platform',
    description: 'Automated skill gap analysis and personalized roadmap generation using Sentence Transformers and NLP extraction.',
    link: 'https://github.com/example/skillforge-ai',
    source: 'user',
    skills: ['Python', 'FastAPI', 'React', 'TypeScript', 'Sentence Transformers', 'PostgreSQL'],
  },
  {
    project_id: 'proj_2',
    profile_id: 'prof_demo_01',
    title: 'Smart Health Triage Chatbot',
    description: 'Medical preliminary intake chatbot utilizing LangChain, Vector embeddings, and Docker deployment.',
    link: 'https://github.com/example/health-triage',
    source: 'resume',
    skills: ['Python', 'LangChain', 'Docker', 'NLP'],
  },
];

export const MOCK_SKILLS: ProfileSkill[] = [
  {
    profile_skill_id: 'ps_1',
    profile_id: 'prof_demo_01',
    skill_id: 'sk_python',
    skill_name: 'Python',
    category: 'backend',
    source: 'both',
    section_found: 'skills',
    confidence: 0.98,
    confirmed_by_user: true,
  },
  {
    profile_skill_id: 'ps_2',
    profile_id: 'prof_demo_01',
    skill_id: 'sk_react',
    skill_name: 'React.js',
    category: 'frontend',
    source: 'both',
    section_found: 'skills',
    confidence: 0.95,
    confirmed_by_user: true,
  },
  {
    profile_skill_id: 'ps_3',
    profile_id: 'prof_demo_01',
    skill_id: 'sk_ts',
    skill_name: 'TypeScript',
    category: 'frontend',
    source: 'user',
    section_found: 'skills',
    confidence: 0.92,
    confirmed_by_user: true,
  },
  {
    profile_skill_id: 'ps_4',
    profile_id: 'prof_demo_01',
    skill_id: 'sk_fastapi',
    skill_name: 'FastAPI',
    category: 'backend',
    source: 'resume',
    section_found: 'experience',
    confidence: 0.94,
    confirmed_by_user: true,
  },
  {
    profile_skill_id: 'ps_5',
    profile_id: 'prof_demo_01',
    skill_id: 'sk_postgres',
    skill_name: 'PostgreSQL',
    category: 'data',
    source: 'resume',
    section_found: 'projects',
    confidence: 0.89,
    confirmed_by_user: true,
  },
  {
    profile_skill_id: 'ps_6',
    profile_id: 'prof_demo_01',
    skill_id: 'sk_docker',
    skill_name: 'Docker',
    category: 'devops',
    source: 'resume',
    section_found: 'projects',
    confidence: 0.88,
    confirmed_by_user: true,
  },
  {
    profile_skill_id: 'ps_7',
    profile_id: 'prof_demo_01',
    skill_id: 'sk_nlp',
    skill_name: 'Natural Language Processing (NLP)',
    category: 'ai_ml',
    source: 'resume',
    section_found: 'skills',
    confidence: 0.84,
    confirmed_by_user: true,
  },
  // Flagged terms with lower confidence or ambiguous alias (UC-04, FR-15)
  {
    profile_skill_id: 'ps_8',
    profile_id: 'prof_demo_01',
    skill_id: 'sk_spacy_cand',
    skill_name: 'spaCy NLP Engine',
    category: 'ai_ml',
    source: 'resume',
    section_found: 'experience',
    confidence: 0.62,
    confirmed_by_user: false,
    flagged_reason: 'Uncertain match: maps to either "spaCy" library or general "NLP Pipeline". Needs confirmation.',
  },
  {
    profile_skill_id: 'ps_9',
    profile_id: 'prof_demo_01',
    skill_id: 'sk_k8s_cand',
    skill_name: 'Microservices Orchestration',
    category: 'devops',
    source: 'resume',
    section_found: 'projects',
    confidence: 0.58,
    confirmed_by_user: false,
    flagged_reason: 'Extracted phrase resembles "Kubernetes", but exact mapping is ambiguous.',
  },
];

// Example-data mode only: fixed numbers that agree with MOCK_SKILLS (7 confirmed + 2 to review),
// MOCK_ATS_RESULT (82) and the mock education / experience / projects.
export const MOCK_ANALYSIS_STAGES: AnalysisStage[] = [
  { key: 'read', label: 'Reading your file', ms: 140, detail: '2 pages, 612 words' },
  { key: 'sections', label: 'Finding sections', ms: 6, detail: '6 sections found' },
  { key: 'extract', label: 'Spotting skills', ms: 38, detail: '12 possible skills found' },
  { key: 'match', label: 'Matching to our skill list', ms: 210, detail: '7 skills matched, 2 need your review' },
  { key: 'score', label: 'Scoring your resume', ms: 4, detail: 'Score 82 out of 100' },
  { key: 'save', label: 'Saving your results', ms: 25, detail: '1 education entry, 1 job, 2 projects added to your profile' },
];

export const MOCK_ATS_RESULT: AtsResult = {
  ats_id: 'ats_res_01',
  resume_id: 'res_demo_01',
  total_score: 82,
  config_version: '2026.1-prod',
  created_at: new Date().toISOString(),
  criteria_scores: {
    section_availability: 95,
    contact_information: 100,
    structure_formatting: 85,
    readability: 78,
    skills_experience: 74,
  },
  suggestions: [
    {
      criterion: 'skills_experience',
      severity: 'high',
      title: 'Quantify Engineering Impact',
      message: 'Several bullet points in the Experience section describe responsibilities without measurable outcomes (e.g. latency reduced by X%, query throughput increased).',
    },
    {
      criterion: 'readability',
      severity: 'medium',
      title: 'Long Paragraphs in Project Section',
      message: 'Project descriptions exceed 3 lines per block. Convert dense descriptive paragraphs into 2 or 3 concise bullet items starting with action verbs.',
    },
    {
      criterion: 'structure_formatting',
      severity: 'low',
      title: 'Standardize Date Formats',
      message: 'Found mixed date formats ("Jun 2024" vs "06/2024"). Standardize to "Month YYYY" for consistent ATS parsing.',
    },
  ],
};

// The 29 careers, generated from skillforge-backend/data/seed/roles.json (Phase F3b): keep them in step.
export const MOCK_CAREER_ROLES: CareerRole[] = [
  {"role_id": "role_fullstack_ai", "title": "Full-Stack AI Engineer", "category": "Software Engineering", "description": "Designs end-to-end applications bridging modern frontend interfaces with LLMs, vector search, and scalable backend microservices.", "required_skills_count": 15, "first_job_titles": ["Junior AI Developer", "Associate Software Engineer (AI)", "Junior Full Stack Developer (AI products)"], "months_min": 9, "months_max": 15, "related_roles": ["role_ai_engineer", "role_fullstack_developer", "role_backend_engineer"], "leads_to": ["Senior Full-Stack Engineer", "AI Engineering Lead", "Solutions Architect"]},
  {"role_id": "role_ml_engineer", "title": "Machine Learning Engineer", "category": "Artificial Intelligence", "description": "Builds, trains, and deploys machine learning models and data pipelines into production environments using PyTorch and MLOps tools.", "required_skills_count": 15, "first_job_titles": ["Junior Machine Learning Engineer", "Associate ML Engineer", "AI/ML Intern"], "months_min": 9, "months_max": 15, "related_roles": ["role_data_scientist", "role_mlops_engineer", "role_ai_engineer"], "leads_to": ["Senior ML Engineer", "ML Team Lead", "Applied Scientist"]},
  {"role_id": "role_cloud_devops", "title": "DevOps Engineer", "category": "Cloud & Infrastructure", "description": "Automates how software is built, tested and released, and keeps it running: CI/CD pipelines, containers, infrastructure as code and monitoring.", "required_skills_count": 14, "first_job_titles": ["Junior DevOps Engineer", "Associate DevOps Engineer", "Build and Release Engineer"], "months_min": 6, "months_max": 12, "related_roles": ["role_cloud_engineer", "role_devsecops_engineer", "role_mlops_engineer"], "leads_to": ["Senior DevOps Engineer", "Site Reliability Engineer", "Platform Engineering Lead"]},
  {"role_id": "role_data_scientist", "title": "Data Scientist", "category": "Data & Analytics", "description": "Extracts strategic insights from complex datasets using statistical modeling, machine learning, and interactive data visualization.", "required_skills_count": 15, "first_job_titles": ["Junior Data Scientist", "Associate Data Scientist", "Data Science Intern"], "months_min": 9, "months_max": 15, "related_roles": ["role_data_analyst", "role_ml_engineer", "role_bi_analyst"], "leads_to": ["Senior Data Scientist", "Lead Data Scientist", "Head of Data"]},
  {"role_id": "role_frontend_architect", "title": "Frontend Developer", "category": "Frontend Engineering", "description": "Builds the parts of websites and web apps people see and use: pages, forms and interactive screens that work well on every device.", "required_skills_count": 15, "first_job_titles": ["Junior Frontend Developer", "React Developer", "Associate Software Engineer (Frontend)"], "months_min": 4, "months_max": 9, "related_roles": ["role_fullstack_developer", "role_ui_ux_designer", "role_wordpress_developer"], "leads_to": ["Senior Frontend Engineer", "Frontend Architect", "Engineering Manager"]},
  {"role_id": "role_backend_engineer", "title": "Backend Engineer", "category": "Software Engineering", "description": "Designs and builds the server side of applications: APIs, databases, background jobs and the services they run on.", "required_skills_count": 14, "first_job_titles": ["Junior Backend Developer", "Associate Software Engineer", "Python Developer"], "months_min": 6, "months_max": 12, "related_roles": ["role_fullstack_developer", "role_cloud_devops", "role_database_administrator"], "leads_to": ["Senior Backend Engineer", "Software Architect", "Engineering Manager"]},
  {"role_id": "role_mobile_developer", "title": "Mobile App Developer", "category": "Mobile Development", "description": "Builds apps for Android and iOS phones, from screens and navigation to APIs, offline storage and app store releases.", "required_skills_count": 12, "first_job_titles": ["Junior Flutter Developer", "Junior Mobile App Developer", "React Native Developer"], "months_min": 6, "months_max": 10, "related_roles": ["role_android_developer", "role_ios_developer", "role_frontend_architect"], "leads_to": ["Senior Mobile Engineer", "Mobile Team Lead", "Mobile Architect"]},
  {"role_id": "role_data_analyst", "title": "Data Analyst", "category": "Data & Analytics", "description": "Turns business data into reports, dashboards and clear answers that help managers decide what to do next.", "required_skills_count": 12, "first_job_titles": ["Junior Data Analyst", "Reporting Analyst", "Data Analyst Intern"], "months_min": 4, "months_max": 8, "related_roles": ["role_bi_analyst", "role_data_scientist", "role_data_engineer"], "leads_to": ["Senior Data Analyst", "Analytics Manager", "Data Scientist"]},
  {"role_id": "role_cybersecurity_analyst", "title": "Cybersecurity Analyst", "category": "Security", "description": "Protects an organisation's systems and data: watches networks for attacks, investigates security incidents, tests systems for weaknesses (penetration testing) and checks that data is encrypted and access is controlled.", "required_skills_count": 12, "first_job_titles": ["SOC Analyst (Tier 1)", "Junior Security Analyst", "Information Security Associate"], "months_min": 9, "months_max": 15, "related_roles": ["role_network_engineer", "role_devsecops_engineer", "role_it_support"], "leads_to": ["Senior Security Analyst", "Security Engineer", "Security Operations Manager"]},
  {"role_id": "role_data_engineer", "title": "Data Engineer", "category": "Data & Analytics", "description": "Builds and runs the pipelines that collect, clean and store data so analysts and data scientists can use it.", "required_skills_count": 13, "first_job_titles": ["Junior Data Engineer", "ETL Developer", "Associate Data Engineer"], "months_min": 8, "months_max": 14, "related_roles": ["role_data_analyst", "role_database_administrator", "role_mlops_engineer"], "leads_to": ["Senior Data Engineer", "Data Architect", "Data Platform Lead"]},
  {"role_id": "role_fullstack_developer", "title": "Full Stack Developer", "category": "Software Engineering", "description": "Builds complete web apps, from the screens people use to the server and database behind them.", "required_skills_count": 15, "first_job_titles": ["Junior Full Stack Developer", "MERN Stack Developer", "Associate Software Engineer"], "months_min": 6, "months_max": 12, "related_roles": ["role_frontend_architect", "role_backend_engineer", "role_fullstack_ai"], "leads_to": ["Senior Full Stack Engineer", "Tech Lead", "Engineering Manager"]},
  {"role_id": "role_ai_engineer", "title": "AI Engineer", "category": "Artificial Intelligence", "description": "Builds products on large language models: chat assistants, document search (RAG) and AI agents that call tools, tested so their answers can be trusted.", "required_skills_count": 15, "first_job_titles": ["Junior AI Engineer", "LLM Application Developer", "AI Developer Intern"], "months_min": 6, "months_max": 12, "related_roles": ["role_fullstack_ai", "role_ml_engineer", "role_mlops_engineer"], "leads_to": ["Senior AI Engineer", "AI Architect", "Head of AI"]},
  {"role_id": "role_mlops_engineer", "title": "MLOps Engineer", "category": "Artificial Intelligence", "description": "Takes machine learning models from a notebook to production and keeps them working: pipelines, deployment, monitoring and retraining.", "required_skills_count": 15, "first_job_titles": ["Junior MLOps Engineer", "Junior ML Platform Engineer", "Associate DevOps Engineer (ML)"], "months_min": 10, "months_max": 16, "related_roles": ["role_ml_engineer", "role_cloud_devops", "role_ai_engineer"], "leads_to": ["Senior MLOps Engineer", "ML Platform Lead", "ML Infrastructure Architect"]},
  {"role_id": "role_bi_analyst", "title": "BI Analyst", "category": "Data & Analytics", "description": "Turns company data into the dashboards and reports managers use every week, and keeps the numbers consistent across teams.", "required_skills_count": 14, "first_job_titles": ["Junior BI Analyst", "Power BI Developer", "Reporting Analyst"], "months_min": 4, "months_max": 8, "related_roles": ["role_data_analyst", "role_data_engineer", "role_product_manager"], "leads_to": ["Senior BI Analyst", "BI Architect", "Analytics Manager"]},
  {"role_id": "role_cloud_engineer", "title": "Cloud Engineer", "category": "Cloud & Infrastructure", "description": "Sets up and runs company systems on AWS or Azure: servers, networks, storage, access and costs, mostly written as code.", "required_skills_count": 15, "first_job_titles": ["Junior Cloud Engineer", "Cloud Support Associate", "Associate Cloud Administrator"], "months_min": 6, "months_max": 12, "related_roles": ["role_cloud_devops", "role_devsecops_engineer", "role_network_engineer"], "leads_to": ["Senior Cloud Engineer", "Cloud Architect", "Head of Infrastructure"]},
  {"role_id": "role_devsecops_engineer", "title": "DevSecOps Engineer", "category": "Security", "description": "Builds security into the way software is built and shipped: code, containers and cloud settings are checked automatically before anything reaches users.", "required_skills_count": 15, "first_job_titles": ["Junior DevSecOps Engineer", "Application Security Associate", "Junior DevOps Engineer (Security)"], "months_min": 12, "months_max": 18, "related_roles": ["role_cloud_devops", "role_cybersecurity_analyst", "role_cloud_engineer"], "leads_to": ["Senior DevSecOps Engineer", "Security Architect", "Head of Application Security"]},
  {"role_id": "role_network_engineer", "title": "Network Engineer", "category": "IT & Networking", "description": "Designs and looks after the networks offices and data centres run on: routers, switches, firewalls, Wi-Fi and VPNs.", "required_skills_count": 13, "first_job_titles": ["Junior Network Engineer", "Network Support Engineer", "NOC Engineer"], "months_min": 6, "months_max": 12, "related_roles": ["role_it_support", "role_cybersecurity_analyst", "role_cloud_engineer"], "leads_to": ["Senior Network Engineer", "Network Architect", "IT Infrastructure Manager"]},
  {"role_id": "role_it_support", "title": "IT Support / System Administrator", "category": "IT & Networking", "description": "Keeps a company's computers, accounts and servers working: helps staff with problems, manages users and email, and looks after updates and backups.", "required_skills_count": 14, "first_job_titles": ["IT Support Officer", "Help Desk Technician", "Junior System Administrator"], "months_min": 3, "months_max": 6, "related_roles": ["role_network_engineer", "role_cloud_engineer", "role_cybersecurity_analyst"], "leads_to": ["System Administrator", "IT Manager", "Infrastructure Engineer"]},
  {"role_id": "role_database_administrator", "title": "Database Administrator", "category": "Data & Analytics", "description": "Keeps databases fast, safe and backed up: installs and tunes them, controls who can see what, and restores data when something goes wrong.", "required_skills_count": 14, "first_job_titles": ["Junior Database Administrator", "Database Support Engineer", "SQL Developer"], "months_min": 6, "months_max": 12, "related_roles": ["role_data_engineer", "role_backend_engineer", "role_it_support"], "leads_to": ["Senior DBA", "Database Architect", "Data Platform Manager"]},
  {"role_id": "role_qa_engineer", "title": "QA / SQA Engineer", "category": "Software Engineering", "description": "Finds problems before users do: writes test cases, tests apps by hand and automates the checks that run on every change.", "required_skills_count": 15, "first_job_titles": ["SQA Engineer", "Junior QA Engineer", "Associate Test Engineer"], "months_min": 3, "months_max": 8, "related_roles": ["role_fullstack_developer", "role_backend_engineer", "role_cloud_devops"], "leads_to": ["Senior QA Engineer", "QA Automation Lead", "QA Manager"]},
  {"role_id": "role_android_developer", "title": "Android Developer", "category": "Mobile Development", "description": "Builds apps for Android phones in Kotlin: the screens, saving data on the phone and talking to servers.", "required_skills_count": 12, "first_job_titles": ["Junior Android Developer", "Associate Android Engineer", "Android Developer Intern"], "months_min": 6, "months_max": 10, "related_roles": ["role_mobile_developer", "role_ios_developer", "role_backend_engineer"], "leads_to": ["Senior Android Engineer", "Mobile Team Lead", "Mobile Architect"]},
  {"role_id": "role_ios_developer", "title": "iOS Developer", "category": "Mobile Development", "description": "Builds apps for iPhone and iPad in Swift: the screens, saving data on the device and talking to servers.", "required_skills_count": 12, "first_job_titles": ["Junior iOS Developer", "Associate iOS Engineer", "iOS Developer Intern"], "months_min": 6, "months_max": 10, "related_roles": ["role_mobile_developer", "role_android_developer", "role_ui_ux_designer"], "leads_to": ["Senior iOS Engineer", "Mobile Team Lead", "Mobile Architect"]},
  {"role_id": "role_game_developer", "title": "Game Developer", "category": "Games", "description": "Programs games: movement, physics, levels, menus and how the game feels, usually in Unity (C#) or Unreal Engine (C++).", "required_skills_count": 13, "first_job_titles": ["Junior Game Developer", "Unity Developer", "Junior Game Programmer"], "months_min": 8, "months_max": 14, "related_roles": ["role_mobile_developer", "role_ui_ux_designer", "role_fullstack_developer"], "leads_to": ["Senior Game Developer", "Lead Game Programmer", "Technical Director"]},
  {"role_id": "role_ui_ux_designer", "title": "UI/UX Designer", "category": "Design", "description": "Plans and designs how apps and websites look and work: talks to users, sketches flows, builds clickable prototypes in Figma and tests them.", "required_skills_count": 14, "first_job_titles": ["Junior UI/UX Designer", "Junior Product Designer", "UX Design Intern"], "months_min": 4, "months_max": 9, "related_roles": ["role_frontend_architect", "role_product_manager", "role_technical_writer"], "leads_to": ["Senior Product Designer", "Design Lead", "Head of Design"]},
  {"role_id": "role_product_manager", "title": "Product Manager", "category": "Product & Business", "description": "Decides what a software team builds next and why: talks to users, writes clear requirements, sets priorities and checks the results with data.", "required_skills_count": 15, "first_job_titles": ["Associate Product Manager", "Junior Product Owner", "Business Analyst"], "months_min": 6, "months_max": 12, "related_roles": ["role_ui_ux_designer", "role_bi_analyst", "role_qa_engineer"], "leads_to": ["Senior Product Manager", "Group Product Manager", "Head of Product"]},
  {"role_id": "role_technical_writer", "title": "Technical Writer", "category": "Product & Business", "description": "Writes the guides, API references and help pages that explain software clearly, working closely with developers.", "required_skills_count": 13, "first_job_titles": ["Junior Technical Writer", "Documentation Specialist", "Software Content Developer"], "months_min": 3, "months_max": 6, "related_roles": ["role_ui_ux_designer", "role_product_manager", "role_qa_engineer"], "leads_to": ["Senior Technical Writer", "Documentation Lead", "Developer Advocate"]},
  {"role_id": "role_blockchain_developer", "title": "Blockchain Developer", "category": "Software Engineering", "description": "Writes smart contracts and the apps around them on blockchains such as Ethereum, with a strong focus on security because mistakes are public and costly.", "required_skills_count": 14, "first_job_titles": ["Junior Blockchain Developer", "Junior Smart Contract Developer", "Web3 Developer"], "months_min": 9, "months_max": 15, "related_roles": ["role_fullstack_developer", "role_backend_engineer", "role_cybersecurity_analyst"], "leads_to": ["Senior Blockchain Engineer", "Smart Contract Auditor", "Blockchain Architect"]},
  {"role_id": "role_wordpress_developer", "title": "WordPress / Shopify Developer", "category": "Web Development", "description": "Builds and customises websites and online shops on WordPress and Shopify for clients, a large freelance market in Pakistan.", "required_skills_count": 15, "first_job_titles": ["WordPress Developer", "Shopify Developer", "Junior Web Developer"], "months_min": 3, "months_max": 6, "related_roles": ["role_frontend_architect", "role_fullstack_developer", "role_ui_ux_designer"], "leads_to": ["Senior WordPress Developer", "E-commerce Consultant", "Web Agency Owner"]},
  {"role_id": "role_embedded_engineer", "title": "Embedded / IoT Engineer", "category": "Hardware & IoT", "description": "Programs the small computers inside devices (microcontrollers) and connects them to the internet: sensors, motors, firmware and data sent to the cloud.", "required_skills_count": 15, "first_job_titles": ["Junior Embedded Engineer", "Junior Firmware Engineer", "IoT Developer"], "months_min": 9, "months_max": 15, "related_roles": ["role_network_engineer", "role_backend_engineer", "role_cloud_engineer"], "leads_to": ["Senior Embedded Engineer", "Embedded Systems Architect", "Hardware Engineering Lead"]},
];

export const MOCK_SKILL_GAP_REPORT: SkillGapReport = {
  report_id: 'sg_rep_01',
  profile_id: 'prof_demo_01',
  role_id: 'role_fullstack_ai',
  role_title: 'Full-Stack AI Engineer',
  created_at: new Date().toISOString(),
  market_data_used: true,
  market_data: { role_post_count: 92, sample_data: true, period_start: '2025-12-06', period_end: '2026-11-18' },
  config_version: '2026.1-standard',
  summary: {
    total_required: 12,
    matched_count: 6,
    partial_count: 2,
    missing_count: 4,
    match_percentage: 67,
  },
  items: [
    // High Priority Missing / Partial first (FR-27, FR-31)
    {
      item_id: 'item_1',
      report_id: 'sg_rep_01',
      skill_id: 'sk_vector_db',
      skill_name: 'Vector Databases (Pinecone / Qdrant / Chroma)',
      category: 'data',
      status: 'missing',
      similarity: 0.12,
      importance: 'high',
      priority_score: 0.94,
      priority: 'high',
      posting_frequency: 0.78,
    },
    {
      item_id: 'item_2',
      report_id: 'sg_rep_01',
      skill_id: 'sk_llm_orch',
      skill_name: 'LLM Orchestration (LangChain / LlamaIndex)',
      category: 'ai_ml',
      status: 'partial',
      similarity: 0.75,
      matched_with_skill: 'LangChain (found in projects)',
      importance: 'high',
      priority_score: 0.88,
      priority: 'high',
      posting_frequency: 0.85,
    },
    {
      item_id: 'item_3',
      report_id: 'sg_rep_01',
      skill_id: 'sk_k8s',
      skill_name: 'Kubernetes Container Orchestration',
      category: 'devops',
      status: 'missing',
      similarity: 0.35,
      importance: 'medium',
      priority_score: 0.72,
      priority: 'medium',
      posting_frequency: 0.62,
    },
    {
      item_id: 'item_4',
      report_id: 'sg_rep_01',
      skill_id: 'sk_graphql',
      skill_name: 'GraphQL & Realtime APIs',
      category: 'backend',
      status: 'missing',
      similarity: 0.28,
      importance: 'medium',
      priority_score: 0.65,
      priority: 'medium',
      posting_frequency: 0.54,
    },
    {
      item_id: 'item_5',
      report_id: 'sg_rep_01',
      skill_id: 'sk_testing',
      skill_name: 'Automated E2E Testing (Playwright / Jest)',
      category: 'frontend',
      status: 'partial',
      similarity: 0.68,
      matched_with_skill: 'Unit Testing Basics',
      importance: 'medium',
      priority_score: 0.60,
      priority: 'medium',
      posting_frequency: 0.58,
    },
    {
      item_id: 'item_6',
      report_id: 'sg_rep_01',
      skill_id: 'sk_ci_cd',
      skill_name: 'GitHub Actions / CI-CD Automation',
      category: 'devops',
      status: 'missing',
      similarity: 0.22,
      importance: 'low',
      priority_score: 0.45,
      priority: 'low',
      posting_frequency: 0.48,
    },
    // Matched skills
    {
      item_id: 'item_7',
      report_id: 'sg_rep_01',
      skill_id: 'sk_python',
      skill_name: 'Python 3',
      category: 'backend',
      status: 'matched',
      similarity: 1.0,
      importance: 'high',
      priority_score: 0.1,
      priority: 'low',
      posting_frequency: 0.96,
    },
    {
      item_id: 'item_8',
      report_id: 'sg_rep_01',
      skill_id: 'sk_react',
      skill_name: 'React.js & State Management',
      category: 'frontend',
      status: 'matched',
      similarity: 0.98,
      importance: 'high',
      priority_score: 0.1,
      priority: 'low',
      posting_frequency: 0.92,
    },
    {
      item_id: 'item_9',
      report_id: 'sg_rep_01',
      skill_id: 'sk_fastapi',
      skill_name: 'FastAPI REST Architecture',
      category: 'backend',
      status: 'matched',
      similarity: 1.0,
      importance: 'high',
      priority_score: 0.1,
      priority: 'low',
      posting_frequency: 0.81,
    },
    {
      item_id: 'item_10',
      report_id: 'sg_rep_01',
      skill_id: 'sk_postgres',
      skill_name: 'PostgreSQL Relational DB',
      category: 'data',
      status: 'matched',
      similarity: 0.96,
      importance: 'medium',
      priority_score: 0.1,
      priority: 'low',
      posting_frequency: 0.74,
    },
    {
      item_id: 'item_11',
      report_id: 'sg_rep_01',
      skill_id: 'sk_docker',
      skill_name: 'Docker Containerization',
      category: 'devops',
      status: 'matched',
      similarity: 0.95,
      importance: 'medium',
      priority_score: 0.1,
      priority: 'low',
      posting_frequency: 0.71,
    },
    {
      item_id: 'item_12',
      report_id: 'sg_rep_01',
      skill_id: 'sk_ts',
      skill_name: 'TypeScript',
      category: 'frontend',
      status: 'matched',
      similarity: 0.94,
      importance: 'high',
      priority_score: 0.1,
      priority: 'low',
      posting_frequency: 0.89,
    },
  ],
  // Separate job market observations per FR-29
  market_insights: [
    {
      skill_name: 'Vector Database Indexing (HNSW / Cosine)',
      demand_level: 'rising',
      growth_trend: '+68% over past 12 months',
      note: 'Frequently requested in AI engineer postings alongside RAG architectures, though rarely listed in standard university curricula.',
      frequency_percent: 74,
    },
    {
      skill_name: 'Model Context Protocol (MCP)',
      demand_level: 'rising',
      growth_trend: 'Emerging technology (2025/2026)',
      note: 'Rapidly growing specification for connecting LLMs with external tools and private databases.',
      frequency_percent: 42,
    },
    {
      skill_name: 'LangSmith / OpenTelemetry Tracing',
      demand_level: 'high',
      growth_trend: '+38% YoY',
      note: 'Companies running LLMs in production prioritize observability and token cost profiling.',
      frequency_percent: 58,
    },
  ],
};

export const MOCK_RECOMMENDATION_RUN: RecommendationRun = {
  run_id: 'rec_run_01',
  profile_id: 'prof_demo_01',
  created_at: new Date().toISOString(),
  weights_used: {
    skill_match: 0.40,
    semantic: 0.30,
    market_demand: 0.20,
    interest: 0.10,
  },
  factors_used: ['skill_match', 'semantic', 'market_demand', 'interest'],
  rebalanced_note: 'All 4 factors active with baseline weights.',
};

// Example recommendations in the same shape as the server's (Phase E5): the final score is the sum of the
// factor points, using the default weights 40 / 30 / 20 / 10.
const exampleRecommendation = (
  n: number,
  role: { role_id: string; role_title: string; category: string; required_skills: string[] },
  scores: { skill_match: number; semantic: number; market_demand: number; interest: number },
  have: string[],
  learn: string[],
  postCount: number
): CareerRecommendation => {
  const w = MOCK_RECOMMENDATION_RUN.weights_used;
  const contributions = {
    skill_match: Math.round(w.skill_match * scores.skill_match * 10) / 10,
    semantic: Math.round(w.semantic * scores.semantic * 10) / 10,
    market_demand: Math.round(w.market_demand * scores.market_demand * 10) / 10,
    interest: Math.round(w.interest * scores.interest * 10) / 10,
  };
  const final = Math.round((contributions.skill_match + contributions.semantic + contributions.market_demand + contributions.interest) * 10) / 10;
  return {
    recommendation_id: `rec_${n}`,
    run_id: MOCK_RECOMMENDATION_RUN.run_id,
    role_id: role.role_id,
    role_title: role.role_title,
    category: role.category,
    rank: n,
    final_score: final,
    skill_match_score: scores.skill_match,
    semantic_score: scores.semantic,
    demand_score: scores.market_demand,
    interest_score: scores.interest,
    explanation:
      `You already have ${have.length} of the skills ${role.role_title} asks for, including ${have.slice(0, 3).join(', ')}. ` +
      `The main skills to learn are ${learn.join(', ')}. It appears in ${postCount} sample job posts.`,
    top_matching_skills: have,
    key_missing_skills: learn,
    contributions,
    required_skills: role.required_skills,
    post_count: postCount,
    sample_data: true,
  };
};

export const MOCK_RECOMMENDATIONS: CareerRecommendation[] = [
  exampleRecommendation(1,
    { role_id: 'role_fullstack_ai', role_title: 'Full-Stack AI Engineer', category: 'Software Engineering',
      required_skills: ['FastAPI', 'Large Language Models', 'Python', 'React', 'REST APIs', 'TypeScript'] },
    { skill_match: 82, semantic: 91, market_demand: 94, interest: 95 },
    ['Python', 'React', 'FastAPI', 'NLP', 'Docker'], ['Vector Databases', 'LangChain', 'Kubernetes'], 92),
  exampleRecommendation(2,
    { role_id: 'role_ml_engineer', role_title: 'Machine Learning Engineer', category: 'Artificial Intelligence',
      required_skills: ['Deep Learning', 'Machine Learning', 'Python', 'PyTorch', 'SQL'] },
    { skill_match: 71, semantic: 84, market_demand: 88, interest: 85 },
    ['Python', 'NLP', 'PostgreSQL', 'Docker'], ['PyTorch', 'MLOps', 'Model Monitoring'], 92),
  exampleRecommendation(3,
    { role_id: 'role_frontend_architect', role_title: 'Frontend Developer', category: 'Frontend Engineering',
      required_skills: ['CSS', 'JavaScript', 'React', 'TypeScript', 'Web Performance'] },
    { skill_match: 76, semantic: 70, market_demand: 81, interest: 65 },
    ['React', 'TypeScript', 'Responsive Design', 'Webpack'], ['Design Systems', 'Micro-frontends', 'Web Performance'], 92),
  exampleRecommendation(4,
    { role_id: 'role_cloud_devops', role_title: 'DevOps Engineer', category: 'Cloud & Infrastructure',
      required_skills: ['AWS', 'CI/CD', 'Docker', 'Kubernetes', 'Linux', 'Terraform'] },
    { skill_match: 55, semantic: 68, market_demand: 85, interest: 60 },
    ['Docker', 'Linux', 'PostgreSQL'], ['Kubernetes', 'Terraform', 'AWS'], 92),
];
export const MOCK_LEARNING_PATH: LearningPath = {
  path_id: 'lp_01',
  profile_id: 'prof_demo_01',
  role_id: 'role_fullstack_ai',
  role_title: 'Full-Stack AI Engineer',
  report_id: 'sg_rep_01',
  created_at: new Date().toISOString(),
  total_estimated_weeks: 10,
  steps: [
    {
      step_id: 'step_1',
      path_id: 'lp_01',
      skill_id: 'sk_vector_db',
      skill_name: 'Vector Embeddings & Vector Databases',
      step_order: 1,
      reason: 'Essential prerequisite for scalable Retrieval-Augmented Generation (RAG) and semantic search.',
      added_as_prerequisite: false,
      estimated_duration_weeks: 2,
      resources: [
        {
          resource_id: 'res_1',
          title: 'DeepLearning.AI: Vector Databases from Embeddings to Applications',
          description: 'Hands-on course exploring embedding distance metrics, vector indexing (HNSW, IVF), and production queries with Chroma and Pinecone.',
          url: 'https://www.deeplearning.ai/short-courses/vector-databases-embeddings-applications/',
          resource_type: 'course',
          source: 'DeepLearning.AI',
          topics: ['Vector Databases', 'Embeddings', 'Pinecone', 'HNSW'],
          estimated_hours: 6,
          relevance_score: 0.94,
        },
        {
          resource_id: 'res_2',
          title: 'Qdrant Official Documentation & Architectural Cookbook',
          description: 'Detailed architecture guide covering payload filtering, quantization, and high-concurrency vector clustering.',
          url: 'https://qdrant.tech/documentation/',
          resource_type: 'documentation',
          source: 'Qdrant',
          topics: ['Vector Search', 'Rust Engine', 'Quantization'],
          estimated_hours: 4,
          relevance_score: 0.89,
        },
      ],
    },
    {
      step_id: 'step_2',
      path_id: 'lp_01',
      skill_id: 'sk_llm_orch_adv',
      skill_name: 'Advanced LLM Orchestration & Evaluation',
      step_order: 2,
      reason: 'Builds upon vector database retrieval to structure multi-agent workflows, tool routing, and automated evaluation.',
      added_as_prerequisite: true,
      prerequisite_for: 'Autonomous AI Agents',
      estimated_duration_weeks: 3,
      resources: [
        {
          resource_id: 'res_3',
          title: 'LangChain & LangGraph: Stateful Multi-Agent Applications',
          description: 'Master cyclical agent graphs, human-in-the-loop validation, and memory persistence in generative applications.',
          url: 'https://academy.langchain.com/',
          resource_type: 'course',
          source: 'LangChain Academy',
          topics: ['LangGraph', 'Agents', 'Evaluation', 'State Machines'],
          estimated_hours: 12,
          relevance_score: 0.96,
        },
      ],
    },
    {
      step_id: 'step_3',
      path_id: 'lp_01',
      skill_id: 'sk_k8s',
      skill_name: 'Kubernetes Container Orchestration',
      step_order: 3,
      reason: 'Production deployment standard for distributed services and high-memory inference workers.',
      added_as_prerequisite: false,
      estimated_duration_weeks: 3,
      resources: [
        {
          resource_id: 'res_4',
          title: 'Kubernetes: Up and Running (Dive into Container Orchestration)',
          description: 'Comprehensive guide to pods, services, ingress controllers, config maps, and rolling deployments.',
          url: 'https://kubernetes.io/docs/tutorials/',
          resource_type: 'tutorial',
          source: 'Kubernetes Documentation',
          topics: ['Containers', 'Kubernetes', 'Ingress', 'Deployments'],
          estimated_hours: 14,
          relevance_score: 0.87,
        },
      ],
    },
    {
      step_id: 'step_4',
      path_id: 'lp_01',
      skill_id: 'sk_eval_benchmark',
      skill_name: 'LLM Benchmarking & Automated Guardrails',
      step_order: 4,
      reason: 'Ensures model safety, token budget control, and systematic regression testing before deployment.',
      added_as_prerequisite: false,
      estimated_duration_weeks: 2,
      no_resources_found: false,
      resources: [
        {
          resource_id: 'res_5',
          title: 'Ragas: Automated Evaluation of Retrieval-Augmented Systems',
          description: 'Metrics for faithfulness, answer relevance, context precision, and context recall.',
          url: 'https://docs.ragas.io/',
          resource_type: 'documentation',
          source: 'Ragas Documentation',
          topics: ['RAG Evaluation', 'Hallucination Detection'],
          estimated_hours: 5,
          relevance_score: 0.91,
        },
      ],
    },
  ],
};

export const MOCK_PORTFOLIO_GUIDANCE: PortfolioGuidance = {
  guidance_id: 'pg_01',
  profile_id: 'prof_demo_01',
  career_goal: 'Full-Stack AI Engineer',
  sections: [
    {
      name: 'Hero & Mission Statement',
      description: 'Concise value proposition positioning you at the intersection of production software engineering and practical AI solutions.',
      importance: 'must-have',
    },
    {
      name: 'Flagship AI Engineering Projects',
      description: 'Deep dives showcasing architecture diagrams, live demo URLs, GitHub repositories, and quantitative results.',
      importance: 'must-have',
    },
    {
      name: 'Technical Competency Matrix',
      description: 'Visual grouping of core stack: Languages (Python, TS), Frameworks (React, FastAPI), AI Tools (Vector DBs, spaCy, LangChain), and Cloud/DevOps (Docker, PostgreSQL).',
      importance: 'must-have',
    },
    {
      name: 'Interactive Live Demos',
      description: 'Embedded sandbox or direct links where recruiters and engineers can test your models in real time.',
      importance: 'recommended',
    },
    {
      name: 'Technical Writing & Architecture Notes',
      description: 'Short technical post explaining an engineering challenge you solved (e.g. optimizing RAG latency or cosine matching algorithms).',
      importance: 'optional',
    },
  ],
  content_suggestions: {
    hero_statement: 'Full-Stack Software Engineer building intelligent, low-latency AI applications with modern React frontends and scalable Python backends.',
    elevator_pitch: 'Bridging the gap between machine learning models and intuitive user experiences. Specializing in RAG pipelines, NLP analysis engines, and robust cloud microservices.',
    skills_highlighted: ['Python', 'React.js', 'FastAPI', 'Sentence Transformers', 'PostgreSQL', 'Docker', 'TypeScript'],
    projects: [
      {
        project_title: 'SkillForge AI: Career & Skill Intelligence Platform',
        tagline: 'End-to-End Skill Gap Analyzer & Learning Roadmap Generator',
        priority: 'primary',
        recommended_format: 'Case Study with Architecture Diagram & Interactive Demo',
        bullet_points: [
          'Implemented NLP resume extraction and fuzzy matching dictionary with 95% normalization accuracy.',
          'Built responsive Plotly analytics and dynamic roadmap rendering with prerequisite dependency resolution.',
          'Engineered session-based anonymous profile architecture with sub-200ms API latency on FastAPI and PostgreSQL.',
        ],
        technologies_to_highlight: ['Python', 'FastAPI', 'React 19', 'Plotly.js', 'PostgreSQL', 'Sentence Transformers'],
      },
      {
        project_title: 'Smart Health Triage Chatbot',
        tagline: 'Vector-Indexed Medical Intake Assistant',
        priority: 'secondary',
        recommended_format: 'Demo Video + Architecture Walkthrough',
        bullet_points: [
          'Engineered vector search retrieval pipeline reducing triage query latency by 45%.',
          'Enforced automated safety guardrails preventing hallucinated medical dosages.',
        ],
        technologies_to_highlight: ['Python', 'LangChain', 'ChromaDB', 'Docker'],
      },
    ],
  },
  design_suggestions: {
    color_palette: {
      primary: '#245F73', // Deep Teal
      secondary: '#317c95', // Petroleum Cyan
      accent: '#10b981', // Emerald
      background: '#F2F0EF', // Warm Mist / Off-White
      rationale: 'Balanced two-color foundation featuring deep petroleum teal (#245F73) as the commanding brand accent alongside warm off-white (#F2F0EF) for clean, high-readability interfaces.',
    },
    typography: {
      heading_font: 'Plus Jakarta Sans (Bold / SemiBold)',
      body_font: 'Inter / Plus Jakarta Sans (Regular)',
      style_tone: 'Crisp, contemporary, confident technical authority.',
    },
    layout_structure: 'Bento Grid + Sticky Sidebar navigation for desktop, with high-impact hero metrics banner.',
  },
  visual_reference: {
    layout_type: 'bento',
    generation_status: 'generated',
    color_swatches: ['#245F73', '#317c95', '#F2F0EF', '#13323d', '#10b981'],
    desktop_wireframe_url: 'bento_ai_portfolio_wireframe.png',
  },
  created_at: new Date().toISOString(),
};

export const MOCK_MARKET_OVERVIEW: MarketOverviewData = {
  roles_demand: [
    { role_id: 'role_fullstack_ai', role_title: 'Full-Stack AI Engineer', openings: 4820, growth_rate: 34.2 },
    { role_id: 'role_ml_engineer', role_title: 'Machine Learning Engineer', openings: 5930, growth_rate: 28.5 },
    { role_id: 'role_cloud_devops', role_title: 'DevOps Engineer', openings: 7120, growth_rate: 19.4 },
    { role_id: 'role_data_scientist', role_title: 'Data Scientist', openings: 5410, growth_rate: 14.1 },
    { role_id: 'role_frontend_architect', role_title: 'Frontend Developer', openings: 4320, growth_rate: 11.8 },
  ],
  top_skills: [
    { skill_name: 'Python', frequency: 78, category: 'backend' },
    { skill_name: 'SQL / PostgreSQL', frequency: 72, category: 'data' },
    { skill_name: 'Docker & Containers', frequency: 65, category: 'devops' },
    { skill_name: 'React.js', frequency: 61, category: 'frontend' },
    { skill_name: 'TypeScript', frequency: 58, category: 'frontend' },
    { skill_name: 'AWS / Cloud Architecture', frequency: 54, category: 'cloud' },
    { skill_name: 'Vector Search / LLMs', frequency: 46, category: 'ai_ml' },
    { skill_name: 'Kubernetes', frequency: 43, category: 'devops' },
    { skill_name: 'FastAPI', frequency: 39, category: 'backend' },
  ],
  data_limitation_notice: {
    sources: ['Public Tech Job Aggregates (2025-2026)', 'Permitted Academic Datasets', 'Industry Skill Registers'],
    period_covered: 'Q1 2025 to Q1 2026',
    total_records: 48920,
    minimum_threshold_applied: 50,
  },
};

export const MOCK_MARKET_TRENDS: MarketTrendPoint[] = [
  { date: '2025-Q1', role_id: 'role_fullstack_ai', role_title: 'Full-Stack AI', index_value: 100, postings: 2800 },
  { date: '2025-Q2', role_id: 'role_fullstack_ai', role_title: 'Full-Stack AI', index_value: 114, postings: 3200 },
  { date: '2025-Q3', role_id: 'role_fullstack_ai', role_title: 'Full-Stack AI', index_value: 129, postings: 3620 },
  { date: '2025-Q4', role_id: 'role_fullstack_ai', role_title: 'Full-Stack AI', index_value: 148, postings: 4150 },
  { date: '2026-Q1', role_id: 'role_fullstack_ai', role_title: 'Full-Stack AI', index_value: 172, postings: 4820 },

  { date: '2025-Q1', role_id: 'role_ml_engineer', role_title: 'ML Engineer', index_value: 100, postings: 4600 },
  { date: '2025-Q2', role_id: 'role_ml_engineer', role_title: 'ML Engineer', index_value: 108, postings: 4970 },
  { date: '2025-Q3', role_id: 'role_ml_engineer', role_title: 'ML Engineer', index_value: 118, postings: 5430 },
  { date: '2025-Q4', role_id: 'role_ml_engineer', role_title: 'ML Engineer', index_value: 124, postings: 5700 },
  { date: '2026-Q1', role_id: 'role_ml_engineer', role_title: 'ML Engineer', index_value: 129, postings: 5930 },

  { date: '2025-Q1', role_id: 'role_cloud_devops', role_title: 'DevOps & Cloud', index_value: 100, postings: 6000 },
  { date: '2025-Q2', role_id: 'role_cloud_devops', role_title: 'DevOps & Cloud', index_value: 105, postings: 6300 },
  { date: '2025-Q3', role_id: 'role_cloud_devops', role_title: 'DevOps & Cloud', index_value: 111, postings: 6660 },
  { date: '2025-Q4', role_id: 'role_cloud_devops', role_title: 'DevOps & Cloud', index_value: 115, postings: 6900 },
  { date: '2026-Q1', role_id: 'role_cloud_devops', role_title: 'DevOps & Cloud', index_value: 119, postings: 7120 },
];

export const MOCK_LOCATION_DATA: MarketLocationData[] = [
  { location: 'Remote / Global', total_openings: 18450, top_roles: ['Full-Stack AI', 'DevOps', 'Data Science'], top_skills: ['Python', 'React', 'Docker'], sample_size: 18450 },
  { location: 'North America (US/CA)', total_openings: 14200, top_roles: ['ML Engineer', 'Full-Stack AI', 'Cloud Architect'], top_skills: ['Python', 'AWS', 'Kubernetes'], sample_size: 14200 },
  { location: 'Europe (UK/DE/NL)', total_openings: 8900, top_roles: ['DevOps', 'Full-Stack AI', 'Data Scientist'], top_skills: ['TypeScript', 'Python', 'SQL'], sample_size: 8900 },
  { location: 'Asia Pacific (SG/IN/PK)', total_openings: 7370, top_roles: ['Full-Stack AI', 'Backend Engineer', 'MLOps'], top_skills: ['FastAPI', 'React', 'PostgreSQL'], sample_size: 7370 },
];

// ---------- Job board (plan Phase F2): made-up sample posts for example-data mode ----------
// `have` is filled in by getJobPosts from the example profile's confirmed skills.

export type MockPost = Omit<JobPostDetail, 'have_count' | 'skill_count' | 'skills'> & {
  skills: Array<{ skill_id: string; name: string }>;
  /** Skills under "Nice to have" (the gap report counts them as less important). */
  nice_ids: string[];
};

const post = (
  n: number,
  title: string,
  company: string,
  location: string,
  posted_at: string,
  role: [string, string] | null,
  experience: string,
  skills: Array<[string, string]>,
  nice: Array<[string, string]> = []
): MockPost => ({
  posting_id: `jp_example_${n}`,
  title,
  company,
  location,
  posted_at,
  role_id: role?.[0] ?? null,
  role_title: role?.[1] ?? null,
  experience,
  work_setup: location === 'Remote' ? 'Remote' : n % 2 ? 'Hybrid' : 'On-site',
  job_type: experience === 'Internship' ? 'Internship' : 'Full-time',
  salary_min: n % 3 ? (experience === 'Internship' ? 20000 : 90000 + n * 15000) : null,
  salary_max: n % 3 ? (experience === 'Internship' ? 30000 : 130000 + n * 20000) : null,
  sample_data: true,
  skills: [...skills, ...nice].map(([skill_id, name]) => ({ skill_id, name })),
  nice_ids: nice.map(([id]) => id),
  description:
    `${company} is hiring a ${title}. ${location === 'Remote' ? 'This is a fully remote role.' : `The role is based in our ${location} office.`}\n\n` +
    `What you will do:\n- Build and improve features with the team.\n- Review code and write short design notes.\n\n` +
    `Requirements:\n${skills.map(([, name]) => `- Experience with ${name}`).join('\n')}\n` +
    (nice.length ? `\nNice to have:\n${nice.map(([, name]) => `- ${name}`).join('\n')}\n` : '') +
    `\nWe offer health insurance and paid time off.`,
});

const FULLSTACK: [string, string] = ['role_fullstack_ai', 'Full-Stack AI Application Engineer'];
const BACKEND: [string, string] = ['role_backend_engineer', 'Backend Engineer'];
const FRONTEND: [string, string] = ['role_frontend_architect', 'Frontend Developer'];
const ML: [string, string] = ['role_ml_engineer', 'Machine Learning Engineer'];
const DEVOPS: [string, string] = ['role_cloud_devops', 'DevOps Engineer'];

export const MOCK_JOB_POSTS: MockPost[] = [
  post(1, 'AI Application Developer', 'Brightmoss Systems', 'Islamabad', '2026-11-28', FULLSTACK, '2+ years',
    [['sk_python', 'Python'], ['sk_fastapi', 'FastAPI'], ['sk_react', 'React'], ['sk_llm_orch', 'LLM Orchestration']],
    [['sk_vector_db', 'Vector Databases'], ['sk_docker', 'Docker']]),
  post(2, 'Junior Backend Developer', 'Tealfield Systems', 'Lahore', '2026-11-25', BACKEND, 'Entry level',
    [['sk_python', 'Python'], ['sk_postgres', 'PostgreSQL'], ['sk_docker', 'Docker']], [['sk_ci_cd', 'CI/CD']]),
  post(3, 'React Developer', 'Copperleaf Digital', 'Karachi', '2026-11-20', FRONTEND, '2+ years',
    [['sk_react', 'React'], ['sk_ts', 'TypeScript'], ['sk_testing', 'Playwright']], [['sk_graphql', 'GraphQL']]),
  post(4, 'Machine Learning Engineer', 'Northwind Labs', 'Remote', '2026-11-18', ML, '3+ years',
    [['sk_python', 'Python'], ['sk_nlp', 'Natural Language Processing'], ['sk_ml_ops', 'Model deployment']],
    [['sk_k8s', 'Kubernetes']]),
  post(5, 'Associate Software Engineer', 'Lakeview Software', 'Rawalpindi', '2026-11-12', FULLSTACK, 'Entry level',
    [['sk_python', 'Python'], ['sk_react', 'React'], ['sk_postgres', 'PostgreSQL']]),
  post(6, 'DevOps Engineer', 'Bluegate Cloud', 'Islamabad', '2026-11-05', DEVOPS, '2+ years',
    [['sk_docker', 'Docker'], ['sk_k8s', 'Kubernetes'], ['sk_ci_cd', 'CI/CD'], ['sk_aws', 'AWS']]),
  post(7, 'Python Backend Intern', 'Saltmarsh Tech', 'Lahore', '2026-10-30', BACKEND, 'Internship',
    [['sk_python', 'Python'], ['sk_fastapi', 'FastAPI']], [['sk_postgres', 'PostgreSQL']]),
  post(8, 'Senior Frontend Engineer', 'Oakridge Apps', 'Remote', '2026-10-22', FRONTEND, 'Senior, 4+ years',
    [['sk_react', 'React'], ['sk_ts', 'TypeScript'], ['sk_graphql', 'GraphQL'], ['sk_testing', 'Playwright']]),
];

// ---------- Phase F6: admin dashboard (example numbers) ----------
const exampleDay = (n: number) => new Date(Date.now() - (29 - n) * 86400000).toISOString().slice(0, 10);

export const MOCK_ADMIN_OVERVIEW: AdminOverview = {
  accounts: { total: 48, members: 19, guests: 29, admins: 1, new_last_7_days: 11, new_last_30_days: 48, active_last_7_days: 14 },
  resumes: { analysed: 41, profiles_with_resume: 33, failed: 2, average_score: 71.4, score_bands: { strong: 12, good: 17, needs_work: 12 } },
  activity: { skill_gap_reports: { career: 37, job_board: 22, pasted: 6 }, career_match_runs: 31, learning_plans: 18, skills_confirmed: 512 },
  daily: Array.from({ length: 30 }, (_, n) => ({ day: exampleDay(n), signups: [0, 1, 2, 1, 3, 2, 0][n % 7], resumes: [1, 0, 2, 3, 1, 2, 1][n % 7] })),
  top_careers: [
    { title: 'Full Stack Developer', count: 9 },
    { title: 'Data Analyst', count: 7 },
    { title: 'AI Engineer', count: 5 },
    { title: 'Frontend Developer', count: 4 },
    { title: 'QA / SQA Engineer', count: 3 },
  ],
  top_missing_skills: [
    { skill: 'Docker', count: 21 },
    { skill: 'Statistics', count: 17 },
    { skill: 'TypeScript', count: 15 },
    { skill: 'Power BI', count: 12 },
    { skill: 'System Design', count: 9 },
  ],
  data: {
    skills: 231, careers: 29, learning_resources: 359, job_posts: 2363, job_posts_unmapped: 35,
    job_sources: [{ name: 'SkillForge sample job posts (synthetic)', type: 'synthetic', posts: 2363 }], sample_job_data: true,
  },
  checks: [
    { key: 'careers_job_posts', label: 'Every career has enough job posts', ok: true, detail: 'All 29 careers have at least 30 posts.' },
    { key: 'unmapped_posts', label: 'Job posts are matched to a career', ok: true, detail: '35 of 2363 posts (1%) match no career title rule.' },
    { key: 'sample_data', label: 'Job data is real', ok: false, detail: 'All job posts are sample (made-up) data. Replace them with a real dataset before the final evaluation.' },
    { key: 'failed_resumes', label: 'Resume uploads are read', ok: false, detail: '2 uploaded resumes could not be read (scanned or damaged files).' },
    { key: 'old_guests', label: 'No old guest accounts', ok: true, detail: 'No guest account is older than 30 days without activity.' },
    { key: 'resources', label: 'Every career skill has learning resources', ok: true, detail: 'All 180 skills careers need have 2 or more resources.' },
  ],
};

export const MOCK_ADMIN_ACCOUNTS: AdminAccount[] = [
  { account_id: 'acc_ex_1', name: 'Ayesha Khan', email: 'ayesha@example.com', is_guest: false, is_admin: true, created_at: exampleDay(2), last_active: exampleDay(29), career_goal: 'Full Stack Developer', skills: 24, latest_score: 88 },
  { account_id: 'acc_ex_2', name: 'Guest', email: null, is_guest: true, is_admin: false, created_at: exampleDay(20), last_active: exampleDay(28), career_goal: 'Data Analyst', skills: 9, latest_score: 64 },
  { account_id: 'acc_ex_3', name: 'Bilal Ahmed', email: 'bilal@example.com', is_guest: false, is_admin: false, created_at: exampleDay(25), last_active: exampleDay(27), career_goal: '', skills: 0, latest_score: null },
];
