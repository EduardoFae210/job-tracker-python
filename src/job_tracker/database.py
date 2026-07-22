from __future__ import annotations

import os
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    empresa TEXT NOT NULL,
    cargo TEXT NOT NULL,
    cidade TEXT NOT NULL DEFAULT '',
    modalidade TEXT NOT NULL DEFAULT '',
    link TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'encontrada',
    observacoes TEXT NOT NULL DEFAULT '',
    criada_em TEXT NOT NULL,
    atualizada_em TEXT NOT NULL
);
"""


def default_database_path() -> Path:
    custom = os.getenv("JOB_TRACKER_DB")
    if custom:
        return Path(custom).expanduser()
    return Path.home() / ".job_tracker" / "candidaturas.db"


def connect(path: Path | None = None) -> sqlite3.Connection:
    db_path = path or default_database_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize(path: Path | None = None) -> Path:
    db_path = path or default_database_path()
    with connect(db_path) as connection:
        connection.executescript(SCHEMA)
    return db_path
