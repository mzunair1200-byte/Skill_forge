import React, { useState } from 'react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import AuthLayout, { PasswordField, RememberMe, TextField } from '../Components/Auth/AuthLayout';
import ErrorAlert from '../Components/Common/ErrorAlert';
import { Button } from '../Components/UI/primitives';
import { checkEmail } from '../utils/auth';

interface LoginPageProps {
  onNavigate: (page: PageId) => void;
  /** Page to open after logging in (the page the user tried to open). */
  returnTo?: PageId;
}

/** Log in (FR-02, UC-13). */
export const LoginPage: React.FC<LoginPageProps> = ({ onNavigate, returnTo }) => {
  const { login, authNotice, isGuest } = useProfile();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(true);
  const [errors, setErrors] = useState<{ email?: string; password?: string }>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const found = { email: checkEmail(email), password: password ? undefined : 'Please enter your password.' };
    setErrors(found);
    setFormError(null);
    if (found.email || found.password) return;
    setBusy(true);
    try {
      await login(email.trim(), password, rememberMe);
      onNavigate(returnTo ?? 'dashboard');
    } catch (err) {
      setFormError(err instanceof Error ? err.message : 'We couldn’t log you in. Please try again.');
      setBusy(false);
    }
  };

  return (
    <AuthLayout
      title="Welcome back"
      description={returnTo ? 'Please log in to continue where you were.' : 'Log in to pick up your career journey where you left off.'}
      photoCaption="Your resume, skills and plans are waiting where you left them."
    >
      {authNotice && !formError && (
        <p role="status" className="mb-5 rounded-xl border border-line bg-soft px-4 py-3 text-sm">
          {authNotice}
        </p>
      )}
      {isGuest && (
        <p className="mb-5 rounded-xl border border-line bg-soft px-4 py-3 text-sm">
          You’re using SkillForge as a guest. Logging in opens your account instead, and what you did as a guest is left
          behind. To keep it, <button type="button" onClick={() => onNavigate('signup')} className="font-medium underline underline-offset-4">sign up instead</button>.
        </p>
      )}
      {formError && <ErrorAlert className="mb-5" title="We couldn’t log you in" message={formError} />}

      <form onSubmit={submit} noValidate className="flex flex-col gap-5">
        <TextField
          id="login-email"
          label="Email"
          type="email"
          autoComplete="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          error={errors.email}
        />
        <PasswordField
          id="login-password"
          label="Password"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          error={errors.password}
        />
        <RememberMe checked={rememberMe} onChange={setRememberMe} />
        <Button type="submit" size="lg" disabled={busy} className="mt-1 w-full">
          {busy ? 'Logging in…' : 'Log in'}
        </Button>
      </form>

      <p className="mt-8 text-sm text-fg-muted">
        New to SkillForge?{' '}
        <button type="button" onClick={() => onNavigate('signup')} className="font-medium text-fg underline-offset-4 hover:underline">
          Create a free account
        </button>
      </p>
    </AuthLayout>
  );
};

export default LoginPage;
