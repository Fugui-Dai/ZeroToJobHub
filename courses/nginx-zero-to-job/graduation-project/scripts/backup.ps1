# 毕业项目自动备份脚本（Windows 原生 PowerShell 版）
# 备份 Nginx 配置 + MySQL 数据库，并自动清理 7 天前旧备份
$ErrorActionPreference = "Stop"

$ScriptDir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectDir = Split-Path -Parent $ScriptDir
$BackupDir  = Join-Path $ProjectDir "backups"
$Date       = Get-Date -Format "yyyyMMdd_HHmmss"

New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null

# 读取 .env（如果存在）
$EnvFile = Join-Path $ProjectDir ".env"
if (Test-Path $EnvFile) {
    Get-Content $EnvFile | ForEach-Object {
        if ($_ -match '^\s*([^#=\s]+)\s*=\s*(.*)\s*$') {
            [System.Environment]::SetEnvironmentVariable($Matches[1], $Matches[2].Trim())
        }
    }
}

$MysqlRootPwd = if ($env:MYSQL_ROOT_PASSWORD) { $env:MYSQL_ROOT_PASSWORD } else { "LabOnly_Root_2026!" }
$MysqlDb      = if ($env:MYSQL_DATABASE)      { $env:MYSQL_DATABASE }      else { "appdb" }

# 1. 备份 Nginx 配置（Windows 10/11 自带 tar）
$NginxTar = Join-Path $BackupDir "nginx_$Date.tar.gz"
tar -czf $NginxTar -C $ProjectDir nginx
Write-Host "[$(Get-Date -Format s)] Nginx 配置已备份: $NginxTar"

# 2. 备份 MySQL（使用 --single-transaction 不锁 InnoDB 表）
$Running = docker ps --format "{{.Names}}"
if ($Running -contains "gp-mysql") {
    $SqlOut = Join-Path $BackupDir "mysql_${MysqlDb}_$Date.sql"
    # 通过环境变量传给 docker exec -e MYSQL_PWD，避免特殊字符(&/%/!)被 cmd 解析或泄露在参数里
    $OldMysqlPwd = $env:MYSQL_PWD
    try {
        $env:MYSQL_PWD = $MysqlRootPwd
        cmd /c "docker exec -e MYSQL_PWD gp-mysql mysqldump -u root --single-transaction --routines --triggers $MysqlDb > `"$SqlOut`""
        if ($LASTEXITCODE -ne 0) { throw "mysqldump 失败，退出码: $LASTEXITCODE" }
    } finally {
        if ($null -eq $OldMysqlPwd) { Remove-Item Env:MYSQL_PWD -ErrorAction SilentlyContinue } else { $env:MYSQL_PWD = $OldMysqlPwd }
    }
    Compress-Archive -Path $SqlOut -DestinationPath "$SqlOut.zip" -Force
    Remove-Item $SqlOut -Force
    Write-Host "[$(Get-Date -Format s)] MySQL 数据库已备份: $SqlOut.zip"
} else {
    Write-Warning "[$(Get-Date -Format s)] gp-mysql 未运行，跳过数据库备份"
}

# 3. 清理 7 天前旧备份
Get-ChildItem -Path $BackupDir -File | Where-Object {
    ($_.Name -like "*.gz" -or $_.Name -like "*.zip") -and $_.LastWriteTime -lt (Get-Date).AddDays(-7)
} | Remove-Item -Force

Write-Host "[$(Get-Date -Format s)] 已清理 7 天前旧备份。建议定期演练一次真实恢复！"
