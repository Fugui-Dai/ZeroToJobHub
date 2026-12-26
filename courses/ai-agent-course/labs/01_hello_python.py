"""练习 01：变量、列表、字典、循环、函数与报错处理（对应第 3–5 课）"""

from __future__ import annotations


def safe_parse_amount(raw: str) -> float | None:
    """把文字安全转成金额数字；遇到脏数据时返回 None，不直接崩溃。"""
    try:
        value = float(raw.strip())
    except ValueError:
        return None
    return value if value >= 0 else None


def summarize_expenses(records: list[dict[str, str]]) -> dict[str, float]:
    """按类别汇总开销。"""
    totals: dict[str, float] = {}
    for row in records:
        category = row["category"]
        amount = safe_parse_amount(row["amount"])
        if amount is None:
            print(f"[跳过脏数据] {row}")
            continue
        totals[category] = round(totals.get(category, 0.0) + amount, 2)
    return totals


def main() -> None:
    sample_records = [
        {"category": "餐饮", "amount": "28.5"},
        {"category": "交通", "amount": "8"},
        {"category": "餐饮", "amount": "abc"},  # 故意放一条脏数据测试 try/except
        {"category": "餐饮", "amount": "22.0"},
        {"category": "学习", "amount": "49.0"},
    ]
    summary = summarize_expenses(sample_records)
    print("按类别汇总：", summary)

    top_category = max(summary, key=summary.get)
    print(f"花钱最多的类别是：{top_category}（共 {summary[top_category]:.2f} 元）")


if __name__ == "__main__":
    main()
