"""SQLite-backed local prototype; use PostgreSQL and external workers at scale."""
import json
import sqlite3
import os
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

DB = Path(os.environ.get('EPOCH_DB', 'epoch.sqlite3'))
def connect():
    conn = sqlite3.connect(DB, timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA journal_mode=WAL')
    conn.executescript('''
    CREATE TABLE IF NOT EXISTS workspaces (id TEXT PRIMARY KEY, title TEXT NOT NULL, created TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL, status TEXT NOT NULL,
        payload TEXT NOT NULL, result TEXT, error TEXT, created TEXT NOT NULL, updated TEXT NOT NULL);
    CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
    ''')
    return conn

def now(): return datetime.now(timezone.utc).isoformat()
def new_id(): return str(uuid4())
def rowdict(row): return dict(row) if row is not None else None

def workspace(title):
    identifier = new_id()
    with connect() as db:
        db.execute('INSERT INTO workspaces VALUES (?,?,?)', (identifier, title, now()))
    return {'id': identifier, 'title': title}

def submit(workspace_id, payload):
    identifier = new_id(); timestamp = now()
    with connect() as db:
        if db.execute('SELECT id FROM workspaces WHERE id=?', (workspace_id,)).fetchone() is None:
            raise KeyError('Workspace not found')
        db.execute('INSERT INTO jobs VALUES (?,?,?,?,?,?,?,?)',
                   (identifier, workspace_id, 'queued', json.dumps(payload), None, None, timestamp, timestamp))
    return identifier

def claim():
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute("SELECT * FROM jobs WHERE status='queued' ORDER BY created LIMIT 1").fetchone()
        if row:
            db.execute("UPDATE jobs SET status='running',updated=? WHERE id=?", (now(), row['id']))
        return rowdict(row)

def complete(identifier, result=None, error=None):
    with connect() as db:
        db.execute('UPDATE jobs SET status=?,result=?,error=?,updated=? WHERE id=?',
                   ('failed' if error else 'completed', json.dumps(result) if result is not None else None, error, now(), identifier))
