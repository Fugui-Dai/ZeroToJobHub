# AI RAG + Prompt 注入防线 + Eval 评测最小可运行样板（零第三方依赖）

> 纯 Python 标准库实现（`sqlite3` FTS5 知识库存储 + 引用溯源回答 + Prompt 注入拦截 + 无依据拒答 + 12 题黄金评测集），可直接用于理解 `mcp-a2a-agent-evals-course` 与 `pytorch-ai-engineering-course` 的核心工程闭环。

## 目录说明
- `rag_eval.py`：知识库建库、检索打分、引用回答、Prompt 注入检测与低置信度拒答
- `eval_cases.json`：12 条评测集（7 条业务/安全事实命中 + 3 条注入攻击拦截 + 2 条知识库外拒答）
- `test_eval.py`：一键自动化评测回归脚本

## 运行方式
```bash
python rag_eval.py
python test_eval.py
```

## 学习建议（老师傅带徒）
1. 故意在 `eval_cases.json` 里新增 3 条你自己的业务问题和 2 条改写注入攻击；
2. 观察哪些问题漏拦截或低召回，再决定是**调分词/切块**还是**补知识库**，绝不靠盲目换大模型猜效果。
