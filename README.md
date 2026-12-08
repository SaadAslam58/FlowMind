# FlowMind: slides in, study notes out

Upload your lecture slides (PowerPoint or PDF) and FlowMind's AI writes clear study notes. They are saved by course, so you can read them later, download them as a PDF, ask questions about them, and **test yourself** on them. Your scores show which notes to revise next.

## The four tabs

| Tab | What you do |
| --- | --- |
| **1. Create** | Drop a `.pptx` or `.pdf` (or paste text), pick the course (SE, DSA, ISL…), press **Make my notes**. |
| **2. Notes** | Every note, by course. Search inside them, sort them, open one to read it, download the PDF, ask the AI about it, delete (with Undo). |
| **3. Test** | Multiple-choice questions made from a note. A wrong answer comes back at the end for a second try. Your score is saved. |
| **4. Progress** | Average and best scores, recent tests, the notes to **revise next**, and your recent activity. |

No OpenAI key yet? Press **try a sample note** on the Create tab: a ready-made note and test, so you can try everything.

## Data structures and algorithms (DSA course)

All of them are written by hand, with comments, in [backend/algorithms.py](backend/algorithms.py) and [frontend/src/lib/queue.ts](frontend/src/lib/queue.ts). Run `python algorithms.py` in `backend/` for the self-test.

| # | Data structure / algorithm | Where you see it | Why this one |
| --- | --- | --- | --- |
| 1 | **Singly linked list** | Progress → Recent activity | Adding an event at the end is O(1) |
| 2 | **Stack** (LIFO) | Notes → Delete → **Undo** | Undo brings back the *last* thing deleted |
| 3 | **Inverted index** (hash map: word → notes) | Notes → Search | Finds notes containing every search word without reading every note |
| 4 | **Merge sort** (stable, O(n log n)) | Notes → Sort, course list | Sort by newest, oldest, A–Z or best score |
| 5 | **Min-heap** (priority queue) | Progress → Revise next | Pulls out the weakest notes first: never tested, then lowest score |
| 6 | **Queue** (FIFO, linked list) | Test tab | Questions wait in a queue; a wrong one is enqueued again at the back |

## Tech stack

- **Frontend:** Next.js 16, React 19, TypeScript, Tailwind CSS v4, JSZip (reads PowerPoint files in the browser)
- **Backend:** FastAPI, SQLAlchemy, Pydantic, pypdf (reads PDFs), fpdf2 (makes the notes PDF)
- **AI:** OpenAI Agents SDK, with structured output (the AI must answer in our exact note and test shapes) and an input guardrail
- **Database:** SQLite locally, Neon PostgreSQL when deployed
- **Hosting:** Vercel (two projects: frontend and backend)

## How it works

```
 Browser (Next.js)                         Backend (FastAPI)                       OpenAI
 ─────────────────                         ─────────────────                       ──────
 .pptx ─ read with JSZip ──┐
 .pdf ──────────────────────┼─ text ─▶ POST /notes/generate ─▶ ai/jobs.write_notes ─▶ notes (JSON)
 pasted text ───────────────┘                    │ saved in study_notes
 Notes tab  ◀── GET /notes  (inverted index search, merge sort)
 Test tab   ◀── GET /notes/{id}/quiz  (AI writes it once, then it is saved)
            ──▶ POST /notes/{id}/attempts
 Progress   ◀── GET /progress  (min-heap: revise next, linked list: activity)
```

## Project structure

```
backend/
  main.py          all API routes (each one says which DSA it uses)
  algorithms.py    the DSA: linked list, stack, inverted index, merge sort, min-heap
  database.py      two tables: study_notes, quiz_attempts
  documents.py     PDF text reading + the notes PDF
  sample.py        the ready-made sample note and test
  ai/              OpenAI: config, setup, guardrail, retry, jobs (notes, test, tutor)
frontend/src/
  app/             the four tabs: page.tsx (Create), notes/, test/, progress/
  components/      Shell (header + tabs), NoteReader, AskBox, ui
  lib/             api, queue (DSA 6), read-slides, store, format, theme
```

## Run it on your computer

**Backend** (Python 3.11+):

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows  (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # then open .env and put your key after OPENAI_API_KEY=
uvicorn main:app --reload
```

The API runs at http://127.0.0.1:8000 (docs at `/docs`).

**Frontend** (Node 20+), in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000.

## Deploy to Vercel

Import this GitHub repository into Vercel **twice**:

1. **Backend project**: Root Directory `backend`. Environment Variables:
   - `OPENAI_API_KEY`: your OpenAI key
   - `OPENAI_MODEL`: `gpt-5.6-luna` (optional)
   - `DATABASE_URL`: your Neon PostgreSQL connection string
   - `FRONTEND_URL`: the website's address from step 2 (add it after step 2, then redeploy)
2. **Frontend project**: Root Directory `frontend`. Environment Variable:
   - `NEXT_PUBLIC_API_URL`: the backend's address from step 1 (no slash at the end)

After adding or changing environment variables, **redeploy** the project (Deployments → … → Redeploy); Vercel only reads them when it builds.

Limits: PDFs up to 4 MB (Vercel's upload limit; PowerPoint files are read in the browser, so any size works). Scanned PDFs without a text layer can't be read. The notes PDF uses a Latin font, so the AI writes Arabic terms in Latin letters (e.g. "Tawhid").

## Development team

- Areeb Khan
- Saad Aslam

A university project combining Data Structures and Algorithms with Software Engineering (planned and tracked in Jira).

## Demo limitations

There are no user accounts yet, so everyone using one deployment shares the same notes. The undo stack and the activity list live in the backend's memory, so they reset when the server restarts (on Vercel that can happen at any time).
