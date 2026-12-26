#!/usr/bin/env python3
"""配套练习脚本：统计 Nginx 访问日志（Top IP / 5xx 占比）与 JSONL 服务报错次数。"""
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def analyze_nginx_log(path: Path) -> None:
    ip_counter = Counter()
    status_counter = Counter()
    not_found_paths = Counter()
    total = 0
    err_5xx = 0

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 9:
                continue
            total += 1
            ip = parts[0]
            req_path = parts[6]
            code = parts[8]
            ip_counter[ip] += 1
            status_counter[code] += 1
            if code.startswith("5") and len(code) == 3:
                err_5xx += 1
            if code == "404":
                not_found_paths[req_path] += 1

    print(f"=== Nginx 日志统计 ({path.name}) ===")
    print(f"总请求数: {total} | 5xx 错误数: {err_5xx} | 5xx 占比: {(err_5xx / total * 100) if total else 0:.2f}%")
    print("Top 5 IP:")
    for ip, cnt in ip_counter.most_common(5):
        print(f"  {ip:16s} {cnt} 次")
    print("Top 5 返回 404 的路径:")
    for p, cnt in not_found_paths.most_common(5):
        print(f"  {p:20s} {cnt} 次")


def analyze_jsonl_log(path: Path) -> None:
    err_by_svc = Counter()
    skipped = 0

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            try:
                row = json.loads(s)
            except json.JSONDecodeError:
                skipped += 1
                continue
            if row.get("level") == "ERROR":
                err_by_svc[row.get("service", "unknown")] += 1

    print(f"\n=== JSONL 日志报错统计 ({path.name}) ===")
    print(f"跳过损坏行: {skipped} 行")
    for svc, cnt in err_by_svc.most_common():
        print(f"  {svc:12s} {cnt} 次 ERROR")


if __name__ == "__main__":
    analyze_nginx_log(BASE / "access.log")
    analyze_jsonl_log(BASE / "app.jsonl")
