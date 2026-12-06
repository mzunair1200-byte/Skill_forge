/**
 * SkillForge AI - TypeScript Interfaces matching SRDS Tables 5.5–5.9 & API Specifications
 * 
 * Table 5.5: Profile & Resume Tables
 * Table 5.6: Skill Tables
 * Table 5.7: Career Role Tables
 * Table 5.8: Result Tables (Skill Gap, ATS Result)
 * Table 5.9: Recommendations, Learning Path, Portfolio Guidance, Market Tables
 */

// ==========================================
// 1. Profile & Resume Models (SRDS Table 5.5)
// ==========================================

/** A SkillForge account (FR-02). The password is never sent back. A guest has no email until they sign up. */
export interface Account {
  account_id: string;
  name: string;
  email: string | null;
  is_guest: boolean;
  /** Phase F6: can open the admin dashboard (set only with scripts/make_admin.py). */
  is_admin?: boolean;
  created_at: string;
}

// ---------- Phase F6: admin dashboard ----------
export interface AdminCheck {
  key: string;
  label: string;
  ok: boolean;
  detail: string;
}

export interface AdminOverview {
  accounts: { total: number; members: number; guests: number; admins: number; new_last_7_days: number; new_last_30_days: number; active_last_7_days: number };
  resumes: { analysed: number; profiles_with_resume: number; failed: number; average_score: number | null; score_bands: { strong: number; good: number; needs_work: number } };
  activity: { skill_gap_reports: { career: number; job_board: number; pasted: number }; career_match_runs: number; learning_plans: number; skills_confirmed: number };
  /** Last 30 days, oldest first. */
  daily: Array<{ day: string; signups: number; resumes: number }>;
  top_careers: Array<{ title: string; count: number }>;
  top_missing_skills: Array<{ skill: string; count: number }>;
  data: { skills: number; careers: number; learning_resources: number; job_posts: number; job_posts_unmapped: number; job_sources: Array<{ name: string; type: string; posts: number }>; sample_job_data: boolean };
  checks: AdminCheck[];
}

export interface AdminAccount {
  account_id: string;
  name: string;
  email: string | null;
  is_guest: boolean;
  is_admin: boolean;
  created_at: string;
  last_active: string | null;
  career_goal: string;
  skills: number;
  latest_score: number | null;
}

export interface AdminAccountList {
  items: AdminAccount[];
  total: number;
  page: number;
  page_size: number;
}

/** Returned by sign-up and login. Each account owns exactly one profile. */
export interface AuthResult {
  token: string;
  expires_at: string;
  account: Account;
  profile_id: string;
}

export interface MeResult {
  account: Account;
  profile_id: string;
}

export interface Profile {
  profile_id: string;
  account_id?: string;
  academic_background: string;
  career_goal: string;
  interests: string[];
  /** Phase E4: '' (not given) | student | fresh_graduate | 1_3_years | 3_plus_years */
  experience_level?: ExperienceLevel;
  preferred_industry?: string;
  created_at: string;
  updated_at: string;
}

export type ExperienceLevel = '' | 'student' | 'fresh_graduate' | '1_3_years' | '3_plus_years';

export interface ProfileEducation {
  education_id: string;
  profile_id: string;
  institution: string;
  degree: string;
  field: string;
  start_year?: number | null;
  end_year?: number | null;
  /** 'user' = added or edited by the user (Phase F4a): a new resume never replaces it. */
  source?: 'resume' | 'user';
}

export interface ProfileExperience {
  experience_id: string;
  profile_id: string;
  title: string;
  organization: string;
  type: 'job' | 'internship' | 'freelance' | 'research';
  start_date: string;
  end_date?: string | null;
  description: string;
  source?: 'resume' | 'user';
}

export interface ProfileProject {
  project_id: string;
  profile_id: string;
  title: string;
  description: string;
  link?: string;
  source: 'resume' | 'user';
  skills?: string[];
}

// ---------- Phase F4a: entries the user adds or edits ----------
export interface EntryTypes {
  education: ProfileEducation;
  experience: ProfileExperience;
  projects: ProfileProject;
}
export type EntryKind = keyof EntryTypes;
export const ENTRY_ID = { education: 'education_id', experience: 'experience_id', projects: 'project_id' } as const;
/** What the user sends: the entry without its id, owner and source. */
export type EntryInput<K extends EntryKind> = Omit<EntryTypes[K], (typeof ENTRY_ID)[K] | 'profile_id' | 'source'>;

export interface Resume {
  resume_id: string;
  profile_id: string;
  file_name: string;
  file_type: 'pdf' | 'docx';
  file_size: number;
  upload_date: string;
  processing_status: 'pending' | 'processing' | 'completed' | 'failed';
  extracted_text?: string;
}

// 5 criteria breakdown according to FR-16 and Section 5.6.3
export interface AtsCriteriaScores {
  section_availability: number; // 0-100
  contact_information: number;  // 0-100
  structure_formatting: number; // 0-100
  readability: number;          // 0-100
  skills_experience: number;    // 0-100
}

export interface AtsSuggestion {
  criterion: keyof AtsCriteriaScores;
  severity: 'high' | 'medium' | 'low';
  title: string;
  message: string;
}

export interface AtsResult {
  ats_id: string;
  resume_id: string;
  total_score: number; // 0-100
  criteria_scores: AtsCriteriaScores;
  suggestions: AtsSuggestion[];
  config_version: string;
  created_at?: string;
}

/** One real step of a resume analysis, with its real numbers (POST /resume/analysis `stages`). */
export type AnalysisStageKey = 'read' | 'sections' | 'extract' | 'match' | 'score' | 'save';

export interface AnalysisStage {
  key: AnalysisStageKey;
  label: string;
  ms: number;
  detail: string;
}

export interface AnalysisResult {
  ats_result: AtsResult;
  /** The profile's full skill list after merging. */
  extracted_skills: ProfileSkill[];
  stages: AnalysisStage[];
}

// ==========================================
// 2. Skill Models (SRDS Table 5.6)
// ==========================================

export interface Skill {
  skill_id: string;
  name: string;
  category: 'frontend' | 'backend' | 'data' | 'ai_ml' | 'devops' | 'soft_skills' | 'cloud' | 'mobile' | 'security' | 'other';
  description?: string;
}

export interface SkillAlias {
  alias_id: string;
  skill_id: string;
  alias_text: string;
}

export interface SkillPrerequisite {
  skill_id: string;
  prerequisite_skill_id: string;
  prerequisite_name?: string;
}

export interface ProfileSkill {
  profile_skill_id: string;
  profile_id: string;
  skill_id: string;
  skill_name: string;
  category?: string;
  source: 'resume' | 'user' | 'both';
  section_found?: 'skills' | 'experience' | 'projects' | 'education' | 'summary' | 'other';
  confidence: number; // 0.0 to 1.0
  confirmed_by_user: boolean;
  flagged_reason?: string; // Flagged if confidence is borderline (FR-15, UC-04)
}

// ==========================================
// 3. Career Role Models (SRDS Table 5.7)
// ==========================================

export interface CareerRole {
  role_id: string;
  title: string;
  category: string;
  description: string;
  required_skills_count?: number;
  /** Phase F3b career facts. Real first-job titles. */
  first_job_titles?: string[];
  /** Typical months of study to be ready for a first job, as a range. */
  months_min?: number | null;
  months_max?: number | null;
  /** Role ids of careers that are easy switches from this one. */
  related_roles?: string[];
  /** Senior roles this career grows into. */
  leads_to?: string[];
}

export interface RoleSkill {
  role_id: string;
  skill_id: string;
  skill_name: string;
  importance_level: 'required' | 'preferred' | 'bonus' | 'high' | 'medium' | 'low';
  posting_frequency: number; // Share of postings (0.0 to 1.0)
}

// ==========================================
// 4. Result Models (SRDS Table 5.8)
// ==========================================

export type SkillGapStatus = 'matched' | 'partial' | 'missing';
export type SkillPriority = 'high' | 'medium' | 'low';

export interface SkillGapItem {
  item_id: string;
  report_id: string;
  skill_id: string;
  skill_name: string;
  category?: string;
  status: SkillGapStatus;
  similarity: number; // 0.0 to 1.0 (exact match = 1.0, semantic match >= threshold)
  matched_with_skill?: string;
  importance: 'high' | 'medium' | 'low' | 'required' | 'preferred' | 'bonus';
  priority_score: number; // calculated from role importance & posting frequency
  priority: SkillPriority;
  posting_frequency?: number;
}

export interface MarketInsight {
  skill_name: string;
  demand_level: 'high' | 'rising' | 'moderate' | 'low';
  growth_trend: string; // e.g. "+24% YoY"
  note: string;
  frequency_percent: number;
  /** false = common in the role's posts but not on its skill list (FR-28): an observation, not a requirement. */
  in_role_profile?: boolean;
}

/** What a skill gap report's market numbers are based on (plan Phase E2). */
export interface MarketDataInfo {
  role_post_count: number;
  /** true = synthetic sample job data made for testing (always say so in the UI). */
  sample_data: boolean;
  period_start?: string;
  period_end?: string;
}

// ---------- Job board (plan Phase F2) ----------

export interface JobPostSkill {
  skill_id: string;
  name: string;
  /** The user has this skill (confirmed): the same rule as "You have it" in the gap report. */
  have: boolean;
}

export interface JobPost {
  posting_id: string;
  title: string;
  /** Made up for sample posts. */
  company: string;
  location: string;
  posted_at: string; // YYYY-MM-DD
  /** The SkillForge career this title belongs to, if any. */
  role_id?: string | null;
  role_title?: string | null;
  /** Plain words: "Entry level", "2+ years", "Not stated". */
  experience: string;
  /** Phase F5 job cards: "On-site" | "Hybrid" | "Remote" (missing when the post doesn't say). */
  work_setup?: string | null;
  /** "Full-time" | "Internship". */
  job_type?: string;
  /** Monthly pay in PKR (sample data: invented). Missing = the post says "Competitive". */
  salary_min?: number | null;
  salary_max?: number | null;
  /** Synthetic sample post (always say so). */
  sample_data: boolean;
  skills: JobPostSkill[];
  have_count: number;
  skill_count: number;
}

export interface JobPostDetail extends JobPost {
  description: string;
}

export type JobPostSort = 'match' | 'newest';

export interface JobPostQuery {
  q?: string;
  role_id?: string;
  city?: string;
  sort?: JobPostSort;
  page?: number;
  page_size?: number;
}

export interface JobPostList {
  items: JobPost[];
  total: number;
  page: number;
  page_size: number;
  /** Every city in the data, for the filter ("Remote" last). */
  cities: string[];
  sample_data: boolean;
}

export interface SkillGapReport {
  report_id: string;
  profile_id: string;
  /** Missing for a report on a pasted job post. */
  role_id?: string;
  /** The career's title, or the pasted job's title ("Pasted job post" without one). */
  role_title: string;
  /** 'job_description' = the user pasted a job post (plan Phase E3); 'job_post' = a post from the job board (Phase F2). */
  source?: 'role' | 'job_description' | 'job_post';
  job_title?: string;
  /** The job-board post this report is for (source 'job_post'). */
  job_post?: JobPostDetail;
  created_at: string;
  market_data_used: boolean;
  config_version: string;
  summary: {
    total_required: number;
    matched_count: number;
    partial_count: number;
    missing_count: number;
    match_percentage: number;
  };
  items: SkillGapItem[];
  market_insights?: MarketInsight[]; // Kept separate per FR-29
  market_data?: MarketDataInfo; // present when market_data_used
}

// ==========================================
// 5. Recommendations, Learning & Portfolio (SRDS Table 5.9)
// ==========================================

export interface WeightsUsed {
  skill_match: number;
  semantic: number;
  market_demand: number;
  interest: number;
}

export interface RecommendationRun {
  run_id: string;
  profile_id: string;
  created_at: string;
  weights_used: WeightsUsed;
  factors_used: string[];
  rebalanced_note?: string; // Note if market demand or interest was omitted and weights dynamically rebalanced
}

export interface CareerRecommendation {
  recommendation_id: string;
  run_id: string;
  role_id: string;
  role_title: string;
  category: string;
  rank: number;
  final_score: number; // 0 to 100
  skill_match_score: number; // 0 to 100
  semantic_score: number; // 0 to 100
  demand_score: number | null; // 0 to 100 or null if no data
  interest_score: number | null; // 0 to 100
  explanation: string;
  top_matching_skills: string[];
  key_missing_skills: string[];
  /** Phase E5: points each factor added to final_score (null = factor not used). */
  contributions?: Record<RecommendationFactor, number | null>;
  /** Skills the career lists as required. */
  required_skills?: string[];
  /** Job posts for this career behind the demand factor (null when demand isn't used). */
  post_count?: number | null;
  /** true = the job posts are synthetic sample data (always say so in the UI). */
  sample_data?: boolean;
}

export type RecommendationFactor = 'skill_match' | 'semantic' | 'market_demand' | 'interest';

export interface LearningResource {
  resource_id: string;
  title: string;
  description: string;
  url: string;
  resource_type: 'course' | 'tutorial' | 'documentation' | 'book' | 'project';
  source: string; // Coursera, edX, Official Docs, YouTube, etc.
  topics: string[];
  estimated_hours?: number;
  relevance_score?: number; // 0.0 to 1.0 (FR-47..51)
}

export interface LearningStep {
  step_id: string;
  path_id: string;
  skill_id: string;
  skill_name: string;
  step_order: number;
  reason: string;
  added_as_prerequisite: boolean;
  prerequisite_for?: string;
  estimated_duration_weeks: number;
  resources: LearningResource[];
  no_resources_found?: boolean; // FR-51: explicitly indicated when below threshold
}

export interface LearningPath {
  path_id: string;
  profile_id: string;
  role_id: string;
  role_title: string;
  report_id: string;
  created_at: string;
  total_estimated_weeks: number;
  steps: LearningStep[];
}

export interface ProjectPresentation {
  project_title: string;
  tagline: string;
  priority: 'primary' | 'secondary' | 'supporting';
  recommended_format: string;
  bullet_points: string[];
  technologies_to_highlight: string[];
}

export interface PortfolioGuidance {
  guidance_id: string;
  profile_id: string;
  career_goal: string;
  sections: Array<{
    name: string;
    description: string;
    importance: 'must-have' | 'recommended' | 'optional';
  }>;
  content_suggestions: {
    hero_statement: string;
    elevator_pitch: string;
    skills_highlighted: string[];
    projects: ProjectPresentation[];
  };
  design_suggestions: {
    color_palette: {
      primary: string;
      secondary: string;
      accent: string;
      background: string;
      rationale: string;
    };
    typography: {
      heading_font: string;
      body_font: string;
      style_tone: string;
    };
    layout_structure: string;
  };
  visual_reference?: VisualMockupData | null; // FR-57 (null if generator is unavailable)
  created_at: string;
}

export interface VisualMockupData {
  layout_type: 'grid' | 'timeline' | 'minimal' | 'bento';
  preview_svg_spec?: string;
  desktop_wireframe_url?: string;
  color_swatches: string[];
  generation_status: 'generated' | 'fallback' | 'unavailable';
}

// ==========================================
// 6. Job Market Aggregates (SRDS Table 5.9)
// ==========================================

export interface MarketAggregate {
  aggregate_id: string;
  role_id: string;
  role_title: string;
  skill_id: string;
  skill_name: string;
  location?: string;
  period: string;
  demand_count: number;
  record_count: number; // for data-limitation notice (FR-71)
  share: number;
}

export interface MarketOverviewData {
  roles_demand: Array<{
    role_id: string;
    role_title: string;
    openings: number;
    growth_rate: number;
  }>;
  top_skills: Array<{
    skill_name: string;
    frequency: number;
    category: string;
  }>;
  data_limitation_notice: {
    sources: string[];
    period_covered: string;
    total_records: number;
    minimum_threshold_applied: number;
  };
}

export interface MarketTrendPoint {
  date: string;
  role_id: string;
  role_title: string;
  index_value: number;
  postings: number;
}

export interface MarketLocationData {
  location: string;
  total_openings: number;
  top_roles: string[];
  top_skills: string[];
  sample_size: number;
}
