"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, ClipboardCheck, Download, ExternalLink, Lightbulb, Trash2 } from "lucide-react";
import { AskBox } from "@/components/AskBox";
import { Callout, CourseTag, DsaTag, ScoreBadge, Spinner, button } from "@/components/ui";
import { api, errorMessage, notePdfUrl } from "@/lib/api";
import { shortDate } from "@/lib/format";
import { notesChanged, openNote, testNote, toast } from "@/lib/store";
import type { Note } from "@/lib/types";

/** One note, laid out like a printed study sheet. */
export function NoteReader({ id }: { id: number }) {
  const router = useRouter();
  const [loaded, setLoaded] = useState<{ id: number; note?: Note; error?: string } | null>(null);

  useEffect(() => {
    api
      .note(id)
      .then((note) => setLoaded({ id, note }))
      .catch((err) => setLoaded({ id, error: errorMessage(err) }));
  }, [id]);

  const back = () => openNote(null);

  if (loaded?.id !== id) return <Spinner label="Opening your note…" />;
  if (!loaded.note) {
    return (
      <div className="space-y-4">
        <button type="button" onClick={back} className={button.quiet}>
          <ArrowLeft className="size-4" aria-hidden /> All notes
        </button>
        <Callout tone="error">{loaded.error ?? "This note could not be opened."}</Callout>
      </div>
    );
  }

  const note = loaded.note;
  const content = note.notes;

  // Delete -> the backend pushes a copy onto its undo stack (DSA 2). Undo pops it.
  async function remove() {
    try {
      await api.remove(note.id);
      openNote(null);
      notesChanged();
      toast(`Deleted “${note.title}”`, {
        action: {
          label: "Undo",
          run: () => {
            api
              .undoDelete()
              .then((restored) => {
                notesChanged();
                toast(`Restored “${restored.title}”`);
              })
              .catch((err) => toast(errorMessage(err), { tone: "error" }));
          },
        },
      });
    } catch (err) {
      toast(errorMessage(err), { tone: "error" });
    }
  }

  return (
    <article className="rise">
      <div className="mb-5 flex flex-wrap items-center gap-2">
        <button type="button" onClick={back} className={`${button.quiet} -ml-3`}>
          <ArrowLeft className="size-4" aria-hidden /> All notes
        </button>
        <div className="ml-auto flex flex-wrap gap-2">
          <a href={notePdfUrl(note.id, true)} className={button.ghost}>
            <Download className="size-4" aria-hidden /> PDF
          </a>
          <a href={notePdfUrl(note.id)} target="_blank" rel="noreferrer" className={`${button.ghost} hidden sm:inline-flex`}>
            <ExternalLink className="size-4" aria-hidden /> Open PDF
          </a>
          <button type="button" onClick={remove} className={button.danger} title="Delete (you can undo)">
            <Trash2 className="size-4" aria-hidden />
            <span className="sr-only sm:not-sr-only">Delete</span>
          </button>
        </div>
      </div>

      {/* The sheet */}
      <div className="shadow-card overflow-hidden rounded-3xl border border-line bg-paper">
        <header className="border-b border-dashed border-line-strong px-5 pt-7 pb-6 sm:px-10 sm:pt-10">
          <div className="flex flex-wrap items-center gap-2">
            <CourseTag course={note.course} />
            <ScoreBadge percent={note.best_score} />
          </div>
          <h1 className="wrap-anywhere mt-4 font-serif text-3xl leading-tight font-semibold tracking-tight text-ink sm:text-[2.6rem]">
            {content.title}
          </h1>
          <p className="wrap-anywhere mt-2 text-sm text-muted">
            From {note.source_name} · {shortDate(note.created_at)}
          </p>
          <div className="mt-5 rounded-2xl bg-marker px-5 py-4 text-[15px] leading-relaxed text-ink">{content.summary}</div>
          <button
            type="button"
            onClick={() => {
              testNote(note.id);
              router.push("/test");
            }}
            className={`${button.primary} mt-5`}
          >
            <ClipboardCheck className="size-4" aria-hidden /> Test me on this
          </button>
        </header>

        <div className="space-y-9 px-5 py-8 sm:px-10 sm:py-10">
          {content.sections.map((section, i) => (
            <section key={i}>
              <h2 className="flex items-baseline gap-3 font-serif text-2xl font-semibold text-ink">
                <span className="font-mono text-sm font-bold text-accent">{String(i + 1).padStart(2, "0")}</span>
                <span className="wrap-anywhere min-w-0">{section.heading}</span>
              </h2>
              <ul className="mt-3 space-y-2 pl-1">
                {section.points.map((point, j) => (
                  <li key={j} className="flex gap-3 leading-relaxed text-ink-soft">
                    <span className="mt-2.5 size-1.5 shrink-0 rounded-full bg-accent" aria-hidden />
                    <span className="wrap-anywhere min-w-0">{point}</span>
                  </li>
                ))}
              </ul>
            </section>
          ))}

          {content.key_terms.length > 0 && (
            <section>
              <h2 className="flex flex-wrap items-center gap-2 font-serif text-2xl font-semibold text-ink">
                Key terms <span className="font-sans text-xs font-medium text-subtle">tap a card to see the meaning</span>
              </h2>
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                {content.key_terms.map((term, i) => (
                  <TermCard key={i} term={term.term} definition={term.definition} />
                ))}
              </div>
            </section>
          )}

          {content.exam_tips.length > 0 && (
            <section>
              <h2 className="font-serif text-2xl font-semibold text-ink">Exam tips</h2>
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                {content.exam_tips.map((tip, i) => (
                  <p
                    key={i}
                    className={`wrap-anywhere flex gap-3 rounded-2xl bg-peach p-4 text-sm leading-relaxed text-peach-ink ${i % 2 ? "rotate-[0.5deg]" : "rotate-[-0.5deg]"}`}
                  >
                    <Lightbulb className="mt-0.5 size-4 shrink-0" aria-hidden />
                    {tip}
                  </p>
                ))}
              </div>
            </section>
          )}
        </div>
      </div>

      <div className="mt-6">
        <AskBox key={note.id} noteId={note.id} />
      </div>

      <p className="mt-6 flex flex-wrap items-center gap-2 text-xs text-subtle">
        <DsaTag>DSA · Stack</DsaTag> Deleting keeps a copy on an undo stack: Undo brings back the last note you deleted.
      </p>
    </article>
  );
}

/** A flashcard: the term on the front, the meaning after a tap. */
function TermCard({ term, definition }: { term: string; definition: string }) {
  const [open, setOpen] = useState(false);
  return (
    <button
      type="button"
      onClick={() => setOpen((o) => !o)}
      aria-expanded={open}
      className={`wrap-anywhere min-h-24 rounded-2xl border p-4 text-left transition ${
        open ? "border-sky bg-sky text-sky-ink" : "border-line-strong bg-raised/60 hover:border-ink"
      }`}
    >
      <span className={`block font-semibold ${open ? "" : "text-ink"}`}>{term}</span>
      <span className={`mt-1 block text-sm leading-relaxed ${open ? "" : "text-subtle"}`}>{open ? definition : "Tap to reveal"}</span>
    </button>
  );
}
