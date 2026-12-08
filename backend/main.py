"""
FlowMind - FastAPI backend
==========================

FlowMind turns lecture slides into study notes, tests you on them and tracks your progress.

    Create    POST /notes/extract-pdf     text from a PDF (PowerPoint is read in the browser)
              POST /notes/generate        AI: slide text -> study notes, saved
              POST /notes/sample          a ready-made note + test (works without an API key)
    Notes     GET  /notes                 list; search = InvertedIndex, sort = merge_sort   (DSA 3, 4)
              GET  /notes/{id}            one note
              GET  /notes/{id}/pdf        the note as a PDF
              DELETE /notes/{id}          delete; the copy goes on the UndoStack            (DSA 2)
              POST /notes/undo-delete     pop the UndoStack and restore                    (DSA 2)
              POST /notes/{id}/ask        AI tutor: a question about this note
    Test      GET  /notes/{id}/quiz       the test questions (AI makes them once, then they are saved)
              POST /notes/{id}/attempts   save a finished test
    Progress  GET  /progress              scores, "revise next" = min-heap,                 (DSA 5)
                                          recent activity = linked list                     (DSA 1)

How one request travels:  browser -> FastAPI checks the JSON (Pydantic) -> get_db() opens a database
session -> the route reads/writes with SQLAlchemy, calls algorithms.py (DSA) or ai/ (OpenAI) -> JSON back.

Run locally:   uvicorn main:app --reload
API docs:      http://127.0.0.1:8000/docs
"""

import json
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

import database
from ai.config import NOT_SET_UP, get_settings
from ai.jobs import ask_tutor, make_quiz, write_notes
from ai.setup import configure_openai
from algorithms import ActivityLog, InvertedIndex, UndoStack, merge_sort, revise_next
from database import QuizAttempt, StudyNote, get_db, initialize_database
from documents import notes_pdf, pdf_text
from sample import SAMPLE_COURSE, SAMPLE_NOTES, SAMPLE_QUIZ, SAMPLE_SOURCE, SAMPLE_SOURCE_TEXT

logger = logging.getLogger("flowmind")

# Connect to OpenAI once (does nothing without a key).
configure_openai()

# Vercel accepts request bodies up to about 4.5 MB.
MAX_UPLOAD_BYTES = 4 * 1024 * 1024
MIN_SOURCE_CHARS = 80

# DSA 1 + DSA 2: kept in memory, so they start empty when the backend restarts.
activity_log = ActivityLog()
undo_stack = UndoStack()


def record(action: str, note_id: int, title: str, detail: str = ""):
    """Append one activity to the linked list. O(1)."""
    activity_log.append({
        "action": action,
        "note_id": note_id,
        "title": title,
        "detail": detail,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })


# =========================================
# APP SETUP
# =========================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="FlowMind API",
    description="Slides in, study notes out: AI notes, tests and progress",
    version="3.0.0",
    lifespan=lifespan,
)

# The local frontend, plus any deployed frontend set in FRONTEND_URL (comma-separated for several).
allowed_origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
allowed_origins += [url.strip().rstrip("/") for url in os.getenv("FRONTEND_URL", "").split(",") if url.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    # Vercel links of a project named "flowmind..." (e.g. flowmind-git-main-you.vercel.app).
    allow_origin_regex=r"^https://flow-?mind[a-z0-9-]*\.vercel\.app$",
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================
# SHAPES OF THE JSON
# =========================================

class NoteSummary(BaseModel):
    id: int
    course: str
    title: str
    summary: str
    source_name: str
    source_kind: str
    created_at: datetime
    has_quiz: bool
    attempts: int
    best_score: int | None        # best test result in percent, None = never tested
    last_tested: datetime | None


class NoteDetail(NoteSummary):
    notes: dict[str, Any]          # title, summary, sections, key_terms, exam_tips


class GenerateIn(BaseModel):
    course: str = Field(min_length=1, max_length=80)
    title: str = Field(default="", max_length=200)
    source_name: str = Field(min_length=1, max_length=255)
    source_kind: Literal["pptx", "pdf", "text"]
    text: str = Field(min_length=1, max_length=2_000_000)


class AttemptIn(BaseModel):
    correct: int = Field(ge=0, le=100)
    total: int = Field(ge=1, le=100)


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class AskIn(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    history: list[ChatTurn] = Field(default_factory=list, max_length=12)


# =========================================
# HELPERS
# =========================================

def require_ai():
    if not get_settings().ai_enabled:
        raise HTTPException(status_code=503, detail=NOT_SET_UP)


def percent(correct: int | float, total: int | float) -> int:
    """7 of 8 -> 88 (always rounds .5 up, like the website does)."""
    return int(correct * 100 / total + 0.5)


def stats_by_note(db: Session) -> dict[int, tuple[int, int | None, datetime | None]]:
    """note id -> (attempts, best percent, last tested)."""
    rows = db.execute(
        select(
            QuizAttempt.note_id,
            func.count(),
            func.max(QuizAttempt.correct * 1.0 / QuizAttempt.total),   # 1.0: no integer division
            func.max(QuizAttempt.created_at),
        ).group_by(QuizAttempt.note_id)
    ).all()
    return {
        note_id: (count, percent(best, 1) if best is not None else None, last)
        for note_id, count, best, last in rows
    }


def summary_of(note: StudyNote, stats: dict) -> NoteSummary:
    content = json.loads(note.notes_json)
    attempts, best, last = stats.get(note.id, (0, None, None))
    return NoteSummary(
        id=note.id,
        course=note.course,
        title=note.title,
        summary=content.get("summary", ""),
        source_name=note.source_name,
        source_kind=note.source_kind,
        created_at=note.created_at,
        has_quiz=bool(note.quiz_json),
        attempts=attempts,
        best_score=best,
        last_tested=last,
    )


def detail_of(note: StudyNote, db: Session) -> NoteDetail:
    base = summary_of(note, stats_by_note(db))
    return NoteDetail(**base.model_dump(), notes=json.loads(note.notes_json))


def get_note(db: Session, note_id: int) -> StudyNote:
    note = db.get(StudyNote, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


def searchable_text(note: StudyNote) -> str:
    """Everything worth searching in a note: course, title and all note text."""
    content = json.loads(note.notes_json)
    parts = [note.course, note.title, content.get("summary", "")]
    for section in content.get("sections", []):
        parts.append(section.get("heading", ""))
        parts.extend(section.get("points", []))
    for term in content.get("key_terms", []):
        parts.extend([term.get("term", ""), term.get("definition", "")])
    parts.extend(content.get("exam_tips", []))
    return " ".join(parts)


# =========================================
# BASIC ROUTES
# =========================================

@app.get("/")
def home():
    return {"message": "FlowMind backend is running", "status": "success"}


@app.get("/health")
def health():
    if not initialize_database():
        return JSONResponse(status_code=503, content={"status": "degraded", "error_type": database.db_error})
    try:
        with database.engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as error:
        logger.exception("Database health check failed")
        return JSONResponse(status_code=503, content={"status": "degraded", "error_type": type(error).__name__})


@app.get("/status")
def status():
    """Is the AI set up? The website shows a friendly message when it isn't."""
    settings = get_settings()
    return {"ai_enabled": settings.ai_enabled, "model": settings.openai_model if settings.ai_enabled else None}


# =========================================
# CREATE
# =========================================

@app.post("/notes/extract-pdf")
async def extract_pdf(file: UploadFile = File(...)):
    """The text inside an uploaded PDF (the website then sends it to /notes/generate)."""
    name = file.filename or "slides.pdf"
    if not name.lower().endswith(".pdf"):
        raise HTTPException(status_code=422, detail="Please choose a PDF file.")
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="This PDF is larger than 4 MB. Upload the PowerPoint (.pptx) instead, or a smaller PDF.",
        )
    try:
        content = pdf_text(data)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    if len(content.strip()) < MIN_SOURCE_CHARS:
        raise HTTPException(
            status_code=422,
            detail="This PDF has almost no text (scanned pages?). Try the PowerPoint file or paste the text.",
        )
    return {"text": content, "chars": len(content)}


@app.post("/notes/generate", response_model=NoteDetail, status_code=201)
async def generate_notes(data: GenerateIn, db: Session = Depends(get_db)):
    """AI turns the slide text into study notes, which are saved."""
    require_ai()
    if len(data.text.strip()) < MIN_SOURCE_CHARS:
        raise HTTPException(status_code=422, detail="There is too little text to make notes from.")
    course = " ".join(data.course.split())

    try:
        notes = await write_notes(course, data.source_name, data.text, data.title.strip())
    except Exception as error:
        logger.exception("AI notes failed")
        raise HTTPException(status_code=502, detail="The AI couldn't write the notes right now. Please try again.") from error

    content = notes.model_dump()
    if data.title.strip():
        content["title"] = data.title.strip()

    note = StudyNote(
        course=course,
        title=content["title"][:200],
        source_name=data.source_name[:255],
        source_kind=data.source_kind,
        notes_json=json.dumps(content, ensure_ascii=False),
        source_text=data.text[: get_settings().max_source_chars],
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    record("Made notes", note.id, note.title, data.source_name)
    return detail_of(note, db)


@app.post("/notes/sample", response_model=NoteDetail, status_code=201)
def create_sample(db: Session = Depends(get_db)):
    """A ready-made note with its test, so the app can be tried without an API key."""
    note = StudyNote(
        course=SAMPLE_COURSE,
        title=SAMPLE_NOTES["title"],
        source_name=SAMPLE_SOURCE,
        source_kind="sample",
        notes_json=json.dumps(SAMPLE_NOTES, ensure_ascii=False),
        source_text=SAMPLE_SOURCE_TEXT,
        quiz_json=json.dumps(SAMPLE_QUIZ, ensure_ascii=False),
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    record("Made notes", note.id, note.title, "sample")
    return detail_of(note, db)


# =========================================
# NOTES
# =========================================

@app.get("/courses")
def list_courses(db: Session = Depends(get_db)):
    rows = db.execute(select(StudyNote.course, func.count()).group_by(StudyNote.course)).all()
    courses = [{"name": name, "count": count} for name, count in rows]
    return merge_sort(courses, key=lambda c: c["name"].lower())          # DSA 4


@app.get("/notes", response_model=list[NoteSummary])
def list_notes(
    course: str = "",
    q: str = "",
    sort: Literal["newest", "oldest", "title", "score"] = "newest",
    db: Session = Depends(get_db),
):
    """
    All notes, optionally for one course, searched and sorted.

    Search (DSA 3): build an inverted index (word -> notes) and keep notes with every search word,
    best match first. Sort (DSA 4): our own merge sort (stable).
    """
    query = select(StudyNote)
    if course:
        query = query.where(StudyNote.course == course)
    notes = db.execute(query).scalars().all()
    stats = stats_by_note(db)
    summaries = [summary_of(n, stats) for n in notes]

    if q.strip():
        index = InvertedIndex()
        for note in notes:
            index.add(note.id, searchable_text(note))
        by_id = {s.id: s for s in summaries}
        return [by_id[note_id] for note_id, _ in index.search(q)]   # already ranked by match

    if sort == "title":
        return merge_sort(summaries, key=lambda s: s.title.lower())
    if sort == "score":   # best score first; never-tested notes last
        return merge_sort(summaries, key=lambda s: -1 if s.best_score is None else s.best_score, reverse=True)
    return merge_sort(summaries, key=lambda s: s.created_at, reverse=(sort == "newest"))


@app.get("/notes/{note_id}", response_model=NoteDetail)
def read_note(note_id: int, db: Session = Depends(get_db)):
    return detail_of(get_note(db, note_id), db)


@app.get("/notes/{note_id}/pdf")
def note_as_pdf(note_id: int, download: bool = False, db: Session = Depends(get_db)):
    note = get_note(db, note_id)
    data = notes_pdf(json.loads(note.notes_json), note.course, note.source_name)
    file_name = "".join(c if c.isalnum() or c in " -_" else "" for c in note.title).strip().replace(" ", "_") or "notes"
    disposition = "attachment" if download else "inline"
    return Response(
        content=data,
        media_type="application/pdf",
        headers={"Content-Disposition": f'{disposition}; filename="{file_name[:80]}.pdf"'},
    )


@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    """Delete a note. A full copy is PUSHED onto the undo stack (DSA 2)."""
    note = get_note(db, note_id)
    attempts = db.execute(select(QuizAttempt).where(QuizAttempt.note_id == note_id)).scalars().all()
    undo_stack.push({
        "note": {c.name: getattr(note, c.name) for c in StudyNote.__table__.columns},
        "attempts": [{c.name: getattr(a, c.name) for c in QuizAttempt.__table__.columns} for a in attempts],
    })
    for attempt in attempts:
        db.delete(attempt)
    db.delete(note)
    db.commit()
    record("Deleted", note_id, note.title)
    return {"message": f'"{note.title}" deleted', "undo_available": True}


@app.post("/notes/undo-delete", response_model=NoteDetail)
def undo_delete(db: Session = Depends(get_db)):
    """POP the most recent delete off the stack and put it back (DSA 2: Last In, First Out)."""
    try:
        saved = undo_stack.pop()
    except IndexError as error:
        raise HTTPException(status_code=409, detail="Nothing to undo.") from error

    values = dict(saved["note"])
    if db.get(StudyNote, values["id"]) is not None:      # the id was reused meanwhile: take a new one
        values.pop("id")
    note = StudyNote(**values)
    db.add(note)
    db.flush()
    for attempt in saved["attempts"]:
        attempt = dict(attempt)
        attempt.pop("id")
        attempt["note_id"] = note.id
        db.add(QuizAttempt(**attempt))
    db.commit()
    db.refresh(note)
    record("Restored", note.id, note.title)
    return detail_of(note, db)


@app.post("/notes/{note_id}/ask")
async def ask_about_note(note_id: int, data: AskIn, db: Session = Depends(get_db)):
    """AI tutor: answer a question using this note."""
    require_ai()
    note = get_note(db, note_id)
    try:
        answer = await ask_tutor(
            json.loads(note.notes_json),
            data.question.strip(),
            [turn.model_dump() for turn in data.history],
        )
    except Exception as error:
        logger.exception("AI tutor failed")
        raise HTTPException(status_code=502, detail="The AI couldn't answer right now. Please try again.") from error
    return {"answer": answer}


# =========================================
# TEST
# =========================================

@app.get("/notes/{note_id}/quiz")
async def get_quiz(note_id: int, fresh: bool = False, db: Session = Depends(get_db)):
    """The test for a note. The AI writes it the first time (or when `fresh`), then it is saved."""
    note = get_note(db, note_id)
    if note.quiz_json and not fresh:
        return json.loads(note.quiz_json)

    require_ai()
    try:
        quiz = await make_quiz(json.loads(note.notes_json))
    except Exception as error:
        logger.exception("AI quiz failed")
        raise HTTPException(status_code=502, detail="The AI couldn't write the test right now. Please try again.") from error
    note.quiz_json = json.dumps(quiz.model_dump(), ensure_ascii=False)
    db.commit()
    return quiz.model_dump()


@app.post("/notes/{note_id}/attempts", status_code=201)
def save_attempt(note_id: int, data: AttemptIn, db: Session = Depends(get_db)):
    note = get_note(db, note_id)
    if data.correct > data.total:
        raise HTTPException(status_code=422, detail="Correct answers can't be more than the total.")
    db.add(QuizAttempt(note_id=note_id, correct=data.correct, total=data.total))
    db.commit()
    record("Took a test", note_id, note.title, f"{data.correct}/{data.total}")
    return {"message": "Saved", "percent": percent(data.correct, data.total)}


# =========================================
# PROGRESS
# =========================================

@app.get("/progress")
def progress(db: Session = Depends(get_db)):
    """
    Your scores, the notes to revise next (DSA 5: min-heap, weakest first)
    and recent activity (DSA 1: linked list, newest first).
    """
    notes = db.execute(select(StudyNote)).scalars().all()
    stats = stats_by_note(db)
    summaries = [summary_of(n, stats) for n in notes]

    attempts = db.execute(select(QuizAttempt).order_by(QuizAttempt.id.desc()).limit(12)).scalars().all()
    titles = {n.id: (n.title, n.course) for n in notes}
    all_scores = [row[0] / row[1] for row in db.execute(select(QuizAttempt.correct, QuizAttempt.total)).all()]

    weakest = revise_next(
        [{"id": s.id, "best_score": s.best_score,
          "last_tested": s.last_tested.isoformat() if s.last_tested else None, "summary": s}
         for s in summaries],
        k=3,
    )

    return {
        "notes_count": len(notes),
        "tests_taken": len(all_scores),
        "average_percent": percent(sum(all_scores), len(all_scores)) if all_scores else None,
        "best_percent": percent(max(all_scores), 1) if all_scores else None,
        "revise_next": [item["summary"] for item in weakest],
        "recent_tests": [
            {
                "note_id": a.note_id,
                "title": titles.get(a.note_id, ("Deleted note", ""))[0],
                "course": titles.get(a.note_id, ("", ""))[1],
                "correct": a.correct,
                "total": a.total,
                "percent": percent(a.correct, a.total),
                "created_at": a.created_at,
            }
            for a in attempts
        ],
        "activity": list(reversed(activity_log.to_list()))[:10],
        "activity_count": len(activity_log),
    }
