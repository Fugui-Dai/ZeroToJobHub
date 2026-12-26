"""Zero-dependency production-pattern backend starter (Python 3.13 + SQLite WAL).

Demonstrates:
- scrypt password hashing with per-user random salt + constant-time compare
- HttpOnly + SameSite=Lax server-side sessions (instant revocation)
- IDOR-safe SQL (always scoped by user_id)
- Idempotency-Key deduplication on POST /api/v1/orders
- Transactional Outbox (order + outbox_event committed atomically)
- /healthz & /metrics (Prometheus text format, low-cardinality labels)
"""
from __future__ import annotations

import hashlib
import hmac
import http.cookies
import json
import os
import secrets
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

METRICS = {"requests_total": 0, "errors_total": 0, "orders_created": 0}
METRICS_LOCK = threading.Lock()


def connect_db(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=5.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at INTEGER NOT NULL
        ) STRICT;

        CREATE TABLE IF NOT EXISTS sessions (
            token_hash TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            expires_at INTEGER NOT NULL
        ) STRICT;

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id),
            idempotency_key TEXT NOT NULL,
            title TEXT NOT NULL,
            amount_cents INTEGER NOT NULL CHECK(amount_cents > 0),
            status TEXT NOT NULL DEFAULT 'PENDING_PAY',
            created_at INTEGER NOT NULL,
            UNIQUE(user_id, idempotency_key)
        ) STRICT;

        CREATE TABLE IF NOT EXISTS outbox_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id),
            event_id TEXT NOT NULL UNIQUE,
            topic TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'NEW',
            created_at INTEGER NOT NULL
        ) STRICT;
        """
    )
    conn.commit()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    parts = stored.split("$")
    if len(parts) != 3 or parts[0] != "scrypt":
        return False
    salt, expected = bytes.fromhex(parts[1]), bytes.fromhex(parts[2])
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return hmac.compare_digest(dk, expected)


def sha256_hex(val: str) -> str:
    return hashlib.sha256(val.encode("utf-8")).hexdigest()


def make_handler(db_path: str):
    db_lock = threading.Lock()
    conn = connect_db(db_path)
    init_schema(conn)

    class Handler(BaseHTTPRequestHandler):
        db_conn = conn
        def log_message(self, fmt, *args):
            pass  # quiet structured output for smoke test / embedding

        def send_json(self, status: int, body: dict, headers: dict | None = None):
            raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Request-Id", secrets.token_hex(8))
            if headers:
                for k, v in headers.items():
                    self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)
            with METRICS_LOCK:
                METRICS["requests_total"] += 1
                if status >= 400:
                    METRICS["errors_total"] += 1

        def read_json(self) -> dict:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 65536:
                raise ValueError("Invalid body size")
            return json.loads(self.rfile.read(length).decode("utf-8"))

        def current_user_id(self) -> int | None:
            ck = http.cookies.SimpleCookie(self.headers.get("Cookie", ""))
            if "sid" not in ck:
                return None
            th = sha256_hex(ck["sid"].value)
            with db_lock:
                row = conn.execute(
                    "SELECT user_id, expires_at FROM sessions WHERE token_hash = ?",
                    (th,),
                ).fetchone()
            if not row or row["expires_at"] < int(time.time()):
                return None
            return int(row["user_id"])

        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/healthz":
                return self.send_json(200, {"status": "ok"})
            if path == "/metrics":
                with METRICS_LOCK:
                    METRICS["requests_total"] += 1
                    txt = (
                        f"app_requests_total {METRICS['requests_total']}\n"
                        f"app_errors_total {METRICS['errors_total']}\n"
                        f"app_orders_created_total {METRICS['orders_created']}\n"
                    ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; version=0.0.4")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Content-Length", str(len(txt)))
                self.end_headers()
                self.wfile.write(txt)
                return
            if path.startswith("/api/v1/orders/"):
                uid = self.current_user_id()
                if not uid:
                    return self.send_json(401, {"error": "unauthorized"})
                try:
                    oid = int(path.rsplit("/", 1)[-1])
                except ValueError:
                    return self.send_json(400, {"error": "invalid_order_id"})
                with db_lock:
                    # IDOR guard: always scope by user_id!
                    row = conn.execute(
                        "SELECT id, title, amount_cents, status FROM orders WHERE id = ? AND user_id = ?",
                        (oid, uid),
                    ).fetchone()
                if not row:
                    return self.send_json(404, {"error": "not_found"})
                return self.send_json(200, dict(row))
            if path == "/api/v1/outbox":
                uid = self.current_user_id()
                if not uid:
                    return self.send_json(401, {"error": "unauthorized"})
                with db_lock:
                    rows = conn.execute(
                        "SELECT event_id, topic, status FROM outbox_events WHERE user_id = ? ORDER BY id DESC LIMIT 20",
                        (uid,),
                    ).fetchall()
                return self.send_json(200, {"events": [dict(r) for r in rows]})
            return self.send_json(404, {"error": "not_found"})

        def do_POST(self):
            path = urlparse(self.path).path
            try:
                data = self.read_json()
            except Exception:
                return self.send_json(400, {"error": "invalid_json"})

            if path == "/api/v1/register":
                email = str(data.get("email", "")).strip().lower()
                pw = str(data.get("password", ""))
                if "@" not in email or len(email) > 120 or len(pw) < 8 or len(pw) > 128:
                    return self.send_json(400, {"error": "invalid_email_or_password"})
                # Run slow scrypt outside global DB lock so reads/writes stay unblocked
                pw_hash = hash_password(pw)
                with db_lock:
                    try:
                        cur = conn.execute(
                            "INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
                            (email, pw_hash, int(time.time())),
                        )
                        conn.commit()
                    except sqlite3.IntegrityError:
                        return self.send_json(409, {"error": "email_exists"})
                return self.send_json(201, {"user_id": cur.lastrowid, "email": email})

            if path == "/api/v1/login":
                email = str(data.get("email", "")).strip().lower()
                pw = str(data.get("password", ""))
                with db_lock:
                    row = conn.execute(
                        "SELECT id, password_hash FROM users WHERE email = ?", (email,)
                    ).fetchone()
                if not row or not verify_password(pw, row["password_hash"]):
                    return self.send_json(401, {"error": "invalid_credentials"})
                sid = secrets.token_urlsafe(32)
                with db_lock:
                    conn.execute(
                        "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
                        (sha256_hex(sid), row["id"], int(time.time()) + 86400),
                    )
                    conn.commit()
                # Add `; Secure` when serving behind HTTPS in production
                cookie = f"sid={sid}; HttpOnly; SameSite=Lax; Path=/; Max-Age=86400"
                return self.send_json(200, {"ok": True}, {"Set-Cookie": cookie})

            if path == "/api/v1/orders":
                uid = self.current_user_id()
                if not uid:
                    return self.send_json(401, {"error": "unauthorized"})
                idem = self.headers.get("Idempotency-Key", "").strip()
                title = str(data.get("title", "")).strip()
                try:
                    cents = int(data.get("amount_cents", 0))
                except (ValueError, TypeError):
                    return self.send_json(400, {"error": "invalid_amount"})
                if not idem or len(idem) > 128 or not title or len(title) > 120 or cents <= 0:
                    return self.send_json(400, {"error": "missing_or_invalid_fields"})
                now = int(time.time())
                with db_lock:
                    existing = conn.execute(
                        "SELECT id, title, amount_cents, status FROM orders WHERE user_id = ? AND idempotency_key = ?",
                        (uid, idem),
                    ).fetchone()
                    if existing:
                        return self.send_json(200, {**dict(existing), "replayed": True})
                    # Atomic Transactional Outbox!
                    with conn:
                        cur = conn.execute(
                            "INSERT INTO orders (user_id, idempotency_key, title, amount_cents, created_at) VALUES (?, ?, ?, ?, ?)",
                            (uid, idem, title, cents, now),
                        )
                        oid = cur.lastrowid
                        evt_id = f"evt_{secrets.token_hex(6)}"
                        payload = json.dumps(
                            {"order_id": oid, "user_id": uid, "amount_cents": cents},
                            ensure_ascii=False,
                        )
                        conn.execute(
                            "INSERT INTO outbox_events (user_id, event_id, topic, payload_json, created_at) VALUES (?, ?, ?, ?, ?)",
                            (uid, evt_id, "order.created", payload, now),
                        )
                with METRICS_LOCK:
                    METRICS["orders_created"] += 1
                return self.send_json(
                    201,
                    {"id": oid, "title": title, "amount_cents": cents, "status": "PENDING_PAY", "replayed": False},
                )

            return self.send_json(404, {"error": "not_found"})

    return Handler


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8090"))
    db = os.environ.get("DB_PATH", "starter.db")
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(db))
    print(f"Serving backend-auth-outbox-starter on http://127.0.0.1:{port} (DB={db})")
    srv.serve_forever()
