"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowLeft, ArrowRight, BookOpen, Check, ClipboardCheck, RefreshCw, RotateCcw, Sparkles, X } from "lucide-react";
import { Callout, Card, CourseTag, DsaTag, Empty, PageTitle, ScoreBadge, Spinner, button } from "@/components/ui";
import { useAiStatus } from "@/lib/ai-status";
import { api, errorMessage } from "@/lib/api";
import { Queue } from "@/lib/queue";
import { notesChanged, openNote, testNote, toast, useNotesVersion, useSelection } from "@/lib/store";
import type { Note, NoteSummary, Quiz } from "@/lib/types";

// =====================================================================
// TAB 3 - TEST
// Pick a note and answer multiple-choice questions one at a time.
// The questions wait in a QUEUE (DSA 6, lib/queue.ts): a wrong answer is
// put back at the end for a second try. Your score counts first tries.
// =====================================================================

export default function TestPage() {
  const { testId } = useSelection();
  return testId !== null ? <TestLoader id={testId} /> : <Picker />;
}

// ---------------------------------------------------------------------------
// Pick a note to be tested on
// ---------------------------------------------------------------------------

function Picker() {
  const version = useNotesVersion();
  const [list, setList] = useState<{ version: number; notes: NoteSummary[]; error?: string } | null>(null);

  useEffect(() => {
    api
      .notes({ sort: "newest" })
      .then((notes) => setList({ version, notes }))
      .catch((err) => setList({ version, notes: [], error: errorMessage(err) }));
  }, [version]);

  return (
    <div>
      <PageTitle before="Test" mark="yourself">
        Pick a note. You get multiple-choice questions made from it; miss one and it comes back for a second try.
      </PageTitle>

      {list?.version !== version ? (
        <Spinner label="Loading your notes…" />
      ) : list.error ? (
        <Callout tone="error">{list.error}</Callout>
      ) : list.notes.length === 0 ? (
        <Empty icon={<ClipboardCheck className="size-6" />} title="Nothing to test yet">
          Make notes from your slides first, then come back here.
          <div className="mt-5">
            <Link href="/" className={button.primary}>
              <Sparkles className="size-4" aria-hidden /> Create notes
            </Link>
          </div>
        </Empty>
      ) : (
        <ul className="space-y-3">
          {list.notes.map((note, i) => (
            <li key={note.id} className="rise" style={{ animationDelay: `${Math.min(i, 8) * 35}ms` }}>
              <button
                type="button"
                onClick={() => testNote(note.id)}
                className="group shadow-card flex w-full min-w-0 items-center gap-4 rounded-3xl border border-line bg-paper p-4 text-left transition hover:border-line-strong sm:p-5"
              >
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <CourseTag course={note.course} />
                    <ScoreBadge percent={note.best_score} />
                    {note.attempts > 0 && (
                      <span className="text-xs text-subtle">
                        {note.attempts} {note.attempts === 1 ? "try" : "tries"}
                      </span>
                    )}
                  </div>
                  <p className="wrap-anywhere mt-2 font-serif text-lg leading-snug font-semibold text-ink">{note.title}</p>
                </div>
                <span className="grid size-11 shrink-0 place-items-center rounded-full bg-accent text-on-accent transition group-hover:translate-x-0.5">
                  <ArrowRight className="size-5" aria-hidden />
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Load the note and its questions
// ---------------------------------------------------------------------------

function TestLoader({ id }: { id: number }) {
  const ai = useAiStatus();
  // round goes up for "New questions" (fresh = ask the AI for a new set)
  const [request, setRequest] = useState({ round: 0, fresh: false });
  const key = `${id}:${request.round}`;
  const [loaded, setLoaded] = useState<{ key: string; note?: Note; quiz?: Quiz; error?: string } | null>(null);

  useEffect(() => {
    Promise.all([api.note(id), api.quiz(id, request.fresh)])
      .then(([note, quiz]) => setLoaded({ key, note, quiz }))
      .catch((err) => setLoaded({ key, error: errorMessage(err) }));
  }, [id, request, key]);

  const back = (
    <button type="button" onClick={() => testNote(null)} className={`${button.quiet} -ml-3 mb-4`}>
      <ArrowLeft className="size-4" aria-hidden /> All tests
    </button>
  );

  if (loaded?.key !== key) {
    return (
      <div>
        {back}
        <Spinner label="Getting your test ready (the first time the AI writes it, this takes a moment)…" />
      </div>
    );
  }
  if (!loaded.note || !loaded.quiz) {
    return (
      <div>
        {back}
        <Callout tone="error">{loaded.error ?? "This test could not be loaded."}</Callout>
      </div>
    );
  }

  return (
    <div>
      {back}
      <QuizRunner
        key={key}
        note={loaded.note}
        quiz={loaded.quiz}
        canRefresh={ai === "on"}
        onNewQuestions={() => setRequest((r) => ({ round: r.round + 1, fresh: true }))}
        onRestart={() => setRequest((r) => ({ round: r.round + 1, fresh: false }))}
      />
    </div>
  );
}

// ---------------------------------------------------------------------------
// The test itself
// ---------------------------------------------------------------------------

type Item = { index: number; second: boolean }; // which question, and is this its second try?

function QuizRunner({
  note,
  quiz,
  canRefresh,
  onNewQuestions,
  onRestart,
}: {
  note: Note;
  quiz: Quiz;
  canRefresh: boolean;
  onNewQuestions: () => void;
  onRestart: () => void;
}) {
  const total = quiz.questions.length;

  // DSA 6: every question starts in the queue, in order.
  const [queue, setQueue] = useState(() => {
    const q = new Queue<Item>();
    quiz.questions.forEach((_, index) => q.enqueue({ index, second: false }));
    return q;
  });
  const [picked, setPicked] = useState<number | null>(null);
  const [firstTry, setFirstTry] = useState<Record<number, number>>({}); // question -> option chosen first
  const [fixed, setFixed] = useState(0); // wrong answers put right on the second try
  const [finished, setFinished] = useState(false);

  const item = queue.peek();
  const question = item ? quiz.questions[item.index] : null;
  const answered = picked !== null;
  const correctNow = question !== null && picked === question.answer;

  function choose(option: number) {
    if (answered || !item) return;
    setPicked(option);
    if (item.second) {
      if (option === quiz.questions[item.index].answer) setFixed((f) => f + 1);
    } else {
      setFirstTry((f) => ({ ...f, [item.index]: option }));
    }
  }

  function next() {
    if (!item || !question) return;
    const q = queue.clone();
    q.dequeue(); // done with the front question
    if (!item.second && picked !== question.answer) {
      q.enqueue({ index: item.index, second: true }); // wrong: back of the queue for a second try
    }
    setQueue(q);
    setPicked(null);
    if (q.isEmpty()) finish();
  }

  function finish() {
    setFinished(true);
    const correct = quiz.questions.filter((qq, i) => firstTry[i] === qq.answer).length;
    api
      .saveAttempt(note.id, correct, total)
      .then(() => notesChanged())
      .catch((err) => toast(`Your score wasn't saved: ${errorMessage(err)}`, { tone: "error" }));
  }

  // Keyboard: 1-4 or A-D to answer, Enter for the next question.
  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (finished || event.metaKey || event.ctrlKey || event.altKey) return;
      const target = event.target as HTMLElement | null;
      if (target && ["INPUT", "TEXTAREA", "SELECT"].includes(target.tagName)) return;
      if (event.key === "Enter" && target?.tagName === "BUTTON") return; // the focused button handles Enter itself
      const n = "1234".indexOf(event.key) + 1 || "abcd".indexOf(event.key.toLowerCase()) + 1;
      if (n > 0 && picked === null) choose(n - 1);
      else if (event.key === "Enter" && picked !== null) next();
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  if (finished || !question || !item) {
    const correct = quiz.questions.filter((q, i) => firstTry[i] === q.answer).length;
    return <Results note={note} quiz={quiz} firstTry={firstTry} correct={correct} fixed={fixed} canRefresh={canRefresh} onRestart={onRestart} onNewQuestions={onNewQuestions} />;
  }

  const doneFirst = Object.keys(firstTry).length;
  const position = item.second ? doneFirst : doneFirst + (answered ? 0 : 1);

  return (
    <div className="mx-auto max-w-2xl">
      <div className="flex flex-wrap items-center gap-2">
        <CourseTag course={note.course} />
        <p className="wrap-anywhere min-w-0 flex-1 truncate text-sm font-semibold text-ink">{note.title}</p>
        <DsaTag>DSA · Queue: {queue.size} left</DsaTag>
      </div>

      {/* One dot per question: green right, red wrong, outlined = still to come */}
      <div className="mt-4 flex gap-1.5" aria-label={`Question ${Math.min(position, total)} of ${total}`}>
        {quiz.questions.map((q, i) => {
          const chosen = firstTry[i];
          const state = chosen === undefined ? "todo" : chosen === q.answer ? "right" : "wrong";
          return (
            <span
              key={i}
              className={`h-2 flex-1 rounded-full ${
                state === "right" ? "bg-mint-ink" : state === "wrong" ? "bg-coral-ink" : i === item.index ? "bg-ink" : "bg-line-strong"
              }`}
            />
          );
        })}
      </div>

      <Card className={`mt-6 p-5 sm:p-8 ${answered && !correctNow ? "shake" : ""}`}>
        <p className="flex items-center gap-2 font-mono text-xs font-bold tracking-wide text-muted uppercase">
          {item.second ? (
            <span className="rounded-full bg-peach px-2 py-0.5 text-peach-ink">Second try</span>
          ) : (
            `Question ${position} of ${total}`
          )}
        </p>
        <h2 className="wrap-anywhere mt-3 font-serif text-2xl leading-snug font-semibold text-ink sm:text-[1.7rem]">{question.question}</h2>

        <div className="mt-6 grid gap-2.5">
          {question.options.map((option, i) => {
            const isAnswer = i === question.answer;
            const isPicked = i === picked;
            let style = "border-line-strong bg-paper hover:border-ink hover:bg-raised";
            if (answered && isAnswer) style = "border-mint-ink bg-mint text-mint-ink";
            else if (answered && isPicked) style = "border-coral-ink bg-coral text-coral-ink";
            else if (answered) style = "border-line bg-paper opacity-55";
            return (
              <button
                key={i}
                type="button"
                onClick={() => choose(i)}
                disabled={answered}
                className={`flex min-h-14 items-center gap-3 rounded-2xl border-2 px-4 py-3 text-left text-[15px] font-medium text-ink transition disabled:cursor-default ${style}`}
              >
                <span className="grid size-8 shrink-0 place-items-center rounded-xl bg-raised font-mono text-sm font-bold text-ink">
                  {answered && isAnswer ? <Check className="size-4" /> : answered && isPicked ? <X className="size-4" /> : "ABCD"[i]}
                </span>
                <span className="wrap-anywhere min-w-0">{option}</span>
              </button>
            );
          })}
        </div>

        {answered && (
          <div className="rise mt-5">
            <p className={`font-bold ${correctNow ? "text-mint-ink" : "text-coral-ink"}`}>
              {correctNow ? "Correct!" : item.second ? "Not quite. Here's why:" : "Not quite. It'll come back for a second try."}
            </p>
            <p className="mt-1 text-sm leading-relaxed text-ink-soft">{question.explanation}</p>
            <button type="button" onClick={next} className={`${button.ink} mt-5 w-full sm:w-auto`} autoFocus>
              {queue.size === 1 && (correctNow || item.second) ? "See my score" : "Next question"}
              <ArrowRight className="size-4" aria-hidden />
            </button>
          </div>
        )}
      </Card>
      <p className="mt-3 hidden text-center text-xs text-subtle sm:block">Keys: 1–4 to answer · Enter for next</p>
    </div>
  );
}

function Results({
  note,
  quiz,
  firstTry,
  correct,
  fixed,
  canRefresh,
  onRestart,
  onNewQuestions,
}: {
  note: Note;
  quiz: Quiz;
  firstTry: Record<number, number>;
  correct: number;
  fixed: number;
  canRefresh: boolean;
  onRestart: () => void;
  onNewQuestions: () => void;
}) {
  const router = useRouter();
  const total = quiz.questions.length;
  const percent = Math.round((correct * 100) / total);
  const wrong = total - correct;
  const message = percent >= 80 ? "Great work!" : percent >= 50 ? "Good effort, nearly there." : "Keep going, revise and try again.";
  const ring = percent >= 80 ? "var(--mint-ink)" : percent >= 50 ? "var(--peach-ink)" : "var(--coral-ink)";

  return (
    <div className="pop mx-auto max-w-2xl">
      <Card className="p-6 text-center sm:p-10">
        <div
          className="mx-auto grid size-36 place-items-center rounded-full"
          style={{ background: `conic-gradient(${ring} ${percent * 3.6}deg, var(--raised) 0deg)` }}
        >
          <div className="grid size-28 place-items-center rounded-full bg-paper">
            <span className="font-serif text-4xl font-semibold text-ink">{percent}%</span>
          </div>
        </div>
        <h2 className="mt-5 font-serif text-3xl font-semibold text-ink">{message}</h2>
        <p className="mt-2 text-muted">
          {correct} of {total} right first time{wrong > 0 && ` · ${fixed} of ${wrong} fixed on the second try`}. Saved to Progress.
        </p>
        <div className="mt-6 flex flex-wrap justify-center gap-2">
          <button type="button" onClick={onRestart} className={button.primary}>
            <RotateCcw className="size-4" aria-hidden /> Try again
          </button>
          {canRefresh && (
            <button type="button" onClick={onNewQuestions} className={button.ghost}>
              <RefreshCw className="size-4" aria-hidden /> New questions
            </button>
          )}
          <button
            type="button"
            onClick={() => {
              openNote(note.id);
              router.push("/notes");
            }}
            className={button.ghost}
          >
            <BookOpen className="size-4" aria-hidden /> Read the notes
          </button>
        </div>
      </Card>

      <h3 className="mt-8 mb-3 font-serif text-xl font-semibold text-ink">Review</h3>
      <ol className="space-y-2">
        {quiz.questions.map((q, i) => {
          const right = firstTry[i] === q.answer;
          return (
            <li key={i} className="flex gap-3 rounded-2xl border border-line bg-paper p-4">
              <span className={`grid size-7 shrink-0 place-items-center rounded-full ${right ? "bg-mint text-mint-ink" : "bg-coral text-coral-ink"}`}>
                {right ? <Check className="size-4" aria-label="Right" /> : <X className="size-4" aria-label="Wrong" />}
              </span>
              <div className="min-w-0 text-sm">
                <p className="wrap-anywhere font-semibold text-ink">{q.question}</p>
                <p className="wrap-anywhere mt-1 text-muted">
                  Answer: <span className="font-semibold text-ink-soft">{q.options[q.answer]}</span>
                  {!right && firstTry[i] !== undefined && <> · you chose {q.options[firstTry[i]]}</>}
                </p>
              </div>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
