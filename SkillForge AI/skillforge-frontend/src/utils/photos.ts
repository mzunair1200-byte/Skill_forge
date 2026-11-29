/**
 * Photography used across the app (free Unsplash licence, loaded from Unsplash's image CDN).
 * The images need an internet connection; if one fails to load, its dark background still shows.
 */
const unsplash = (id: string) => (width: number) =>
  `https://images.unsplash.com/photo-${id}?auto=format&fit=crop&w=${width}&q=70`;

export const PHOTOS = {
  /** Pine forest in fog: landing hero. */
  forestFog: { src: unsplash('1476362555312-ab9e108a0b7e'), alt: 'Pine trees rising out of thick fog on a mountain slope' },
  /** Person walking a forest path in sunlight: the journey. */
  forestPath: { src: unsplash('1758438919146-f3f59a6d2544'), alt: 'A person walking along a forest path through beams of sunlight' },
  /** A trail that splits in two: choosing a career. */
  crossroads: { src: unsplash('1429743305873-d4065c15f93e'), alt: 'A forest trail splitting into two paths' },
  /** Hands typing on a laptop: studying. */
  studying: { src: unsplash('1515378960530-7c0da6231fb1'), alt: 'A student typing on a laptop' },
  /** Layered mountain ridges in haze: the bigger picture. */
  ridges: { src: unsplash('1508108712903-49b7ef9b1df8'), alt: 'Layers of mountain ridges fading into haze' },
};
