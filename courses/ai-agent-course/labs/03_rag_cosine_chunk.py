"""练习 03：零依赖离线 RAG 核心实验 —— 带重叠切块 + 字符向量余弦相似度检索（对应第 32–33 课）

说明：真实上线时请把这里的“字符二元组计数向量”换成专业 Embedding 模型 + 混合检索/Rerank。
本脚本仅用 Python 标准库，目的是让你用 50 行代码亲眼看懂“切块 → 向量 → 相似度排名”。
"""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path

KB_PATH = Path(__file__).resolve().parent / "data" / "sample_kb.txt"


def chunk_text(text: str, chunk_size: int = 140, overlap: int = 30) -> list[dict]:
    """按字符窗口切片，并保留 overlap 重叠防止一句话被腰斩。"""
    if overlap >= chunk_size:
        raise ValueError("overlap 必须小于 chunk_size")
    cleaned = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    chunks: list[dict] = []
    start = 0
    idx = 0
    step = chunk_size - overlap
    while start < len(cleaned):
        piece = cleaned[start : start + chunk_size]
        chunks.append({"id": f"chunk-{idx:02d}", "start": start, "text": piece})
        if start + chunk_size >= len(cleaned):
            break
        start += step
        idx += 1
    return chunks


def to_bigram_vector(text: str) -> Counter[str]:
    """把中文/英文连续两字滑窗转成词频向量（离线教学版 Embedding）。"""
    normalized = "".join(ch.lower() for ch in text if ch.isalnum())
    if len(normalized) < 2:
        return Counter([normalized]) if normalized else Counter()
    return Counter(normalized[i : i + 2] for i in range(len(normalized) - 1))


def cosine_similarity(a: Counter[str], b: Counter[str]) -> float:
    """计算两个向量的夹角余弦相似度（范围 0~1，越接近 1 越像）。"""
    common = set(a.keys()) & set(b.keys())
    dot = sum(a[k] * b[k] for k in common)
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def retrieve(query: str, chunks: list[dict], top_k: int = 2) -> list[tuple[float, dict]]:
    qv = to_bigram_vector(query)
    scored = [(cosine_similarity(qv, to_bigram_vector(c["text"])), c) for c in chunks]
    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[:top_k]


def main() -> None:
    raw = KB_PATH.read_text(encoding="utf-8")
    chunks = chunk_text(raw, chunk_size=140, overlap=30)
    print(f"共切分出 {len(chunks)} 个知识片段。\n")

    questions = [
        "去上海出差住酒店最多能报销多少钱？",
        "客服遇到 300 元退款可以直接退吗？",
        "未休完的年假可以折算现金吗？",
    ]
    for q in questions:
        print(f"提问：{q}")
        for score, c in retrieve(q, chunks, top_k=2):
            preview = c["text"].replace("\n", " ")[:95]
            print(f"  [{c['id']}] 相似度={score:.3f} | {preview}...")
        print()


if __name__ == "__main__":
    main()
