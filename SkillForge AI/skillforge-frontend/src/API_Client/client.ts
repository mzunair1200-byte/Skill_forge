import axios, { AxiosInstance } from 'axios';

// Storage keys
const AUTH_TOKEN_KEY = 'skillforge_auth_token';
const MOCK_OVERRIDE_KEY = 'skillforge_use_mock';
const TARGET_ROLE_KEY = 'skillforge_target_role';
// Keys used by builds before accounts existed; removed on login/logout.
const LEGACY_KEYS = [
  'skillforge_session_token',
  'skillforge_active_profile_id',
  'skillforge_active_profile_id_mock',
  'skillforge_active_profile_id_live',
];

/** Fired when the server says the login has ended (401), so the app can show the Log in page. */
export const AUTH_EXPIRED_EVENT = 'skillforge:auth-expired';

export class ApiError extends Error {
  status?: number;
  constructor(message: string, status?: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

/**
 * Login token (FR-02). Example-data mode and live mode keep separate tokens, so a pretend login is
 * never sent to the server. "Remember me" keeps the token in localStorage (stays after the browser
 * closes); otherwise sessionStorage (ends with the tab), matching the server's 30 days / 24 hours.
 */
function authTokenKey(): string {
  return `${AUTH_TOKEN_KEY}_${isMockMode() ? 'mock' : 'live'}`;
}

export function getAuthToken(): string | null {
  const key = authTokenKey();
  return localStorage.getItem(key) ?? sessionStorage.getItem(key);
}

export function saveAuthToken(token: string, rememberMe: boolean): void {
  const key = authTokenKey();
  localStorage.removeItem(key);
  sessionStorage.removeItem(key);
  (rememberMe ? localStorage : sessionStorage).setItem(key, token);
  LEGACY_KEYS.forEach((k) => localStorage.removeItem(k));
}

export function clearAuthToken(): void {
  const key = authTokenKey();
  localStorage.removeItem(key);
  sessionStorage.removeItem(key);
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

/**
 * Records which account last logged in on this browser. Returns true if it is a different account
 * from last time, so the previous user's journey progress can be cleared.
 */
export function rememberAccount(accountId: string): boolean {
  const key = `skillforge_last_account_${isMockMode() ? 'mock' : 'live'}`;
  const previous = localStorage.getItem(key);
  localStorage.setItem(key, accountId);
  return previous !== null && previous !== accountId;
}

/** Forgets this browser's journey progress (target career, flags). Called on log out and account/data deletion. */
export function clearLocalProgress(): void {
  Object.keys(localStorage)
    .filter((k) => k.startsWith(JOURNEY_FLAG_PREFIX))
    .forEach((k) => localStorage.removeItem(k));
  localStorage.removeItem(`${TARGET_ROLE_KEY}_mock`);
  localStorage.removeItem(`${TARGET_ROLE_KEY}_live`);
  LEGACY_KEYS.forEach((k) => localStorage.removeItem(k));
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
 * - The "Example data" switch on the Account page (isMockMode) puts every module on example data.
 * - Otherwise a module is live if it is listed in VITE_LIVE_MODULES (comma-separated); unset = all live.
 *
 * Accounts and profiles belong to the `profile` module: when it is live, login and the profile use the server.
 * Example-data modules never send the profile id anywhere.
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
 * other modules). False when the "Example data" switch (Account page) is on: then everything is example data on purpose.
 */
export function isUnbuiltModule(module: ModuleId): boolean {
  return !isMockMode() && !isModuleLive(module);
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8001/api';

// Create configured Axios instance
export const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 45000, // 45s for heavy AI operations (NLP & Embedding calculation)
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor: attach the login token, if any.
apiClient.interceptors.request.use((config) => {
  const token = getAuthToken();
  if (token) config.headers['Authorization'] = `Bearer ${token}`;
  return config;
}, (error) => {
  return Promise.reject(error);
});

// Response interceptor to handle errors gracefully (FR-73)
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Return sanitized error object without exposing sensitive internals
    const status: number | undefined = error.response?.status;
    const url: string = error.config?.url ?? '';
    // A 401 on anything but the login/sign-up forms means the login has ended (expired, logged out elsewhere).
    if (status === 401 && !url.startsWith('/auth/login') && !url.startsWith('/auth/register') && getAuthToken()) {
      clearAuthToken();
      window.dispatchEvent(new Event(AUTH_EXPIRED_EVENT));
    }
    const detail = error.response?.data?.detail;
    const message =
      (typeof detail === 'string' ? detail : null) ||
      error.response?.data?.message ||
      (error.response ? `Request failed (${error.response.status}).` : 'Could not reach the SkillForge server. Check that the backend is running.');
    return Promise.reject(new ApiError(message, status));
  }
);

export default apiClient;
