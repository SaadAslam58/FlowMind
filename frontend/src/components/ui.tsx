// Small building blocks shared by every tab, so they all look the same.

import type { ReactNode } from "react";
import { AlertTriangle, Info, Loader2 } from "lucide-react";
import { courseColour, scoreTone } from "@/lib/format";

const base =
  "inline-flex min-h-10 items-center justify-center gap-2 rounded-full px-4 text-sm font-semibold transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-50";

/** Button styles: <button className={button.primary}> */
export const button = {
  primary: `${base} bg-accent text-on-accent hover:brightness-105 active:translate-y-px`,
  ink: `${base} bg-inverse text-on-inverse hover:opacity-90 active:translate-y-px`,
  ghost: `${base} border border-line-strong bg-paper text-ink hover:bg-raised`,
  quiet: `${base} text-muted hover:bg-raised hover:text-ink`,
  danger: `${base} text-coral-ink hover:bg-coral`,
};

export const input =
  "min-h-11 w-full rounded-2xl border border-line-strong bg-paper px-4 text-sm text-ink placeholder:text-subtle focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/25";

/** Big serif page title. `mark` is the word painted with the highlighter. */
export function PageTitle({ before, mark, after, children }: { before?: string; mark: string; after?: string; children?: ReactNode }) {
  return (
    <div className="rise mb-7 sm:mb-9">
      <h1 className="font-serif text-[2.1rem] leading-[1.1] font-semibold tracking-tight text-ink sm:text-5xl">
        {before} <span className="marker">{mark}</span>
        {after}
      </h1>
      {children && <p className="mt-3 max-w-xl text-[15px] leading-relaxed text-muted">{children}</p>}
    </div>
  );
}

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`shadow-card rounded-3xl border border-line bg-paper ${className}`}>{children}</div>;
}

export function CourseTag({ course }: { course: string }) {
  const colour = courseColour(course);
  return (
    <span className={`inline-flex max-w-40 items-center truncate rounded-full px-2.5 py-0.5 text-xs font-bold tracking-wide ${colour.bg} ${colour.text}`}>
      {course}
    </span>
  );
}

export function ScoreBadge({ percent }: { percent: number | null }) {
  const tone = scoreTone(percent);
  return (
    <span className={`inline-flex shrink-0 items-center rounded-full px-2.5 py-0.5 text-xs font-bold ${tone.bg} ${tone.text}`}>
      {tone.label}
    </span>
  );
}

/** Shows which data structure / algorithm powers a feature (for the DSA course). */
export function DsaTag({ children }: { children: ReactNode }) {
  return (
    <span className="inline-flex shrink-0 items-center rounded-md border border-dashed border-line-strong px-1.5 py-0.5 font-mono text-[10.5px] font-medium tracking-tight text-subtle">
      {children}
    </span>
  );
}

export function Callout({ tone = "info", children }: { tone?: "info" | "error"; children: ReactNode }) {
  const Icon = tone === "error" ? AlertTriangle : Info;
  const colours = tone === "error" ? "bg-coral text-coral-ink" : "bg-sky text-sky-ink";
  return (
    <div role={tone === "error" ? "alert" : "status"} className={`flex gap-3 rounded-2xl px-4 py-3 text-sm leading-relaxed ${colours}`}>
      <Icon className="mt-0.5 size-4 shrink-0" aria-hidden />
      <div className="wrap-anywhere min-w-0">{children}</div>
    </div>
  );
}

export function Spinner({ label }: { label: string }) {
  return (
    <div className="flex items-center justify-center gap-2 py-16 text-sm text-muted" role="status">
      <Loader2 className="size-4 animate-spin" aria-hidden />
      {label}
    </div>
  );
}

export function Empty({ icon, title, children }: { icon: ReactNode; title: string; children?: ReactNode }) {
  return (
    <div className="rise flex flex-col items-center rounded-3xl border-2 border-dashed border-line-strong px-6 py-14 text-center">
      <div className="mb-4 grid size-14 place-items-center rounded-2xl bg-marker text-ink">{icon}</div>
      <p className="font-serif text-xl font-semibold text-ink">{title}</p>
      {children && <div className="mt-2 max-w-sm text-sm leading-relaxed text-muted">{children}</div>}
    </div>
  );
}
