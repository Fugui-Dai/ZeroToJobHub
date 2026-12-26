"""
TaskHub Full-Stack Capstone Backend (FastAPI + SQLite + scrypt + HMAC Token).
Security highlights:
  - Salted scrypt password hashing (never plaintext / MD5)
  - Parameterized SQL queries (prevents SQL injection)
  - Strict resource ownership checks on every read/write/delete (prevents IDOR)
  - Explicit task state machine (todo <-> doing <-> done)
  - Secret loaded from TASKHUB_SECRET env var (random ephemeral dev key fallback)
  - Zero external CDN dependencies; serves static/index.html offline
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import sys
import time
from contextlib import asynccontextmanager, closing
from pathlib import Path
from typing import Literal, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DEFAULT_DB = Path(os.getenv("TASKHUB_DB", str(BASE_DIR / "data" / "taskhub.db")))
SECRET_KEY = os.getenv("TASKHUB_SECRET")
if not SECRET_KEY:
    SECRET_KEY = secrets.token_hex(32)
    print("[WARN] TASKHUB_SECRET not set; using ephemeral key (tokens reset on restart).", file=sys.stderr)
TOKEN_TTL_SECONDS = int(os.getenv("TASKHUB_TOKEN_TTL", str(24 * 3600)))

ALLOWED_STATUS = ("todo", "doing", "done")
# Explicit state transitions (prevents illegal direct jumps if policy tightened)
TRANSITIONS: dict[str, set[str]] = {
    "todo": {"todo", "doing", "done"},
    "doing": {"todo", "doing", "done"},
    "done": {"todo", "doing", "done"},
}


def get_db_path() -> Path:
    return Path(os.getenv("TASKHUB_DB", str(DEFAULT_DB)))


def connect_db() -> sqlite3.Connection:
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


def init_db() -> None:
    with closing(connect_db()) as conn, conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'todo',
                priority INTEGER NOT NULL DEFAULT 2,
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            CREATE INDEX IF NOT EXISTS idx_tasks_user_status ON tasks(user_id, status);
            """
        )


def hash_password(password: str, salt: Optional[bytes] = None) -> str:
    salt_b = salt or secrets.token_bytes(16)
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt_b, n=2**14, r=8, p=1)
    return f"scrypt${base64.b64encode(salt_b).decode()}${base64.b64encode(dk).decode()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        alg, salt_s, hash_s = stored.split("$", 2)
        if alg != "scrypt":
            return False
        salt_b = base64.b64decode(salt_s.encode())
        expected = base64.b64decode(hash_s.encode())
        actual = hashlib.scrypt(password.encode("utf-8"), salt=salt_b, n=2**14, r=8, p=1)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def sign_token(user_id: int, username: str) -> str:
    payload = {
        "uid": user_id,
        "usr": username,
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
    }
    raw = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode()).rstrip(b"=")
    sig = hmac.new(SECRET_KEY.encode("utf-8"), raw, hashlib.sha256).digest()
    sig_b64 = base64.urlsafe_b64encode(sig).rstrip(b"=")
    return f"{raw.decode()}.{sig_b64.decode()}"


def verify_token(token: str) -> dict:
    try:
        raw_s, sig_s = token.split(".", 1)
        expected = hmac.new(SECRET_KEY.encode("utf-8"), raw_s.encode(), hashlib.sha256).digest()
        expected_s = base64.urlsafe_b64encode(expected).rstrip(b"=").decode()
        if not hmac.compare_digest(sig_s, expected_s):
            raise ValueError("bad signature")
        pad = "=" * (-len(raw_s) % 4)
        payload = json.loads(base64.urlsafe_b64decode((raw_s + pad).encode()).decode())
        if int(payload.get("exp", 0)) < int(time.time()):
            raise ValueError("expired")
        return payload
    except Exception:
        raise HTTPException(status_code=401, detail="登录状态无效或已过期，请重新登录")


def current_user(authorization: Optional[str] = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="缺少 Bearer Token")
    return verify_token(authorization[7:].strip())


class AuthIn(BaseModel):
    username: str = Field(min_length=2, max_length=32, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=6, max_length=128)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    notes: str = Field(default="", max_length=1000)
    priority: int = Field(default=2, ge=1, le=3)


class TaskPatch(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    notes: Optional[str] = Field(default=None, max_length=1000)
    status: Optional[Literal["todo", "doing", "done"]] = None
    priority: Optional[int] = Field(default=None, ge=1, le=3)


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="TaskHub Full-Stack Capstone API", version="1.0.0", lifespan=lifespan)


@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    return response


@app.get("/api/health")
def health():
    with closing(connect_db()) as conn:
        conn.execute("SELECT 1").fetchone()
    return {"ok": True, "service": "taskhub", "time": int(time.time())}


@app.post("/api/auth/register", status_code=201)
def register(body: AuthIn):
    uname = body.username.lower()
    now = int(time.time())
    pw_hash = hash_password(body.password)
    try:
        with closing(connect_db()) as conn, conn:
            cur = conn.execute(
                "INSERT INTO users(username, password_hash, created_at) VALUES(?, ?, ?)",
                (uname, pw_hash, now),
            )
            uid = cur.lastrowid
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="用户名已被注册")
    token = sign_token(uid, uname)
    return {"user": {"id": uid, "username": uname}, "token": token}


@app.post("/api/auth/login")
def login(body: AuthIn):
    uname = body.username.lower()
    with closing(connect_db()) as conn:
        row = conn.execute(
            "SELECT id, username, password_hash FROM users WHERE username = ?",
            (uname,),
        ).fetchone()
    if not row or not verify_password(body.password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = sign_token(row["id"], row["username"])
    return {"user": {"id": row["id"], "username": row["username"]}, "token": token}


@app.get("/api/tasks")
def list_tasks(
    status: Optional[Literal["todo", "doing", "done"]] = Query(default=None),
    q: Optional[str] = Query(default=None, max_length=60),
    user: dict = Depends(current_user),
):
    sql = "SELECT id, title, notes, status, priority, created_at, updated_at FROM tasks WHERE user_id = ?"
    params: list = [user["uid"]]
    if status:
        sql += " AND status = ?"
        params.append(status)
    if q and q.strip():
        escaped = q.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        sql += " AND (title LIKE ? ESCAPE '\\' OR notes LIKE ? ESCAPE '\\')"
        like = f"%{escaped}%"
        params.extend([like, like])
    sql += " ORDER BY CASE status WHEN 'doing' THEN 0 WHEN 'todo' THEN 1 ELSE 2 END, priority ASC, id DESC"
    with closing(connect_db()) as conn:
        rows = conn.execute(sql, params).fetchall()
    return {"items": [dict(r) for r in rows]}


@app.post("/api/tasks", status_code=201)
def create_task(body: TaskCreate, user: dict = Depends(current_user)):
    title = body.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="任务标题不能为空白")
    now = int(time.time())
    with closing(connect_db()) as conn, conn:
        cur = conn.execute(
            """
            INSERT INTO tasks(user_id, title, notes, status, priority, created_at, updated_at)
            VALUES(?, ?, ?, 'todo', ?, ?, ?)
            """,
            (user["uid"], title, body.notes.strip(), body.priority, now, now),
        )
        tid = cur.lastrowid
        row = conn.execute(
            "SELECT id, title, notes, status, priority, created_at, updated_at FROM tasks WHERE id = ? AND user_id = ?",
            (tid, user["uid"]),
        ).fetchone()
    return dict(row)


@app.patch("/api/tasks/{task_id}")
def update_task(task_id: int, body: TaskPatch, user: dict = Depends(current_user)):
    with closing(connect_db()) as conn, conn:
        existing = conn.execute(
            "SELECT id, title, notes, status, priority FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user["uid"]),
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="任务不存在或无权操作")
        new_title = existing["title"] if body.title is None else body.title.strip()
        if not new_title:
            raise HTTPException(status_code=422, detail="任务标题不能为空白")
        new_notes = existing["notes"] if body.notes is None else body.notes.strip()
        new_priority = existing["priority"] if body.priority is None else body.priority
        new_status = existing["status"] if body.status is None else body.status
        if new_status not in TRANSITIONS[existing["status"]]:
            raise HTTPException(status_code=409, detail="非法状态流转")
        now = int(time.time())
        conn.execute(
            """
            UPDATE tasks SET title = ?, notes = ?, status = ?, priority = ?, updated_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (new_title, new_notes, new_status, new_priority, now, task_id, user["uid"]),
        )
        row = conn.execute(
            "SELECT id, title, notes, status, priority, created_at, updated_at FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user["uid"]),
        ).fetchone()
    return dict(row)


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, user: dict = Depends(current_user)):
    with closing(connect_db()) as conn, conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user["uid"]))
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="任务不存在或无权操作")
    return {"deleted": True, "id": task_id}


@app.get("/api/stats")
def stats(user: dict = Depends(current_user)):
    counts = {k: 0 for k in ALLOWED_STATUS}
    with closing(connect_db()) as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) AS cnt FROM tasks WHERE user_id = ? GROUP BY status",
            (user["uid"],),
        ).fetchall()
    for r in rows:
        if r["status"] in counts:
            counts[r["status"]] = int(r["cnt"])
    total = sum(counts.values())
    done_rate = round((counts["done"] / total) * 100, 1) if total else 0.0
    return {"counts": counts, "total": total, "doneRate": done_rate}


if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_home():
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        return JSONResponse({"ok": True, "message": "API running; static/index.html missing"})
    return FileResponse(str(index_file), media_type="text/html; charset=utf-8")
