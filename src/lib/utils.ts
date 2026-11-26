import { clsx, type ClassValue } from 'clsx';
import readingTime from 'reading-time';
import { twMerge } from 'tailwind-merge';

/**
 * Merges Tailwind CSS class names safely, resolving conflicting utilities.
 */
export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}

export interface ReadingStats {
  wordCount: number;
  readingTimeMinutes: number;
  text: string;
  formatted: string;
}

/**
 * Computes exact word count and estimated reading time for markdown/MDX content.
 */
export function getReadingStats(content: string): ReadingStats {
  const cleaned = content
    .replace(/^---[\s\S]*?---/, '')
    .replace(/```[\s\S]*?```/g, (block) => block.replace(/```[^\n]*\n?/, '').replace(/```$/, ''))
    .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/[#>*_`~|-]+/g, ' ')
    .trim();

  const stats = readingTime(cleaned || content);
  const wordCount = stats.words;
  const readingTimeMinutes = Math.max(1, Math.ceil(stats.minutes));
  const text = `${readingTimeMinutes} min read`;

  return {
    wordCount,
    readingTimeMinutes,
    text,
    formatted: `${text} • ${wordCount.toLocaleString('en-US')} words`,
  };
}

/**
 * Formats a Date into a concise human-readable string (e.g., "Nov 25, 2026").
 */
export function formatDate(date: Date, style: 'short' | 'long' = 'short'): string {
  return new Intl.DateTimeFormat('en-US', {
    year: 'numeric',
    month: style === 'long' ? 'long' : 'short',
    day: 'numeric',
    timeZone: 'UTC',
  }).format(date);
}

/**
 * Converts a documentation category label into a URL-safe slug.
 * e.g. "Cloud & FinOps" -> "cloud-finops"
 */
export function slugifyCategory(cat: string): string {
  return cat
    .toLowerCase()
    .trim()
    .replace(/&/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

export interface StatusMediaItem {
  src: string;
  alt: string;
}

/**
 * Normalizes single (`image` / `imageAlt`) and multi (`images`) status media frontmatter fields.
 */
export function getStatusMedia(data: {
  image?: string;
  imageAlt?: string;
  images?: Array<{ src: string; alt?: string }>;
  shortId: string;
}): StatusMediaItem[] {
  if (data.images && data.images.length > 0) {
    return data.images.map((item, idx) => ({
      src: item.src,
      alt: item.alt ?? `Media attachment ${idx + 1} for status /s/${data.shortId}`,
    }));
  }
  if (data.image) {
    return [
      {
        src: data.image,
        alt: data.imageAlt ?? `Media attachment for status /s/${data.shortId}`,
      },
    ];
  }
  return [];
}
