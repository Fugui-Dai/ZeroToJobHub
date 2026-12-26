# -*- coding: utf-8 -*-
"""
小书店后端 API 最小可运行脚手架（FastAPI + PostgreSQL psycopg3 连接池）
对应教程：第 37、38、55、64 课
特性：
- 连接池按需懒初始化（方便单元测试注入 mock 或连接独立测试库）
- 参数化查询彻底防 SQL 注入
- 游标分页（Keyset Pagination）替代慢速 OFFSET
- 原子条件更新 + 事务实现防超卖下单 + 幂等键防重复下单
"""
from contextlib import asynccontextmanager
import os
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:change_me_in_prod@localhost:5432/bookstore",
)

pool: Optional[ConnectionPool] = None


def get_pool() -> ConnectionPool:
    global pool
    if pool is None:
        pool = ConnectionPool(DATABASE_URL, min_size=1, max_size=10, open=True)
    return pool


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时按需建立连接池；关闭时优雅释放
    yield
    global pool
    if pool is not None:
        pool.close()
        pool = None


app = FastAPI(title="小书店 API（PostgreSQL 实战起步版）", lifespan=lifespan)


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    price: float = Field(ge=0)
    stock: int = Field(default=0, ge=0)


class OrderCreate(BaseModel):
    customer_id: int = Field(gt=0)
    book_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=100)
    idempotency_key: str = Field(min_length=4, max_length=100)


def calc_order_amount(unit_price: float, quantity: int) -> float:
    """纯函数：方便直接用 pytest 做无数据库依赖的单元测试。"""
    if unit_price < 0 or quantity <= 0:
        raise ValueError("价格不能为负且数量必须大于 0")
    return round(unit_price * quantity, 2)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/books")
def list_books(
    after_id: int = Query(default=0, ge=0, description="游标：上一页最后一条图书 id"),
    limit: int = Query(default=20, ge=1, le=100),
):
    with get_pool().connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, title, price::FLOAT AS price, stock, published_date
                FROM books
                WHERE deleted_at IS NULL AND is_on_sale = true AND id > %s
                ORDER BY id ASC
                LIMIT %s
                """,
                (after_id, limit),
            )
            rows = cur.fetchall()
    next_cursor = rows[-1]["id"] if len(rows) == limit else None
    return {"items": rows, "next_cursor": next_cursor}


@app.get("/books/{book_id}")
def get_book(book_id: int):
    with get_pool().connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, title, price::FLOAT AS price, stock, extra
                FROM books
                WHERE id = %s AND deleted_at IS NULL
                """,
                (book_id,),
            )
            row = cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="找不到这本书")
    return row


@app.post("/books", status_code=201)
def create_book(payload: BookCreate):
    with get_pool().connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                INSERT INTO books (title, price, stock)
                VALUES (%s, %s, %s)
                RETURNING id, title, price::FLOAT AS price, stock
                """,
                (payload.title, payload.price, payload.stock),
            )
            row = cur.fetchone()
        conn.commit()
    return row


@app.post("/orders", status_code=201)
def place_order(payload: OrderCreate):
    """事务 + 幂等键防重 + 原子条件扣库存防超卖。"""
    with get_pool().connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            # 1. 先检查幂等键是否已处理过
            cur.execute(
                "SELECT id, status, total_amount::FLOAT AS total_amount FROM orders WHERE idempotency_key = %s",
                (payload.idempotency_key,),
            )
            existing = cur.fetchone()
            if existing:
                return {"duplicate": True, "order": existing}

            # 2. 原子扣减库存（核心防超卖！stock >= quantity 在数据库层一次性校验）
            cur.execute(
                """
                UPDATE books
                SET stock = stock - %s
                WHERE id = %s AND deleted_at IS NULL AND is_on_sale = true AND stock >= %s
                RETURNING id, title, price::FLOAT AS price
                """,
                (payload.quantity, payload.book_id, payload.quantity),
            )
            book = cur.fetchone()
            if not book:
                conn.rollback()
                raise HTTPException(status_code=409, detail="图书不存在、已下架或库存不足")

            total = calc_order_amount(book["price"], payload.quantity)

            # 3. 写入订单与成交价快照（同一事务，任一步出错整体回滚）
            cur.execute(
                """
                INSERT INTO orders (customer_id, status, total_amount, idempotency_key)
                VALUES (%s, 'pending', %s, %s)
                ON CONFLICT (idempotency_key) DO NOTHING
                RETURNING id, status, total_amount::FLOAT AS total_amount
                """,
                (payload.customer_id, total, payload.idempotency_key),
            )
            order = cur.fetchone()
            if not order:
                # 极短并发窗口下另一请求刚抢先写入了同一个幂等键，回滚库存扣减并查回旧订单
                conn.rollback()
                cur.execute(
                    "SELECT id, status, total_amount::FLOAT AS total_amount FROM orders WHERE idempotency_key = %s",
                    (payload.idempotency_key,),
                )
                return {"duplicate": True, "order": cur.fetchone()}

            cur.execute(
                """
                INSERT INTO order_items (order_id, book_id, quantity, unit_price)
                VALUES (%s, %s, %s, %s)
                """,
                (order["id"], book["id"], payload.quantity, book["price"]),
            )
        conn.commit()
    return {"duplicate": False, "order": order}
