import React, { useState } from 'react';
import { LogOut } from 'lucide-react';
import { useProfile } from '../context/ProfileContext';
import { PageId } from '../Components/Layout/AppShell';
import ErrorAlert from '../Components/Common/ErrorAlert';
import Switch from '../Components/Layout/Switch';
import { Button, Card, PageHeader, SectionTitle } from '../Components/UI/primitives';

interface AccountPageProps {
  onNavigate: (page: PageId) => void;
}

/**
 * Account settings, kept apart from the Skills page (which holds what we learn from the resume):
 * who is logged in, sign up / log out, and deleting data or the account (FR-02, FR-08).
 */
export const AccountPage: React.FC<AccountPageProps> = ({ onNavigate }) => {
  const { account, isGuest, logout, resetAll, deleteAccount, mockMode, toggleMockMode } = useProfile();
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [confirmAccountDelete, setConfirmAccountDelete] = useState(false);
  const [deletingAccount, setDeletingAccount] = useState(false);
  const [accountDeleteError, setAccountDeleteError] = useState<string | null>(null);
  const [loggingOut, setLoggingOut] = useState(false);

  const handleDeleteAccount = async () => {
    setDeletingAccount(true);
    setAccountDeleteError(null);
    try {
      await deleteAccount(); // goes to the landing page when done
    } catch (err) {
      setAccountDeleteError(err instanceof Error ? err.message : 'Your account could not be deleted. Please try again.');
      setDeletingAccount(false);
    }
  };

  return (
    <div className="flex flex-col gap-8">
      <PageHeader title="Your account" description="Your login and your data. Your skills and resume details are on the Skills page." />

      <Card>
        <SectionTitle title={isGuest ? 'Guest account' : 'Logged in'} />
        {isGuest ? (
          <div className="flex flex-col gap-4">
            <p className="max-w-xl text-sm text-fg-muted">
              You’re using SkillForge as a guest. Your progress is kept on this browser only. Sign up to keep it and come back
              from any device.
            </p>
            <div className="flex flex-wrap gap-2">
              <Button onClick={() => onNavigate('signup')}>Sign up to save your progress</Button>
              <Button variant="ghost" onClick={() => onNavigate('login')}>I already have an account</Button>
            </div>
          </div>
        ) : account ? (
          <div className="flex flex-wrap items-center justify-between gap-4">
            <dl className="grid grid-cols-[auto_1fr] gap-x-6 gap-y-1 text-sm">
              <dt className="text-fg-muted">Name</dt>
              <dd className="font-medium">{account.name}</dd>
              <dt className="text-fg-muted">Email</dt>
              <dd className="font-medium">{account.email}</dd>
            </dl>
            <Button
              variant="secondary"
              disabled={loggingOut}
              onClick={() => {
                setLoggingOut(true);
                void logout();
              }}
            >
              <LogOut size={16} aria-hidden="true" />
              {loggingOut ? 'Logging out…' : 'Log out'}
            </Button>
          </div>
        ) : null}
      </Card>

      {/* Developer setting, moved off the sidebar in Phase F1 so the menu fits at 100% zoom. */}
      <Card>
        <SectionTitle
          title="For developers"
          description="Example data shows built-in sample results and doesn’t use the server. Turning it on or off reloads the page."
        />
        <Switch
          label="Example data"
          checked={mockMode}
          onChange={toggleMockMode}
          className="-mx-3 max-w-xs text-sm text-fg"
        />
      </Card>

      <Card className="border-danger/30">
        <SectionTitle title="Delete" description="These can’t be undone." />
        <div className="flex flex-col divide-y divide-line">
          <div className="flex flex-wrap items-center justify-between gap-3 pb-5">
            <div className="max-w-lg">
              <p className="text-sm font-semibold">Delete my data</p>
              <p className="text-[13px] text-fg-muted">
                Removes your resume, skills and all results, and keeps your account so you can start again.
              </p>
            </div>
            {confirmDelete ? (
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-sm font-medium">Delete your data?</span>
                <Button variant="danger" onClick={() => resetAll()}>Yes, delete my data</Button>
                <Button variant="ghost" onClick={() => setConfirmDelete(false)}>Cancel</Button>
              </div>
            ) : (
              <Button variant="danger" onClick={() => setConfirmDelete(true)}>Delete my data</Button>
            )}
          </div>
          <div className="flex flex-wrap items-center justify-between gap-3 pt-5">
            <div className="max-w-lg">
              <p className="text-sm font-semibold">Delete my account</p>
              <p className="text-[13px] text-fg-muted">
                {isGuest
                  ? 'Deletes this guest account and everything in it.'
                  : 'Deletes your account and everything in it, and logs you out.'}
              </p>
            </div>
            {confirmAccountDelete ? (
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-sm font-medium">Delete your account for good?</span>
                <Button variant="danger" disabled={deletingAccount} onClick={handleDeleteAccount}>
                  {deletingAccount ? 'Deleting…' : 'Yes, delete my account'}
                </Button>
                <Button variant="ghost" disabled={deletingAccount} onClick={() => setConfirmAccountDelete(false)}>Cancel</Button>
              </div>
            ) : (
              <Button variant="danger" onClick={() => setConfirmAccountDelete(true)}>Delete my account</Button>
            )}
          </div>
        </div>
        {accountDeleteError && <ErrorAlert className="mt-4" message={accountDeleteError} />}
      </Card>
    </div>
  );
};

export default AccountPage;
