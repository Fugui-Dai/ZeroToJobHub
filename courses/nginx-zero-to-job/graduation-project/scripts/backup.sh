#!/bin/bash
# 毕业项目自动备份脚本：备份 Nginx 配置 + MySQL 数据库（保留最近 7 天）
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
BAK_DIR="${PROJECT_DIR}/backups"
DATE="$(date +%Y%m%d_%H%M%S)"

mkdir -p "${BAK_DIR}"

# 读取 .env（如果存在）
if [ -f "${PROJECT_DIR}/.env" ]; then
    set -a
    # shellcheck disable=SC1091
    source "${PROJECT_DIR}/.env"
    set +a
fi

MYSQL_ROOT_PWD="${MYSQL_ROOT_PASSWORD:-LabOnly_Root_2026!}"
MYSQL_DB="${MYSQL_DATABASE:-appdb}"

# 1. 备份 Nginx 配置
tar -czf "${BAK_DIR}/nginx_${DATE}.tar.gz" -C "${PROJECT_DIR}" nginx
echo "[$(date)] Nginx 配置已备份: nginx_${DATE}.tar.gz"

# 2. 备份 MySQL（使用 --single-transaction 不锁 InnoDB 表）
if docker ps --format '{{.Names}}' | grep -q '^gp-mysql$'; then
    docker exec -e MYSQL_PWD="${MYSQL_ROOT_PWD}" gp-mysql \
        mysqldump -u root --single-transaction --routines --triggers "${MYSQL_DB}" \
        | gzip > "${BAK_DIR}/mysql_${MYSQL_DB}_${DATE}.sql.gz"
    echo "[$(date)] MySQL 数据库已备份: mysql_${MYSQL_DB}_${DATE}.sql.gz"
else
    echo "[$(date)] 提示: gp-mysql 未运行，跳过数据库备份" >&2
fi

# 3. 清理 7 天前旧备份
find "${BAK_DIR}" -type f -name "*.gz" -mtime +7 -delete
echo "[$(date)] 已清理 7 天前旧备份。建议定期演练一次真实恢复！"
