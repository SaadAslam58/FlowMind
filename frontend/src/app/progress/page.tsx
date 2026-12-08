"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { BookOpen, ClipboardCheck, Sparkles, TrendingUp } from "lucide-react";
import { Callout, Card, CourseTag, DsaTag, Empty, PageTitle, ScoreBadge, Spinner, button } from "@/components/ui";
import { api, errorMessage } from "@/lib/api";
import { dateTime, scoreTone, shortDate } from "@/lib/format";
import { openNote, testNote, useNotesVersion } from "@/lib/store";
import type { Progress } from "@/lib/types";

// =====================================================================
// TAB 4 - PROGRESS
//   Revise next     -> the backend's min-heap (DSA 5): lowest score first,
//                      never-tested notes before everything else
//   Recent activity -> the backend's linked list (DSA 1)
// =====================================================================

export default function ProgressPage() {
  const router = useRouter();
  const version = useNotesVersion();
  const [data, setData] = useState<{ version: number; progress?: Progress; error?: string } | null>(null);

  useEffect(() => {
    api
      .progress()
      .then((progress) => setData({ version, progress }))
      .catch((err) => setData({ version, error: errorMessage(err) }));
  }, [version]);

  const title = (
    <PageTitle before="Your" mark="progress">
      How your tests are going, and what to revise next.
    </PageTitle>
  );

  if (data?.version !== version) return (<div>{title}<Spinner label="Adding up your scores…" /></div>);
  if (!data.progress) return (<div>{title}<Callout tone="error">{data.error}</Callout></div>);

  const p = data.progress;
  if (p.notes_count === 0) {
    return (
      <div>
        {title}
        <Empty icon={<TrendingUp className="size-6" />} title="Nothing to show yet">
          Make some notes and take a test. Your scores will show up here.
          <div className="mt-5">
            <Link href="/" className={button.primary}>
              <Sparkles className="size-4" aria-hidden /> Create notes
            </Link>
          </div>
        </Empty>
      </div>
    );
  }

  const stats = [
    { label: "Notes", value: String(p.notes_count), tone: "bg-sky text-sky-ink" },
    { label: "Tests taken", value: String(p.tests_taken), tone: "bg-lilac text-lilac-ink" },
    { label: "Average", value: p.average_percent === null ? "–" : `${p.average_percent}%`, tone: "bg-marker text-ink" },
    { label: "Best", value: p.best_percent === null ? "–" : `${p.best_percent}%`, tone: "bg-mint text-mint-ink" },
  ];

  return (
    <div>
      {title}

      <div className="rise grid grid-cols-2 gap-3 lg:grid-cols-4">
        {stats.map((s) => (
          <div key={s.label} className={`rounded-3xl p-5 ${s.tone}`}>
            <p className="text-xs font-bold tracking-wide uppercase opacity-75">{s.label}</p>
            <p className="mt-1 font-serif text-4xl font-semibold">{s.value}</p>
          </div>
        ))}
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        {/* Revise next: min-heap */}
        <section className="min-w-0">
          <h2 className="flex flex-wrap items-center gap-2 font-serif text-2xl font-semibold text-ink">
            Revise next <DsaTag>DSA · Min-heap</DsaTag>
          </h2>
          <p className="mt-1 text-sm text-muted">Your weakest notes first. Never tested counts as weakest.</p>
          <ul className="mt-4 space-y-3">
            {p.revise_next.map((note, i) => (
              <li key={note.id}>
                <Card className="flex min-w-0 items-center gap-4 p-4">
                  <span className="font-serif text-3xl font-semibold text-line-strong">{i + 1}</span>
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <CourseTag course={note.course} />
                      <ScoreBadge percent={note.best_score} />
                    </div>
                    <p className="wrap-anywhere mt-1.5 font-semibold text-ink">{note.title}</p>
                  </div>
                  <div className="flex shrink-0 flex-col gap-1.5 sm:flex-row">
                    <button
                      type="button"
                      onClick={() => {
                        testNote(note.id);
                        router.push("/test");
                      }}
                      className={`${button.primary} min-h-9 px-3`}
                      aria-label={`Test me on ${note.title}`}
                    >
                      <ClipboardCheck className="size-4" aria-hidden />
                      <span className="hidden sm:inline">Test</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        openNote(note.id);
                        router.push("/notes");
                      }}
                      className={`${button.ghost} min-h-9 px-3`}
                      aria-label={`Read ${note.title}`}
                    >
                      <BookOpen className="size-4" aria-hidden />
                      <span className="hidden sm:inline">Read</span>
                    </button>
                  </div>
                </Card>
              </li>
            ))}
          </ul>
        </section>

        {/* Recent tests */}
        <section className="min-w-0">
          <h2 className="font-serif text-2xl font-semibold text-ink">Recent tests</h2>
          <p className="mt-1 text-sm text-muted">Your latest results, newest first.</p>
          {p.recent_tests.length === 0 ? (
            <p className="mt-4 rounded-3xl border-2 border-dashed border-line-strong p-6 text-center text-sm text-muted">
              No tests yet. Open the Test tab and pick a note.
            </p>
          ) : (
            <Card className="mt-4 divide-y divide-line">
              {p.recent_tests.map((t, i) => {
                const tone = scoreTone(t.percent);
                return (
                  <div key={i} className="flex min-w-0 items-center gap-3 px-4 py-3">
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-semibold text-ink">{t.title}</p>
                      <div className="mt-1.5 h-2 overflow-hidden rounded-full bg-raised">
                        <div className={`h-full rounded-full ${tone.bg}`} style={{ width: `${Math.max(t.percent, 3)}%` }} />
                      </div>
                    </div>
                    <div className="shrink-0 text-right">
                      <p className={`text-sm font-bold ${tone.text === "text-muted" ? "text-ink" : tone.text}`}>
                        {t.correct}/{t.total}
                      </p>
                      <p className="text-[11px] text-subtle">{shortDate(t.created_at)}</p>
                    </div>
                  </div>
                );
              })}
            </Card>
          )}
        </section>
      </div>

      {/* Activity: linked list */}
      <section className="mt-10">
        <h2 className="flex flex-wrap items-center gap-2 font-serif text-2xl font-semibold text-ink">
          Recent activity <DsaTag>DSA · Linked list</DsaTag>
        </h2>
        <p className="mt-1 text-sm text-muted">What you did since the backend last started ({p.activity_count} in the list).</p>
        {p.activity.length === 0 ? (
          <p className="mt-4 text-sm text-subtle">Nothing yet.</p>
        ) : (
          <ol className="mt-5 border-l-2 border-dashed border-line-strong pl-5">
            {p.activity.map((a, i) => (
              <li key={i} className="relative pb-5 last:pb-0">
                <span
                  className={`absolute top-1 -left-[27px] size-3 rounded-full ring-4 ring-desk ${
                    a.action === "Deleted" ? "bg-coral-ink" : a.action === "Took a test" ? "bg-accent" : "bg-mint-ink"
                  }`}
                  aria-hidden
                />
                <p className="wrap-anywhere text-sm text-ink-soft">
                  <span className="font-semibold text-ink">{a.action}</span> · {a.title}
                  {a.detail && a.action === "Took a test" && <span className="text-muted"> ({a.detail})</span>}
                </p>
                <p className="text-xs text-subtle">{dateTime(a.timestamp)}</p>
              </li>
            ))}
          </ol>
        )}
      </section>
    </div>
  );
}
