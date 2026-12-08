"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { BookOpen, FileText, Presentation, Search, Sparkles, Type, X } from "lucide-react";
import { NoteReader } from "@/components/NoteReader";
import { Callout, CourseTag, DsaTag, Empty, PageTitle, ScoreBadge, Spinner, button, input } from "@/components/ui";
import { api, errorMessage } from "@/lib/api";
import { courseColour, shortDate } from "@/lib/format";
import { openNote, useNotesVersion, useSelection } from "@/lib/store";
import type { Course, NoteSummary, SortBy } from "@/lib/types";

// =====================================================================
// TAB 2 - NOTES
// All your study notes, by course. Search uses the backend's inverted index
// (DSA 3) and sorting uses its merge sort (DSA 4). Click a card to read it.
// =====================================================================

const SORTS: { id: SortBy; label: string }[] = [
  { id: "newest", label: "Newest" },
  { id: "oldest", label: "Oldest" },
  { id: "title", label: "A–Z" },
  { id: "score", label: "Best score" },
];

export default function NotesPage() {
  const { readId } = useSelection();
  return readId !== null ? <NoteReader id={readId} /> : <NoteShelf />;
}

function NoteShelf() {
  const version = useNotesVersion();
  const [course, setCourse] = useState("");
  const [sort, setSort] = useState<SortBy>("newest");
  const [typed, setTyped] = useState("");
  const [query, setQuery] = useState("");
  const [courses, setCourses] = useState<Course[]>([]);
  const [list, setList] = useState<{ key: string; notes: NoteSummary[]; error?: string } | null>(null);

  // Search a moment after typing stops, not on every key.
  useEffect(() => {
    const timer = window.setTimeout(() => setQuery(typed.trim()), 250);
    return () => window.clearTimeout(timer);
  }, [typed]);

  const key = JSON.stringify([course, query, sort, version]);

  // Runs again whenever the tab is shown, so new notes from Create appear.
  useEffect(() => {
    api
      .notes({ course, q: query, sort })
      .then((notes) => setList({ key, notes }))
      .catch((err) => setList({ key, notes: [], error: errorMessage(err) }));
    api.courses().then(setCourses).catch(() => {});
  }, [course, query, sort, version, key]);

  const loading = list?.key !== key;
  const total = courses.reduce((sum, c) => sum + c.count, 0);
  const nothingYet = !loading && !list?.error && total === 0 && !query && !course;

  return (
    <div>
      <PageTitle before="Your" mark="notes">
        Everything FlowMind wrote for you, sorted by course. Open one to read it, download it or test yourself.
      </PageTitle>

      {nothingYet ? (
        <Empty icon={<BookOpen className="size-6" />} title="No notes yet">
          Make your first notes from a slide deck in the Create tab.
          <div className="mt-5">
            <Link href="/" className={button.primary}>
              <Sparkles className="size-4" aria-hidden /> Create notes
            </Link>
          </div>
        </Empty>
      ) : (
        <>
          {/* Search + sort */}
          <div className="rise flex flex-col gap-3 sm:flex-row">
            <div className="relative min-w-0 flex-1">
              <Search className="pointer-events-none absolute top-1/2 left-4 size-4 -translate-y-1/2 text-subtle" aria-hidden />
              <input
                value={typed}
                onChange={(e) => setTyped(e.target.value)}
                placeholder="Search inside every note…"
                aria-label="Search notes"
                className={`${input} pr-10 pl-11`}
              />
              {typed && (
                <button
                  type="button"
                  onClick={() => setTyped("")}
                  className="absolute top-1/2 right-3 grid size-7 -translate-y-1/2 place-items-center rounded-full text-muted hover:bg-raised"
                  aria-label="Clear search"
                >
                  <X className="size-4" />
                </button>
              )}
            </div>
            <label className="flex items-center gap-2 text-sm text-muted">
              Sort
              <select
                value={sort}
                onChange={(e) => setSort(e.target.value as SortBy)}
                disabled={Boolean(query)}
                className={`${input} w-auto min-w-36 cursor-pointer pr-8`}
              >
                {SORTS.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.label}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <p className="mt-2 flex flex-wrap items-center gap-2 text-xs text-subtle">
            {query ? (
              <>
                <DsaTag>DSA · Inverted index</DsaTag> notes containing every word, best match first
              </>
            ) : (
              <>
                <DsaTag>DSA · Merge sort</DsaTag> sorted on the backend
              </>
            )}
          </p>

          {/* Course filter */}
          <div className="thin-scroll mt-5 -mx-4 flex gap-2 overflow-x-auto px-4 pb-1 sm:mx-0 sm:flex-wrap sm:px-0">
            <CourseChip label="All courses" count={total} active={course === ""} onClick={() => setCourse("")} />
            {courses.map((c) => (
              <CourseChip key={c.name} label={c.name} count={c.count} active={course === c.name} onClick={() => setCourse(c.name)} />
            ))}
          </div>

          <div className="mt-6">
            {loading ? (
              <Spinner label="Loading notes…" />
            ) : list?.error ? (
              <Callout tone="error">{list.error}</Callout>
            ) : list && list.notes.length === 0 ? (
              <Empty icon={<Search className="size-6" />} title="Nothing found">
                {query ? `No note contains all of “${query}”. Try fewer or different words.` : "No notes in this course yet."}
              </Empty>
            ) : (
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {list?.notes.map((note, i) => (
                  <NoteCard key={note.id} note={note} index={i} />
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}

function CourseChip({ label, count, active, onClick }: { label: string; count: number; active: boolean; onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={active}
      className={`flex shrink-0 items-center gap-2 rounded-full border px-3.5 py-1.5 text-sm font-semibold transition ${
        active ? "border-inverse bg-inverse text-on-inverse" : "border-line-strong bg-paper text-ink-soft hover:border-ink"
      }`}
    >
      <span className="max-w-40 truncate">{label}</span>
      <span className={`rounded-full px-1.5 font-mono text-[11px] ${active ? "bg-accent text-on-accent" : "bg-raised text-muted"}`}>{count}</span>
    </button>
  );
}

const KIND_ICON = { pptx: Presentation, pdf: FileText, text: Type, sample: Sparkles };

/** A note as an index card: a coloured strip for its course, title, summary, score. */
function NoteCard({ note, index }: { note: NoteSummary; index: number }) {
  const Icon = KIND_ICON[note.source_kind] ?? FileText;
  return (
    <button
      type="button"
      onClick={() => {
        openNote(note.id);
        window.scrollTo({ top: 0 });
      }}
      style={{ animationDelay: `${Math.min(index, 8) * 40}ms` }}
      className="rise group shadow-card flex min-w-0 flex-col overflow-hidden rounded-3xl border border-line bg-paper text-left transition hover:-translate-y-1 hover:border-line-strong focus-visible:outline-2 focus-visible:outline-accent"
    >
      <span className={`h-2.5 w-full ${courseColour(note.course).strip}`} aria-hidden />
      <span className="flex flex-1 flex-col p-5">
        <span className="flex items-center justify-between gap-2">
          <CourseTag course={note.course} />
          <ScoreBadge percent={note.best_score} />
        </span>
        <span className="wrap-anywhere mt-3 font-serif text-xl leading-snug font-semibold text-ink group-hover:text-accent-ink">{note.title}</span>
        <span className="mt-2 line-clamp-3 text-sm leading-relaxed text-muted">{note.summary}</span>
        <span className="mt-auto flex items-center gap-1.5 pt-4 text-xs text-subtle">
          <Icon className="size-3.5 shrink-0" aria-hidden />
          <span className="truncate">{note.source_name}</span>
          <span className="ml-auto shrink-0">{shortDate(note.created_at)}</span>
        </span>
      </span>
    </button>
  );
}
