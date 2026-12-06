import React from 'react';
import { cx } from '../../utils/ui';

interface PhotoProps {
  photo: { src: (width: number) => string; alt: string };
  /** Width to request from the image CDN. */
  width?: number;
  className?: string;
  /** Decorative photos are hidden from screen readers. */
  decorative?: boolean;
  /** Load straight away (above the fold) instead of lazily. */
  eager?: boolean;
}

/**
 * A photo that fills its box. Colour is muted so photos sit calmly next to the zinc palette;
 * the dark background shows if the image can't load.
 */
export const Photo: React.FC<PhotoProps> = ({ photo, width = 1200, className = '', decorative = false, eager = false }) => (
  <img
    src={photo.src(width)}
    srcSet={`${photo.src(Math.round(width / 2))} ${Math.round(width / 2)}w, ${photo.src(width)} ${width}w`}
    sizes="(max-width: 768px) 100vw, 50vw"
    alt={decorative ? '' : photo.alt}
    aria-hidden={decorative ? true : undefined}
    loading={eager ? 'eager' : 'lazy'}
    decoding="async"
    className={cx('h-full w-full bg-zinc-800 object-cover saturate-[.55]', className)}
  />
);

/** The SkillForge mark: a thin eight-point star. */
/**
 * SkillForge logo: "Summit" (user's pick, 2026-12-06): your career is the summit, the flag marks where you are going.
 * Colours from the user's palette: burgundy tile (#610C27), off-white mountain (#EFECE9), blush flag (#E3C1B4).
 * Fixed colours; same drawing as public/favicon.svg.
 */
export const LogoMark: React.FC<{ className?: string }> = ({ className = '' }) => (
  <svg viewBox="0 0 32 32" aria-hidden="true" className={className}>
    <rect width="32" height="32" rx="8" fill="#610C27" />
    <path d="M5 24.5 L13.2 11.5 L17.4 18 L20.2 14 L27 24.5 Z" fill="#EFECE9" />
    <path d="M13.2 11.5 V5.5" stroke="#E3C1B4" strokeWidth="1.8" strokeLinecap="round" />
    <path d="M13.2 5.6 L18.4 7.4 L13.2 9.2 Z" fill="#E3C1B4" />
  </svg>
);

export default Photo;
