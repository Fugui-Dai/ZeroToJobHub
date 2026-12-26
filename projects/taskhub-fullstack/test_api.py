"""Automated API & security tests for TaskHub Full-Stack Capstone (stdlib unittest)."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

import app as taskhub_app


class TaskHubApiTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="taskhub_test_"))
        os.environ["TASKHUB_DB"] = str(self.tmp / "test.db")
        taskhub_app.init_db()
        self.client = TestClient(taskhub_app.app)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _register(self, username: str, password: str = "secret123") -> dict:
        r = self.client.post("/api/auth/register", json={"username": username, "password": password})
        self.assertEqual(r.status_code, 201, r.text)
        return r.json()

    def test_health_and_home(self) -> None:
        r = self.client.get("/api/health")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["ok"])
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn("TaskHub", home.text)

    def test_auth_password_hashing_and_duplicate(self) -> None:
        self._register("alice", "pw_123456")
        dup = self.client.post("/api/auth/register", json={"username": "alice", "password": "pw_123456"})
        self.assertEqual(dup.status_code, 409)
        bad = self.client.post("/api/auth/login", json={"username": "alice", "password": "wrong_password"})
        self.assertEqual(bad.status_code, 401)
        ok = self.client.post("/api/auth/login", json={"username": "alice", "password": "pw_123456"})
        self.assertEqual(ok.status_code, 200)
        # Verify password stored as scrypt hash, never plaintext
        from contextlib import closing
        with closing(taskhub_app.connect_db()) as conn:
            row = conn.execute("SELECT password_hash FROM users WHERE username='alice'").fetchone()
        self.assertTrue(row["password_hash"].startswith("scrypt$"))
        self.assertNotIn("pw_123456", row["password_hash"])

    def test_unauthenticated_blocked(self) -> None:
        self.assertEqual(self.client.get("/api/tasks").status_code, 401)
        self.assertEqual(self.client.post("/api/tasks", json={"title": "x"}).status_code, 401)

    def test_crud_stats_and_idor_protection(self) -> None:
        a = self._register("user_a")
        b = self._register("user_b")
        ha = {"Authorization": f"Bearer {a['token']}"}
        hb = {"Authorization": f"Bearer {b['token']}"}

        # Validation rejects blank title
        blank = self.client.post("/api/tasks", json={"title": "   "}, headers=ha)
        self.assertEqual(blank.status_code, 422)

        # Create & update
        c = self.client.post("/api/tasks", json={"title": "学完微服务", "priority": 1}, headers=ha)
        self.assertEqual(c.status_code, 201)
        tid = c.json()["id"]

        # IDOR protection: user_b cannot modify or delete user_a's task
        self.assertEqual(self.client.patch(f"/api/tasks/{tid}", json={"status": "done"}, headers=hb).status_code, 404)
        self.assertEqual(self.client.delete(f"/api/tasks/{tid}", headers=hb).status_code, 404)

        # user_a completes task and checks stats
        u = self.client.patch(f"/api/tasks/{tid}", json={"status": "done"}, headers=ha)
        self.assertEqual(u.status_code, 200)
        self.assertEqual(u.json()["status"], "done")

        st = self.client.get("/api/stats", headers=ha).json()
        self.assertEqual(st["total"], 1)
        self.assertEqual(st["counts"]["done"], 1)
        self.assertEqual(st["doneRate"], 100.0)

        # Search filter works (parameterized, immune to SQL injection payload)
        sqli = self.client.get("/api/tasks", params={"q": "' OR '1'='1"}, headers=ha)
        self.assertEqual(sqli.status_code, 200)
        self.assertEqual(len(sqli.json()["items"]), 0)

        # Delete
        d = self.client.delete(f"/api/tasks/{tid}", headers=ha)
        self.assertEqual(d.status_code, 200)
        self.assertEqual(self.client.get("/api/stats", headers=ha).json()["total"], 0)


if __name__ == "__main__":
    unittest.main()
