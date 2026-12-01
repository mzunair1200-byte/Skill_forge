import React, { useState } from 'react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import AuthLayout, { PasswordField, RememberMe, TextField } from '../Components/Auth/AuthLayout';
import ErrorAlert from '../Components/Common/ErrorAlert';
import { Button } from '../Components/UI/primitives';
import { ApiError } from '../API_Client/client';
import { checkEmail, checkName, checkNewPassword, PASSWORD_HINT } from '../utils/auth';

interface SignupPageProps {
  onNavigate: (page: PageId) => void;
  /** Page to open after signing up (the page the user tried to open). */
  returnTo?: PageId;
}

/** Create an account (FR-02, UC-13). New accounts start at step 1: the resume. */
export const SignupPage: React.FC<SignupPageProps> = ({ onNavigate, returnTo }) => {
  const { signup } = useProfile();
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(true);
  const [errors, setErrors] = useState<{ name?: string; email?: string; password?: string }>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [emailTaken, setEmailTaken] = useState(false);
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const found = { name: checkName(name), email: checkEmail(email), password: checkNewPassword(password) };
    setErrors(found);
    setFormError(null);
    setEmailTaken(false);
    if (found.name || found.email || found.password) return;
    setBusy(true);
    try {
      await signup(name.trim(), email.trim(), password, rememberMe);
      onNavigate(returnTo ?? 'resume');
    } catch (err) {
      setEmailTaken(err instanceof ApiError && err.status === 409);
      setFormError(err instanceof Error ? err.message : 'We couldn’t create your account. Please try again.');
      setBusy(false);
    }
  };

  return (
    <AuthLayout
      title="Create your account"
      description="It’s free. Your account keeps your resume, skills and plans in one place, so you can come back any time."
      photoCaption="Find your way into the career you want."
    >
      {formError && <ErrorAlert className="mb-5" title="We couldn’t create your account" message={formError} />}
      {emailTaken && (
        <p className="-mt-2 mb-5 text-sm">
          <button type="button" onClick={() => onNavigate('login')} className="font-medium underline underline-offset-4">
            Log in instead
          </button>
        </p>
      )}

      <form onSubmit={submit} noValidate className="flex flex-col gap-5">
        <TextField
          id="signup-name"
          label="Your name"
          autoComplete="name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          error={errors.name}
        />
        <TextField
          id="signup-email"
          label="Email"
          type="email"
          autoComplete="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          error={errors.email}
        />
        <PasswordField
          id="signup-password"
          label="Password"
          autoComplete="new-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          error={errors.password}
          hint={PASSWORD_HINT}
        />
        <RememberMe checked={rememberMe} onChange={setRememberMe} />
        <Button type="submit" size="lg" disabled={busy} className="mt-1 w-full">
          {busy ? 'Creating your account…' : 'Create account'}
        </Button>
      </form>

      <p className="mt-8 text-sm text-fg-muted">
        Already have an account?{' '}
        <button type="button" onClick={() => onNavigate('login')} className="font-medium text-fg underline-offset-4 hover:underline">
          Log in
        </button>
      </p>
    </AuthLayout>
  );
};

export default SignupPage;
