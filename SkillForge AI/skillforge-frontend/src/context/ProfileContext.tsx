import React, { createContext, useContext, useState, useEffect, useRef, ReactNode } from 'react';
import {
  Account,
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
  EntryKind,
  EntryInput,
  EntryTypes,
  ENTRY_ID,
} from '../API_Client/types';
import * as api from '../API_Client/skillforgeApi';
import {
  ApiError,
  AUTH_EXPIRED_EVENT,
  getAuthToken,
  saveAuthToken,
  clearAuthToken,
  clearLocalProgress,
  rememberAccount,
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
  /** The logged-in account (a guest or a member), or null when there is none yet (FR-02). */
  account: Account | null;
  /** True while using SkillForge as a guest (no email or password yet). */
  isGuest: boolean;
  /** False until the saved login (if any) has been checked on page load. */
  authReady: boolean;
  /** Message for the Log in page, e.g. when a login has ended. */
  authNotice: string | null;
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
  /** True once there is something to analyse: an analysed resume or skills added by hand. */
  hasSkillData: boolean;

  // Actions
  /** Logs in; throws ApiError with a plain message (shown on the form) if it fails. */
  login: (email: string, password: string, rememberMe: boolean) => Promise<void>;
  /** Starts without signing up: creates a guest account and its profile (runs once even if called twice). */
  startAsGuest: () => Promise<void>;
  /** Creates an account and logs in, or turns the current guest into a full account (keeping all data).
   * Throws ApiError with a plain message if it fails. */
  signup: (name: string, email: string, password: string, rememberMe: boolean) => Promise<void>;
  logout: () => Promise<void>;
  /** Deletes the account and everything in it, then goes to the landing page. Throws on failure. */
  deleteAccount: () => Promise<void>;
  toggleMockMode: (enabled: boolean) => void;
  /** Switches the career being looked at (e.g. the dropdown on Skill gaps). Doesn't count as choosing one. */
  setSelectedRoleId: (roleId: string) => void;
  /** The user picks this career as their target on the Careers page. */
  chooseCareer: (roleId: string) => void;
  /** Saves the career the user is aiming for ('' = not sure yet) and makes it the target career. */
  saveCareerGoal: (roleId: string) => Promise<void>;
  /** role_id whose title equals the saved career goal, or '' (free text from before, or not set). */
  careerGoalRoleId: string;
  markMarketVisited: () => void;
  updateProfileInfo: (updates: Partial<Profile>) => Promise<void>;
  /** Phase F4: education / experience / projects the user adds, edits or removes (throw ApiError for the form). */
  addEntry: <K extends EntryKind>(kind: K, data: EntryInput<K>) => Promise<void>;
  editEntry: <K extends EntryKind>(kind: K, entryId: string, data: EntryInput<K>) => Promise<void>;
  removeEntry: (kind: EntryKind, entryId: string) => Promise<void>;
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
  const [account, setAccount] = useState<Account | null>(null);
  const [authReady, setAuthReady] = useState(false);
  const [authNotice, setAuthNotice] = useState<string | null>(null);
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

  // Clears everything that belongs to the logged-in user (used when a login ends).
  const clearUserState = () => {
    gapRequestRef.current += 1;
    pathRequestRef.current += 1;
    recsRequestRef.current += 1;
    setAccount(null);
    setProfile(null);
    setEducation([]);
    setExperience([]);
    setProjects([]);
    setSkillsState([]);
    setAtsResult(null);
    setSkillGapReport(null);
    setRecommendations([]);
    setLearningPath(null);
    setPortfolioGuidance(null);
  };

  // Loads the profile, its details, the career list and any saved resume analysis.
  async function loadProfileData(profileId: string, isCurrent: () => boolean = () => true) {
    const [profData, roleList] = await Promise.all([api.getProfile(profileId), api.getRoles()]);

    // A previously analysed resume is optional: a 404 just means none has been uploaded yet.
    let savedAts: AtsResult | null = null;
    try {
      savedAts = await api.getResumeAnalysis(profileId);
    } catch (err) {
      if (!(err instanceof ApiError && err.status === 404)) {
        console.warn('Saved resume analysis could not be loaded:', err);
      }
    }

    if (!isCurrent()) return;
    setAtsResult(savedAts);
    setProfile(profData.profile);
    setEducation(profData.education);
    setExperience(profData.experience);
    setProjects(profData.projects);
    setSkillsState(profData.skills);
    setRoles(roleList);
    setSelectedRoleIdState((current) => pickInitialRole(roleList, current, profData.profile.career_goal));
  }

  // A different account on this browser must not inherit the previous user's journey progress.
  const startAccount = (acc: Account) => {
    if (rememberAccount(acc.account_id)) {
      clearLocalProgress();
      setRoleChosen(false);
      setMarketVisited(false);
      setSelectedRoleIdState('');
    }
    setAccount(acc);
    setAuthNotice(null);
  };

  // On page load: if a login token is saved, check it with the server and load that account's profile.
  useEffect(() => {
    let mounted = true;

    async function restoreLogin() {
      setError(null);
      if (!getAuthToken()) return;
      let me: Awaited<ReturnType<typeof api.getMe>>;
      try {
        me = await api.getMe();
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) {
          clearAuthToken(); // the saved login has ended; the Log in page will show
          return;
        }
        throw err;
      }
      if (!mounted) return;
      startAccount(me.account);
      await loadProfileData(me.profile_id, () => mounted);
    }

    // eslint-disable-next-line react/set-state-in-effect -- loading is already true on mount; this only counts the request
    track(restoreLogin)
      .catch((err) => {
        if (mounted) {
          console.error('Initialization error:', err);
          setError(errorMessage(err, 'Your profile could not be loaded.'));
        }
      })
      .finally(() => {
        if (mounted) setAuthReady(true);
      });

    return () => {
      mounted = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const accountRef = useRef<Account | null>(null);
  useEffect(() => {
    accountRef.current = account;
  }, [account]);

  const guestPromiseRef = useRef<Promise<void> | null>(null);

  // The server said the login has ended (expired, or logged out elsewhere): back to Log in.
  useEffect(() => {
    const onExpired = () => {
      const wasMember = accountRef.current !== null && !accountRef.current.is_guest;
      clearUserState();
      // A member is asked to log in again; an expired guest simply starts over as a new guest.
      if (wasMember) setAuthNotice('Your login has ended. Please log in again.');
    };
    window.addEventListener(AUTH_EXPIRED_EVENT, onExpired);
    return () => window.removeEventListener(AUTH_EXPIRED_EVENT, onExpired);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const finishLogin = async (result: Awaited<ReturnType<typeof api.login>>, rememberMe: boolean) => {
    saveAuthToken(result.token, rememberMe);
    startAccount(result.account);
    setError(null);
    try {
      await track(() => loadProfileData(result.profile_id));
    } catch (err) {
      setError(errorMessage(err, 'Your profile could not be loaded.'));
    }
  };

  const login = async (email: string, password: string, rememberMe: boolean) => {
    const result = await api.login(email, password, rememberMe);
    await finishLogin(result, rememberMe);
  };

  const signup = async (name: string, email: string, password: string, rememberMe: boolean) => {
    const result = account?.is_guest
      ? await api.upgradeAccount(name, email, password, rememberMe)
      : await api.register(name, email, password, rememberMe);
    await finishLogin(result, rememberMe);
  };

  const startAsGuest = () => {
    if (!guestPromiseRef.current) {
      guestPromiseRef.current = (async () => {
        try {
          const result = await api.createGuest();
          await finishLogin(result, true);
        } catch (err) {
          setError(errorMessage(err, 'We couldn’t start SkillForge. Please try again.'));
        } finally {
          guestPromiseRef.current = null;
        }
      })();
    }
    return guestPromiseRef.current;
  };

  // Leaves the app on the landing page with nothing of the user's left in memory or storage.
  const leaveToLanding = () => {
    clearAuthToken();
    clearLocalProgress();
    window.location.replace(`${window.location.pathname}${window.location.search}#landing`);
    window.location.reload();
  };

  const logout = async () => {
    try {
      await api.logout();
    } catch (err) {
      // The token is forgotten here anyway, so the user is logged out on this device.
      console.warn('Logout could not reach the server:', err);
    }
    leaveToLanding();
  };

  const deleteAccount = async () => {
    await api.deleteAccount();
    leaveToLanding();
  };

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
    // The chosen career becomes the career goal too. Saved without clearing the recommendations the user is
    // looking at (they change a little with a new goal; the next visit gets fresh ones).
    const title = roles.find((r) => r.role_id === roleId)?.title;
    if (profile && title && profile.career_goal !== title) {
      api.updateProfile(profile.profile_id, { career_goal: title }).then(setProfile).catch(() => undefined);
    }
  };

  // The career the user says they are aiming for (Resume page after an analysis, Skills page): saved as the
  // career goal and made the target career for Skill gaps and the Learning plan. '' = not sure yet.
  const saveCareerGoal = async (roleId: string) => {
    const title = roles.find((r) => r.role_id === roleId)?.title ?? '';
    await updateProfileInfo({ career_goal: title });
    if (roleId) setSelectedRoleId(roleId);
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
  const goalText = profile?.career_goal.trim().toLowerCase() ?? '';
  const careerGoalRoleId = (goalText && roles.find((r) => r.title.toLowerCase() === goalText)?.role_id) || '';

  const reloadProfileDetails = async () => {
    if (!profile) return;
    try {
      const data = await api.getProfile(profile.profile_id);
      setProfile(data.profile); // the analysis may have filled the education background (Phase F4a)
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
      // Career goal, interests, industry and experience level feed the career recommendations (Phase E5).
      recsRequestRef.current += 1;
      setRecommendations([]);
    } catch (err) {
      setError(errorMessage(err, 'Profile could not be updated.'));
      throw err;
    }
  };

  // Phase F4: entries. Each list is replaced with a new array so the pages redraw.
  const setEntries = <K extends EntryKind>(kind: K, update: (rows: EntryTypes[K][]) => EntryTypes[K][]) => {
    if (kind === 'education') setEducation((rows) => update(rows as EntryTypes[K][]) as ProfileEducation[]);
    else if (kind === 'experience') setExperience((rows) => update(rows as EntryTypes[K][]) as ProfileExperience[]);
    else setProjects((rows) => update(rows as EntryTypes[K][]) as ProfileProject[]);
  };
  const idOf = <K extends EntryKind>(kind: K, row: EntryTypes[K]) => (row as unknown as Record<string, string>)[ENTRY_ID[kind]];

  const addEntry = async <K extends EntryKind>(kind: K, data: EntryInput<K>) => {
    if (!profile) return;
    const row = await api.addEntry(profile.profile_id, kind, data);
    setEntries(kind, (rows) => [...rows, row]);
  };

  const editEntry = async <K extends EntryKind>(kind: K, entryId: string, data: EntryInput<K>) => {
    if (!profile) return;
    const row = await api.editEntry(profile.profile_id, kind, entryId, data);
    setEntries(kind, (rows) => rows.map((r) => (idOf(kind, r) === entryId ? row : r)));
  };

  const removeEntry = async (kind: EntryKind, entryId: string) => {
    if (!profile) return;
    await api.removeEntry(profile.profile_id, kind, entryId);
    setEntries(kind, (rows) => rows.filter((r) => idOf(kind, r) !== entryId));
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
    // The account stays; a fresh empty profile is created on the next load.
    clearLocalProgress();
    window.location.reload();
  };

  return (
    <ProfileContext.Provider
      value={{
        account,
        isGuest: !!account?.is_guest,
        startAsGuest,
        authReady,
        authNotice,
        login,
        signup,
        logout,
        deleteAccount,
        hasSkillData: !!atsResult || skills.length > 0,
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
        saveCareerGoal,
        careerGoalRoleId,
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
        addEntry,
        editEntry,
        removeEntry,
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
