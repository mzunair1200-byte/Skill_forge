import axios, { AxiosInstance } from 'axios';

// Storage keys
const SESSION_TOKEN_KEY = 'skillforge_session_token';
const ACTIVE_PROFILE_ID_KEY = 'skillforge_active_profile_id';
const MOCK_OVERRIDE_KEY = 'skillforge_use_mock';
const TARGET_ROLE_KEY = 'skillforge_target_role';

// Mock and live mode keep separate profile ids, so a mock id is never sent to the real backend.
function activeProfileKey(): string {
  return `${ACTIVE_PROFILE_ID_KEY}_${isMockMode() ? 'mock' : 'live'}`;
}

export class ApiError extends Error {
  status?: number;
  constructor(message: string, status?: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

// Generate a random session token if none exists (SRDS Section 5.3.1)
export function getOrCreateSessionToken(): string {
  let token = localStorage.getItem(SESSION_TOKEN_KEY);
  if (!token) {
    const random =
      typeof crypto !== 'undefined' && 'randomUUID' in crypto
        ? crypto.randomUUID().replace(/-/g, '')
        : Math.random().toString(36).substring(2) + Date.now().toString(36);
    token = 'sf_sess_' + random;
    localStorage.setItem(SESSION_TOKEN_KEY, token);
  }
  return token;
}

export function getActiveProfileId(): string | null {
  return localStorage.getItem(activeProfileKey());
}

export function setActiveProfileId(id: string): void {
  localStorage.setItem(activeProfileKey(), id);
}

export function clearActiveProfileId(): void {
  localStorage.removeItem(activeProfileKey());
}

// The career role the user chose as their target (kept per mode, like the profile id).
function targetRoleKey(): string {
  return `${TARGET_ROLE_KEY}_${isMockMode() ? 'mock' : 'live'}`;
}

export function getSavedTargetRole(): string | null {
  return localStorage.getItem(targetRoleKey());
}

export function saveTargetRole(roleId: string): void {
  localStorage.setItem(targetRoleKey(), roleId);
}

// Journey progress flags that have no server data of their own (e.g. "career chosen",
// "job market visited"). Kept per mode, like the profile id.
const JOURNEY_FLAG_PREFIX = 'skillforge_flag_';
export type JourneyFlag = 'career_chosen' | 'market_visited';

export function getJourneyFlag(flag: JourneyFlag): boolean {
  return localStorage.getItem(`${JOURNEY_FLAG_PREFIX}${flag}_${isMockMode() ? 'mock' : 'live'}`) === 'true';
}

export function setJourneyFlag(flag: JourneyFlag): void {
  localStorage.setItem(`${JOURNEY_FLAG_PREFIX}${flag}_${isMockMode() ? 'mock' : 'live'}`, 'true');
}

export function clearSession(): void {
  Object.keys(localStorage)
    .filter((k) => k.startsWith(JOURNEY_FLAG_PREFIX))
    .forEach((k) => localStorage.removeItem(k));
  localStorage.removeItem(SESSION_TOKEN_KEY);
  localStorage.removeItem(`${TARGET_ROLE_KEY}_mock`);
  localStorage.removeItem(`${TARGET_ROLE_KEY}_live`);
  localStorage.removeItem(`${ACTIVE_PROFILE_ID_KEY}_mock`);
  localStorage.removeItem(`${ACTIVE_PROFILE_ID_KEY}_live`);
  localStorage.removeItem(ACTIVE_PROFILE_ID_KEY); // key used by older builds
}

// Mock switch logic
export function isMockMode(): boolean {
  const override = localStorage.getItem(MOCK_OVERRIDE_KEY);
  if (override !== null) {
    return override === 'true';
  }
  return import.meta.env.VITE_USE_MOCK === 'true' || !import.meta.env.VITE_API_BASE_URL;
}

export function setMockMode(enabled: boolean): void {
  localStorage.setItem(MOCK_OVERRIDE_KEY, String(enabled));
}

/**
 * Per-module live switch. The backend is built module by module, so modules that aren't built yet
 * keep using example data (and say so on their page) while the others use the server.
 * - The "Example data" switch in the header (isMockMode) puts every module on example data.
 * - Otherwise a module is live if it is listed in VITE_LIVE_MODULES (comma-separated); unset = all live.
 *
 * Profile ids: `profile` is live whenever any module is live, and example-data modules never send
 * the profile id anywhere, so a mock profile id is never sent to the server.
 */
export type ModuleId = 'profile' | 'resume' | 'gaps' | 'learning' | 'recommendations' | 'portfolio' | 'market';

export function isModuleLive(module: ModuleId): boolean {
  if (isMockMode()) return false;
  const listed = (import.meta.env.VITE_LIVE_MODULES as string | undefined)?.trim();
  if (!listed) return true;
  return listed.split(',').map((m) => m.trim()).includes(module);
}

/**
 * True when this module shows example data only because it isn't built yet (the server is used for
 * other modules). False when the header "Example data" switch is on: then everything is example data on purpose.
 */
export function isUnbuiltModule(module: ModuleId): boolean {
  return !isMockMode() && !isModuleLive(module);
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001/api';

// Create configured Axios instance
export const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 45000, // 45s for heavy AI operations (NLP & Embedding calculation)
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to attach session token and active profile
apiClient.interceptors.request.use((config) => {
  const token = getOrCreateSessionToken();
  config.headers['X-Session-Token'] = token;
  config.headers['Authorization'] = `Bearer ${token}`;
  return config;
}, (error) => {
  return Promise.reject(error);
});

// Response interceptor to handle errors gracefully (FR-73)
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Return sanitized error object without exposing sensitive internals
    const detail = error.response?.data?.detail;
    const message =
      (typeof detail === 'string' ? detail : null) ||
      error.response?.data?.message ||
      (error.response ? `Request failed (${error.response.status}).` : 'Could not reach the SkillForge server. Check that the backend is running.');
    return Promise.reject(new ApiError(message, error.response?.status));
  }
);

export default apiClient;
