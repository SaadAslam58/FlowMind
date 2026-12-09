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
import re
from datetime import datetime, timezone
from threading import Lock
from urllib.parse import quote, unquote

from fastapi import HTTPException
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

logger = logging.getLogger("flowmind")


def clean_database_url(raw: str) -> str:
    """
    Forgive the usual copy-paste mistakes in DATABASE_URL:
      - spaces, line breaks or quotes around it, or "DATABASE_URL=" pasted into the value
      - a "psql '...'" or "jdbc:" version of the string
      - the password still in [brackets], or containing characters like @ / ? #
        (they are encoded so the URL can be read)
    """
    url = raw.strip().strip("\"'").strip()
    url = re.sub(r"^DATABASE_URL\s*=\s*", "", url, flags=re.IGNORECASE).strip("\"'").strip()
    url = re.sub(r"^psql\s+", "", url).strip("\"'").strip()
    url = re.sub(r"^jdbc:", "", url)
    # A connection string never contains spaces: drop line breaks and invisible characters copied with it.
    url = re.sub(r"[\s​‌‍﻿]+", "", url)

    scheme, sep, rest = url.partition("://")
    if sep and scheme.startswith("postgres") and "@" in rest:
        credentials, _, address = rest.rpartition("@")      # the LAST @ separates password from host
        user, colon, password = credentials.partition(":")
        if colon:
            if password.startswith("[") and password.endswith("]"):
                password = password[1:-1]
            credentials = f"{user}:{quote(unquote(password), safe='')}"
        url = f"{scheme}://{credentials}@{address}"
    return url


def describe_url_problem(url: str) -> str:
    """A hint about what is wrong with DATABASE_URL, without showing the password."""
    if not re.match(r"^(postgres|postgresql)(\+\w+)?://", url):
        return "DATABASE_URL must start with postgresql:// (copy the Session pooler string from Supabase)"
    if "@" not in url:
        return "DATABASE_URL has no user and password (expected postgresql://user:password@host:5432/postgres)"
    return "DATABASE_URL could not be read"


DATABASE_URL = clean_database_url(os.getenv("DATABASE_URL", ""))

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
            if DATABASE_URL.startswith("sqlite"):
                connect_args = {"check_same_thread": False}
            else:
                # No prepared statements: works with Supabase's and Neon's connection poolers too.
                connect_args = {"prepare_threshold": None}
            new_engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
            Base.metadata.create_all(bind=new_engine)
            engine = new_engine
            SessionLocal = sessionmaker(bind=new_engine)
            db_error = None
            return True
        except Exception as error:
            name = type(error).__name__
            # A readable hint for the /health page. Never the URL itself: it contains the password.
            if name == "ArgumentError":
                db_error = f"{name}: {describe_url_problem(DATABASE_URL)}"
            elif name == "OperationalError":
                db_error = f"{name}: could not connect. Check the password, and use Supabase's Session pooler string"
            else:
                db_error = name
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
