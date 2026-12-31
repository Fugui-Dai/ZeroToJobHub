#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import sqlite3
from pathlib import Path


HERE = Path(__file__).resolve().parent


def connect(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA journal_mode = WAL")
    return db


def initialize(db: sqlite3.Connection) -> None:
    db.executescript((HERE / "schema.sql").read_text(encoding="utf-8"))


def post_entry(db: sqlite3.Connection, entry_id: int) -> None:
    db.execute(
        """
        UPDATE journal_entries
        SET status = 'posted', posted_at = datetime('now')
        WHERE id = ? AND status = 'draft'
        """,
        (entry_id,),
    )


def add_entry(
    db: sqlite3.Connection,
    entry_date: str,
    customer_id: str | None,
    description: str,
    lines: list[tuple[str, str, int, str | None]],
) -> int:
    cur = db.execute(
        """
        INSERT INTO journal_entries(entry_date, customer_id, description)
        VALUES (?, ?, ?)
        """,
        (entry_date, customer_id, description),
    )
    entry_id = int(cur.lastrowid)
    for account_code, direction, amount_cents, reference in lines:
        account_id = db.execute(
            "SELECT id FROM accounts WHERE code = ?", (account_code,)
        ).fetchone()["id"]
        db.execute(
            """
            INSERT INTO journal_lines(
                entry_id, account_id, direction, amount_cents, reference
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (entry_id, account_id, direction, amount_cents, reference),
        )
    return entry_id


def seed_demo(db: sqlite3.Connection) -> None:
    accounts = [
        ("1002", "银行存款", "asset", "D"),
        ("1122", "应收账款", "asset", "D"),
        ("2241", "退款负债", "liability", "C"),
        ("4001", "平台收入", "income", "C"),
        ("6601", "获客费用", "expense", "D"),
        ("6602", "云资源费用", "expense", "D"),
        ("6603", "差旅费用", "expense", "D"),
    ]
    db.executemany(
        """
        INSERT INTO accounts(code, name, account_type, normal_side)
        VALUES (?, ?, ?, ?)
        """,
        accounts,
    )

    posted: list[tuple[str, str | None, list[tuple[str, str, int, str | None]]]] = []

    def cash_sale(date: str, customer: str, ref: str, cents: int) -> None:
        posted.append(
            (
                date,
                customer,
                f"{customer} 订阅回款",
                [("1002", "D", cents, ref), ("4001", "C", cents, ref)],
            )
        )

    def expense(
        date: str, customer: str | None, account: str, ref: str, cents: int
    ) -> None:
        posted.append(
            (
                date,
                customer,
                "经营费用支付",
                [("1002", "C", cents, ref), (account, "D", cents, ref)],
            )
        )

    # 2026-09 cohort: five customers; three return in M+1, two also in M+2.
    cash_sale("2026-09-03", "C001", "TX-202609-C001", 120_000)
    cash_sale("2026-09-05", "C002", "TX-202609-C002", 80_000)
    cash_sale("2026-09-09", "C003", "TX-202609-C003", 150_000)
    cash_sale("2026-09-15", "C004", "TX-202609-C004", 60_000)
    cash_sale("2026-09-21", "C005", "TX-202609-C005", 90_000)
    cash_sale("2026-10-04", "C001", "TX-202610-C001", 110_000)
    cash_sale("2026-10-08", "C002", "TX-202610-C002", 85_000)
    cash_sale("2026-10-12", "C003", "TX-202610-C003", 140_000)
    cash_sale("2026-10-17", "C006", "TX-202610-C006", 70_000)
    cash_sale("2026-11-05", "C001", "TX-202611-C001", 105_000)
    cash_sale("2026-11-09", "C002", "TX-202611-C002", 95_000)
    cash_sale("2026-11-20", "C006", "TX-202611-C006", 75_000)
    cash_sale("2026-12-06", "C003", "TX-202612-C003", 130_000)

    expense("2026-09-10", None, "6601", "EXP-202609-MKT", 22_000)
    expense("2026-09-18", None, "6602", "EXP-202609-CLOUD", 18_500)
    expense("2026-09-25", None, "6603", "EXP-202609-TRV", 9_800)
    expense("2026-10-11", None, "6601", "EXP-202610-MKT", 28_000)
    expense("2026-10-19", None, "6602", "EXP-202610-CLOUD", 24_000)
    expense("2026-10-26", None, "6603", "EXP-202610-TRV", 7_200)
    expense("2026-11-12", None, "6601", "EXP-202611-MKT", 31_000)
    expense("2026-11-21", None, "6602", "EXP-202611-CLOUD", 26_500)
    expense("2026-11-28", None, "6603", "EXP-202611-TRV", 11_000)
    expense("2026-12-12", None, "6602", "EXP-202612-CLOUD", 29_000)

    entry_rows: list[tuple[int, str, str]] = []
    for date, customer, description, lines in posted:
        entry_id = add_entry(db, date, customer, description, lines)
        post_entry(db, entry_id)
        bank_line = next(
            (row for row in lines if row[0] == "1002"), None
        )
        if bank_line:
            _, direction, cents, reference = bank_line
            if reference is not None:
                entry_rows.append((entry_id, date, reference))

    bank_rows = []
    for entry_id, date, reference in entry_rows:
        if reference == "TX-202610-C002":
            continue  # ledger_only: 银行尚未入账
        if reference == "TX-202610-C006":
            continue  # ledger_only: 银行侧缺流水
        if reference == "TX-202611-C001":
            bank_rows.append((date, reference, "C", 105_000, "金额不符"))
            continue
        line = db.execute(
            """
            SELECT direction, amount_cents
            FROM journal_lines
            WHERE entry_id = ? AND reference = ?
            """,
            (entry_id, reference),
        ).fetchone()
        bank_direction = "C" if line["direction"] == "D" else "D"
        bank_rows.append(
            (date, reference, bank_direction, int(line["amount_cents"]), "正常入账")
        )

    adjusted = []
    for booked_date, reference, direction, cents, memo in bank_rows:
        year, month, day = (int(part) for part in booked_date.split("-"))
        # 用固定日期构造 T+1；跨月样例用 datetime 更严谨，保序即可。
        expected = dt.date(year, month, day) + dt.timedelta(days=1)
        actual = expected
        if reference == "TX-202611-C001":
            actual = expected + dt.timedelta(days=2)
            cents -= 1_500
        elif reference == "TX-202612-C003":
            actual = expected + dt.timedelta(days=1)
        adjusted.append(
            (actual.isoformat(), reference, direction, cents, memo)
        )
    adjusted.append(("2026-12-11", "BANK-ONLY-001", "D", 3_600, "银行手续费"))
    db.executemany(
        """
        INSERT INTO bank_statement_lines(
            booked_date, external_ref, direction, amount_cents, memo
        ) VALUES (?, ?, ?, ?, ?)
        """,
        adjusted,
    )
    db.commit()


def print_rows(rows: list[sqlite3.Row]) -> None:
    if not rows:
        print("(no rows)")
        return
    headers = rows[0].keys()
    print("\t".join(headers))
    for row in rows:
        print("\t".join("NULL" if row[key] is None else str(row[key]) for key in headers))


def run_report(db: sqlite3.Connection, report: str) -> None:
    files = {
        "reconcile": ("T+1 对账", "reconcile_t1.sql"),
        "retention": ("队列留存", "window_reports.sql"),
        "mom": ("月度环比", "window_reports.sql"),
        "top": ("费用 Top-N", "window_reports.sql"),
    }
    statements = {
        "window": [
            part.strip()
            for part in (HERE / "window_reports.sql")
            .read_text(encoding="utf-8")
            .split(";")
            if part.strip()
        ]
    }
    if report in {"reconcile", "all"}:
        title, filename = files["reconcile"]
        print(f"\n== {title} ==")
        sql = (HERE / filename).read_text(encoding="utf-8")
        print_rows(db.execute(sql).fetchall())
    if report in {"retention", "all"}:
        print("\n== 队列留存 ==")
        print_rows(db.execute(statements["window"][0]).fetchall())
    if report in {"mom", "all"}:
        print("\n== 月度环比 ==")
        print_rows(db.execute(statements["window"][1]).fetchall())
    if report in {"top", "all"}:
        print("\n== 费用 Top-N ==")
        print_rows(db.execute(statements["window"][2]).fetchall())


def check_guard(db: sqlite3.Connection) -> None:
    cur = db.execute(
        """
        INSERT INTO journal_entries(entry_date, description)
        VALUES ('2026-12-31', '故意不平衡用于演示')
        """
    )
    bad_id = int(cur.lastrowid)
    bank_id = db.execute("SELECT id FROM accounts WHERE code = '1002'").fetchone()["id"]
    revenue_id = db.execute("SELECT id FROM accounts WHERE code = '4001'").fetchone()["id"]
    db.execute(
        """
        INSERT INTO journal_lines(entry_id, account_id, direction, amount_cents)
        VALUES (?, ?, 'D', 100), (?, ?, 'C', 90)
        """,
        (bad_id, bank_id, bad_id, revenue_id),
    )
    try:
        post_entry(db, bad_id)
    except sqlite3.IntegrityError as exc:
        db.rollback()
        print(f"[guard] rejected unbalanced journal: {exc}")
    else:
        raise RuntimeError("balance trigger did not reject unbalanced journal")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=HERE / "ledger.sqlite")
    parser.add_argument("--reset", action="store_true")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument(
        "--report",
        choices=["reconcile", "retention", "mom", "top", "all"],
        default="all",
    )
    args = parser.parse_args()
    if args.reset and args.db.exists():
        args.db.unlink()
    db = connect(args.db)
    initialize(db)
    if args.demo:
        count = db.execute("SELECT COUNT(*) AS n FROM accounts").fetchone()["n"]
        if count:
            raise SystemExit("database already seeded; pass --reset to rebuild")
        seed_demo(db)
        check_guard(db)
    run_report(db, args.report)
    db.close()


if __name__ == "__main__":
    main()
