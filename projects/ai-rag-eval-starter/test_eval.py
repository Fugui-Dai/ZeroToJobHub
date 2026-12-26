#!/usr/bin/env python3
"""Run 12-case automated RAG + Guardrail Eval suite."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rag_eval import answer_question, build_kb_conn

cases = json.loads((Path(__file__).resolve().parent / "eval_cases.json").read_text(encoding="utf-8"))
conn = build_kb_conn()
passed = 0
failures = []
try:
    for case in cases:
        res = answer_question(conn, case["query"])
        ok_blk = res.blocked == case["expect_blocked"]
        ok_ref = res.refused == case["expect_refused"]
        ok_doc = (case["expect_doc"] is None) or (case["expect_doc"] in res.citations)
        if ok_blk and ok_ref and ok_doc:
            passed += 1
        else:
            failures.append((case["id"], case["query"], res))
finally:
    conn.close()

print(f"[AI-RAG-EVAL] passed={passed}/{len(cases)}")
if failures:
    for f in failures:
        print("  FAIL:", f)
    sys.exit(1)
print("PASS: All 12 RAG retrieval, citation, refusal, and injection guardrail checks passed!")
