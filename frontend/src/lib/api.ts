// Every call to the FastAPI backend goes through this file,
// so the backend address and the error handling live in one place.

import type { ChatTurn, Course, Note, NoteSummary, Progress, Quiz, SortBy } from "./types";

export const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "");

/** Error thrown for every failed request. `status` 503 = the AI isn't set up. */
export class ApiError extends Error {
  status: number;

  constructor(message: string, status = 0) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

/** Turn any caught error into text that can be shown to the user. */
export function errorMessage(error: unknown, fallback = "Something went wrong."): string {
  return error instanceof Error && error.message ? error.message : fallback;
}

const OFFLINE = "Can't reach the FlowMind backend. Is it running? (locally: uvicorn main:app --reload in /backend)";

async function send<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, { ...init, cache: "no-store" });
  } catch {
    throw new ApiError(OFFLINE);
  }
  if (!response.ok) throw await readError(response);
  return (await response.json()) as T;
}

function json<T>(path: string, method: string, body?: unknown): Promise<T> {
  return send<T>(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
}

// FastAPI sends errors as { "detail": "..." } (or a list of field problems for 422).
async function readError(response: Response): Promise<ApiError> {
  try {
    const body = await response.json();
    if (typeof body?.detail === "string") return new ApiError(body.detail, response.status);
    if (Array.isArray(body?.detail)) return new ApiError("Some fields are invalid. Please check them.", response.status);
  } catch {
    // not JSON: use the message below
  }
  if (response.status === 413) return new ApiError("This file is too big to upload.", 413);
  return new ApiError(`Request failed (${response.status}).`, response.status);
}

export const api = {
  status: () => send<{ ai_enabled: boolean; model: string | null }>("/status"),

  // ---- Create ----
  /** The text inside a PDF (read by the backend). PowerPoint is read in the browser: lib/read-slides.ts */
  pdfText: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return send<{ text: string; chars: number }>("/notes/extract-pdf", { method: "POST", body: form });
  },

  /** AI: slide text -> saved study notes (can take up to a minute). */
  generate: (input: { course: string; title: string; source_name: string; source_kind: "pptx" | "pdf" | "text"; text: string }) =>
    json<Note>("/notes/generate", "POST", input),

  sample: () => json<Note>("/notes/sample", "POST"),

  // ---- Notes ----
  courses: () => send<Course[]>("/courses"),

  /** DSA 3 (inverted index) when `q` is given, else DSA 4 (merge sort) by `sort`. */
  notes: (params: { course?: string; q?: string; sort?: SortBy }) => {
    const query = new URLSearchParams();
    if (params.course) query.set("course", params.course);
    if (params.q) query.set("q", params.q);
    if (params.sort) query.set("sort", params.sort);
    return send<NoteSummary[]>(`/notes?${query}`);
  },

  note: (id: number) => send<Note>(`/notes/${id}`),

  /** DSA 2: the deleted note is pushed onto the undo stack. */
  remove: (id: number) => json<{ message: string }>(`/notes/${id}`, "DELETE"),

  /** DSA 2: pop the undo stack. */
  undoDelete: () => json<Note>("/notes/undo-delete", "POST"),

  ask: (id: number, question: string, history: ChatTurn[]) =>
    json<{ answer: string }>(`/notes/${id}/ask`, "POST", { question, history }),

  // ---- Test ----
  quiz: (id: number, fresh = false) => send<Quiz>(`/notes/${id}/quiz${fresh ? "?fresh=true" : ""}`),

  saveAttempt: (id: number, correct: number, total: number) =>
    json<{ percent: number }>(`/notes/${id}/attempts`, "POST", { correct, total }),

  // ---- Progress ----
  /** DSA 5 (min-heap: revise next) + DSA 1 (linked list: activity). */
  progress: () => send<Progress>("/progress"),
};

/** Address of a note's PDF: open it in a new tab, or download it. */
export function notePdfUrl(id: number, download = false): string {
  return `${API_URL}/notes/${id}/pdf${download ? "?download=true" : ""}`;
}
