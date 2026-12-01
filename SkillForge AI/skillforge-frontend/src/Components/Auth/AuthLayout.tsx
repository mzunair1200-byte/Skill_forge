import React, { useState } from 'react';
import { Eye, EyeOff } from 'lucide-react';
import Photo from '../UI/Photo';
import { PHOTOS } from '../../utils/photos';
import { cx, inputClass } from '../../utils/ui';

interface AuthLayoutProps {
  title: string;
  description: string;
  /** Text over the photo (left column on large screens). */
  photoCaption: string;
  children: React.ReactNode;
}

/** Log in / Sign up frame: muted photo on the left (large screens only), the form on the right. */
export const AuthLayout: React.FC<AuthLayoutProps> = ({ title, description, photoCaption, children }) => (
  <div className="grid grid-cols-1 gap-6 lg:min-h-[640px] lg:grid-cols-2">
    <div className="relative isolate hidden overflow-hidden rounded-3xl bg-zinc-900 lg:block">
      <Photo photo={PHOTOS.forestPath} width={1200} eager decorative className="absolute inset-0 -z-10" />
      <div className="absolute inset-0 -z-10 bg-gradient-to-t from-zinc-950/80 via-zinc-950/30 to-transparent" aria-hidden="true" />
      <p className="absolute inset-x-10 bottom-10 max-w-sm text-3xl font-normal leading-tight tracking-tight text-white">{photoCaption}</p>
    </div>

    <div className="flex flex-col justify-center px-1 py-4 sm:px-10 lg:px-14">
      <div className="mx-auto w-full max-w-sm">
        <h1 className="text-3xl font-medium tracking-tight sm:text-4xl">{title}</h1>
        <p className="mt-3 text-[15px] leading-relaxed text-fg-muted">{description}</p>
        <div className="mt-8">{children}</div>
      </div>
    </div>
  </div>
);

interface TextFieldProps extends React.InputHTMLAttributes<HTMLInputElement> {
  id: string;
  label: string;
  /** Error under the field. */
  error?: string;
  /** Help text under the field (hidden while an error shows). */
  hint?: string;
}

/** Labelled input with its error or hint linked for screen readers. */
export const TextField: React.FC<TextFieldProps> = ({ id, label, error, hint, className = '', ...rest }) => {
  const noteId = `${id}-note`;
  const note = error ?? hint;
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-sm font-medium">
        {label}
      </label>
      <input
        id={id}
        aria-invalid={error ? true : undefined}
        aria-describedby={note ? noteId : undefined}
        className={cx(inputClass, error && '!border-danger', className)}
        {...rest}
      />
      {note && (
        <p id={noteId} className={cx('text-[13px]', error ? 'text-danger' : 'text-fg-subtle')}>
          {note}
        </p>
      )}
    </div>
  );
};

/** Password input with a show/hide button. */
export const PasswordField: React.FC<Omit<TextFieldProps, 'type'>> = (props) => {
  const [visible, setVisible] = useState(false);
  return (
    <div className="relative">
      <TextField {...props} type={visible ? 'text' : 'password'} className="pr-11" />
      <button
        type="button"
        onClick={() => setVisible((v) => !v)}
        aria-label={visible ? 'Hide password' : 'Show password'}
        aria-pressed={visible}
        className="absolute right-1 top-[29px] flex h-9 w-9 items-center justify-center rounded-lg text-fg-subtle hover:text-fg"
      >
        {visible ? <EyeOff size={17} aria-hidden="true" /> : <Eye size={17} aria-hidden="true" />}
      </button>
    </div>
  );
};

/** "Remember me" checkbox with a plain explanation. */
export const RememberMe: React.FC<{ checked: boolean; onChange: (value: boolean) => void }> = ({ checked, onChange }) => (
  <label className="flex cursor-pointer items-start gap-2.5 text-sm">
    <input
      type="checkbox"
      checked={checked}
      onChange={(e) => onChange(e.target.checked)}
      className="mt-0.5 h-4 w-4 rounded border-line-strong accent-zinc-900 dark:accent-white"
    />
    <span>
      Keep me logged in
      <span className="block text-[13px] text-fg-subtle">For 30 days on this device. Leave it off on a shared computer.</span>
    </span>
  </label>
);

export default AuthLayout;
