from __future__ import annotations

import sqlite3
from collections.abc import Generator
from pathlib import Path

from app.config import get_settings

settings = get_settings()


def _resolve_sqlite_path(database_url: str) -> Path:
    if database_url.startswith("sqlite:///"):
        return Path(database_url.replace("sqlite:///", "", 1))
    return Path("support_orchestrator.db")


DB_PATH = _resolve_sqlite_path(settings.database_url)


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL,
            skills TEXT NOT NULL,
            business_hours TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS kb_articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            keywords TEXT NOT NULL,
            solution TEXT NOT NULL,
            linked_team TEXT NOT NULL,
            source TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            external_ref TEXT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            company TEXT,
            channel TEXT NOT NULL,
            environment TEXT NOT NULL,
            product_area TEXT,
            raw_payload TEXT NOT NULL,
            ticket_type TEXT NOT NULL,
            priority TEXT NOT NULL,
            assigned_team TEXT NOT NULL,
            matched_kb_title TEXT,
            kb_confidence REAL NOT NULL,
            duplicate_of_ticket_id INTEGER,
            extracted_entities TEXT NOT NULL,
            triage_summary TEXT NOT NULL,
            draft_reply TEXT NOT NULL,
            suggested_actions TEXT NOT NULL,
            sla_deadline TEXT,
            sentiment_score REAL NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS ticket_comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER NOT NULL,
            author TEXT NOT NULL,
            comment TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER,
            actor TEXT NOT NULL,
            event_type TEXT NOT NULL,
            payload TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )
    conn.commit()
    conn.close()


def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
