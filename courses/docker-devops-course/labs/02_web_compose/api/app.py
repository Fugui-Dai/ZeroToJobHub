#!/usr/bin/env python3
"""零依赖标准库演示 API：支持 /、/health、/info、结构化 JSON 日志与优雅停机 (SIGTERM)。"""
import json
import os
import signal
import socket
import sys
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.getenv("PORT", "8000"))
APP_ENV = os.getenv("APP_ENV", "dev")
DB_HOST = os.getenv("DB_HOST", "db")
REDIS_HOST = os.getenv("REDIS_HOST", "redis")


def log_json(level: str, msg: str, **extra) -> None:
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "service": "demo-api",
        "msg": msg,
        **extra,
    }
    print(json.dumps(record, ensure_ascii=False), flush=True)


def check_tcp(host: str, port: int, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args) -> None:
        # 使用统一 JSON 日志代替默认纯文本日志
        log_json("INFO", "http_request", path=self.path, method=self.command, client=self.client_address[0])

    def _send_json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            db_ok = check_tcp(DB_HOST, 5432)
            redis_ok = check_tcp(REDIS_HOST, 6379)
            ok = db_ok and redis_ok
            self._send_json(
                200 if ok else 503,
                {"status": "ok" if ok else "degraded", "db": db_ok, "redis": redis_ok},
            )
        elif self.path == "/":
            self._send_json(
                200,
                {
                    "message": "你好！Nginx + Python API + PostgreSQL + Redis 四件套已连通！",
                    "env": APP_ENV,
                    "hostname": socket.gethostname(),
                },
            )
        elif self.path == "/info":
            self._send_json(
                200,
                {"env": APP_ENV, "uid": os.getuid() if hasattr(os, "getuid") else None, "port": PORT},
            )
        else:
            self._send_json(404, {"error": "not found", "path": self.path})


def main() -> None:
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)

    def handle_signal(signum, _frame) -> None:
        log_json("INFO", "shutdown_signal_received", signal=signum)
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, handle_signal)
    signal.signal(signal.SIGINT, handle_signal)

    log_json("INFO", "server_started", host="0.0.0.0", port=PORT, env=APP_ENV)
    server.serve_forever()
    server.server_close()
    log_json("INFO", "server_stopped")
    sys.exit(0)


if __name__ == "__main__":
    main()
