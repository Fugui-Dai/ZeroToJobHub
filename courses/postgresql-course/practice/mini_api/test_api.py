# -*- coding: utf-8 -*-
"""基础自动化测试（运行方式：pytest -v）"""
import pytest
from fastapi.testclient import TestClient

from main import app, calc_order_amount

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_calc_order_amount_normal():
    assert calc_order_amount(59.9, 2) == 119.8


def test_calc_order_amount_zero_price():
    assert calc_order_amount(0.0, 3) == 0.0


def test_calc_order_amount_invalid_input():
    with pytest.raises(ValueError):
        calc_order_amount(59.0, 0)
    with pytest.raises(ValueError):
        calc_order_amount(-1.0, 1)


def test_create_book_rejects_negative_price():
    # 参数校验层在连数据库之前就会拦截非法负数价格
    resp = client.post("/books", json={"title": "非法书", "price": -5})
    assert resp.status_code == 422


def test_place_order_rejects_short_idempotency_key():
    resp = client.post(
        "/orders",
        json={"customer_id": 1, "book_id": 1, "quantity": 1, "idempotency_key": "a"},
    )
    assert resp.status_code == 422
