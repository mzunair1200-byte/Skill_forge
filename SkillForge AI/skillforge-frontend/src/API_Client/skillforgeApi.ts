import apiClient, { ApiError, isModuleLive } from './client';
import {
  Account,
  AuthResult,
  MeResult,
  Profile,
  ProfileSkill,
  AtsResult,
  AnalysisResult,
  CareerRole,
  SkillGapReport,
  CareerRecommendation,
  LearningPath,
  PortfolioGuidance,
  MarketOverviewData,
  MarketTrendPoint,
  MarketLocationData,
  ProfileEducation,
  ProfileExperience,
  ProfileProject,
} from './types';
import {
  MOCK_PROFILE,
  MOCK_EDUCATION,
  MOCK_EXPERIENCE,
  MOCK_PROJECTS,
  MOCK_SKILLS,
  MOCK_ATS_RESULT,
  MOCK_ANALYSIS_STAGES,
  MOCK_CAREER_ROLES,
  MOCK_SKILL_GAP_REPORT,
  MOCK_RECOMMENDATIONS,
  MOCK_LEARNING_PATH,
  MOCK_PORTFOLIO_GUIDANCE,
  MOCK_MARKET_OVERVIEW,
  MOCK_MARKET_TRENDS,
  MOCK_LOCATION_DATA,
} from './mockData';

// Live mode never falls back to mock data: a failed request surfaces as an error in the UI.
// Delay helper to emulate realistic AI processing time in mock mode (FR-11..16, UC-03)
const delay = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

/**
 * 0. Accounts (FR-02, UC-13). "Get started" creates a guest account (no email or password) with its profile;
 * signing up later upgrades the same account, so nothing is lost. Login returns a token that every other
 * request sends as `Authorization: Bearer <token>`.
 *
 * Example-data mode keeps a pretend login in this browser (any password works), so demos run without the server.
 */
const MOCK_ACCOUNT_KEY = 'skillforge_mock_account';

function mockAuthResult(account: Account, rememberMe: boolean): AuthResult {
  localStorage.setItem(MOCK_ACCOUNT_KEY, JSON.stringify(account));
  const hours = rememberMe ? 30 * 24 : 24;
  return {
    token: 'sf_mock_' + Math.random().toString(36).substring(2, 12),
    expires_at: new Date(Date.now() + hours * 3600000).toISOString(),
    account,
    profile_id: MOCK_PROFILE.profile_id,
  };
}

function savedMockAccount(): Account | null {
  try {
    const raw = localStorage.getItem(MOCK_ACCOUNT_KEY);
    return raw ? (JSON.parse(raw) as Account) : null;
  } catch {
    return null;
  }
}

export async function createGuest(): Promise<AuthResult> {
  if (!isModuleLive('profile')) {
    await delay(200);
    return mockAuthResult({ account_id: 'acc_demo_01', name: 'Guest', email: null, is_guest: true, created_at: new Date().toISOString() }, true);
  }
  const res = await apiClient.post<AuthResult>('/auth/guest', { remember_me: true });
  return res.data;
}

/** A guest signs up: same account and profile, now with a name, email and password. */
export async function upgradeAccount(name: string, email: string, password: string, rememberMe: boolean): Promise<AuthResult> {
  if (!isModuleLive('profile')) {
    await delay(400);
    return mockAuthResult(
      { account_id: 'acc_demo_01', name: name.trim(), email: email.trim().toLowerCase(), is_guest: false, created_at: new Date().toISOString() },
      rememberMe
    );
  }
  const res = await apiClient.post<AuthResult>('/auth/upgrade', { name, email, password, remember_me: rememberMe });
  return res.data;
}

export async function register(name: string, email: string, password: string, rememberMe: boolean): Promise<AuthResult> {
  if (!isModuleLive('profile')) {
    await delay(400);
    return mockAuthResult(
      { account_id: 'acc_demo_01', name: name.trim(), email: email.trim().toLowerCase(), is_guest: false, created_at: new Date().toISOString() },
      rememberMe
    );
  }
  const res = await apiClient.post<AuthResult>('/auth/register', { name, email, password, remember_me: rememberMe });
  return res.data;
}

export async function login(email: string, password: string, rememberMe: boolean): Promise<AuthResult> {
  if (!isModuleLive('profile')) {
    await delay(400);
    const cleanEmail = email.trim().toLowerCase();
    const saved = savedMockAccount();
    const name = saved && saved.email === cleanEmail ? saved.name : cleanEmail.split('@')[0];
    return mockAuthResult({ account_id: 'acc_demo_01', name, email: cleanEmail, is_guest: false, created_at: new Date().toISOString() }, rememberMe);
  }
  const res = await apiClient.post<AuthResult>('/auth/login', { email, password, remember_me: rememberMe });
  return res.data;
}

export async function logout(): Promise<void> {
  if (!isModuleLive('profile')) {
    await delay(150);
    return;
  }
  await apiClient.post('/auth/logout');
}

export async function getMe(): Promise<MeResult> {
  if (!isModuleLive('profile')) {
    await delay(150);
    const account = savedMockAccount();
    if (!account) throw new ApiError('Please log in to continue.', 401);
    return { account, profile_id: MOCK_PROFILE.profile_id };
  }
  const res = await apiClient.get<MeResult>('/auth/me');
  return res.data;
}

export async function deleteAccount(): Promise<{ success: boolean; message: string }> {
  if (!isModuleLive('profile')) {
    await delay(200);
    localStorage.removeItem(MOCK_ACCOUNT_KEY);
    return { success: true, message: 'Your account and all of its data have been deleted.' };
  }
  const res = await apiClient.delete('/auth/account');
  return res.data;
}

/**
 * 1. Profile Management Endpoints (SRDS Table 3.27 & UC-01)
 */
export async function createProfile(data?: Partial<Profile>): Promise<Profile> {
  if (!isModuleLive('profile')) {
    await delay(300);
    return {
      ...MOCK_PROFILE,
      ...data,
      profile_id: 'prof_' + Math.random().toString(36).substring(2, 9),
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
  }
  const res = await apiClient.post<Profile>('/profiles', data || {});
  return res.data;
}

export async function getProfile(profileId: string): Promise<{
  profile: Profile;
  education: ProfileEducation[];
  experience: ProfileExperience[];
  projects: ProfileProject[];
  skills: ProfileSkill[];
}> {
  if (!isModuleLive('profile')) {
    await delay(250);
    return {
      profile: MOCK_PROFILE,
      education: MOCK_EDUCATION,
      experience: MOCK_EXPERIENCE,
      projects: MOCK_PROJECTS,
      skills: MOCK_SKILLS,
    };
  }
  const res = await apiClient.get(`/profiles/${profileId}`);
  return res.data;
}

export async function updateProfile(profileId: string, data: Partial<Profile>): Promise<Profile> {
  if (!isModuleLive('profile')) {
    await delay(200);
    return { ...MOCK_PROFILE, ...data, updated_at: new Date().toISOString() };
  }
  const res = await apiClient.put<Profile>(`/profiles/${profileId}`, data);
  return res.data;
}

export async function deleteProfile(profileId: string): Promise<{ success: boolean; message: string }> {
  if (!isModuleLive('profile')) {
    await delay(200);
    return { success: true, message: 'Profile data wiped successfully.' };
  }
  const res = await apiClient.delete(`/profiles/${profileId}`);
  return res.data;
}

/**
 * 2. Resume Upload & Analysis Endpoints (SRDS Table 3.27 & UC-02, UC-03)
 */
export async function uploadResume(profileId: string, file: File): Promise<{ resume_id: string; message: string; file_name: string }> {
  if (!isModuleLive('resume')) {
    await delay(1200); // simulate upload
    return {
      resume_id: 'res_' + Math.random().toString(36).substring(2, 8),
      message: 'Resume uploaded and validated successfully.',
      file_name: file.name,
    };
  }
  const formData = new FormData();
  formData.append('file', file);
  const res = await apiClient.post(`/profiles/${profileId}/resume`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return res.data;
}

export async function analyzeResume(profileId: string): Promise<AnalysisResult> {
  if (!isModuleLive('resume')) {
    await delay(900); // the processing view then plays back the (example) stages
    return {
      ats_result: MOCK_ATS_RESULT,
      extracted_skills: MOCK_SKILLS,
      stages: MOCK_ANALYSIS_STAGES,
    };
  }
  const res = await apiClient.post(`/profiles/${profileId}/resume/analysis`);
  return res.data;
}

export async function getResumeAnalysis(profileId: string): Promise<AtsResult> {
  if (!isModuleLive('resume')) {
    await delay(200);
    return MOCK_ATS_RESULT;
  }
  const res = await apiClient.get(`/profiles/${profileId}/resume/analysis`);
  return res.data;
}

/**
 * 3. Skill Profile Review & Update (SRDS Table 3.27 & UC-04)
 */
export async function getProfileSkills(profileId: string): Promise<ProfileSkill[]> {
  if (!isModuleLive('profile')) {
    await delay(150);
    return MOCK_SKILLS;
  }
  const res = await apiClient.get<ProfileSkill[]>(`/profiles/${profileId}/skills`);
  return res.data;
}

export async function updateProfileSkills(profileId: string, skills: ProfileSkill[]): Promise<ProfileSkill[]> {
  if (!isModuleLive('profile')) {
    await delay(300);
    return skills;
  }
  const res = await apiClient.put<ProfileSkill[]>(`/profiles/${profileId}/skills`, { skills });
  return res.data;
}

/**
 * 4. Career Roles (SRDS Table 3.27)
 */
export async function getRoles(): Promise<CareerRole[]> {
  if (!isModuleLive('profile')) {
    await delay(150);
    return MOCK_CAREER_ROLES;
  }
  const res = await apiClient.get<CareerRole[]>('/roles');
  return res.data;
}

/**
 * 5. Skill Gap Analysis (SRDS Table 3.27 & UC-05)
 */
export async function createSkillGapReport(profileId: string, roleId: string): Promise<SkillGapReport> {
  if (!isModuleLive('gaps')) {
    await delay(1000); // simulate semantic comparison
    const matchedRole = MOCK_CAREER_ROLES.find(r => r.role_id === roleId) || MOCK_CAREER_ROLES[0];
    return {
      ...MOCK_SKILL_GAP_REPORT,
      role_id: roleId,
      role_title: matchedRole.title,
    };
  }
  const res = await apiClient.post<SkillGapReport>(`/profiles/${profileId}/skill-gap`, { role_id: roleId });
  return res.data;
}

/** Skill gap against a job post the user pasted (plan Phase E3). Server: 400 with a plain message if too vague. */
export async function createJobPostSkillGapReport(
  profileId: string,
  jobDescription: string,
  jobTitle?: string
): Promise<SkillGapReport> {
  if (!isModuleLive('gaps')) {
    await delay(1000);
    const title = jobTitle?.trim() || 'Pasted job post';
    return {
      ...MOCK_SKILL_GAP_REPORT,
      role_id: undefined,
      role_title: title,
      source: 'job_description',
      job_title: jobTitle?.trim() || undefined,
      market_data_used: false,
      market_data: undefined,
      market_insights: [],
      items: MOCK_SKILL_GAP_REPORT.items.map((i) => ({ ...i, posting_frequency: undefined })),
    };
  }
  const res = await apiClient.post<SkillGapReport>(`/profiles/${profileId}/skill-gap`, {
    job_description: jobDescription,
    job_title: jobTitle?.trim() || undefined,
  });
  return res.data;
}

/**
 * 6. Career Recommendations (SRDS Table 3.27 & UC-06)
 */
export async function getCareerRecommendations(profileId: string): Promise<CareerRecommendation[]> {
  if (!isModuleLive('recommendations')) {
    await delay(1200); // simulate 4-factor scoring
    return MOCK_RECOMMENDATIONS;
  }
  const res = await apiClient.post<CareerRecommendation[]>(`/profiles/${profileId}/recommendations`);
  return res.data;
}

/**
 * 7. Personalized Learning Path (SRDS Table 3.27 & UC-07)
 */
export async function getLearningPath(profileId: string, roleId: string): Promise<LearningPath> {
  if (!isModuleLive('learning')) {
    await delay(1400); // simulate prerequisite graph topological ordering
    const matchedRole = MOCK_CAREER_ROLES.find(r => r.role_id === roleId) || MOCK_CAREER_ROLES[0];
    return {
      ...MOCK_LEARNING_PATH,
      role_id: roleId,
      role_title: matchedRole.title,
    };
  }
  const res = await apiClient.post<LearningPath>(`/profiles/${profileId}/learning-path`, { role_id: roleId });
  return res.data;
}

/**
 * 8. AI Portfolio Advisor (SRDS Table 3.27 & UC-08)
 */
export async function getPortfolioGuidance(profileId: string, careerGoal?: string): Promise<PortfolioGuidance> {
  if (!isModuleLive('portfolio')) {
    await delay(1300); // simulate generative portfolio structuring
    return {
      ...MOCK_PORTFOLIO_GUIDANCE,
      career_goal: careerGoal || MOCK_PORTFOLIO_GUIDANCE.career_goal,
    };
  }
  const res = await apiClient.post<PortfolioGuidance>(`/profiles/${profileId}/portfolio-guidance`, { career_goal: careerGoal });
  return res.data;
}

/**
 * 9. Job Market Analytics Dashboard (SRDS Table 3.27 & UC-09, UC-10)
 */
export async function getMarketOverview(roleCategory?: string): Promise<MarketOverviewData> {
  if (!isModuleLive('market')) {
    await delay(200);
    return MOCK_MARKET_OVERVIEW;
  }
  const res = await apiClient.get<MarketOverviewData>('/market/overview', {
    params: { category: roleCategory },
  });
  return res.data;
}

export async function getMarketTrends(roleId?: string): Promise<MarketTrendPoint[]> {
  if (!isModuleLive('market')) {
    await delay(250);
    if (!roleId || roleId === 'all') return MOCK_MARKET_TRENDS;
    return MOCK_MARKET_TRENDS.filter(t => t.role_id === roleId);
  }
  const res = await apiClient.get<MarketTrendPoint[]>('/market/trends', {
    params: { role_id: roleId },
  });
  return res.data;
}

export async function getMarketLocations(): Promise<MarketLocationData[]> {
  if (!isModuleLive('market')) {
    await delay(200);
    return MOCK_LOCATION_DATA;
  }
  const res = await apiClient.get<MarketLocationData[]>('/market/locations');
  return res.data;
}
