// Small display helpers.

/** The backend sends UTC times without a "Z"; add it so the browser shows local time. */
export function toDate(iso: string): Date {
  return new Date(/[zZ]|[+-]\d\d:\d\d$/.test(iso) ? iso : `${iso}Z`);
}

/** "8 Dec" (or "8 Dec 2025" for another year). */
export function shortDate(iso: string): string {
  const date = toDate(iso);
  const sameYear = date.getFullYear() === new Date().getFullYear();
  return date.toLocaleDateString("en-GB", { day: "numeric", month: "short", ...(sameYear ? {} : { year: "numeric" }) });
}

/** "8 Dec, 14:05" */
export function dateTime(iso: string): string {
  return toDate(iso).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

// Every course gets its own highlighter colour, picked from its name,
// so "SE" is always the same colour everywhere in the app.
const COURSE_COLOURS = [
  { bg: "bg-marker", text: "text-ink", strip: "bg-marker" },
  { bg: "bg-mint", text: "text-mint-ink", strip: "bg-mint" },
  { bg: "bg-sky", text: "text-sky-ink", strip: "bg-sky" },
  { bg: "bg-lilac", text: "text-lilac-ink", strip: "bg-lilac" },
  { bg: "bg-peach", text: "text-peach-ink", strip: "bg-peach" },
  { bg: "bg-coral", text: "text-coral-ink", strip: "bg-coral" },
];

export function courseColour(course: string) {
  let hash = 0;
  for (const char of course.toUpperCase()) hash = (hash * 31 + char.charCodeAt(0)) >>> 0;
  return COURSE_COLOURS[hash % COURSE_COLOURS.length];
}

/** Score -> colour words for badges. */
export function scoreTone(percent: number | null): { bg: string; text: string; label: string } {
  if (percent === null) return { bg: "bg-raised", text: "text-muted", label: "Not tested" };
  if (percent >= 80) return { bg: "bg-mint", text: "text-mint-ink", label: `${percent}%` };
  if (percent >= 50) return { bg: "bg-peach", text: "text-peach-ink", label: `${percent}%` };
  return { bg: "bg-coral", text: "text-coral-ink", label: `${percent}%` };
}
