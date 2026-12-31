# SQL 复式记账、T+1 对账与窗口函数入门工程

零第三方依赖的最小财务数据工程：Python 3.11+ 标准库 `sqlite3` + 纯 SQL。金额全部用整数“分”保存，演示借贷平衡、T+1 银行对账、队列留存、环比和月内 Top-N。

## 30 秒运行

```powershell
cd E:\ZeroToJobHub\projects\sql-ledger-analytics-starter
python ledger.py --db ledger.sqlite --reset --demo --report all
```

预期结果包含：
- `unbalanced journal` 被触发器拒绝；
- 对账结果出现 `matched`、`timing_exception`、`amount_mismatch`、`ledger_only`、`bank_only`；
- 三张窗口函数报表输出 `retention`、`month_over_month`、`expense_top_n`。

## 文件

| 文件 | 用途 |
|---|---|
| `schema.sql` | 复式记账、银行流水、借贷平衡与已过账不可变触发器 |
| `reconcile_t1.sql` | 账本与银行流水按参考号对账，并校验 T+1 入账日期 |
| `window_reports.sql` | 队列留存、环比、月内费用 Top-N 三条窗口函数报表 |
| `ledger.py` | 建库、演示数据、过账、报表打印 |

## 复式记账约束

1. 日记账先以 `draft` 写入至少两条分录。
2. 借贷方向分别记 `D` / `C`；同一凭证借方合计必须等于贷方合计。
3. 调用 `post` 将 `draft` 改为 `posted` 时，触发器检查平衡。
4. `posted` 分录禁止新增、修改或删除，纠正只能反向冲销。

> 仅供工程教学，不构成会计、审计或税务意见。

## 扩展练习

- 给 `journal_lines` 增加 `external_ref` 唯一索引，重复入账检出率应达到 100%。
- 把 `ledger.py` 的演示数据改成参数化 CSV 导入，仍须使用 `?` 占位符。
- 用 `EXPLAIN QUERY PLAN` 验证对账按键查询是否命中索引。
