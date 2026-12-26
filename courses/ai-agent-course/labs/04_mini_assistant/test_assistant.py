"""练习 04 的自动化测试：兼容 pytest，也可以直接 `python test_assistant.py` 运行。"""

from __future__ import annotations

import tempfile
from pathlib import Path

from assistant import ExpenseStore, run_agent


def test_weather_and_expense_flow() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        store = ExpenseStore(db_path=Path(tmp) / "test.db")

        out_weather = run_agent("明天上海下雨吗？要带伞吗？", store)
        assert "小雨" in out_weather and "带伞" in out_weather, out_weather

        out_add = run_agent("记账 餐饮 午饭 28.5", store)
        assert "已记账" in out_add and "28.50" in out_add, out_add

        out_multi = run_agent("记账 交通 地铁 8，然后帮我汇总账单", store)
        assert "36.50" in out_multi and "餐饮" in out_multi and "交通" in out_multi, out_multi


def test_invalid_amount_is_handled_gracefully() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        store = ExpenseStore(db_path=Path(tmp) / "test.db")
        msg = store.add("餐饮", "免费测试", 0)
        assert "大于 0" in msg, msg
        assert "空的" in run_agent("汇总账单", store)


def test_unknown_city_and_fallback() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        store = ExpenseStore(db_path=Path(tmp) / "test.db")
        assert "支持" in run_agent("帮我写首诗", store)


if __name__ == "__main__":
    test_weather_and_expense_flow()
    test_invalid_amount_is_handled_gracefully()
    test_unknown_city_and_fallback()
    print("ALL 3 TESTS PASSED!")
