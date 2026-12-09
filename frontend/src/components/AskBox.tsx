"use client";

import { useState, type FormEvent } from "react";
import { Loader2, MessageCircle, Send } from "lucide-react";
import { Callout, button, input } from "@/components/ui";
import { useAiStatus } from "@/lib/ai-status";
import { api, errorMessage } from "@/lib/api";
import type { ChatTurn } from "@/lib/types";

const SUGGESTIONS = ["Explain this more simply", "Give me an example", "What will the exam ask?"];

/** "Ask about this note": the AI tutor answers using only this note. */
export function AskBox({ noteId }: { noteId: number }) {
  const ai = useAiStatus();
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function ask(text: string) {
    const q = text.trim();
    if (!q || busy) return;
    setError(null);
    setBusy(true);
    setQuestion("");
    const history = turns.slice(-6);
    setTurns((t) => [...t, { role: "user", content: q }]);
    try {
      const { answer } = await api.ask(noteId, q, history);
      setTurns((t) => [...t, { role: "assistant", content: answer }]);
    } catch (err) {
      setError(errorMessage(err));
      setTurns((t) => t.slice(0, -1));
      setQuestion(q);
    } finally {
      setBusy(false);
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    ask(question);
  }

  return (
    <section className="rounded-3xl border border-line bg-raised/60 p-5 sm:p-6">
      <h2 className="flex items-center gap-2 font-serif text-xl font-semibold text-ink">
        <MessageCircle className="size-5 text-accent" aria-hidden /> Ask about this note
      </h2>

      {ai === "off" ? (
        <p className="mt-2 text-sm text-muted">Switch on the AI (add your OpenAI key) to ask questions about your notes.</p>
      ) : (
        <>
          {turns.length > 0 && (
            <div className="mt-4 space-y-3">
              {turns.map((turn, i) => (
                <div key={i} className={`flex ${turn.role === "user" ? "justify-end" : ""}`}>
                  <p
                    className={`wrap-anywhere max-w-[85%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed whitespace-pre-line ${
                      turn.role === "user" ? "rounded-br-md bg-inverse text-on-inverse" : "rounded-bl-md border border-line bg-paper text-ink-soft"
                    }`}
                  >
                    {turn.content}
                  </p>
                </div>
              ))}
              {busy && (
                <p className="flex items-center gap-2 text-sm text-muted">
                  <Loader2 className="size-4 animate-spin" aria-hidden /> Thinking…
                </p>
              )}
            </div>
          )}

          {turns.length === 0 && (
            <div className="mt-3 flex flex-wrap gap-2">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  type="button"
                  onClick={() => ask(s)}
                  disabled={busy}
                  className="rounded-full border border-line-strong bg-paper px-3 py-1.5 text-xs font-semibold text-ink-soft transition hover:border-accent hover:text-accent-ink"
                >
                  {s}
                </button>
              ))}
            </div>
          )}

          {error && (
            <div className="mt-3">
              <Callout tone="error">{error}</Callout>
            </div>
          )}

          <form onSubmit={onSubmit} className="mt-4 flex gap-2">
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              maxLength={1000}
              placeholder="Ask anything about this note…"
              aria-label="Your question"
              className={input}
            />
            <button type="submit" disabled={busy || !question.trim()} className={`${button.ink} min-h-11 shrink-0 px-3.5`} aria-label="Send">
              {busy ? <Loader2 className="size-4 animate-spin" /> : <Send className="size-4" />}
            </button>
          </form>
        </>
      )}
    </section>
  );
}
