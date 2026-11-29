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
export const LogoMark: React.FC<{ className?: string }> = ({ className = '' }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" aria-hidden="true" className={className}>
    <path d="M12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6 5.6 18.4" />
  </svg>
);

export default Photo;
