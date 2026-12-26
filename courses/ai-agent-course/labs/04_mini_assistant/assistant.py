"""练习 04：原生「个人天气与行程记账小助理」（离线模拟版，对应第 31 课）

特色：
- 零第三方依赖，默认纯离线运行，让你看清 Agent 的核心结构：
  1) 工具注册表（TOOL_MAP）
  2) 真实落盘记忆（SQLite 账本）
  3) 简单决策循环（支持多步顺序调用，带 max_steps 防死循环）
  4) 友好报错返回（不让坏参数弄崩程序）
- 进阶练习：把 decide_next_action() 替换成真实大模型 Tool Calling 调用即可升级为完整 AI Agent。
"""

from __future__ import annotations

import logging
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Callable

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("mini_assistant")

DEFAULT_DB = Path(__file__).resolve().parent / "expenses.db"

MOCK_WEATHER = {
    "上海": "小雨，降水概率 80%，12–17°C，建议带伞和薄外套",
    "北京": "晴，空气干燥，3–12°C，注意保暖",
    "深圳": "多云，20–26°C，体感舒适",
}


class ExpenseStore:
    """用 SQLite 持久化记账（相当于 Agent 的长期记忆）。"""

    def __init__(self, db_path: Path = DEFAULT_DB) -> None:
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    item TEXT NOT NULL,
                    amount REAL NOT NULL
                )
                """
            )

    def add(self, category: str, item: str, amount: float) -> str:
        if amount <= 0:
            return "参数错误：金额必须大于 0。"
        with closing(self._connect()) as conn, conn:
            conn.execute(
                "INSERT INTO expenses (category, item, amount) VALUES (?, ?, ?)",
                (category.strip(), item.strip(), round(amount, 2)),
            )
        return f"已记账：{category} - {item}，金额 {amount:.2f} 元。"

    def summary(self) -> str:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT category, ROUND(SUM(amount), 2) FROM expenses GROUP BY category ORDER BY 2 DESC"
            ).fetchall()
        if not rows:
            return "账本还是空的。"
        total = round(sum(r[1] for r in rows), 2)
        parts = [f"{cat}: {amt:.2f}元" for cat, amt in rows]
        return f"总开销 {total:.2f} 元（" + "，".join(parts) + "）。"


def get_weather(city: str) -> str:
    clean = city.strip().rstrip("市")
    if clean in MOCK_WEATHER:
        return f"{clean}明天天气：{MOCK_WEATHER[clean]}"
    return f"暂无「{clean}」的模拟天气数据（可试：上海、北京、深圳）。"


def build_tools(store: ExpenseStore) -> dict[str, Callable[..., str]]:
    return {
        "get_weather": get_weather,
        "add_expense": store.add,
        "get_expense_summary": store.summary,
    }


def plan_tool_calls(user_text: str) -> list[tuple[str, dict]]:
    """离线规则大脑：演示把自然语言拆成结构化工具调用。"""
    calls: list[tuple[str, dict]] = []

    for city in ("上海", "北京", "深圳"):
        if city in user_text and ("天气" in user_text or "下雨" in user_text or "带伞" in user_text):
            calls.append(("get_weather", {"city": city}))

    m = re.search(r"记账\s*(\S+)\s+(\S+)\s+(\d+(?:\.\d+)?)", user_text)
    if m:
        calls.append(
            (
                "add_expense",
                {"category": m.group(1), "item": m.group(2), "amount": float(m.group(3))},
            )
        )

    if any(k in user_text for k in ("汇总", "总共花", "账单总结", "统计")):
        calls.append(("get_expense_summary", {}))

    return calls


def run_agent(user_text: str, store: ExpenseStore, max_steps: int = 5) -> str:
    tools = build_tools(store)
    planned = plan_tool_calls(user_text)
    if not planned:
        return (
            "我目前支持这 3 类指令：\n"
            "1) 明天上海下雨吗？\n"
            "2) 记账 餐饮 午饭 28.5\n"
            "3) 帮我汇总账单"
        )

    observations: list[str] = []
    for step, (name, kwargs) in enumerate(planned, start=1):
        if step > max_steps:
            logger.warning("达到最大步数 %d，停止执行", max_steps)
            break
        fn = tools.get(name)
        if fn is None:
            observations.append(f"工具不存在：{name}")
            continue
        try:
            logger.info("Step %d -> 调用工具 %s(%s)", step, name, kwargs)
            result = fn(**kwargs)
        except Exception as exc:  # 友好的报错回传，不崩主程序
            result = f"工具 {name} 执行失败：{exc}"
        observations.append(result)

    return "\n".join(observations)


def main() -> None:
    store = ExpenseStore()
    print("个人天气与记账小助理（离线版，输入 q 退出）")
    while True:
        user_text = input("\n你：").strip()
        if user_text.lower() in {"q", "quit", "exit"}:
            print("拜拜！")
            break
        print("助理：" + run_agent(user_text, store))


if __name__ == "__main__":
    main()
