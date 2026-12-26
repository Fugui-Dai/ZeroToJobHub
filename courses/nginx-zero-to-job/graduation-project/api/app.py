# -*- coding: utf-8 -*-
"""零依赖后端演示服务：用于验证负载均衡、透传 IP、缓存与限流。"""
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

NODE_NAME = os.environ.get("NODE_NAME", "api-local")
PORT = int(os.environ.get("PORT", "8000"))


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send_json(self, status: int, data: dict):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/health":
            return self._send_json(200, {"status": "ok", "node": NODE_NAME})
        if path == "/api/public-list":
            # 模拟一点后端查询耗时，更容易感受 proxy_cache 的提速效果
            time.sleep(0.15)
            return self._send_json(200, {
                "node": NODE_NAME,
                "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "items": ["Nginx 负载均衡", "HTTPS 证书自动续期", "Prometheus 告警闭环"],
            })
        if path == "/api/login":
            return self._send_json(200, {
                "node": NODE_NAME,
                "msg": "login ok (用于限流 429 压测)",
            })
        return self._send_json(200, {
            "node": NODE_NAME,
            "path": self.path,
            "real_ip": self.headers.get("X-Real-IP", self.client_address[0]),
            "forwarded_for": self.headers.get("X-Forwarded-For", ""),
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        })

    def log_message(self, format, *args):
        print(f"[{NODE_NAME}] {self.address_string()} - {format % args}", flush=True)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"[{NODE_NAME}] listening on 0.0.0.0:{PORT}", flush=True)
    server.serve_forever()
