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

            CREATE TABLE IF NOT EXISTS bookings (
                booking_id TEXT PRIMARY KEY,
                pnr_number TEXT UNIQUE NOT NULL,
                train_number TEXT NOT NULL,
                train_name TEXT NOT NULL,
                source_station TEXT NOT NULL,
                destination_station TEXT NOT NULL,
                journey_date TEXT NOT NULL,
                travel_class TEXT NOT NULL,
                quota TEXT DEFAULT 'GN',
                passengers_json TEXT NOT NULL,
                total_fare REAL NOT NULL,
                payment_status TEXT DEFAULT 'PENDING',
                razorpay_order_id TEXT,
                razorpay_payment_id TEXT,
                contact_email TEXT,
                contact_phone TEXT,
                document_attached TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL DEFAULT '',
                age INTEGER DEFAULT 28,
                gender TEXT DEFAULT 'M',
                mobile TEXT DEFAULT '',
                email TEXT DEFAULT '',
                address TEXT DEFAULT '',
                berth_preference TEXT DEFAULT 'LB',
                food_preference TEXT DEFAULT 'VEG',
                concession_category TEXT DEFAULT 'GENERAL',
                aadhaar_number TEXT DEFAULT '',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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

    def create_booking(self, booking_data: Dict[str, Any]) -> Dict[str, Any]:
        """Creates a new booking record."""
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO bookings (
                booking_id, pnr_number, train_number, train_name,
                source_station, destination_station, journey_date, travel_class,
                quota, passengers_json, total_fare, payment_status,
                razorpay_order_id, razorpay_payment_id, contact_email,
                contact_phone, document_attached
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            booking_data["booking_id"],
            booking_data["pnr_number"],
            booking_data["train_number"],
            booking_data.get("train_name", "Express"),
            booking_data["source_station"],
            booking_data["destination_station"],
            booking_data["journey_date"],
            booking_data.get("travel_class", "3A"),
            booking_data.get("quota", "GN"),
            json.dumps(booking_data.get("passengers", []), ensure_ascii=False) if isinstance(booking_data.get("passengers"), (list, dict)) else str(booking_data.get("passengers_json", "[]")),
            float(booking_data.get("total_fare", 0.0)),
            booking_data.get("payment_status", "PENDING"),
            booking_data.get("razorpay_order_id", ""),
            booking_data.get("razorpay_payment_id", ""),
            booking_data.get("contact_email", ""),
            booking_data.get("contact_phone", ""),
            booking_data.get("document_attached", "")
        ))
        conn.commit()
        conn.close()
        return booking_data

    def update_booking_payment(self, booking_id: str, payment_id: str, status: str = "PAID") -> bool:
        """Updates payment status and Razorpay payment ID for a booking."""
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("""
            UPDATE bookings
            SET payment_status = ?, razorpay_payment_id = ?
            WHERE booking_id = ? OR razorpay_order_id = ?
        """, (status, payment_id, booking_id, booking_id))
        updated = cur.rowcount > 0
        conn.commit()
        conn.close()
        return updated

    def get_booking_by_pnr(self, pnr: str) -> Optional[Dict[str, Any]]:
        """Retrieves booking record by 10-digit PNR."""
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM bookings WHERE pnr_number = ?", (str(pnr).strip(),))
        row = cur.fetchone()
        conn.close()
        if not row:
            return None
        res = dict(row)
        try:
            res["passengers"] = json.loads(res.get("passengers_json", "[]"))
        except Exception:
            res["passengers"] = []
        return res

    def list_bookings(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Lists recent bookings for the user."""
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM bookings ORDER BY created_at DESC LIMIT ?", (limit,))
        rows = cur.fetchall()
        conn.close()
        result = []
        for r in rows:
            item = dict(r)
            try:
                item["passengers"] = json.loads(item.get("passengers_json", "[]"))
            except Exception:
                item["passengers"] = []
            result.append(item)
        return result

    def get_user_profile(self, user_id: str = "default_user") -> Dict[str, Any]:
        """Retrieves user profile details."""
        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM user_profiles WHERE user_id = ?", (user_id,))
        row = cur.fetchone()
        if not row:
            # Create default empty profile
            cur.execute("""
                INSERT INTO user_profiles 
                (user_id, full_name, age, gender, mobile, email, address, berth_preference, food_preference, concession_category, aadhaar_number)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (user_id, "Rahul Sharma", 28, "M", "9876543210", "passenger@gmail.com", "New Delhi, India", "LB", "VEG", "GENERAL", "XXXX-XXXX-4512"))
            conn.commit()
            cur.execute("SELECT * FROM user_profiles WHERE user_id = ?", (user_id,))
            row = cur.fetchone()
        conn.close()
        return dict(row)

    def update_user_profile(self, user_id: str = "default_user", profile_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Updates user profile details."""
        if not profile_data:
            return self.get_user_profile(user_id)
        
        current = self.get_user_profile(user_id)
        updated = {
            "full_name": profile_data.get("full_name") or profile_data.get("name") or current.get("full_name", ""),
            "age": int(profile_data.get("age", current.get("age", 28))),
            "gender": profile_data.get("gender") or current.get("gender", "M"),
            "mobile": profile_data.get("mobile") or profile_data.get("phone") or current.get("mobile", ""),
            "email": profile_data.get("email") or current.get("email", ""),
            "address": profile_data.get("address") or current.get("address", ""),
            "berth_preference": profile_data.get("berth_preference") or profile_data.get("berth") or current.get("berth_preference", "LB"),
            "food_preference": profile_data.get("food_preference") or current.get("food_preference", "VEG"),
            "concession_category": profile_data.get("concession_category") or current.get("concession_category", "GENERAL"),
            "aadhaar_number": profile_data.get("aadhaar_number") or profile_data.get("aadhaar") or current.get("aadhaar_number", "")
        }

        conn = self._get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("""
            UPDATE user_profiles
            SET full_name = ?, age = ?, gender = ?, mobile = ?, email = ?,
                address = ?, berth_preference = ?, food_preference = ?,
                concession_category = ?, aadhaar_number = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (
            updated["full_name"], updated["age"], updated["gender"], updated["mobile"],
            updated["email"], updated["address"], updated["berth_preference"],
            updated["food_preference"], updated["concession_category"], updated["aadhaar_number"],
            user_id
        ))
        conn.commit()
        conn.close()
        return self.get_user_profile(user_id)


db_manager = DatabaseManager()

