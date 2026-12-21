"""Persistence + auth. SupabaseStore when keys are configured, otherwise LocalStore (SQLite)."""
import hashlib
import hmac
import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone

from services import config

ANSWER_FIELDS = ["question", "topic", "answer_text", "clarity", "accuracy", "structure", "depth",
                 "overall", "feedback", "ideal_answer", "strengths", "missed_points"]


class AuthError(Exception):
    pass


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _hash(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000).hex()


def _decode_answer(row: dict) -> dict:
    for k in ("strengths", "missed_points"):
        if isinstance(row.get(k), str):
            row[k] = json.loads(row[k] or "[]")
    return row


class LocalStore:
    backend = "Local SQLite"

    def __init__(self, path=None):
        config.DATA_DIR.mkdir(exist_ok=True)
        self.path = path or config.DATA_DIR / "app.db"
        with self._conn() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, name TEXT,
                pw_hash TEXT NOT NULL, salt TEXT NOT NULL, created_at TEXT);
            CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, user_id TEXT NOT NULL, role TEXT,
                level TEXT, resume_path TEXT, overall_score REAL, created_at TEXT);
            CREATE TABLE IF NOT EXISTS answers (id TEXT PRIMARY KEY, session_id TEXT NOT NULL,
                question TEXT, topic TEXT, answer_text TEXT, clarity INTEGER, accuracy INTEGER,
                structure INTEGER, depth INTEGER, overall REAL, feedback TEXT, ideal_answer TEXT,
                strengths TEXT, missed_points TEXT, created_at TEXT);
            """)

    def _conn(self):
        c = sqlite3.connect(self.path)
        c.row_factory = sqlite3.Row
        return c

    def sign_up(self, email: str, password: str, name: str) -> dict:
        email = email.strip().lower()
        if len(password) < 6:
            raise AuthError("Password must be at least 6 characters.")
        salt = os.urandom(16)
        user = {"id": str(uuid.uuid4()), "email": email, "name": name.strip() or email.split("@")[0]}
        try:
            with self._conn() as c:
                c.execute("INSERT INTO users VALUES (?,?,?,?,?,?)",
                          (user["id"], email, user["name"], _hash(password, salt), salt.hex(), _now()))
        except sqlite3.IntegrityError:
            raise AuthError("An account with this email already exists.")
        return user

    def sign_in(self, email: str, password: str) -> dict:
        with self._conn() as c:
            row = c.execute("SELECT * FROM users WHERE email=?", (email.strip().lower(),)).fetchone()
        if not row or not hmac.compare_digest(row["pw_hash"], _hash(password, bytes.fromhex(row["salt"]))):
            raise AuthError("Invalid email or password.")
        return {"id": row["id"], "email": row["email"], "name": row["name"]}

    def sign_out(self):
        pass

    def save_resume(self, user_id: str, filename: str, data: bytes) -> str:
        folder = config.DATA_DIR / "resumes" / user_id
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{uuid.uuid4().hex[:8]}_{os.path.basename(filename)}"
        path.write_bytes(data)
        return str(path.relative_to(config.DATA_DIR))

    def create_session(self, user_id: str, role: str, level: str, resume_path: str | None) -> str:
        sid = str(uuid.uuid4())
        with self._conn() as c:
            c.execute("INSERT INTO sessions VALUES (?,?,?,?,?,?,?)",
                      (sid, user_id, role, level, resume_path, None, _now()))
        return sid

    def add_answer(self, session_id: str, answer: dict) -> None:
        row = {k: answer.get(k) for k in ANSWER_FIELDS}
        row["strengths"] = json.dumps(row["strengths"] or [])
        row["missed_points"] = json.dumps(row["missed_points"] or [])
        with self._conn() as c:
            c.execute(f"INSERT INTO answers (id, session_id, {', '.join(ANSWER_FIELDS)}, created_at) "
                      f"VALUES (?, ?, {', '.join('?' * len(ANSWER_FIELDS))}, ?)",
                      (str(uuid.uuid4()), session_id, *row.values(), _now()))

    def finish_session(self, session_id: str, overall: float) -> None:
        with self._conn() as c:
            c.execute("UPDATE sessions SET overall_score=? WHERE id=?", (overall, session_id))

    def list_sessions(self, user_id: str) -> list[dict]:
        with self._conn() as c:
            rows = c.execute("SELECT * FROM sessions WHERE user_id=? AND overall_score IS NOT NULL "
                             "ORDER BY created_at", (user_id,)).fetchall()
        return [dict(r) for r in rows]

    def list_answers(self, session_ids: list[str]) -> list[dict]:
        if not session_ids:
            return []
        with self._conn() as c:
            rows = c.execute(f"SELECT * FROM answers WHERE session_id IN ({','.join('?' * len(session_ids))}) "
                             "ORDER BY created_at", session_ids).fetchall()
        return [_decode_answer(dict(r)) for r in rows]

    def delete_user_data(self, user_id: str) -> None:
        with self._conn() as c:
            ids = [r[0] for r in c.execute("SELECT id FROM sessions WHERE user_id=?", (user_id,))]
            c.executemany("DELETE FROM answers WHERE session_id=?", [(i,) for i in ids])
            c.execute("DELETE FROM sessions WHERE user_id=?", (user_id,))
        folder = config.DATA_DIR / "resumes" / user_id
        if folder.exists():
            for f in folder.iterdir():
                f.unlink()
            folder.rmdir()


class SupabaseStore:
    backend = "Supabase"
    BUCKET = "resumes"

    def __init__(self):
        from supabase import create_client
        self.client = create_client(config.supabase_url(), config.supabase_key())

    @staticmethod
    def _user(u) -> dict:
        meta = u.user_metadata or {}
        return {"id": u.id, "email": u.email, "name": meta.get("name") or u.email.split("@")[0]}

    def sign_up(self, email: str, password: str, name: str) -> dict:
        try:
            res = self.client.auth.sign_up({"email": email.strip(), "password": password,
                                            "options": {"data": {"name": name.strip()}}})
        except Exception as e:
            raise AuthError(str(e))
        if not res.session:
            raise AuthError("Account created. Check your email to confirm it, then log in.")
        return self._user(res.user)

    def sign_in(self, email: str, password: str) -> dict:
        try:
            res = self.client.auth.sign_in_with_password({"email": email.strip(), "password": password})
        except Exception as e:
            raise AuthError(str(e))
        return self._user(res.user)

    def sign_out(self):
        try:
            self.client.auth.sign_out()
        except Exception:
            pass

    def save_resume(self, user_id: str, filename: str, data: bytes) -> str:
        path = f"{user_id}/{uuid.uuid4().hex[:8]}_{os.path.basename(filename)}"
        self.client.storage.from_(self.BUCKET).upload(path, data, {"content-type": "application/pdf"})
        return path

    def create_session(self, user_id: str, role: str, level: str, resume_path: str | None) -> str:
        res = self.client.table("sessions").insert(
            {"user_id": user_id, "role": role, "level": level, "resume_path": resume_path}).execute()
        return res.data[0]["id"]

    def add_answer(self, session_id: str, answer: dict) -> None:
        row = {k: answer.get(k) for k in ANSWER_FIELDS}
        self.client.table("answers").insert({"session_id": session_id, **row}).execute()

    def finish_session(self, session_id: str, overall: float) -> None:
        self.client.table("sessions").update({"overall_score": overall}).eq("id", session_id).execute()

    def list_sessions(self, user_id: str) -> list[dict]:
        return (self.client.table("sessions").select("*").eq("user_id", user_id)
                .not_.is_("overall_score", "null").order("created_at").execute().data)

    def list_answers(self, session_ids: list[str]) -> list[dict]:
        if not session_ids:
            return []
        rows = (self.client.table("answers").select("*").in_("session_id", session_ids)
                .order("created_at").execute().data)
        return [_decode_answer(r) for r in rows]

    def delete_user_data(self, user_id: str) -> None:
        sessions = self.client.table("sessions").select("id, resume_path").eq("user_id", user_id).execute().data
        paths = [s["resume_path"] for s in sessions if s.get("resume_path")]
        if paths:
            self.client.storage.from_(self.BUCKET).remove(paths)
        self.client.table("sessions").delete().eq("user_id", user_id).execute()


def create_store():
    return SupabaseStore() if config.use_supabase() else LocalStore()
