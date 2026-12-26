#!/usr/bin/env bash
set -e

TARGET="${1:-01_hello}"
ROOT="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$ROOT/.." && pwd)"
OS_NAME="$(uname -s)"

CC=""
if command -v gcc >/dev/null 2>&1; then
    CC="gcc"
elif command -v clang >/dev/null 2>&1; then
    CC="clang"
fi

if [ -z "$CC" ]; then
    echo "未检测到 gcc 或 clang 编译器！"
    if [ "$OS_NAME" = "Darwin" ]; then
        echo "macOS 请先在终端执行: xcode-select --install"
    else
        echo "Linux/WSL2 请先在终端执行: sudo apt update && sudo apt install -y build-essential gdb"
    fi
    exit 1
fi

DIR=""
INC_ARGS=""
case "$TARGET" in
    01_hello|02_guess_game|03_dynamic_vec|04_fsm_parser|05_ring_buffer|06_contacts|07_sorting|08_hashmap|09_binary_tree)
        DIR="$ROOT/$TARGET"
        [ "$TARGET" = "06_contacts" ] && INC_ARGS="-I$DIR"
        ;;
    env_monitor)
        DIR="$REPO_ROOT/projects/env_monitor"
        INC_ARGS="-I$DIR/include"
        ;;
    http_server)
        if [ "$OS_NAME" != "Linux" ]; then
            echo "提示：http_server 依赖 Linux epoll；macOS 请使用 Docker 或 Ubuntu 虚拟机运行。"
            exit 0
        fi
        cd "$REPO_ROOT/projects/http_server"
        make
        echo "编译成功！手动启动: cd projects/http_server && ./mini_http --port 8080 --root www"
        exit 0
        ;;
    *)
        echo "用法: $0 [01_hello|02_guess_game|03_dynamic_vec|04_fsm_parser|05_ring_buffer|06_contacts|07_sorting|08_hashmap|09_binary_tree|env_monitor|http_server]"
        exit 1
        ;;
esac

if [ -d "$DIR/src" ]; then
    SRCS=("$DIR"/src/*.c)
else
    SRCS=("$DIR"/*.c)
fi

OUT="$DIR/$TARGET"
EXTRA_FLAGS=()
if "$CC" -x c -fsanitize=address,undefined - -o /tmp/c_san_test <<<'int main(void){return 0;}' >/dev/null 2>&1; then
    rm -f /tmp/c_san_test
    EXTRA_FLAGS=(-O1 -fsanitize=address,undefined)
    echo "使用 $CC ($OS_NAME) + ASan/UBSan 编译 $TARGET ..."
else
    echo "使用 $CC ($OS_NAME) 编译 $TARGET ..."
fi

"$CC" -std=c11 -Wall -Wextra -g "${EXTRA_FLAGS[@]}" $INC_ARGS "${SRCS[@]}" -o "$OUT"
echo "编译成功！正在运行 $OUT ..."
echo "----------------------------------------"
(cd "$DIR" && "$OUT")
