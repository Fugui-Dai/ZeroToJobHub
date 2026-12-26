# cJSON 示例说明

本示例演示如何调用知名轻量级开源库 **cJSON**（MIT 协议）。

## 运行步骤
1. 从官方仓库 https://github.com/DaveGamble/cJSON 下载 `cJSON.c` 与 `cJSON.h`，放到本目录（与 `cjson_demo.c` 同级）。
2. 执行编译并运行：
   ```bash
   gcc -std=c11 -Wall -Wextra -g cjson_demo.c cJSON.c -o cjson_demo
   ./cjson_demo
   ```
   (macOS 把 `gcc` 换成 `clang`；Linux 可额外加 `-fsanitize=address,undefined` 检查泄漏。)
