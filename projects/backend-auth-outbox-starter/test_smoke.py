"""End-to-end automated smoke test for backend-auth-outbox-starter."""
import json
import os
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from server import make_handler


def req(base, method, path, body=None, headers=None):
    hdrs = dict(headers or {})
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    r = urllib.request.Request(base + path, data=data, headers=hdrs, method=method)
    try:
        resp = urllib.request.urlopen(r, timeout=5)
        return resp.status, json.loads(resp.read().decode("utf-8")), resp.headers
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        return e.code, (json.loads(raw) if raw.startswith("{") else raw), e.headers


def main():
    with tempfile.TemporaryDirectory() as td:
        db = os.path.join(td, "test.db")
        srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(db))
        port = srv.server_address[1]
        base = f"http://127.0.0.1:{port}"
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            st, body, _ = req(base, "GET", "/healthz")
            assert st == 200 and body["status"] == "ok", f"healthz failed: {st} {body}"

            # Register two users
            st, _, _ = req(base, "POST", "/api/v1/register", {"email": "a@example.com", "password": "password123"})
            assert st == 201
            st, _, _ = req(base, "POST", "/api/v1/register", {"email": "b@example.com", "password": "password456"})
            assert st == 201

            # Login user A -> HttpOnly cookie
            st, _, hdrs = req(base, "POST", "/api/v1/login", {"email": "a@example.com", "password": "password123"})
            assert st == 200 and "HttpOnly" in hdrs.get("Set-Cookie", "")
            cookie_a = hdrs["Set-Cookie"].split(";")[0]

            # Login user B
            st, _, hdrs_b = req(base, "POST", "/api/v1/login", {"email": "b@example.com", "password": "password456"})
            assert st == 200
            cookie_b = hdrs_b["Set-Cookie"].split(";")[0]

            # Create order with Idempotency-Key
            st, o1, _ = req(base, "POST", "/api/v1/orders", {"title": "书", "amount_cents": 9900}, {"Cookie": cookie_a, "Idempotency-Key": "k-1"})
            assert st == 201 and o1["replayed"] is False

            # Replay exact same Idempotency-Key -> 200 replayed, same ID
            st, o2, _ = req(base, "POST", "/api/v1/orders", {"title": "书", "amount_cents": 9900}, {"Cookie": cookie_a, "Idempotency-Key": "k-1"})
            assert st == 200 and o2["replayed"] is True and o2["id"] == o1["id"]

            # IDOR guard: user B cannot read user A's order!
            st, _, _ = req(base, "GET", f"/api/v1/orders/{o1['id']}", headers={"Cookie": cookie_b})
            assert st == 404, f"IDOR leak! got {st}"

            # Transactional Outbox scoped to user_id (no cross-tenant event leak)
            st, ob, _ = req(base, "GET", "/api/v1/outbox", headers={"Cookie": cookie_a})
            assert st == 200 and len(ob["events"]) == 1 and ob["events"][0]["topic"] == "order.created"
            st, ob_b, _ = req(base, "GET", "/api/v1/outbox", headers={"Cookie": cookie_b})
            assert st == 200 and len(ob_b["events"]) == 0, f"Outbox cross-user leak: {ob_b}"

            # Malformed numeric inputs return clean 400 (no handler crash)
            st, _, _ = req(base, "GET", "/api/v1/orders/abc", headers={"Cookie": cookie_a})
            assert st == 400
            st, _, _ = req(base, "POST", "/api/v1/orders", {"title": "书", "amount_cents": "abc"}, {"Cookie": cookie_a, "Idempotency-Key": "k-bad"})
            assert st == 400

            # Metrics endpoint reachable
            raw_m = urllib.request.urlopen(base + "/metrics", timeout=5).read().decode("utf-8")
            assert "app_orders_created_total 1" in raw_m

            print("PASS: backend-auth-outbox-starter passed all 11 security & reliability assertions!")
        finally:
            srv.shutdown()
            srv.server_close()
            srv.RequestHandlerClass.db_conn.close()


if __name__ == "__main__":
    main()
