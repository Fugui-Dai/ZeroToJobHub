#!/usr/bin/env bash
# 配套练习脚本：带时间戳、非空校验、保留期清理与日志的通用备份脚本（仅在 Linux / WSL2 / macOS 使用）
set -euo pipefail

SRC_DIR="${1:-$PWD}"
BACKUP_ROOT="${2:-$HOME/backups}"
KEEP_DAYS="${KEEP_DAYS:-7}"
TS="$(date '+%Y%m%d_%H%M%S')"
NAME="$(basename "$SRC_DIR")"
ARCHIVE="${BACKUP_ROOT}/${NAME}_${TS}.tar.gz"
LOG_FILE="${BACKUP_ROOT}/backup.log"

log() {
    echo "[$(date '+%F %T')] $*" | tee -a "$LOG_FILE"
}

if [ ! -d "$SRC_DIR" ]; then
    echo "错误：源目录不存在: $SRC_DIR" >&2
    exit 1
fi

mkdir -p "$BACKUP_ROOT"
log "开始备份: $SRC_DIR -> $ARCHIVE"

tar -czf "$ARCHIVE" -C "$(dirname "$SRC_DIR")" "$NAME"

if [ ! -s "$ARCHIVE" ]; then
    log "失败：生成的压缩包为空！"
    exit 1
fi

SIZE="$(du -h "$ARCHIVE" | awk '{print $1}')"
log "备份成功，大小: $SIZE"

# 先确认压缩包可正常读取列表
tar -tzf "$ARCHIVE" >/dev/null
log "压缩包校验通过！"

# 清理超过 KEEP_DAYS 天的旧备份（限定文件名模式和 -type f 防误删）
find "$BACKUP_ROOT" -maxdepth 1 -type f -name "${NAME}_*.tar.gz" -mtime +"$KEEP_DAYS" -print -delete >> "$LOG_FILE" 2>&1
log "任务完成。"
