import React, { createContext, useContext, useState, useEffect, useRef, ReactNode } from 'react';
import {
  Profile,
  ProfileSkill,
  AtsResult,
  CareerRole,
  SkillGapReport,
  CareerRecommendation,
  LearningPath,
  PortfolioGuidance,
  ProfileEducation,
  ProfileExperience,
  ProfileProject,
} from '../API_Client/types';
import * as api from '../API_Client/skillforgeApi';
import {
  ApiError,
  getActiveProfileId,
  setActiveProfileId,
  clearActiveProfileId,
  getOrCreateSessionToken,
  clearSession,
  isMockMode,
  setMockMode as saveMockModeSetting,
  getSavedTargetRole,
  saveTargetRole,
  getJourneyFlag,
  setJourneyFlag,
} from '../API_Client/client';

// Preferred starting role when it exists in the role list returned by the backend.
const DEFAULT_ROLE_ID = 'role_fullstack_ai';

interface ProfileContextType {
  profile: Profile | null;
  education: ProfileEducation[];
  experience: ProfileExperience[];
  projects: ProfileProject[];
  skills: ProfileSkill[];
  atsResult: AtsResult | null;
  roles: CareerRole[];
  selectedRoleId: string;
  selectedRole: CareerRole | null;
  /** True once the user has chosen a career on the Careers page (journey step 4). */
  roleChosen: boolean;
  /** True once the user has opened the Job market page (journey step 7). */
  marketVisited: boolean;
  skillGapReport: SkillGapReport | null;
  recommendations: CareerRecommendation[];
  learningPath: LearningPath | null;
  portfolioGuidance: PortfolioGuidance | null;
  loading: boolean;
  error: string | null;
  mockMode: boolean;

  // Actions
  toggleMockMode: (enabled: boolean) => void;
  /** Switches the career being looked at (e.g. the dropdown on Skill gaps). Doesn't count as choosing one. */
  setSelectedRoleId: (roleId: string) => void;
  /** The user picks this career as their target on the Careers page. */
  chooseCareer: (roleId: string) => void;
  markMarketVisited: () => void;
  updateProfileInfo: (updates: Partial<Profile>) => Promise<void>;
  addSkill: (name: string, category?: string) => void;
  confirmSkill: (profileSkillId: string) => void;
  editSkill: (profileSkillId: string, updatedName: string, category?: string) => void;
  discardSkill: (profileSkillId: string) => void;
  setAtsResult: (result: AtsResult | null) => void;
  setSkills: (skills: ProfileSkill[]) => void;
  /** Re-reads education, experience and projects (the resume analysis replaces them on the server). */
  reloadProfileDetails: () => Promise<void>;
  loadSkillGap: (roleId?: string) => Promise<void>;
  loadRecommendations: () => Promise<void>;
  loadLearningPath: (roleId?: string) => Promise<void>;
  loadPortfolioGuidance: (goal?: string) => Promise<void>;
  resetAll: () => Promise<void>;
}

const ProfileContext = createContext<ProfileContextType | undefined>(undefined);

function errorMessage(err: unknown, fallback: string): string {
  return err instanceof Error && err.message ? err.message : fallback;
}

function pickInitialRole(roleList: CareerRole[], current: string, careerGoal?: string): string {
  if (roleList.some((r) => r.role_id === current)) return current;
  const goal = careerGoal?.trim().toLowerCase();
  const byGoal = goal ? roleList.find((r) => r.title.toLowerCase() === goal) : undefined;
  const byDefault = roleList.find((r) => r.role_id === DEFAULT_ROLE_ID);
  return (byGoal ?? byDefault ?? roleList[0])?.role_id ?? '';
}

export const ProfileProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [education, setEducation] = useState<ProfileEducation[]>([]);
  const [experience, setExperience] = useState<ProfileExperience[]>([]);
  const [projects, setProjects] = useState<ProfileProject[]>([]);
  const [skills, setSkillsState] = useState<ProfileSkill[]>([]);
  const [atsResult, setAtsResult] = useState<AtsResult | null>(null);
  const [roles, setRoles] = useState<CareerRole[]>([]);
  const [selectedRoleId, setSelectedRoleIdState] = useState<string>(() => getSavedTargetRole() ?? '');
  const [roleChosen, setRoleChosen] = useState<boolean>(() => getJourneyFlag('career_chosen'));
  const [marketVisited, setMarketVisited] = useState<boolean>(() => getJourneyFlag('market_visited'));
  const [skillGapReport, setSkillGapReport] = useState<SkillGapReport | null>(null);
  const [recommendations, setRecommendations] = useState<CareerRecommendation[]>([]);
  const [learningPath, setLearningPath] = useState<LearningPath | null>(null);
  const [portfolioGuidance, setPortfolioGuidance] = useState<PortfolioGuidance | null>(null);

  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [mockMode] = useState<boolean>(isMockMode());

  // Number of requests in flight, so one finishing request does not hide another's spinner.
  const pendingRef = useRef(0);
  // Request counters: a response is only applied if no newer request (or invalidation) happened since.
  const gapRequestRef = useRef(0);
  const pathRequestRef = useRef(0);
  const recsRequestRef = useRef(0);

  async function track<T>(fn: () => Promise<T>): Promise<T> {
    pendingRef.current += 1;
    setLoading(true);
    try {
      return await fn();
    } finally {
      pendingRef.current -= 1;
      if (pendingRef.current === 0) setLoading(false);
    }
  }

  // Initialize session profile on mount
  useEffect(() => {
    let mounted = true;

    async function initSession() {
      setError(null);
      getOrCreateSessionToken();

      let currentProfileId = getActiveProfileId();
      let profData: Awaited<ReturnType<typeof api.getProfile>> | null = null;

      if (currentProfileId) {
        try {
          profData = await api.getProfile(currentProfileId);
        } catch (err) {
          // The saved profile no longer exists on the server (e.g. database reset): start a new one.
          if (err instanceof ApiError && err.status === 404) {
            clearActiveProfileId();
            currentProfileId = null;
          } else {
            throw err;
          }
        }
      }

      if (!currentProfileId) {
        const newProf = await api.createProfile();
        currentProfileId = newProf.profile_id;
        setActiveProfileId(currentProfileId);
        profData = await api.getProfile(currentProfileId);
      }

      const roleList = await api.getRoles();

      // A previously analysed resume is optional: a 404 just means none has been uploaded yet.
      let savedAts: AtsResult | null = null;
      try {
        savedAts = await api.getResumeAnalysis(currentProfileId);
      } catch (err) {
        if (!(err instanceof ApiError && err.status === 404)) {
          console.warn('Saved resume analysis could not be loaded:', err);
        }
      }

      if (mounted && profData) {
        setAtsResult(savedAts);
        setProfile(profData.profile);
        setEducation(profData.education);
        setExperience(profData.experience);
        setProjects(profData.projects);
        setSkillsState(profData.skills);
        setRoles(roleList);
        setSelectedRoleIdState((current) => pickInitialRole(roleList, current, profData?.profile.career_goal));
      }
    }

    // eslint-disable-next-line react/set-state-in-effect -- loading is already true on mount; this only counts the request
    track(initSession).catch((err) => {
      if (mounted) {
        console.error('Initialization error:', err);
        setError(errorMessage(err, 'Failed to initialize session profile.'));
      }
    });

    return () => {
      mounted = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Switching between mock and live data reloads the app so no data from the other mode is left on screen.
  const toggleMockMode = (enabled: boolean) => {
    saveMockModeSetting(enabled);
    window.location.reload();
  };

  // Changing the target role discards results that belong to the previous role.
  const chooseCareer = (roleId: string) => {
    setJourneyFlag('career_chosen');
    setRoleChosen(true);
    setSelectedRoleId(roleId);
  };

  const markMarketVisited = () => {
    if (marketVisited) return;
    setJourneyFlag('market_visited');
    setMarketVisited(true);
  };

  const setSelectedRoleId = (roleId: string) => {
    saveTargetRole(roleId);
    if (roleId === selectedRoleId) return;
    gapRequestRef.current += 1;
    pathRequestRef.current += 1;
    setSelectedRoleIdState(roleId);
    setSkillGapReport(null);
    setLearningPath(null);
  };

  const selectedRole = roles.find((r) => r.role_id === selectedRoleId) || (roles.length > 0 ? roles[0] : null);

  const reloadProfileDetails = async () => {
    if (!profile) return;
    try {
      const data = await api.getProfile(profile.profile_id);
      setEducation(data.education);
      setExperience(data.experience);
      setProjects(data.projects);
    } catch (err) {
      // Not fatal: the analysis itself succeeded; the lists refresh on the next page load.
      console.warn('Profile details could not be reloaded:', err);
    }
  };

  const updateProfileInfo = async (updates: Partial<Profile>) => {
    if (!profile) return;
    try {
      const updated = await api.updateProfile(profile.profile_id, updates);
      setProfile(updated);
    } catch (err) {
      setError(errorMessage(err, 'Profile could not be updated.'));
      throw err;
    }
  };

  // Results computed from the old skill list are no longer valid once skills change.
  const invalidateSkillDerivedResults = () => {
    gapRequestRef.current += 1;
    pathRequestRef.current += 1;
    recsRequestRef.current += 1;
    setSkillGapReport(null);
    setLearningPath(null);
    setRecommendations([]);
  };

  // Applies a new skill list; user edits are also saved to the backend (UC-04).
  const commitSkills = (updated: ProfileSkill[], persist: boolean) => {
    setSkillsState(updated);
    invalidateSkillDerivedResults();
    if (persist && profile) {
      api.updateProfileSkills(profile.profile_id, updated).catch((err) => {
        setError(`Your skill changes could not be saved: ${errorMessage(err, 'unknown error')}`);
      });
    }
  };

  // Skills returned by resume analysis are already stored by the backend, so they are not re-saved.
  const setSkills = (updated: ProfileSkill[]) => commitSkills(updated, false);

  const addSkill = (name: string, category = 'backend') => {
    if (!profile || !name.trim()) return;
    const exists = skills.some((s) => s.skill_name.toLowerCase() === name.trim().toLowerCase());
    if (exists) return;
    const newSkill: ProfileSkill = {
      profile_skill_id: 'ps_' + Math.random().toString(36).substring(2, 9),
      profile_id: profile.profile_id,
      skill_id: 'sk_' + name.trim().toLowerCase().replace(/[^a-z0-9]/g, '_'),
      skill_name: name.trim(),
      category,
      source: 'user',
      confidence: 1.0,
      confirmed_by_user: true,
    };
    commitSkills([newSkill, ...skills], true);
  };

  // UC-04: Confirm flagged skill
  const confirmSkill = (profileSkillId: string) => {
    const updated = skills.map((s) =>
      s.profile_skill_id === profileSkillId
        ? { ...s, confirmed_by_user: true, confidence: 1.0, flagged_reason: undefined }
        : s
    );
    commitSkills(updated, true);
  };

  // UC-04: Edit flagged or extracted skill
  const editSkill = (profileSkillId: string, updatedName: string, category?: string) => {
    if (!updatedName.trim()) return;
    const updated = skills.map((s) =>
      s.profile_skill_id === profileSkillId
        ? {
            ...s,
            skill_name: updatedName.trim(),
            category: category || s.category,
            confirmed_by_user: true,
            confidence: 1.0,
            flagged_reason: undefined,
          }
        : s
    );
    commitSkills(updated, true);
  };

  // UC-04: Discard flagged or invalid skill
  const discardSkill = (profileSkillId: string) => {
    commitSkills(
      skills.filter((s) => s.profile_skill_id !== profileSkillId),
      true
    );
  };

  const loadSkillGap = async (targetRoleId?: string) => {
    const rId = targetRoleId || selectedRoleId;
    if (!profile || !rId) return;
    const requestId = ++gapRequestRef.current;
    setError(null);
    try {
      const report = await track(() => api.createSkillGapReport(profile.profile_id, rId));
      if (requestId === gapRequestRef.current) setSkillGapReport(report);
    } catch (err) {
      if (requestId === gapRequestRef.current) setError(errorMessage(err, 'Skill gap analysis failed.'));
    }
  };

  const loadRecommendations = async () => {
    if (!profile) return;
    const requestId = ++recsRequestRef.current;
    setError(null);
    try {
      const recs = await track(() => api.getCareerRecommendations(profile.profile_id));
      if (requestId === recsRequestRef.current) setRecommendations(recs);
    } catch (err) {
      if (requestId === recsRequestRef.current) setError(errorMessage(err, 'Career recommendations failed.'));
    }
  };

  const loadLearningPath = async (targetRoleId?: string) => {
    const rId = targetRoleId || selectedRoleId;
    if (!profile || !rId) return;
    const requestId = ++pathRequestRef.current;
    setError(null);
    try {
      const path = await track(() => api.getLearningPath(profile.profile_id, rId));
      if (requestId === pathRequestRef.current) setLearningPath(path);
    } catch (err) {
      if (requestId === pathRequestRef.current) setError(errorMessage(err, 'Learning path generation failed.'));
    }
  };

  const loadPortfolioGuidance = async (goal?: string) => {
    if (!profile) return;
    setError(null);
    try {
      const guidance = await track(() =>
        api.getPortfolioGuidance(profile.profile_id, goal || profile.career_goal)
      );
      setPortfolioGuidance(guidance);
    } catch (err) {
      setError(errorMessage(err, 'Portfolio guidance failed.'));
    }
  };

  const resetAll = async () => {
    if (profile) {
      try {
        await api.deleteProfile(profile.profile_id);
      } catch (err) {
        // Still clear the local session so the user can start fresh.
        console.warn('Profile could not be deleted on the server:', err);
      }
    }
    clearSession();
    window.location.reload();
  };

  return (
    <ProfileContext.Provider
      value={{
        profile,
        education,
        experience,
        projects,
        skills,
        atsResult,
        roles,
        selectedRoleId,
        selectedRole,
        roleChosen,
        marketVisited,
        chooseCareer,
        markMarketVisited,
        skillGapReport,
        recommendations,
        learningPath,
        portfolioGuidance,
        loading,
        error,
        mockMode,
        toggleMockMode,
        setSelectedRoleId,
        updateProfileInfo,
        addSkill,
        confirmSkill,
        editSkill,
        discardSkill,
        setAtsResult,
        setSkills,
        reloadProfileDetails,
        loadSkillGap,
        loadRecommendations,
        loadLearningPath,
        loadPortfolioGuidance,
        resetAll,
      }}
    >
      {children}
    </ProfileContext.Provider>
  );
};

// eslint-disable-next-line react-refresh/only-export-components
export const useProfile = () => {
  const context = useContext(ProfileContext);
  if (!context) {
    throw new Error('useProfile must be used within a ProfileProvider');
  }
  return context;
};
