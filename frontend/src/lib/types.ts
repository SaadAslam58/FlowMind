// The shapes of the JSON the backend sends (see backend/main.py).

/** One note in a list (without the full content). */
export type NoteSummary = {
  id: number;
  course: string;
  title: string;
  summary: string;
  source_name: string;
  source_kind: "pptx" | "pdf" | "text" | "sample";
  created_at: string;
  has_quiz: boolean;
  attempts: number;
  best_score: number | null; // best test in percent, null = never tested
  last_tested: string | null;
};

export type NoteContent = {
  title: string;
  summary: string;
  sections: { heading: string; points: string[] }[];
  key_terms: { term: string; definition: string }[];
  exam_tips: string[];
};

export type Note = NoteSummary & { notes: NoteContent };

export type Course = { name: string; count: number };

export type Question = {
  question: string;
  options: string[]; // always 4
  answer: number; // index of the right option
  explanation: string;
};

export type Quiz = { questions: Question[] };

export type SortBy = "newest" | "oldest" | "title" | "score";

export type Activity = {
  action: string;
  note_id: number;
  title: string;
  detail: string;
  timestamp: string;
};

export type Progress = {
  notes_count: number;
  tests_taken: number;
  average_percent: number | null;
  best_percent: number | null;
  revise_next: NoteSummary[];
  recent_tests: {
    note_id: number;
    title: string;
    course: string;
    correct: number;
    total: number;
    percent: number;
    created_at: string;
  }[];
  activity: Activity[];
  activity_count: number;
};

export type ChatTurn = { role: "user" | "assistant"; content: string };
