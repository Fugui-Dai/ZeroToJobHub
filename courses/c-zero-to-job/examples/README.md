# 独立可运行 C 语言示例集 (`examples/`)

每个子目录都可以单独编译运行，**已内置 Windows / macOS / Linux 三平台一键编译运行脚本**：
- **Windows (PowerShell)**：`.\build_windows.ps1 01_hello`（或 `06_contacts` / `env_monitor`）
- **macOS / Linux / WSL2**：`chmod +x build_mac_linux.sh && ./build_mac_linux.sh 01_hello`（自动探测 `gcc`/`clang` 并开启 ASan/UBSan！）

| 目录 | 对应课程 | 手动编译运行命令（进入对应目录后） |
| --- | --- | --- |
| `01_hello/` | 第 3 课 | `gcc -std=c11 -Wall -Wextra hello.c -o hello && ./hello` |
| `02_guess_game/` | 阶段二小实战 | `gcc -std=c11 -Wall -Wextra guess.c -o guess && ./guess` |
| `03_dynamic_vec/` | 第 28 课动态数组 | `gcc -std=c11 -Wall -Wextra vec.c -o vec && ./vec` |
| `04_fsm_parser/` | 第 31 课状态机协议 | `gcc -std=c11 -Wall -Wextra fsm.c -o fsm && ./fsm` |
| `05_ring_buffer/` | 第 48 课环形缓冲区 | `gcc -std=c11 -Wall -Wextra ringbuf.c -o ringbuf && ./ringbuf` |
| `06_contacts/` | 第 35 课多文件通讯录 | `make`（或 `cmake -S . -B build && cmake --build build`） |
| `07_sorting/` | 第 52 课快排与归并 | `gcc -std=c11 -Wall -Wextra sort.c -o sort && ./sort` |
| `08_hashmap/` | 第 49 课拉链哈希表 | `gcc -std=c11 -Wall -Wextra hashmap.c -o hashmap && ./hashmap` |
| `09_binary_tree/` | 第 50 课二叉树遍历 | `gcc -std=c11 -Wall -Wextra btree.c -o btree && ./btree` |
| `10_cjson_demo/` | 第 45 课开源库实践 | 见目录内 `README.md`（需自行放入 `cJSON.c`/`cJSON.h`） |

> **提示**：Windows PowerShell 5.1 不支持 `&&`，请拆成两行执行，运行写成 `.\hello.exe`。Linux/macOS 强烈建议编译时加上 `-fsanitize=address,undefined` 自动抓越界和内存泄漏！
