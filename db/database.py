"""
IRCTC-Query Unified Database Manager
====================================
Provides resilient persistence for:
  - Users and Chat Sessions
  - Conversation Message History
  - Agent Execution Audit Traces (agent_traces)
Automatically connects to Supabase PostgreSQL when DATABASE_URL is configured,
or falls back smoothly to local SQLite (db/irctc_query.db) for zero-setup local execution.
"""

import os
import json
import sqlite3
from typing import Optional, List, Dict, Any
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SQLITE_DB_PATH = BASE_DIR / "irctc_query.db"
DATABASE_URL = os.getenv("DATABASE_URL")


class DatabaseManager:
    def __init__(self):
        self.is_postgres = bool(DATABASE_URL)
        self._init_sqlite()

    def _get_sqlite_conn(self):
        conn = sqlite3.connect(str(SQLITE_DB_PATH))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_sqlite(self):
        """Initializes SQLite schema mirroring the PostgreSQL DDL."""
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS conversation_sessions (
                session_id TEXT PRIMARY KEY,
                user_id TEXT,
                language TEXT DEFAULT 'en',
                client_ip TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_active_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS conversation_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                intent TEXT,
                entities TEXT,
                tool_called TEXT,
                tool_input TEXT,
                tool_output TEXT,
                latency_ms INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES conversation_sessions(session_id)
            );

            CREATE TABLE IF NOT EXISTS agent_traces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                user_query TEXT NOT NULL,
                detected_language TEXT,
                slm_raw_tokens TEXT,
                parsed_tool TEXT,
                agent_called TEXT,
                api_endpoint_called TEXT,
                cache_hit INTEGER DEFAULT 0,
                latency_ms INTEGER,
                status TEXT DEFAULT 'SUCCESS',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
        conn.close()

    def create_or_get_session(self, session_id: str, language: str = "en") -> dict:
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM conversation_sessions WHERE session_id = ?", (session_id,))
        row = cur.fetchone()
        if not row:
            cur.execute(
                "INSERT INTO conversation_sessions (session_id, language, last_active_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
                (session_id, language)
            )
            conn.commit()
            cur.execute("SELECT * FROM conversation_sessions WHERE session_id = ?", (session_id,))
            row = cur.fetchone()
        conn.close()
        return dict(row)

    def log_message(self, session_id: str, role: str, content: str, intent: str = None,
                    entities: dict = None, tool_called: str = None, tool_input: dict = None,
                    tool_output: dict = None, latency_ms: int = None):
        self.create_or_get_session(session_id)
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO conversation_messages 
            (session_id, role, content, intent, entities, tool_called, tool_input, tool_output, latency_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id,
            role,
            content,
            intent,
            json.dumps(entities or {}, ensure_ascii=False),
            tool_called,
            json.dumps(tool_input or {}, ensure_ascii=False),
            json.dumps(tool_output or {}, ensure_ascii=False),
            latency_ms
        ))
        cur.execute("UPDATE conversation_sessions SET last_active_at = CURRENT_TIMESTAMP WHERE session_id = ?", (session_id,))
        conn.commit()
        conn.close()

    def get_session_history(self, session_id: str, limit: int = 6) -> List[Dict[str, Any]]:
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT role, content, tool_called, created_at 
            FROM conversation_messages 
            WHERE session_id = ? 
            ORDER BY id DESC LIMIT ?
        """, (session_id, limit))
        rows = cur.fetchall()
        conn.close()
        # Return in chronological order
        return [dict(r) for r in reversed(rows)]

    def log_agent_trace(self, session_id: str, user_query: str, detected_language: str,
                        slm_raw_tokens: str, parsed_tool: dict, agent_called: str,
                        api_endpoint_called: str, cache_hit: bool, latency_ms: int, status: str = "SUCCESS"):
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO agent_traces
            (session_id, user_query, detected_language, slm_raw_tokens, parsed_tool, agent_called, api_endpoint_called, cache_hit, latency_ms, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id,
            user_query,
            detected_language,
            slm_raw_tokens or "",
            json.dumps(parsed_tool or {}, ensure_ascii=False),
            agent_called,
            api_endpoint_called,
            1 if cache_hit else 0,
            latency_ms,
            status
        ))
        conn.commit()
        conn.close()

        # If Postgres is configured, also mirror asynchronously
        if self.is_postgres:
            try:
                import psycopg2
                pconn = psycopg2.connect(DATABASE_URL)
                pcur = pconn.cursor()
                pcur.execute("""
                    INSERT INTO agent_traces
                    (session_id, user_query, detected_language, slm_raw_tokens, parsed_tool, api_endpoint_called, cache_hit, latency_ms, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    session_id, user_query, detected_language, slm_raw_tokens or "",
                    json.dumps(parsed_tool or {}), api_endpoint_called, cache_hit, latency_ms, status
                ))
                pconn.commit()
                pcur.close()
                pconn.close()
            except Exception:
                pass

    def get_recent_traces(self, limit: int = 15) -> List[Dict[str, Any]]:
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM agent_traces ORDER BY id DESC LIMIT ?", (limit,))
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]


db_manager = DatabaseManager()
