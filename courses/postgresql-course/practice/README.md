# 练习数据包与四大项目脚手架使用说明

| 路径 | 对应课程 | 用途 |
| :--- | :--- | :--- |
| `books.csv` | 第 6 课 | UTF-8 中文图书样例，直接练 `\copy` 批量导入 |
| `bookstore_setup.sql` | 第 7–29、32、58 课 & 附录 D/E | 一键建好完整书店库 14 张练习表（含软删除部分唯一索引、幂等键、边界数据；末尾附可选 20 万行 `perf_orders`） |
| `compose.yml` | 第 42 课 | Docker 一键启动 PostgreSQL 19 + Redis 8（采用 PG 18+ 官方新卷路径 `/var/lib/postgresql`，仅监听本机 `127.0.0.1`） |
| `project_labs/ecommerce_schema.sql` | 第 53 课（项目一） | 电商建模起步脚本 + 原子条件更新防超卖下单事务 |
| `project_labs/analytics_100k.sql` | 第 54 课（项目二） | 10 万行（可改 100 万）模拟订单生成 + GMV/渠道/Cohort 留存分析 |
| `mini_api/` | 第 37–38、55、64 课（项目三） | 可运行 `FastAPI + PostgreSQL psycopg3 连接池 + pytest` 起步项目 |
| `project_labs/incident_lab.sql` & `postmortem_template.md` | 第 56 课（项目四） | 慢查、死锁、表膨胀、误删恢复 4 大实验脚本与复盘模板 |

## 30 秒开练流程

```sql
-- 在 psql 中先建库并初始化统一练习库（按自己的系统选对应路径，Windows 也建议用正斜杠 /）：
CREATE DATABASE bookstore;
\c bookstore
-- Windows:
\i 'C:/Users/11154/.gemini/antigravity/scratch/postgresql_course/practice/bookstore_setup.sql'
\copy books(title, price, published_date) FROM 'C:/Users/11154/.gemini/antigravity/scratch/postgresql_course/practice/books.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
-- macOS 示例：
-- \i '/Users/你的用户名/postgresql_course/practice/bookstore_setup.sql'
-- \copy books(title, price, published_date) FROM '/Users/你的用户名/postgresql_course/practice/books.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
-- Linux 示例：
-- \i '/home/你的用户名/postgresql_course/practice/bookstore_setup.sql'
-- \copy books(title, price, published_date) FROM '/home/你的用户名/postgresql_course/practice/books.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
```

> 安全提醒：所有 `compose.yml` / `.env.example` 中的 `change_me_in_prod` 仅用于本地学习，上线任何服务器前务必更换为强密码！
