# 阶段六：数据库与缓存实操补丁（第 30~31 课）

> 几乎所有初级 Linux 运维 / 实施运维面试都会问 MySQL 和 Redis。不用学成 DBA，但**安装、权限、基础命令、备份与恢复演练、主从概念**必须亲手做一遍！

## 第 30 课：MySQL 运维实操（安装、授权、SQL、备份恢复与主从） 【求职必学】

**本课目标**：能独立部署 MySQL、管理账号、跑基础 SQL、做备份并真的恢复回来。

> **⚠️ 版本提醒（截至 2026-12）**：**MySQL 8.0 已于 2026 年 4 月停止官方社区维护（EOL）**，不再发布安全补丁！新项目请直接选 **MySQL 8.4 LTS**（生态最稳）或最新的 **MySQL 9.7 LTS**（创新版已改用 `YY.M.P` 日历版本号，如 `26.10`）。

### 一、安装与安全初始化
```bash
# Linux（Ubuntu / Debian）
sudo apt update && sudo apt install -y mysql-server
sudo systemctl enable --now mysql

# Linux（Rocky Linux / AlmaLinux / RHEL）
# sudo dnf install -y mysql-server && sudo systemctl enable --now mysqld

# Mac（Homebrew）
# brew install mysql && brew services start mysql

# Windows：推荐在 WSL 2 里按上方 Ubuntu 安装，或用 Docker（mysql:8.4），也可装官方 MySQL Installer

# 安全初始化（设置 root 策略、删匿名用户/测试库、禁远程 root 登录）
sudo mysql_secure_installation
sudo mysql -u root -p
```

### 二、建库、建用户、授权与基础 SQL（增删改查）
```sql
-- 1. 建数据库和最小权限的业务账号（千万别让程序用 root 连数据库！）
CREATE DATABASE shop DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'shop_app'@'127.0.0.1' IDENTIFIED BY 'StrongPass_2026!';
GRANT SELECT, INSERT, UPDATE, DELETE ON shop.* TO 'shop_app'@'127.0.0.1';
FLUSH PRIVILEGES;

-- 2. 查看数据库和表
SHOW DATABASES;
USE shop;
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. 基础增删改查（CRUD）
INSERT INTO users (name) VALUES ('Alice'), ('Bob');
SELECT * FROM users WHERE name = 'Alice';
UPDATE users SET name = 'Alice_New' WHERE id = 1;
DELETE FROM users WHERE id = 2;   -- ⚠️ DELETE / UPDATE 敲之前务必先写 WHERE！
```

### 三、备份与“真恢复”演练（运维保命第一技能！）
```bash
# 备份：--single-transaction 可以在不锁死 InnoDB 业务表的情况下一致备份！
mysqldump -u root -p --single-transaction --routines --triggers shop > /data/backups/shop_20261226.sql

# 模拟误删后恢复
mysql -u root -p -e "DROP DATABASE shop; CREATE DATABASE shop DEFAULT CHARACTER SET utf8mb4;"
mysql -u root -p shop < /data/backups/shop_20261226.sql

# 验证表和数据是不是真回来了！（没验证过的备份等于没有备份！）
mysql -u root -p -e "SELECT * FROM shop.users;"
```

### 四、面试必问：MySQL 主从复制原理（大白话 3 步）
一台负责写（**主库 Primary/Master**），另一台自动抄作业负责读（**从库 Replica/Slave**），既做容灾又做读写分离：
1. 主库把所有修改写进自己的日记本——**`binlog`（二进制日志）**。
2. 从库的 **I/O 线程** 连上主库，把新日记抄回自己本地的 **`relay log`（中继日志）**。
3. 从库的 **SQL 线程** 把本地中继日志按顺序重新执行一遍，数据就同步了！

> **安全红线**：**永远不要把 MySQL 的 `3306` 端口直接暴露到公网！** 应该只监听内网或 `127.0.0.1`，并在安全组里严格限制来源 IP。

### 五、慢查询排查与时间点恢复（面试进阶高频！）
```sql
-- ① 查看慢查询日志是否开启及阈值（默认常用 1~2 秒）
SHOW VARIABLES LIKE 'slow_query%';
-- ② 用 EXPLAIN 看 SQL 有没有走索引（重点盯 type=ALL 全表扫描！）
EXPLAIN SELECT * FROM users WHERE name = 'Alice';
```
```bash
# ③ 下午 3 点有人误 DROP TABLE 了，凌晨 2 点的备份怎么找回 2:00~14:59 的新数据？
#    先恢复凌晨全备，再用 mysqlbinlog 回放 binlog 到误操作之前那一秒！
mysqlbinlog --start-datetime="2026-12-26 02:00:00" \
            --stop-datetime="2026-12-26 14:59:50" \
            /var/lib/mysql/binlog.000012 | mysql -u root -p
```

### 动手小练习与面试自测
1. **动手练习**：亲手做一次“建表插数据 → `mysqldump` 备份 → `DROP DATABASE` 删库 → 从 `.sql` 恢复 → `SELECT` 验证”全流程。
2. **面试题**：`mysqldump` 为什么要加 `--single-transaction`？简述 MySQL 主从复制的 3 个核心步骤。

<details>
<summary>💡 点我看参考答案</summary>

- **`--single-transaction`**：针对 InnoDB 引擎利用一致性快照（MVCC）导出，**备份期间不锁表**，业务可继续正常写入。
- **主从 3 步**：主库写 `binlog` → 从库 I/O 线程拉回写进 `relay log` → 从库 SQL 线程按顺序重放。

</details>

---

## 第 31 课：Redis 运维实操（安装、密码、内存与持久化） 【求职必学】

**本课目标**：会部署和保护 Redis，懂它为什么快、怎么和 Nginx/后端配合。

> **📌 2026-12 生态常识（面试加分！）**：Redis 最新稳定版已到 **Redis 8.12**（开源版采用 RSALv2 / SSPLv1 / AGPLv3 三协议）。由于许可证变化，越来越多云厂商和开源项目也在用 Linux 基金会旗下 BSD 协议的高性能兼容分支——**Valkey**（最新 **Valkey 9.2**），命令与客户端基本无缝兼容！

### 一、它和 MySQL 的区别是什么？
- **MySQL**（硬盘仓库）：容量大、持久化最稳、适合存订单/用户信息等核心账本。
- **Redis**（内存快取）：数据放内存里，读写比 MySQL 快几十上百倍，常用来存**热点数据缓存、登录 Session、限流计数器、验证码**。

### 二、安装与安全配置
```bash
# Linux（Ubuntu / Debian）
sudo apt install -y redis-server
sudo systemctl enable --now redis-server

# Linux（Rocky Linux / AlmaLinux / RHEL）
# sudo dnf install -y redis && sudo systemctl enable --now redis

# Mac（Homebrew）
# brew install redis && brew services start redis

# Windows：官方不直接维护原生 Windows Redis 包，推荐用 WSL 2 或 Docker（redis:8-alpine）！
```
打开 `/etc/redis/redis.conf` 检查 3 个关键安全项：
```text
bind 127.0.0.1 -::1         # 别写 0.0.0.0 对公网裸奔！
requirepass StrongRedis!26  # 必须设强密码！
maxmemory 256mb             # 限制最大内存，防止吃爆整台服务器
maxmemory-policy allkeys-lru # 内存满了自动淘汰最久没用的缓存
```
改完重启：`sudo systemctl restart redis-server`。

### 三、常用排查命令
```bash
redis-cli -a 'StrongRedis!26'
# 在交互界面里：
PING                        # 回 PONG 说明活着
SET site:name "my-shop" EX 60   # 存一个 60 秒自动过期的值
GET site:name
TTL site:name               # 还有几秒过期
INFO memory                 # 查看内存占用情况
INFO replication            # 查看主从状态
CONFIG GET dir              # 看数据文件存哪
```

### 四、面试必问：Redis 持久化 RDB vs AOF
Redis 数据在内存里，断电就没了，所以需要落盘保存：
- **RDB（快照）**：隔一段时间给整个内存“拍张照”存成 `.rdb` 文件。优点：体积小、恢复快；缺点：可能丢掉最后几分钟数据。
- **AOF（操作日记）**：把每一条写命令追加记进日记本。优点：最多丢 1 秒数据，更安全；缺点：文件相对大、恢复稍慢。
- **生产常用**：**两者都开（混合持久化）**，既保安全又恢复快。

> **和 Nginx 的黄金搭档**：后端集群（挂在 Nginx `upstream` 后面的 3 台服务器）把用户登录态 Session 统一放进 **Redis**，这样 Nginx 就能放心用普通轮询负载均衡，用户被分到哪台都能认出他！

### 五、高可用与排查常识（面试常问）
- **查大 Key**（防止单个超大 Key 阻塞单线程 Redis）：`redis-cli -a '密码' --bigkeys`。
- **热 Key**：瞬间几十万请求全打同一个 Key（如秒杀爆款商品）→ 可配合本地缓存 / Nginx `proxy_cache` / 分片分摊。
- **主从 vs 哨兵（Sentinel）vs 集群（Cluster）**：
  - **主从**：读写分离 + 备份，但主挂了需要手动切换。
  - **哨兵（Sentinel）**：在主从基础上加几个“裁判员”，主挂了**自动选新主并切换**（中小规模最稳）。
  - **集群（Cluster）**：把数据拆成 16384 个槽分给多组主从，**既高可用又能横向扩内存**。

### 动手小练习与面试自测
1. **动手练习**：启动 Redis 后执行 `SET k1 v1 EX 30`、`TTL k1`、`INFO memory`，确认密码验证生效。
2. **面试题**：Redis 的 RDB 和 AOF 有什么区别？为什么 Redis 绝不能无密码监听 `0.0.0.0:6379` 暴露公网？

<details>
<summary>💡 点我看参考答案</summary>

- **RDB vs AOF**：RDB 定期拍内存快照（恢复快、体积小、可能丢几分钟数据）；AOF 追加记录每条写命令（更安全、通常最多丢 1 秒、体积大恢复慢）；生产多开混合持久化。
- **暴露公网危险**：黑客会直接扫 6379 端口，删库勒索，甚至利用写文件功能往 `~/.ssh/authorized_keys` 注入公钥直接控制你的整台 Linux！

</details>
