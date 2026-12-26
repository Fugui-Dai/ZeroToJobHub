param(
    [string]$Target = "01_hello"
)

# 让 Windows PowerShell 正确显示 UTF-8 中文
chcp 65001 | Out-Null
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Split-Path -Parent $root

$cc = $null
if (Get-Command gcc -ErrorAction SilentlyContinue) { $cc = "gcc" }
elseif (Get-Command clang -ErrorAction SilentlyContinue) { $cc = "clang" }

if (-not $cc) {
    Write-Host "未检测到 gcc 或 clang 编译器！" -ForegroundColor Red
    Write-Host "请打开教程【附录 C.1】安装 MSYS2 (UCRT64 GCC) 并把 C:\msys64\ucrt64\bin 加入 Path，重启终端后再试。"
    Write-Host "也可以先运行: wsl --install  进入 Ubuntu 后改用 ./build_mac_linux.sh"
    exit 1
}

$map = @{
    "01_hello"       = Join-Path $root "01_hello"
    "02_guess_game"  = Join-Path $root "02_guess_game"
    "03_dynamic_vec" = Join-Path $root "03_dynamic_vec"
    "04_fsm_parser"  = Join-Path $root "04_fsm_parser"
    "05_ring_buffer" = Join-Path $root "05_ring_buffer"
    "06_contacts"    = Join-Path $root "06_contacts"
    "07_sorting"     = Join-Path $root "07_sorting"
    "08_hashmap"     = Join-Path $root "08_hashmap"
    "09_binary_tree" = Join-Path $root "09_binary_tree"
    "env_monitor"    = Join-Path $repoRoot "projects\env_monitor"
}

if ($Target -eq "http_server") {
    Write-Host "提示：http_server 使用 Linux epoll，请在 WSL2 (Ubuntu) 中运行: cd projects/http_server && make" -ForegroundColor Yellow
    exit 0
}

if (-not $map.ContainsKey($Target)) {
    Write-Host "未知目标: $Target" -ForegroundColor Yellow
    Write-Host ("可用目标: " + (($map.Keys | Sort-Object) -join ", ") + ", http_server")
    exit 1
}

$dir = $map[$Target]
$srcFiles = @()
if (Test-Path (Join-Path $dir "src")) {
    $srcFiles = Get-ChildItem -Path (Join-Path $dir "src") -Filter "*.c" | ForEach-Object { $_.FullName }
} else {
    $srcFiles = Get-ChildItem -Path $dir -Filter "*.c" | ForEach-Object { $_.FullName }
}

$incArgs = @()
if (Test-Path (Join-Path $dir "include")) {
    $incArgs += "-I" + (Join-Path $dir "include")
} elseif ($Target -eq "06_contacts") {
    $incArgs += "-I" + $dir
}

$outExe = Join-Path $dir ($Target + ".exe")
Write-Host "使用 $cc 编译 $Target ..." -ForegroundColor Cyan
$argsList = @("-std=c11", "-Wall", "-Wextra", "-g") + $incArgs + $srcFiles + @("-o", $outExe)
& $cc @argsList
if ($LASTEXITCODE -ne 0) {
    Write-Host "编译失败，请查看上面红字提示。" -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host "编译成功！正在运行 $outExe ..." -ForegroundColor Green
Write-Host "----------------------------------------"
Push-Location $dir
& $outExe
Pop-Location
