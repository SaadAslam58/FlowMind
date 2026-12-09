"use client";

import { useEffect, useRef, useState, type DragEvent, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, BookOpen, Check, ClipboardCheck, FileText, Loader2, Presentation, Sparkles, Type, Upload, X } from "lucide-react";
import { Callout, Card, CourseTag, PageTitle, button, input } from "@/components/ui";
import { refreshAiStatus, useAiStatus } from "@/lib/ai-status";
import { api, errorMessage } from "@/lib/api";
import { readSlides } from "@/lib/read-slides";
import { openNote, testNote } from "@/lib/store";
import type { Course, Note } from "@/lib/types";

// =====================================================================
// TAB 1 - CREATE
// Drop your slides (.pptx or .pdf) or paste text, pick the course, and the
// AI writes study notes. They are saved straight into the Notes tab.
//   .pptx -> read here in the browser (lib/read-slides.ts)
//   .pdf  -> its text is read by the backend (documents.py)
// =====================================================================

const MAX_PDF_BYTES = 4 * 1024 * 1024;
const SUGGESTED_COURSES = ["SE", "DSA", "ISL"];

type Phase = "idle" | "reading" | "writing";

function formatBytes(bytes: number) {
  return bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB` : `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function CreatePage() {
  const router = useRouter();
  const ai = useAiStatus();

  const [mode, setMode] = useState<"file" | "paste">("file");
  const [file, setFile] = useState<File | null>(null);
  const [pasted, setPasted] = useState("");
  const [course, setCourse] = useState("");
  const [title, setTitle] = useState("");
  const [courses, setCourses] = useState<Course[]>([]);
  const [phase, setPhase] = useState<Phase>("idle");
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<Note | null>(null);
  const [dragging, setDragging] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);

  // Courses you already have notes for become quick-pick chips.
  useEffect(() => {
    api.courses().then(setCourses).catch(() => {});
  }, [result]);

  const chips = [...new Set([...courses.map((c) => c.name), ...SUGGESTED_COURSES])].slice(0, 8);
  const busy = phase !== "idle";
  const hasSource = mode === "file" ? file !== null : pasted.trim().length > 0;

  function pickFile(chosen: File | undefined) {
    setError(null);
    if (!chosen) return;
    const name = chosen.name.toLowerCase();
    if (!name.endsWith(".pptx") && !name.endsWith(".pdf")) {
      setError(name.endsWith(".ppt") ? "Old .ppt files can't be read. Open it in PowerPoint and save as .pptx." : "Please choose a .pptx or .pdf file.");
      return;
    }
    if (name.endsWith(".pdf") && chosen.size > MAX_PDF_BYTES) {
      setError("This PDF is larger than 4 MB. Upload the PowerPoint (.pptx) instead, or paste the text.");
      return;
    }
    setFile(chosen);
  }

  function onDrop(event: DragEvent) {
    event.preventDefault();
    setDragging(false);
    if (!busy) pickFile(event.dataTransfer.files[0]);
  }

  async function makeNotes(event: FormEvent) {
    event.preventDefault();
    if (!hasSource || !course.trim()) return;
    setError(null);
    setPhase("reading");
    try {
      // 1. Get the text out of the slides.
      let text = pasted;
      let kind: "pptx" | "pdf" | "text" = "text";
      let sourceName = title.trim() || "Pasted text";
      if (mode === "file" && file) {
        sourceName = file.name;
        if (file.name.toLowerCase().endsWith(".pptx")) {
          kind = "pptx";
          text = (await readSlides(file)).text;
        } else {
          kind = "pdf";
          text = (await api.pdfText(file)).text;
        }
      }
      if (text.trim().length < 80) throw new Error("There's too little text in this to make notes from.");

      // 2. The AI writes the notes; the backend saves them.
      setPhase("writing");
      const note = await api.generate({ course: course.trim(), title: title.trim(), source_name: sourceName, source_kind: kind, text });
      setResult(note);
      reset();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setPhase("idle");
    }
  }

  async function trySample() {
    setError(null);
    setPhase("writing");
    try {
      setResult(await api.sample());
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setPhase("idle");
    }
  }

  function reset() {
    setFile(null);
    setPasted("");
    setTitle("");
    if (fileInput.current) fileInput.current.value = "";
  }

  return (
    <div>
      <PageTitle before="Drop your slides." mark="Get study notes.">
        FlowMind reads your lecture slides and writes clear notes you can revise from, then tests you on them.
      </PageTitle>

      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_300px]">
        <div className="min-w-0 space-y-4">
          {ai === "off" && (
            <Callout>
              <b>The AI isn&apos;t switched on yet.</b> Add your OpenAI key as <code className="font-mono">OPENAI_API_KEY</code> in{" "}
              <code className="font-mono">backend/.env</code> (or in Vercel&apos;s Environment Variables) and restart the backend. Until then,
              try the ready-made sample note.
            </Callout>
          )}
          {ai === "offline" && (
            <Callout tone="error">
              Can&apos;t reach the FlowMind backend.{" "}
              <button type="button" className="font-semibold underline" onClick={refreshAiStatus}>
                Try again
              </button>
            </Callout>
          )}

          {result ? (
            <ResultCard
              note={result}
              onRead={() => {
                openNote(result.id);
                router.push("/notes");
              }}
              onTest={() => {
                testNote(result.id);
                router.push("/test");
              }}
              onAnother={() => setResult(null)}
            />
          ) : (
            <Card className="rise p-5 sm:p-7">
              <form onSubmit={makeNotes} className="space-y-6">
                {/* Source: file or pasted text */}
                <div>
                  <div className="mb-3 flex items-center justify-between gap-3">
                    <StepLabel n={1}>Your slides</StepLabel>
                    <div className="flex rounded-full bg-raised p-0.5 text-xs font-semibold">
                      {(["file", "paste"] as const).map((m) => (
                        <button
                          key={m}
                          type="button"
                          onClick={() => setMode(m)}
                          disabled={busy}
                          className={`flex items-center gap-1.5 rounded-full px-3 py-1.5 transition ${mode === m ? "bg-paper text-ink shadow-card" : "text-muted"}`}
                        >
                          {m === "file" ? <Upload className="size-3.5" aria-hidden /> : <Type className="size-3.5" aria-hidden />}
                          {m === "file" ? "Upload" : "Paste text"}
                        </button>
                      ))}
                    </div>
                  </div>

                  {mode === "file" ? (
                    file ? (
                      <div className="pop flex items-center gap-3 rounded-2xl border border-line-strong bg-raised p-3">
                        <div className="grid size-11 shrink-0 place-items-center rounded-xl bg-peach text-peach-ink">
                          {file.name.toLowerCase().endsWith(".pdf") ? <FileText className="size-5" /> : <Presentation className="size-5" />}
                        </div>
                        <div className="min-w-0 flex-1">
                          <p className="truncate text-sm font-semibold text-ink">{file.name}</p>
                          <p className="text-xs text-muted">{formatBytes(file.size)}</p>
                        </div>
                        <button type="button" onClick={reset} disabled={busy} className={button.quiet} aria-label="Remove file">
                          <X className="size-4" />
                        </button>
                      </div>
                    ) : (
                      <label
                        onDragOver={(e) => {
                          e.preventDefault();
                          setDragging(true);
                        }}
                        onDragLeave={() => setDragging(false)}
                        onDrop={onDrop}
                        className={`flex cursor-pointer flex-col items-center rounded-3xl border-2 border-dashed px-6 py-10 text-center transition ${
                          dragging ? "border-accent bg-peach" : "border-line-strong bg-raised/50 hover:border-accent hover:bg-raised"
                        }`}
                      >
                        <div className="mb-3 grid size-14 rotate-[-4deg] place-items-center rounded-2xl bg-accent text-on-accent shadow-card">
                          <Upload className="size-6" aria-hidden />
                        </div>
                        <span className="font-serif text-lg font-semibold text-ink">Drop your PowerPoint or PDF here</span>
                        <span className="mt-1 text-sm text-muted">or click to choose · .pptx any size · .pdf up to 4 MB</span>
                        <input ref={fileInput} type="file" accept=".pptx,.pdf" className="sr-only" onChange={(e) => pickFile(e.target.files?.[0])} />
                      </label>
                    )
                  ) : (
                    <textarea
                      value={pasted}
                      onChange={(e) => setPasted(e.target.value)}
                      disabled={busy}
                      rows={8}
                      placeholder="Paste the text of your slides or lecture here…"
                      className={`${input} thin-scroll min-h-44 resize-y py-3 leading-relaxed`}
                    />
                  )}
                </div>

                {/* Course */}
                <div>
                  <StepLabel n={2}>Which course?</StepLabel>
                  <div className="mt-3 flex flex-wrap gap-2">
                    {chips.map((name) => (
                      <button
                        key={name}
                        type="button"
                        disabled={busy}
                        onClick={() => setCourse(name)}
                        className={`rounded-full border px-3.5 py-1.5 text-sm font-semibold transition ${
                          course === name ? "border-inverse bg-inverse text-on-inverse" : "border-line-strong bg-paper text-ink-soft hover:border-ink"
                        }`}
                      >
                        {name}
                      </button>
                    ))}
                  </div>
                  <div className="mt-3 grid gap-3 sm:grid-cols-2">
                    <input
                      value={course}
                      onChange={(e) => setCourse(e.target.value)}
                      maxLength={80}
                      disabled={busy}
                      placeholder="…or type a course name"
                      aria-label="Course"
                      className={input}
                    />
                    <input
                      value={title}
                      onChange={(e) => setTitle(e.target.value)}
                      maxLength={200}
                      disabled={busy}
                      placeholder="Title (optional)"
                      aria-label="Title"
                      className={input}
                    />
                  </div>
                </div>

                {error && <Callout tone="error">{error}</Callout>}

                {busy ? (
                  <Working phase={phase} />
                ) : (
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
                    <button type="submit" disabled={!hasSource || !course.trim() || ai === "off"} className={`${button.primary} min-h-12 px-6 text-base`}>
                      <Sparkles className="size-4" aria-hidden />
                      Make my notes
                    </button>
                    <button type="button" onClick={trySample} className={button.quiet}>
                      or try a sample note
                    </button>
                  </div>
                )}
              </form>
            </Card>
          )}
        </div>

        <HowItWorks />
      </div>
    </div>
  );
}

function StepLabel({ n, children }: { n: number; children: string }) {
  return (
    <p className="flex items-center gap-2 text-sm font-bold text-ink">
      <span className="grid size-6 place-items-center rounded-full bg-inverse font-mono text-xs text-on-inverse">{n}</span>
      {children}
    </p>
  );
}

function Working({ phase }: { phase: Phase }) {
  const steps = [
    { id: "reading", label: "Reading your slides" },
    { id: "writing", label: "Writing your study notes (up to a minute)" },
  ];
  const current = steps.findIndex((s) => s.id === phase);
  return (
    <ol className="space-y-2 rounded-2xl bg-raised p-4" aria-live="polite">
      {steps.map((step, i) => (
        <li key={step.id} className={`flex items-center gap-3 text-sm ${i <= current ? "text-ink" : "text-subtle"}`}>
          {i < current ? (
            <Check className="size-4 text-mint-ink" aria-hidden />
          ) : i === current ? (
            <Loader2 className="size-4 animate-spin text-accent" aria-hidden />
          ) : (
            <span className="size-4 rounded-full border border-line-strong" aria-hidden />
          )}
          {step.label}
        </li>
      ))}
    </ol>
  );
}

function ResultCard({ note, onRead, onTest, onAnother }: { note: Note; onRead: () => void; onTest: () => void; onAnother: () => void }) {
  return (
    <Card className="pop overflow-hidden">
      <div className="flex items-center gap-2 bg-mint px-5 py-3 text-sm font-bold text-mint-ink sm:px-7">
        <Check className="size-4" aria-hidden /> Your notes are ready and saved
      </div>
      <div className="p-5 sm:p-7">
        <CourseTag course={note.course} />
        <h2 className="wrap-anywhere mt-3 font-serif text-3xl font-semibold tracking-tight text-ink">{note.title}</h2>
        <p className="mt-3 leading-relaxed text-ink-soft">{note.summary}</p>
        <p className="mt-3 text-sm text-muted">
          {note.notes.sections.length} sections · {note.notes.key_terms.length} key terms · {note.notes.exam_tips.length} exam tips
        </p>
        <div className="mt-6 flex flex-wrap gap-2">
          <button type="button" onClick={onRead} className={button.ink}>
            <BookOpen className="size-4" aria-hidden /> Read notes
          </button>
          <button type="button" onClick={onTest} className={button.primary}>
            <ClipboardCheck className="size-4" aria-hidden /> Take the test
          </button>
          <button type="button" onClick={onAnother} className={button.quiet}>
            Make another
          </button>
        </div>
      </div>
    </Card>
  );
}

function HowItWorks() {
  const steps = [
    { title: "Create", text: "Upload a .pptx or .pdf. The AI writes summary, key points, key terms and exam tips." },
    { title: "Notes", text: "Every note is saved by course. Search, read, ask questions, download as PDF." },
    { title: "Test", text: "A multiple-choice test made from your notes. Wrong answers come back for a second try." },
    { title: "Progress", text: "Your scores, and which notes to revise next." },
  ];
  return (
    <aside className="rise h-fit rotate-[0.6deg] rounded-3xl bg-marker p-6 text-ink shadow-card lg:sticky lg:top-24">
      <p className="font-serif text-xl font-semibold">How it works</p>
      <ol className="mt-4 space-y-4">
        {steps.map((step, i) => (
          <li key={step.title} className="flex gap-3">
            <span className="grid size-7 shrink-0 place-items-center rounded-full bg-inverse font-mono text-xs font-bold text-on-inverse">{i + 1}</span>
            <div className="min-w-0">
              <p className="flex items-center gap-1 text-sm font-bold">
                {step.title}
                {i < steps.length - 1 && <ArrowRight className="size-3 opacity-40" aria-hidden />}
              </p>
              <p className="text-[13px] leading-snug opacity-75">{step.text}</p>
            </div>
          </li>
        ))}
      </ol>
    </aside>
  );
}
