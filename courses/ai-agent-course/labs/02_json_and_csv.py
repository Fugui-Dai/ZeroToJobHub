"""练习 02：读取 CSV 账单、按类别统计并导出 JSON（对应第 6、10 课）"""

from __future__ import annotations

import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "sample_expenses.csv"
OUT_JSON = BASE_DIR / "output" / "expense_summary.json"


def build_summary(csv_path: Path) -> dict:
    by_category: dict[str, float] = {}
    total = 0.0
    count = 0

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cat = row["category"].strip()
            amount = float(row["amount"])
            by_category[cat] = round(by_category.get(cat, 0.0) + amount, 2)
            total = round(total + amount, 2)
            count += 1

    sorted_cats = dict(sorted(by_category.items(), key=lambda kv: kv[1], reverse=True))
    return {
        "record_count": count,
        "total_amount": total,
        "by_category": sorted_cats,
        "top_category": next(iter(sorted_cats), None),
    }


def main() -> None:
    report = build_summary(CSV_PATH)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"\n已保存到：{OUT_JSON}")


if __name__ == "__main__":
    main()
