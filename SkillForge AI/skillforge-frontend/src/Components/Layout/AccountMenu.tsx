import React, { useEffect, useRef, useState } from 'react';
import { ChevronDown, LogOut, UserRound } from 'lucide-react';
import { Account } from '../../API_Client/types';
import { cx } from '../../utils/ui';

interface AccountMenuProps {
  account: Account;
  onOpenProfile: () => void;
  onLogout: () => void;
}

/** Header button with the user's name; opens a small menu (profile, log out). */
export const AccountMenu: React.FC<AccountMenuProps> = ({ account, onOpenProfile, onLogout }) => {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);
  const buttonRef = useRef<HTMLButtonElement>(null);

  // Close on a click outside or on Escape.
  useEffect(() => {
    if (!open) return;
    const onPointer = (e: PointerEvent) => {
      if (rootRef.current && !rootRef.current.contains(e.target as Node)) setOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setOpen(false);
        buttonRef.current?.focus();
      }
    };
    document.addEventListener('pointerdown', onPointer);
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('pointerdown', onPointer);
      document.removeEventListener('keydown', onKey);
    };
  }, [open]);

  const firstName = account.name.split(' ')[0] || account.name;
  const itemClass = 'flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-left text-sm hover:bg-subtle';

  return (
    <div ref={rootRef} className="relative">
      <button
        ref={buttonRef}
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        aria-haspopup="true"
        className="flex h-9 items-center gap-2 rounded-full pl-1 pr-2.5 text-sm font-medium hover:bg-subtle"
      >
        <span className="flex h-7 w-7 items-center justify-center rounded-full bg-accent-strong text-[13px] text-accent-fg" aria-hidden="true">
          {firstName.charAt(0).toUpperCase()}
        </span>
        <span className="hidden max-w-32 truncate sm:inline">{firstName}</span>
        <span className="sr-only sm:hidden">Account</span>
        <ChevronDown size={15} className={cx('text-fg-subtle transition-transform', open && 'rotate-180')} aria-hidden="true" />
      </button>

      {open && (
        <div className="absolute right-0 top-11 z-40 w-64 rounded-2xl border border-line bg-surface p-1.5 shadow-lg">
          <div className="border-b border-line px-3 pb-3 pt-2">
            <p className="truncate text-sm font-medium">{account.name}</p>
            <p className="truncate text-[13px] text-fg-muted">{account.email}</p>
          </div>
          <div className="pt-1.5">
            <button
              type="button"
              className={itemClass}
              onClick={() => {
                setOpen(false);
                onOpenProfile();
              }}
            >
              <UserRound size={16} className="text-fg-subtle" aria-hidden="true" />
              Your skills and account
            </button>
            <button
              type="button"
              className={itemClass}
              disabled={busy}
              onClick={() => {
                setBusy(true);
                onLogout();
              }}
            >
              <LogOut size={16} className="text-fg-subtle" aria-hidden="true" />
              {busy ? 'Logging out…' : 'Log out'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default AccountMenu;
