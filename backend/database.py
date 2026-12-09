"""
FlowMind - database
===================

Two tables (SQLite locally, Neon PostgreSQL when deployed on Vercel):

    study_notes     one row = one set of study notes made from your slides
                    (course, title, the notes, the source text, the saved quiz)
    quiz_attempts   one row = one finished test (which note, score, when)

The notes and the quiz are stored as JSON text, so their shape can grow
without database migrations. Older FlowMind tables (tasks, folders, notes)
may still exist in a shared database; this version simply doesn't use them.
"""

import logging
import os
from datetime import datetime, timezone
from threading import Lock

from fastapi import HTTPException
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

logger = logging.getLogger("flowmind")

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

# Keep local development easy, but do not use temporary SQLite on Vercel.
if not DATABASE_URL and not os.getenv("VERCEL"):
    DATABASE_URL = "sqlite:///./flowmind.db"

# SQLAlchemy needs the "postgresql+psycopg://" prefix to use the psycopg driver.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class StudyNote(Base):
    """Study notes the AI made from one upload."""

    __tablename__ = "study_notes"

    id = Column(Integer, primary_key=True, index=True)
    course = Column(String(80), nullable=False, index=True)    # e.g. "SE"
    title = Column(String(200), nullable=False)
    source_name = Column(String(255), nullable=False)          # e.g. "Lecture 3.pptx"
    source_kind = Column(String(20), nullable=False)           # "pptx" | "pdf" | "text" | "sample"
    notes_json = Column(Text, nullable=False)                  # the notes: summary, sections, terms, tips
    source_text = Column(Text, nullable=False, default="")     # text from the slides (for questions and search)
    quiz_json = Column(Text, nullable=True)                    # the saved test questions, made on first test
    created_at = Column(DateTime, default=utc_now)


class QuizAttempt(Base):
    """One finished test."""

    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    note_id = Column(Integer, ForeignKey("study_notes.id", ondelete="CASCADE"), nullable=False, index=True)
    correct = Column(Integer, nullable=False)
    total = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=utc_now)


engine = None
SessionLocal = None
db_error = None
_db_lock = Lock()


def initialize_database() -> bool:
    """Connect once per running instance and create the tables if needed."""
    global engine, SessionLocal, db_error

    if SessionLocal is not None:
        return True

    with _db_lock:
        if SessionLocal is not None:
            return True

        if not DATABASE_URL:
            db_error = "DATABASE_URL is missing"
            logger.error("DATABASE_URL has not been set for the backend")
            return False

        new_engine = None
        try:
            connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
            new_engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
            Base.metadata.create_all(bind=new_engine)
            engine = new_engine
            SessionLocal = sessionmaker(bind=new_engine)
            db_error = None
            return True
        except Exception as error:
            db_error = type(error).__name__
            logger.exception("FlowMind database initialization failed")
            if new_engine is not None:
                new_engine.dispose()
            return False


def get_db():
    """Give each request its own database session and always close it afterwards."""
    if not initialize_database():
        raise HTTPException(status_code=503, detail="Database unavailable. Check the backend logs.")

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
