// Form checks for Log in / Sign up. They match the server's rules (backend auth_service.py),
// so most mistakes are caught before the form is sent. The server checks again either way.

const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

export const PASSWORD_HINT = 'At least 8 characters, with a letter and a number.';

export function checkName(name: string): string | undefined {
  const clean = name.trim();
  if (!clean) return 'Please enter your name.';
  if (clean.length > 100) return 'Your name is too long (100 characters at most).';
  return undefined;
}

export function checkEmail(email: string): string | undefined {
  const clean = email.trim();
  if (!clean) return 'Please enter your email address.';
  if (clean.length > 254 || !EMAIL_RE.test(clean)) return 'Please enter a valid email address.';
  return undefined;
}

export function checkNewPassword(password: string): string | undefined {
  if (password.length < 8 || !/[A-Za-z]/.test(password) || !/\d/.test(password)) {
    return 'Your password must be at least 8 characters long and include a letter and a number.';
  }
  if (password.length > 128) return 'Your password is too long (128 characters at most).';
  return undefined;
}
