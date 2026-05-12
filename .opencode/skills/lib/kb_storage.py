#!/usr/bin/env python3
"""Buzi knowledge base SQLite storage.

Records files imported, knowledge entries built, and documents generated,
along with timestamps and source tracking.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    original_path TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    stored_name TEXT NOT NULL,
    extension TEXT NOT NULL,
    sha256 TEXT,
    parsed_at TEXT,
    source_md_path TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS knowledge (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    source_slug TEXT,
    path TEXT NOT NULL UNIQUE,
    category TEXT DEFAULT 'uncategorized',
    created_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS generations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gen_type TEXT NOT NULL,
    topic TEXT NOT NULL,
    path TEXT NOT NULL,
    related_count INTEGER DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);
"""


class KBStorage:
    """SQLite-backed storage for knowledge base metadata."""

    def __init__(self, kb_root: str | Path):
        self.kb_root = Path(kb_root)
        self.kb_root.mkdir(parents=True, exist_ok=True)
        self.db_path = self.kb_root / "buzi.db"
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.executescript(SCHEMA)
            conn.commit()

    def insert_source(
        self,
        slug: str,
        original_path: str | Path,
        original_filename: str,
        stored_name: str,
        extension: str,
        sha256: str | None = None,
        parsed_at: str | None = None,
        source_md_path: str | Path | None = None,
    ) -> None:
        now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO sources "
                "(slug, original_path, original_filename, stored_name, extension, sha256, parsed_at, source_md_path, created_at) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    slug,
                    str(original_path),
                    original_filename,
                    stored_name,
                    extension.lower(),
                    sha256,
                    parsed_at or now,
                    str(source_md_path) if source_md_path else None,
                    now,
                ),
            )
            conn.commit()

    def insert_knowledge(
        self, title: str, source_slug: str | None, path: str | Path, category: str = "uncategorized"
    ) -> None:
        now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO knowledge (title, source_slug, path, category, created_at) "
                "VALUES (?,?,?,?,?)",
                (title, source_slug, str(path), category, now),
            )
            conn.commit()

    def insert_generation(
        self, gen_type: str, topic: str, path: str | Path, related_count: int = 0
    ) -> None:
        now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute(
                "INSERT INTO generations (gen_type, topic, path, related_count, created_at) "
                "VALUES (?,?,?,?,?)",
                (gen_type, topic, str(path), related_count, now),
            )
            conn.commit()

    def get_sources(self) -> list[dict]:
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            return [dict(r) for r in conn.execute(
                "SELECT * FROM sources ORDER BY created_at DESC"
            ).fetchall()]

    def get_knowledge(self) -> list[dict]:
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            return [dict(r) for r in conn.execute(
                "SELECT * FROM knowledge ORDER BY created_at DESC"
            ).fetchall()]

    def get_generations(self) -> list[dict]:
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            return [dict(r) for r in conn.execute(
                "SELECT * FROM generations ORDER BY created_at DESC"
            ).fetchall()]
