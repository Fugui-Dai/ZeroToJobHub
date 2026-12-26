## 阶段二：计算机基础、网络、并发与数据库必修（第 10–19 课）

> **阶段导读**：学会写基础 Python 只是拿到钥匙，要让 AI Agent 真正“活”起来、能连上大模型接口、部署到公司服务器、同时接待很多用户、查得了公司表格还不翻车，就必须补齐这 10 课地基。别怕名词多，每一课我们都先用生活画面讲透，再带你敲出能跑的代码和命令。

### 第 10 课：JSON 数据格式与联网基础（HTTP/REST API、状态码与密钥安全） `【首份工作必学】`

> **一句话记住它**：互联网上的程序互相聊天，用的是 HTTP 这套“点餐规矩”，递来递去的“菜单小票”通常叫 JSON，进门暗号叫 API Key。
> **生活打个比方**：你去餐厅吃饭，服务员（HTTP 请求）拿着写清菜品和备注的规范小票（JSON）交给后厨（服务器），后厨做完按回执码（状态码：200 上菜成功、404 没这道菜、500 后厨灶台坏了）把菜端回来；包间VIP会员卡（API Key）得揣兜里，绝不能贴在朋友圈里。

#### 这节课你要搞懂什么

- 为什么程序之间爱用 JSON（JavaScript Object Notation，一种通用文本数据格式）传数据，它和 Python 字典有哪几个小差别
- HTTP 请求的四件套：地址（URL）、动作（GET/POST/PUT/DELETE）、信封头（Headers）、正文（Body）
- REST API 常见状态码怎么一眼定位是谁的锅
- 怎么用 `httpx`（现代 Python 联网库）安全调用接口，以及怎么用环境变量藏好密钥（API Key）

#### 手把手讲解

```text
你的电脑 (客户端 Client)                      远端大模型服务器 (服务端 Server)
       |                                                    |
       |--- POST /v1/messages ----------------------------->|
       |    Header: Authorization: Bearer $AI_API_KEY       |
       |    Body:   {"model": "demo", "text": "你好"}       |
       |                                                    |
       |<-- 200 OK -----------------------------------------|
       |    Body:   {"reply": "你好！有什么可以帮你？"}       |
```

JSON 看起来几乎和 Python 的 `dict`（字典）一模一样，但为了跨语言通用，它规定了 3 条死规矩：**只能用双引号**、布尔值小写（`true`/`false`）、空值写作 `null`（Python 里是 `None`）。

```json
{
  "user_id": 10086,
  "name": "小李",
  "vip": true,
  "nickname": null,
  "tags": ["Python", "Agent"]
}
```

| 状态码 | 名字 | 白话含义 | 先查谁 |
| :--- | :--- | :--- | :--- |
| `200` / `201` | OK / Created | 成功拿到结果 / 新建成功 | 一切正常 |
| `400` | Bad Request | 你递的小票格式不对或漏字段 | 查自己的请求体 JSON |
| `401` | Unauthorized | 没带密钥或密钥写错了 | 查 Headers 和环境变量 |
| `403` | Forbidden | 身份认识你，但没权限进这间房 | 查账号额度或权限范围 |
| `404` | Not Found | 地址拼错了，或这条数据不存在 | 查 URL 路径和 ID |
| `429` | Too Many Requests | 问得太快，触发了限流（Rate Limit） | 降频、等待后重试 |
| `500` / `502` / `503` | Server Error | 对方后厨崩了或正在维护 | 看对方状态页，稍后重试 |

激活 `.venv` 后安装 `httpx`（Windows / macOS / Linux 终端统一运行 `pip install httpx`），用下面这段 Python 3.11+ 代码感受 JSON 互转与安全读取密钥（这里请求本地模拟地址，或换成你的测试接口）：

```python
import json
import os
import httpx

# 1. JSON 字符串与 Python 字典互转（ensure_ascii=False 让中文正常显示）
payload = {"user": "小李", "vip": True, "note": None}
raw_text = json.dumps(payload, ensure_ascii=False)
parsed = json.loads(raw_text)
print(raw_text, "->", parsed["note"])  # None

# 2. 从环境变量读取密钥，代码里绝不写死真实 Key！
# Windows PowerShell 临时设置：$env:AI_API_KEY="sk-your-demo-key"
# macOS (zsh) / Linux (bash)：export AI_API_KEY="sk-your-demo-key"
api_key = os.getenv("AI_API_KEY", "")
if not api_key:
    print("提示：还没设置 AI_API_KEY，先演示请求公开结构的写法")

headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
with httpx.Client(timeout=10.0) as client:
    # 实操时先启动你自己的本地测试服务，或把地址换成真实测试接口
    resp = client.get("http://127.0.0.1:8000/hello", headers=headers)
    resp.raise_for_status()  # 不是 2xx 直接报错，别把错误页当正常数据吞掉
    print("状态码:", resp.status_code, "返回:", resp.json())
```

> **三平台环境变量小贴士**：Windows 的 `$env:AI_API_KEY="xxx"` 和 macOS/Linux 的 `export AI_API_KEY="xxx"` 都只在**当前终端窗口**有效，关掉就消失；长期放项目里请用 `.env` 文件，并且**第一件事就把 `.env` 写进 `.gitignore`**。

#### 本课新词白话卡

- **JSON**：跨编程语言通用的“纯文本小票”，长得像 Python 字典但只认双引号。
- **HTTP**：浏览器和程序向服务器要数据、送数据的“通信规矩”。
- **REST API**：按“资源地址 + 动作词（`GET` 查 / `POST` 增 / `PUT` 改 / `DELETE` 删）”设计的接口风格。
- **状态码**：服务器盖在回执单上的三位数字，2 开头顺利，4 开头自己传参/权限有问题，5 开头对面挂了。
- **API Key / 环境变量**：进接口大门的钥匙，放在操作系统环境里而不是写进源码里。

#### 新手最容易踩的坑

- **把真实 API Key 传到 GitHub**：很多爬虫几秒内就会扫走公开仓库里的密钥，一晚刷光你的余额。哪怕后来删掉提交记录也没用，一旦泄露必须立刻去平台**作废并重新生成**。
- **在 JSON 里手滑用单引号或留尾逗号**：`{'a': 1,}` 在 Python 字典里没事，但 `json.loads()` 会直接报 `JSONDecodeError`。
- **忘记调 `resp.raise_for_status()`**：接口返回 `401` 或 `500` 时，`httpx` 默认不会自动抛异常，你接着取 `resp.json()["reply"]` 只会得到摸不着头脑的 `KeyError`。

#### 动笔小练习 & 参考思路

**练习**：写一段脚本，用 `json.dumps()` 把包含中文昵称、年龄、是否是会员（`True`）、邮箱（`None`）的字典转成 JSON 文件 `user.json`（UTF-8 编码），再用 `json.loads()` 读回来并检查 `email is None`。
**参考思路**：打开文件时务必写 `open("user.json", "w", encoding="utf-8")`，否则 Windows 默认编码容易把中文弄乱码；读回时打印 `type(data["is_vip"])` 会看到 JSON 的 `true` 已自动变回 Python 的 `bool`。

---

### 第 11 课：网络进阶（DNS、HTTPS、SSE 流式输出与 WebSocket） `【首份工作必学】`

> **一句话记住它**：DNS 负责把域名翻成门牌号，HTTPS 负责给信封加锁防偷看，SSE 负责 AI 一个字一个字往外吐，WebSocket 负责双方随时插话实时对讲。
> **生活打个比方**：你寄信给“小明家”（域名），得先查通讯录（DNS）找到“xx路8号”（IP），装进防拆密码箱（HTTPS）再寄出；听老师逐句读课文用 SSE（单向直播），和朋友打微信语音用 WebSocket（双向对讲机）。

#### 这节课你要搞懂什么

- 一次请求从输入域名到拿到回复，中间经过 DNS、IP、端口（Port）和 HTTPS 加密这几关
- 为什么 ChatGPT 等 AI 聊天都是“打字机效果”：SSE（Server-Sent Events，服务端推送事件）长什么样
- SSE 与 WebSocket 怎么选，不会在面试或做需求时选错方案
- 用 Python `httpx` 读取 SSE 数据流的核心代码模板

#### 手把手讲解

```text
1. 查通讯录 (DNS):   "api.example.com"  -->  "93.184.216.34" (IP门牌) + 443 (HTTPS窗口/端口)
2. 密码箱握手 (HTTPS/TLS): 验明服务器身份证(证书)，商量一把只有双方知道的加密钥匙
3. 开始发消息:       以后所有请求头、API Key、聊天记录都在加密隧道里跑，偷听者只看到乱码
```

端口号（Port）就像大楼里的窗口号：`80` 是不加密的普通 HTTP 窗口，`443` 是加密的 HTTPS 窗口；你本地开发时常用的 `8000`、`3000` 是留给程序员测试的侧门。

做 AI 应用时，大模型生成 500 个字可能要 8 秒。如果用普通 HTTP 等它全部写完再返回，用户盯着白屏以为卡死了。于是大家普遍用 **SSE 流式输出**：连上后服务器每隔几十毫秒推一小段 `data: ...`，直到 `data: [DONE]` 结束。

```text
普通 HTTP:  [请求] -------- 傻等 8 秒 -------- [一次性返回全文]
SSE 流式:   [请求] -> "你" -> "好" -> "呀" -> "！" -> [DONE]   (单向：服务器推给客户端)
WebSocket:  [握手] <=> 你说一句 / 它推一句 / 你随时打断 <=>    (双向长连接，全双工)
```

| 对比项 | 普通 HTTP | SSE 流式输出 | WebSocket |
| :--- | :--- | :--- | :--- |
| 通信方向 | 一问一答 | 客户端发一次，服务器持续推 | 双方随时互相发 |
| 底层协议 | HTTP/HTTPS | 就是普通 HTTP 响应 | 升级后的 `ws://` / `wss://` |
| 断线重连 | 自己重试 | 浏览器原生支持自动重连 | 需要自己写心跳与重连 |
| AI 常见场景 | 查订单、改配置 | **大模型文本打字机输出** | 实时语音对话、多人协作白板 |

用 `httpx` 接收 SSE 流式响应，核心就是 `client.stream(...)` 配合 `iter_lines()`（不要用 `resp.text`，不然还是会傻等全文！）：

```python
import json
import httpx

def read_sse_stream(url: str, payload: dict) -> None:
    """消费标准 SSE 文本流：一行一行收，遇到 data: 就解析并立刻打印。"""
    with httpx.Client(timeout=60.0) as client:
        with client.stream("POST", url, json=payload) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines():
                if not line or not line.startswith("data:"):
                    continue  # 跳过空行或注释心跳行
                data = line.removeprefix("data:").strip()
                if data == "[DONE]":
                    print("\n--- 生成完毕 ---")
                    break
                chunk = json.loads(data)
                print(chunk.get("delta", ""), end="", flush=True)
```

注意 `flush=True`：它让终端立刻把新收到的字蹦出来，而不是攒满一行再刷。

#### 本课新词白话卡

- **DNS**：互联网通讯录，把人类好记的域名翻译成电脑认的 IP 地址。
- **IP / 端口**：IP 是大楼门牌号，端口（如 `443`、`8000`）是大楼里具体的办事窗口。
- **HTTPS / TLS**：给 HTTP 套上防窃听、防篡改、防冒充的加密信封（锁头图标）。
- **SSE**：基于 HTTP 的单向持续推送格式，每条消息通常以 `data: ` 开头。
- **WebSocket**：一条常驻不关的双向管道，适合实时语音或你随时能“插嘴打断”的交互。

#### 新手最容易踩的坑

- **调试时随便写 `verify=False` 关掉 HTTPS 证书校验**：公司内网报错时抄网上的 `verify=False` 确实“不报错了”，但相当于把密码箱锁拆掉，上线后 API Key 有被中间人窃取的风险。正确做法是配好信任证书或检查系统时间/代理。
- **接 SSE 接口却忘了加 `stream=True` / `client.stream()`**：结果代码死等服务器发完全部内容才一次性打印，还以为接口不支持流式。
- **所有实时需求都盲目上 WebSocket**：其实单纯的 AI 文本聊天用 SSE 简单得多，防火墙和代理兼容性也更好。

#### 动笔小练习 & 参考思路

**练习**：写一个纯本地解析函数 `parse_sse_lines(lines: list[str]) -> str`，输入 `["data: {\"delta\":\"你\"}", "", "data: {\"delta\":\"好\"}", "data: [DONE]"]`，把所有 `delta` 拼成完整字符串 `"你好"`。
**参考思路**：复用上面循环里的 `startswith("data:")`、`removeprefix("data:").strip()`、`if data == "[DONE]": break` 和 `json.loads(data)`，用列表 `parts` 收集后 `"".join(parts)` 返回，这样不用联网也能立刻验证逻辑。

---

### 第 12 课：Linux 服务器常用命令（看日志、找文件、查端口、管权限） `【首份工作必学】`

> **一句话记住它**：线上代码大多跑在没有鼠标桌面的 Linux 服务器上，记住十来个高频命令，你就能像老运维一样找文件、盯日志、查谁占了端口。
> **生活打个比方**：Windows 桌面像带图形导览的商场，Linux 命令行像对讲机——你不用点开十层文件夹，直接喊一句“把今天报错的最后 50 行日志念给我听”，两秒就搞定。

#### 这节课你要搞懂什么

- Linux 里每天都会敲的三大组命令：逛目录找文件、盯日志搜报错、查进程查端口
- 权限 `rwx` 和 `755`/`644` 到底啥意思，为什么有时脚本报 `Permission denied`
- 在 Windows 上怎么零门槛练 Linux 命令（WSL2 / Git Bash / PowerShell 对照）

#### 手把手讲解

| 场景 | Linux 命令（高频必背） | 白话作用 |
| :--- | :--- | :--- |
| 看我在哪 / 列出文件 | `pwd` / `ls -la` | 打印当前路径 / 列出含 `.env` 在内的隐藏文件与权限 |
| 切换目录 / 建目录 | `cd /var/log` / `mkdir -p a/b` | 进目录 / 一次建好嵌套文件夹 |
| 实时盯日志 | `tail -f app.log` | 像微信一样滚动刷新最新日志（`Ctrl+C` 退出） |
| 查最后 100 行 | `tail -n 100 app.log` | 迅速看刚发生了什么 |
| 按关键词搜报错 | `grep -rn "ERROR" logs/` | 递归搜 `logs/` 下所有含 `ERROR` 的行并带行号 |
| 找文件 | `find . -name "*.py"` | 从当前目录往下找所有 Python 文件 |
| 管道组合 | `tail -n 500 app.log \| grep "429"` | 把前一条的结果喂给后一条二次过滤 |
| 看进程 / 杀进程 | `ps aux \| grep python` / `kill 12345` | 找卡死的 Python 进程 PID 并礼貌结束它 |
| 查端口被谁占了 | `ss -tulpn \| grep 8000` | 查 8000 端口是哪个程序在占座 |
| 看硬盘 / 内存 | `df -h` / `free -h` | `-h` 表示用人类好读的 GB/MB 显示 |

再看一眼管道 `|` 的威力，它像工厂流水线：

```text
app.log  --[cat/tail 取出末尾日志]-->  |  --[grep 挑出 ERROR]-->  |  --[wc -l 数几行]-->  17
```

**看懂权限**：敲 `ls -l` 时常见 `-rwxr-xr--`，拆成 3 组看就行：

```text
-   rwx   r-x   r--
|    |     |     |
文件 主人 同组 其他人     r=读(4)  w=写(2)  x=执行(1)
     7     5     4        所以 rwxr-xr-- 简写为 754
```

所以常用 `chmod +x deploy.sh` 给脚本加上“可执行”权限；而存密钥的 `.env` 推荐 `chmod 600 .env`（只有文件主人能读写，别人都看不了）。

> **Windows / macOS / Linux 命令差异贴士**：
> - **Linux**：上面表格原生全支持。
> - **macOS**：`pwd` / `ls -la` / `tail -f` / `grep` / `find` / `ps aux` / `kill` / `chmod` / `df -h` 与 Linux 基本一致；但**没有 `ss` 和 `free -h`**——查 8000 端口请改用 `lsof -i :8000`，看内存改用 `top -l 1 | head -n 10` 或活动监视器。
> - **Windows**：推荐装 **WSL2**（Windows 里的正宗 Ubuntu Linux）或用 **Git Bash** 练原汁原味的 Linux 命令；临时在 PowerShell 里对照：`ls -Force`（≈ `ls -la`）、`Get-Content app.log -Tail 50 -Wait`（≈ `tail -f`）、`Select-String "ERROR" app.log`（≈ `grep`）、`Get-NetTCPConnection -LocalPort 8000`（≈ `ss`）。

#### 本课新词白话卡

- **Shell**：接收你敲的文字命令、并交给操作系统执行的“翻译官”（Linux 常用 Bash）。
- **PID**：每个正在运行程序的身份证号，`kill` 就是拿着 PID 请它下班。
- **管道 `|`**：把左边命令的输出，直接当成右边命令的输入，像积木一样串起来。
- **端口占用**：两家店不能共用同一个 8000 号窗口，先用 `ss`（或旧命令 `lsof`）查清是谁占着。
- **权限 `600` / `755`**：给“主人 / 同组 / 其他人”分别勾选读(4)写(2)执行(1)三项开关后的相加值。

#### 新手最容易踩的坑

- **乱敲 `rm -rf` 和 `sudo chmod 777`**：Linux 的 `rm` 没有回收站，删了基本救不回来，敲之前用 `pwd` 和 `ls` 确认两遍；`chmod 777` 等于把家门钥匙挂门口，极其危险。
- **查日志直接 `cat big.log`**：如果日志文件有 5GB，终端会瞬间刷屏卡死，改用 `tail`、`head` 或 `less big.log`（按 `q` 退出）。
- **一上来就 `kill -9`**：`kill PID` 会让程序优雅保存数据再退出，只有在它彻底卡死不听话时才用 `kill -9 PID` 强制断电。

#### 动笔小练习 & 参考思路

**练习**：假设线上接口 `8000` 端口起不来，报错“Address already in use”，请写出从排查到确认报错日志的三条 Linux 命令（不用真杀掉系统服务，写在笔记本或 WSL2 里自测即可）。
**参考思路**：① `ss -tulpn | grep 8000` 找出占用端口的 PID；② `ps -fp <PID>` 看清楚是不是自己旧启动的 Python 测试进程，确认无误再 `kill <PID>`；③ `grep -n "ERROR" app.log | tail -n 20` 看最近 20 条报错确认原因。

---

### 第 13 课：进程、线程、协程与并发冲突（加锁防撞车） `【首份工作必学】`

> **一句话记住它**：并发是让程序在“等待时间”里别发呆；同时改同一份数据时不加锁，就会出现“钱扣了两遍”或“余额算丢了”的撞车事故。
> **生活打个比方**：一家奶茶店就是一个**进程**（有独立厨房和冰柜），店员是**线程**（共享同一台收银机），一个手脚麻利的服务员趁烧水时去贴杯签、收钱、出杯就是**协程**（一个人高效切换任务）；如果两个店员同时往同一个账本里写“加1”，不排队拿笔（**加锁**），就会把数字写丢。

#### 这节课你要搞懂什么

- 进程、线程、协程三者的本质区别，以及“CPU 密集”和“I/O 密集”任务怎么选
- 什么是竞争条件（Race Condition，并发撞车），为什么看似简单的 `balance -= 100` 会出错
- 用 Python `threading.Lock` 亲手复现一次“钱算丢了”再修好它

#### 手把手讲解

```text
进程 Process (独立内存, 隔离稳, 开销大)
  └── 线程 Thread 1, Thread 2 (共享进程内存, 切换快, 要防同时改同一变量)
        └── 协程 Coroutine (在单线程里遇到“等待网络/硬盘”主动让位, 开销极小, 可开成千上万个)
```

| 维度 | 进程 (Process) | 线程 (Thread) | 协程 (Coroutine) |
| :--- | :--- | :--- | :--- |
| 内存是否共享 | 不共享（像不同店铺） | 共享（同店共账本） | 共享（同线程内轮流干） |
| 切换开销 | 大 | 中 | 极小 |
| 适合场景 | **CPU 密集**（视频转码、大图计算、跑本地模型） | 少量阻塞型 I/O（老库不支持异步时） | **高并发 I/O 密集**（同时调几十上百个大模型/数据库/网页） |
| Python 里的避坑 | 避开 GIL 限制，吃满多核 | 受 GIL 限制，纯算力不加速 | 单线程跑，千万别用 `time.sleep` 堵死循环 |

> **名词顺带懂**：**I/O 密集**指时间花在“等网络回复、等硬盘读写”（AI Agent 90% 的时间都在等大模型吐字！）；**GIL（全局解释器锁）**是 CPython 历史上的“一次只让一个线程跑 Python 字节码”规则，所以纯数学计算想用满多核得靠多进程。

来看一个经典的**并发撞车现场**：`count += 1` 在电脑眼里其实是 3 步——① 读出旧值、② 加 1、③ 写回内存。两个线程交错执行时，后写的会把先写的覆盖掉！

```python
import threading

count = 0
lock = threading.Lock()

def add_unsafe(n: int) -> None:
    global count
    for _ in range(n):
        count += 1  # 没拿锁：读-改-写可能被另一线程插队！

def add_safe(n: int) -> None:
    global count
    for _ in range(n):
        with lock:  # 拿锁 -> 改账本 -> 自动还锁，保证一次只有一个人写
            count += 1

def run_test(fn) -> int:
    global count
    count = 0
    # 5 个线程各加 10 万次，理论上一定是 500000
    threads = [threading.Thread(target=fn, args=(100_000,)) for _ in range(5)]
    for t in threads: t.start()
    for t in threads: t.join()
    return count

print("不加锁结果（视调度可能算丢）:", run_test(add_unsafe))
print("加锁结果（稳稳 500000）:      ", run_test(add_safe))
```

注：在较新 Python 版本里单次循环不一定每次都撞车，可以把 `add_unsafe` 改成读到临时变量、微等一下再写回，或者放到真实数据库扣余额场景里，就必现“丢失更新”。

#### 本课新词白话卡

- **并发 vs 并行**：并发是“一个人切换着照看三口锅”（交替推进）；并行是“三个厨师同时各自炒一盘”（真正同时）。
- **I/O 密集 / CPU 密集**：前者大半时间在等外部回应，后者大脑一直在满负荷算数。
- **竞争条件（Race Condition）**：多个任务抢同一份共享数据，结果取决于谁手快，极其难排查。
- **锁（Lock / Mutex）**：洗手间门栓——进去反锁、出来解锁，保证同一时刻只有一个人改共享账本。
- **死锁（Deadlock）**：你拿着筷子等我的勺子，我拿着勺子等你的筷子，程序永远卡死。

#### 新手最容易踩的坑

- **多开进程就一定更快**：如果每个用户请求都起一个进程，内存很快爆掉；AI 接口这种等待型任务，用协程（下一课）比开 100 个进程省几十倍内存。
- **在 `with lock:` 里做耗时网络请求**：锁的范围要尽量小！只锁“改内存变量”那一瞬，别把调 API 的 5 秒锁进去，否则并发瞬间变单线程排队。
- **手写 `lock.acquire()` 忘记 `release()`**：一旦中间报错，锁永远不释放，后面所有人都卡死。务必用 `with lock:` 自动释放。

#### 动笔小练习 & 参考思路

**练习**：把上面代码里的“抢计数”换成模拟“抢购 1 张优惠券”——初始 `stock = 1`，10 个线程同时调用 `buy()` 检查 `if stock > 0:` 后扣减，先不加锁（在判断和扣减之间加 `time.sleep(0.01)` 放大撞车），看看卖出多少张；再加上 `with lock:` 验证只卖出 1 张。
**参考思路**：把 `if stock > 0:` 和 `stock -= 1` 两句**一起**放进 `with lock:` 里，这叫让“检查+扣减”变成原子操作（不可插队）。如果只锁 `stock -= 1` 却把 `if` 留在外面，照样会超卖。

---

### 第 14 课：Python 异步编程实战（async/await、并发请求、超时重试） `【首份工作必学】`

> **一句话记住它**：在 Python 里写 `async def` 和 `await`，就是告诉事件循环“这步我在等网络，你先去帮别人发请求，好了再叫我”。
> **生活打个比方**：泡 3 杯茶，同步写法是烧完第 1 壶才插第 2 壶电源（耗时 9 分钟）；异步写法是 3 壶水**同时插电**，哪个先响倒哪个（总耗时只要 3 分钟），而且还是你一个人干的。

#### 这节课你要搞懂什么

- `async def`、`await`、`asyncio.run()`、`asyncio.gather()` 怎么配合跑起来
- 为什么一定要用 `httpx.AsyncClient`，而不能在 `async def` 里混用阻塞的 `time.sleep` 或同步请求
- 实战级三件套：限并发信号量（`Semaphore`）、超时（`timeout`）、指数退避重试（Exponential Backoff）

#### 手把手讲解

```text
同步 (顺序等):   任务A [===等3s===] -> 任务B [===等3s===] -> 任务C [===等3s===]   合计 9s
异步 (并发等):   任务A [===等3s===]
                 任务B [===等3s===]   --> 三件事同时挂起等待，约 3s 全部完成！
                 任务C [===等3s===]
```

下面这段 Python 3.11+ 代码直接能跑，先用 `asyncio.sleep` 模拟 5 个 AI 工具调用（不用联网），同时演示 `Semaphore` 限流（比如接口只允许同时飞 2 个请求）、超时保护和失败指数退避重试：

```python
import asyncio

async def fake_llm_call(task_id: int, delay: float) -> str:
    """模拟一次异步大模型请求；task_id==3 故意模拟超时或网络抖动。"""
    if task_id == 3:
        await asyncio.sleep(3.0)
    else:
        await asyncio.sleep(delay)
    return f"任务{task_id}完成"

async def call_with_retry(sem: asyncio.Semaphore, task_id: int) -> str:
    async with sem:  # 最多同时放行 2 个请求，防止打爆对面触发 429
        for attempt in range(1, 4):  # 最多试 3 次
            try:
                return await asyncio.wait_for(
                    fake_llm_call(task_id, delay=0.5),
                    timeout=1.0,  # 单次最多等 1 秒，超时果断放弃
                )
            except (asyncio.TimeoutError, ConnectionError):
                if attempt == 3:
                    return f"任务{task_id}最终失败（已重试3次）"
                wait_s = 0.5 * (2 ** (attempt - 1))  # 0.5s -> 1.0s 指数退避
                print(f"任务{task_id}第{attempt}次超时，{wait_s}s后重试...")
                await asyncio.sleep(wait_s)

async def main() -> None:
    sem = asyncio.Semaphore(2)
    results = await asyncio.gather(*(call_with_retry(sem, i) for i in range(1, 6)))
    print("全部结果:", results)

asyncio.run(main())
```

当你真正要发起联网请求时，把 `fake_llm_call` 换成 `httpx.AsyncClient` 就行（注意 `async with` 和 `await`）：

```python
import httpx

async def fetch_json(url: str) -> dict:
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.json()
```

#### 本课新词白话卡

- **事件循环（Event Loop）**：单线程里的大堂经理，盯着谁在等网络、谁的回应到了，随时切换干活。
- **`async def` / `await`**：前者把函数标记为“可暂停的协程”，后者是“这里暂停等结果，先让别人跑”的交接点。
- **`asyncio.gather`**：把一群协程同时发车，等大家全跑完按原顺序交回结果列表。
- **信号量（`Semaphore`）**：门口限流牌，比如只放 5 个并发请求同时出门，避免对方限流或自己内存炸掉。
- **指数退避（Exponential Backoff）**：重试间隔越拉越长（0.5s → 1s → 2s），别疯狂轰炸刚出故障的服务器。

#### 新手最容易踩的坑

- **在 `async def` 里调用 `time.sleep(5)` 或同步 `requests.get()`**：这相当于大堂经理自己去后厨发呆 5 秒，**所有其他用户全卡死**。异步里休眠用 `await asyncio.sleep(5)`，联网用 `httpx.AsyncClient`。
- **调用协程函数忘了写 `await`**：直接写 `fake_llm_call(1, 0.5)` 不会真的执行，只会得到一个没跑的协程对象并报 `RuntimeWarning: coroutine '...' was never awaited`。
- **无限重试或没有超时**：网络接口不设 `timeout`，服务端一挂你的程序就永远卡着；对 `400`/`401` 这种参数或密钥错误别重试，只重试超时、`429` 和 `5xx`。

#### 动笔小练习 & 参考思路

**练习**：用 `asyncio.gather` 并发调用 4 个 `asyncio.sleep(1)` 的模拟任务，用 `time.perf_counter()` 计总耗时，对比顺序 `await` 4 次的时间差异；再试着在其中一个任务里抛 `ValueError`，看看 `gather(..., return_exceptions=True)` 有什么效果。
**参考思路**：并发耗时约 1 秒，顺序耗时约 4 秒；默认 `gather` 只要一个炸了整体就抛异常，加上 `return_exceptions=True` 会把异常当普通元素装进结果列表，让其他成功任务的结果不至于全军覆没。

---

### 第 15 课：软件测试与 Mock（pytest 与假工具防真扣钱） `【首份工作必学】`

> **一句话记住它**：测试就是让电脑替你反复按“验收按钮”；Mock 就是演习时把真枪换成玩具水枪，免得跑一次测试真扣你银行卡、真给老板发邮件。
> **生活打个比方**：消防演习总不能真点着办公楼吧？我们会按响模拟警铃、喷水雾替代真火情（**Mock**），然后逐项打勾验收逃生门是不是 3 分钟能疏散完（**断言 Assert**）。

#### 这节课你要搞懂什么

- 为什么做 AI Agent 特别需要自动化测试（改一行 Prompt 或代码，别把旧功能改坏）
- `pytest`（Python 最主流测试框架）怎么发现和运行测试、怎么写清晰的 AAA 结构
- 什么是 Mock（假替身），怎么用 `monkeypatch` 或 `unittest.mock.patch` 拦住真实付费 API / 邮件发送

#### 手把手讲解

写好测试通常遵循 **AAA 三步法**：**Arrange**（准备测试数据）→ **Act**（调用要测的函数）→ **Assert**（检查结果对不对）。

```python
# 保存为 test_agent_tools.py，命令行运行：pip install pytest ; pytest -v
from unittest.mock import patch
import pytest

def charge_and_reply(user: str, amount: int, pay_fn) -> str:
    """示例业务函数：先调外部扣款接口，成功后再返回提示。"""
    if amount <= 0:
        raise ValueError("金额必须大于 0")
    receipt = pay_fn(user, amount)  # 依赖注入：方便测试时塞假函数进来
    return f"已为 {user} 扣款 {amount} 元，单号 {receipt}"

def real_pay_api(user: str, amount: int) -> str:
    raise RuntimeError("测试绝不该真的连到银行接口扣钱！")

# 测试 1：用参数化一次测多组正常/边界输入
@pytest.mark.parametrize("amount", [0, -10])
def test_charge_rejects_invalid_amount(amount: int) -> None:
    with pytest.raises(ValueError, match="大于 0"):
        charge_and_reply("小李", amount, real_pay_api)

# 测试 2：把真实扣款接口换成 Mock（假替身），不花一分钱！
def test_charge_success_with_mock() -> None:
    with patch("__main__.real_pay_api", return_value="MOCK-001") as fake_pay:
        msg = charge_and_reply("小李", 99, fake_pay)
        assert "MOCK-001" in msg
        fake_pay.assert_called_once_with("小李", 99)  # 确认它确实被调用了 1 次且参数没传错
```

| 术语 | 作用 | 一句话记忆 |
| :--- | :--- | :--- |
| 单元测试（Unit Test） | 测一个独立函数或小模块 | 查单颗螺丝钉紧不紧，毫秒级跑完 |
| 集成测试（Integration Test） | 测几个模块连起来跑（如接口+数据库） | 查发动机和变速箱接上能不能转 |
| `fixture` | `pytest` 的公共准备道具（如临时数据库） | 每场测试开演前自动摆好布景，结束收拾 |
| `Mock` / `patch` | 临时换掉真实外部依赖（大模型/支付/发邮件） | 演习用道具枪，不真扣钱、不乱发短信 |

> **三平台提醒**：在 Windows / macOS / Linux 终端（已激活 `.venv`）里均统一用 `pytest -v` 运行当前目录所有 `test_*.py` 文件（注意文件名必须以 `test_` 开头，测试函数也必须以 `test_` 开头，`pytest` 才找得到）。另外，上面示例里直接运行 `pytest test_agent_tools.py` 时模块名是 `test_agent_tools`，所以实际项目里通常把业务放进 `app.py`、测试放进 `test_app.py`，写 `patch("app.real_pay_api", ...)` 最稳妥！

#### 本课新词白话卡

- **断言（`assert`）**：拍桌子下定论——“这里结果必须等于 X，不然立刻报错变红灯”。
- **`pytest`**：自动找 `test_*.py` 跑测试、把通过变绿、失败打印差异的工具。
- **Mock（模拟替身）**：顶替真实外部接口的“演员”，你说让它返回 `"MOCK-001"` 或抛超时错，它就照演。
- **依赖注入**：像上面把 `pay_fn` 当参数传进来，不用硬编码死绑在函数里，换假工具超轻松。
- **回归测试**：每次改完代码把旧测试全跑一遍，确保没“修好一个 Bug、踩出三个新 Bug”。

#### 新手最容易踩的坑

- **只测“正常好路径”，不测“坏输入”**：真实用户会传空字符串、负数、超长文本，大模型也会吐歪 JSON——专门测这些异常边界才值钱。
- **Mock 把自己被测的逻辑也替换掉了**：记住只 Mock **外部边界**（网络、LLM、支付、当前时间），不要 Mock 你自己要验证的计算逻辑，否则测试永远假绿灯。
- **跑测试依赖真实公网和真实 API Key**：既慢（一次几十秒）、又不稳定（断网就挂），还会悄悄烧钱。

#### 动笔小练习 & 参考思路

**练习**：把 `charge_and_reply` 拆分到 `billing.py`，在 `test_billing.py` 里用 `pytest` 的 `monkeypatch.setattr` 或普通 `lambda` 假函数写 3 个测试：① 正常扣款 50 元；② 金额 `-1` 报 `ValueError`；③ 假扣款接口抛出 `TimeoutError` 时确认异常不会被静默吞掉。
**参考思路**：`fake_pay = lambda u, a: "TEST-99"` 是最简单的手动替身；测超时时写 `def broken_pay(u, a): raise TimeoutError("boom")`，配合 `with pytest.raises(TimeoutError):` 验证即可。

---

### 第 16 课：数据结构与快慢直觉（数组、哈希表、队列、栈、树、图与复杂度） `【首份工作必学】`

> **一句话记住它**：数据结构是“怎么摆东西”，时间复杂度是“数据变多 100 倍后，你会慢 1 倍还是慢 1 万倍”。
> **生活打个比方**：找一本书，挨个翻书架（数组遍历，`O(n)`）书多就翻到手软；看书架索引标签直接拿（哈希表/字典，`O(1)`）书再多也是一伸手就拿到；排队买奶茶是队列（先进先出），叠盘子是栈（后放先拿）。

#### 这节课你要搞懂什么

- 6 个高频数据结构的直观画面，以及它们在 Python / AI Agent 里的真实用途
- 不背数学公式，只凭直觉看懂 `O(1)`、`O(log n)`、`O(n)`、`O(n²)` 谁快谁慢
- 为什么“把 `list` 换成 `set` 或 `dict`”常常能让代码瞬间快几百倍

#### 手把手讲解

```text
数组/列表 list :  [A][B][C][D]         按编号秒拿，但从头挨个找慢 O(n)
哈希表 dict/set:  "小李" -> 抽屉#42     按名字一伸手就拿 O(1)（最常用的提速神器！）
队列 queue     :  进 -> [C][B][A] -> 出 先进先出 (FIFO)，比如排队处理的任务
栈 stack       :  进出都在顶 [A][B][C]  后进先出 (LIFO)，比如撤销 Ctrl+Z、函数调用
树 tree        :  根 -> 枝 -> 叶        层级目录、网页 DOM、数据库 B+ 树索引
图 graph       :  节点之间任意连线      知识图谱、社交关系、Agent 工作流(DAG/LangGraph)
```

| 复杂度（大 O 记号） | 数据量从 100 涨到 10000（×100） | 白话速度感受 | 常见动作 |
| :--- | :--- | :--- | :--- |
| `O(1)` | 还是 1 次 | **闪电秒查** | `dict[key]`、`key in my_set` |
| `O(log n)` | 仅多约 7 次 | 几乎无感 | 在排好序的数组里二分查找、查数据库索引 |
| `O(n)` | 慢 100 倍 | 还能接受 | 单层 `for` 循环、`x in my_list` |
| `O(n log n)` | 慢约 150 倍 | 挺快 | Python 内置 `sorted()` 排序 |
| `O(n²)` | **慢 10000 倍！** | 数据一多直接卡死 | 两层 `for` 循环互相逐个比对 |

亲眼看一次 `list` 和 `set` 查找速度的天壤之别（直接运行即可）：

```python
import time
from collections import deque

# 1. 造 5 万个黑名单 ID，分别放 list 和 set 里查 5000 次
ids_list = [f"user_{i}" for i in range(50_000)]
ids_set = set(ids_list)
targets = [f"user_{i}" for i in range(45_000, 50_000)]

t0 = time.perf_counter()
_ = sum(1 for x in targets if x in ids_list)  # O(n * m) 每次从头翻
t1 = time.perf_counter()
_ = sum(1 for x in targets if x in ids_set)   # O(m) 每次哈希秒查
t2 = time.perf_counter()
print(f"list 查找: {(t1 - t0)*1000:.1f} ms | set 查找: {(t2 - t1)*1000:.2f} ms")

# 2. 做队列务必用 deque，头部弹出是 O(1)，比 list.pop(0) 快得多
q = deque(["任务1", "任务2", "任务3"])
q.append("任务4")
print("最先出队:", q.popleft())  # 任务1
```

#### 本课新词白话卡

- **时间复杂度（Big-O）**：衡量“数据变大时，步数增长趋势”的尺子，看最坏情况的大头，忽略小常数。
- **哈希表（Hash Table）**：Python 里的 `dict` 和 `set`，靠“算名字位置”实现近乎 `O(1)` 查找。
- **队列（FIFO） / 栈（LIFO）**：排队先来先走叫队列；叠盘子最后放的最先拿叫栈。
- **树 / 图**：树有唯一“老祖宗”且不打圈（像文件夹）；图允许节点之间自由连线，常用来画 AI Agent 的状态流转图。

#### 新手最容易踩的坑

- **在 `for` 循环里反复写 `if item in big_list:`**：外层循环 `n` 次、内层列表扫描 `n` 次，悄悄写出 `O(n²)` 卡死线上服务。提前 `big_set = set(big_list)` 就变 `O(n)` 了！
- **拿 `list` 当队列反复 `list.pop(0)`**：每次抽掉第 0 个，后面所有元素都要往前挪一格，是 `O(n)`；改用 `collections.deque` 的 `popleft()`。
- **过早过度优化**：数据只有 10 条时怎么写都一样快，先把代码写清晰；遇到大列表循环查找、嵌套比对时再亮出复杂度直觉。

#### 动笔小练习 & 参考思路

**练习**：给你两个包含 10000 个用户 ID 的列表 `old_users` 和 `new_users`，找出“既在旧列表又在新列表里”的交集用户，先想一想两层 `for` 循环多慢，再写出 `O(n)` 版本。
**参考思路**：`common = set(old_users) & set(new_users)`（或者先转 `old_set = set(old_users)` 再 `[u for u in new_users if u in old_set]`），只需扫一遍即可，又快又保留清晰语义。

---

### 第 17 课：SQL 入门（查公司表格的万能语言：JOIN 与统计） `【首份工作必学】`

> **一句话记住它**：SQL 就是跟数据库说话的“超级筛选器”，你只要描述“想要哪几列、按啥条件过滤、把哪两张表拼起来、怎么分组统计”，它自己去找最快路径。
> **生活打个比方**：把公司数据想成一摞互相关联的 Excel 工作表——“员工表”存姓名，“订单表”存谁买了啥。SQL 就是既不用你手动点筛选、也不用害怕卡死的超级透视表语言。

#### 这节课你要搞懂什么

- 用 SQL 增删改查（CRUD）：`SELECT`、`INSERT`、`UPDATE`、`DELETE`
- 过滤、排序、限制条数：`WHERE`、`ORDER BY`、`LIMIT`
- 把两张表拼在一起查：`INNER JOIN` 和 `LEFT JOIN` 的关键区别
- 做老板最爱的汇总统计：`GROUP BY`、`COUNT`、`SUM`、`AVG` 和 `HAVING`

#### 手把手讲解

```text
users (用户表)                  orders (订单表)
+----+------+                  +-----+---------+--------+
| id | name | <--- 1 对 多 ---> | id  | user_id | amount |
+----+------+                  +-----+---------+--------+
|  1 | 小李 |                  | 101 |    1    |   100  |
|  2 | 小王 |                  | 102 |    1    |    50  |
+----+------+                  +-----+---------+--------+
(小王还没下过单！)
```

看清 `INNER JOIN` 和 `LEFT JOIN` 的差别：
- `INNER JOIN` 只保留**两边都匹配得上**的行（查出小李的 2 笔订单，小王**看不见**）。
- `LEFT JOIN` **保住左边表的全部人**，右边没订单就填 `NULL`（小王也会出现，订单金额显示 `0`/`NULL`）。

直接用 Python 内置的 `sqlite3` 就能零安装跑完所有 SQL 练习（不用装 MySQL/PostgreSQL！）：

```python
import sqlite3

conn = sqlite3.connect(":memory:")  # 在内存里开一个临时数据库
cur = conn.cursor()

# 建表 + 插入数据 (C: Create)
cur.executescript("""
CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, amount INTEGER);
INSERT INTO users VALUES (1, '小李', '上海'), (2, '小王', '北京'), (3, '小张', '上海');
INSERT INTO orders VALUES (101, 1, 100), (102, 1, 50), (103, 3, 200);
""")

# 1. LEFT JOIN + 分组统计每位用户的下单次数和总金额（COALESCE 把 NULL 变成 0）
sql_stats = """
SELECT u.name,
       COUNT(o.id) AS order_count,
       COALESCE(SUM(o.amount), 0) AS total_amount
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.name
HAVING total_amount >= 0
ORDER BY total_amount DESC
LIMIT 10;
"""
print("每位用户消费:", cur.execute(sql_stats).fetchall())
# [('小张', 1, 200), ('小李', 2, 150), ('小王', 0, 0)]

# 2. 更新和删除 (U / D) —— 永远先写 WHERE！
cur.execute("UPDATE users SET city = ? WHERE id = ?", ("杭州", 2))
conn.commit()
print("更新后小王:", cur.execute("SELECT * FROM users WHERE id = 2").fetchall())
```

记忆口诀：**`WHERE` 是在分组前筛单行，`HAVING` 是在 `GROUP BY` 分组汇总后筛统计结果**（比如只看“总消费 > 100 的用户”）。

#### 本课新词白话卡

- **关系型数据库（RDBMS）**：按“二维表格 + 表间关系”存数据的库，常见有 SQLite（本地轻量）、PostgreSQL、MySQL。
- **主键（Primary Key）**：每张表里唯一标识一行的身份证号（如 `users.id`）。
- **JOIN**：按共同编号（如 `u.id = o.user_id`）把两张表横着拼到一起。
- **`GROUP BY` / 聚合函数**：把同组行折成一行汇总，常用 `COUNT`（计数）、`SUM`（求和）、`AVG`（平均）。
- **`NULL`**：表示“不知道/没有值”，不是 `0` 也不是空字符串 `""`；判断空值必须用 `IS NULL` 而非 `= NULL`。

#### 新手最容易踩的坑

- **`UPDATE` 或 `DELETE` 忘了写 `WHERE`**：一回车，整张生产表的几万条记录全被改掉或清空！**习惯**：改删之前先用相同的 `WHERE` 写一句 `SELECT *` 看一眼影响哪几行。
- **线上乱写 `SELECT *` 不加 `LIMIT`**：一张几百万行的日志表直接拉爆网络和内存；查排查数据时养成随手加 `LIMIT 20` 的好习惯。
- **写 `WHERE x = NULL`**：在 SQL 里任何值跟 `NULL` 用 `=` 比结果都不是真，必须写 `WHERE x IS NULL` 或 `IS NOT NULL`。

#### 动笔小练习 & 参考思路

**练习**：在上面的内存数据库表结构里，写一条 SQL 查出“来自上海、且总消费超过 160 元的用户姓名和总消费”。
**参考思路**：`SELECT u.name, SUM(o.amount) AS total FROM users u INNER JOIN orders o ON u.id = o.user_id WHERE u.city = '上海' GROUP BY u.id, u.name HAVING SUM(o.amount) > 160;` —— 结果只会返回 `('小张', 200)`。

---

### 第 18 课：数据库设计、索引、事务与 SQL 注入防护 `【首份工作必学】`

> **一句话记住它**：建表靠主外键少存重复废话，查快靠索引，转账不丢钱靠事务，防黑客靠参数化查询绝不拼接 SQL 字符串。
> **生活打个比方**：索引像字典开头的拼音目录（不用从第 1 页翻到第 800 页）；事务像银行柜台转账——“A 扣 100”和“B 加 100”捆成一包，要么全办成，要么全当没发生；SQL 注入就像有人在快递备注里夹纸条冒充管理员命令。

#### 这节课你要搞懂什么

- 建表设计三原则（范式直觉）：为什么不把用户信息在每张订单里复制一遍，主外键和唯一约束的作用
- 索引（Index）为什么能加速查询，以及为什么不能给每一列都建索引
- 事务（Transaction）和 ACID 四特性（原子性/一致性/隔离性/持久性）白话理解
- **高危红线**：什么是 SQL 注入，为什么 `?` 占位符能彻底堵死它

#### 手把手讲解

```text
错误拼接 SQL（黑客输入: ' OR '1'='1 ）:
  "SELECT * FROM users WHERE name = '" + user_input + "'"
  实际变成: SELECT * FROM users WHERE name = '' OR '1'='1'   --> 整张用户表被拖走！

正确参数化查询（占位符 ? / :name）:
  cur.execute("SELECT * FROM users WHERE name = ?", (user_input,))
  数据库把 user_input 严格当成“纯文字人名”，绝不会当成 SQL 命令执行！
```

下面用 `sqlite3` 演示**索引**、**外键约束**、**事务回滚（Rollback）**和**防注入查询**：

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("PRAGMA foreign_keys = ON;")  # SQLite 默认需手动打开外键检查
conn.executescript("""
CREATE TABLE accounts (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, balance INTEGER NOT NULL);
CREATE TABLE logs (id INTEGER PRIMARY KEY, account_id INTEGER NOT NULL, delta INTEGER,
                   FOREIGN KEY (account_id) REFERENCES accounts(id));
-- 给高频查询字段建索引，加速 WHERE name = ? 查找
CREATE INDEX idx_logs_account_id ON logs(account_id);
INSERT INTO accounts VALUES (1, '小李', 100), (2, '小王', 50);
""")

def transfer(from_id: int, to_id: int, amount: int) -> None:
    try:
        # SQLite/DB 库里一组修改捆成同一个事务，出任何错全部撤回！
        conn.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, from_id))
        if amount > 80:
            raise RuntimeError("模拟中途停电/余额校验失败")
        conn.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, to_id))
        conn.commit()  # 全部成功才正式落盘
    except Exception as exc:
        conn.rollback()  # 撤回前面已经扣掉的钱，保证账平！
        print("转账已回滚:", exc)

transfer(1, 2, 100)
print("回滚后余额:", conn.execute("SELECT name, balance FROM accounts").fetchall())
# [('小李', 100), ('小王', 50)]  一分钱没丢！

# 防 SQL 注入演示：恶意输入查不出任何数据
evil = "' OR '1'='1"
print("安全查询结果:", conn.execute("SELECT name FROM accounts WHERE name = ?", (evil,)).fetchall())
```

| 特性 / 概念 | 一句话白话 | 对你写代码的影响 |
| :--- | :--- | :--- |
| 外键（Foreign Key） | 订单里的 `user_id` 必须真实存在于 `users` 表 | 防止出现“找不到主人的幽灵订单” |
| 索引（Index） | 按某列排序好的快速目录 | 查得飞快，但每次写入/修改都要顺带维护目录，所以**只给高频查/关联列建** |
| 事务（ACID） | 原子（全成/全撤）、一致（规则不破）、隔离（互不干扰）、持久（提交不丢） | 扣钱+记账、创建订单+减库存必须放同一事务 |
| 参数化查询 | SQL 骨架和用户输入分两个通道传 | 彻底免疫 SQL 注入攻击 |

#### 本课新词白话卡

- **范式（Normalization）**：少重复存同一份数据的设计直觉，比如用户手机号只放 `users` 表，别抄到 100 张订单里（否则改手机号要改 100 处）。
- **索引（Index）**：数据库的“目录”，常见底层是 B+ 树，把 `O(n)` 全表扫描降到 `O(log n)`。
- **事务（Transaction）**：打包在一起的 SQL 操作组，靠 `COMMIT`（确认）和 `ROLLBACK`（撤销）保命。
- **SQL 注入**：黑客利用字符串拼接把恶意指令混进 SQL 的严重安全漏洞。

#### 新手最容易踩的坑

- **用 f-string 拼 SQL**：哪怕是 `f"SELECT ... WHERE id = {user_id}"` 这种“看起来简单”的写法也不行！永远使用参数化占位符（SQLite 用 `?`，PostgreSQL/SQLAlchemy 用 `:param` 或 `%s`）。
- **给每张表的每一列都加索引**：查询虽然不一定更快，写入和占磁盘会越来越慢。通常给主键、外键、高频 `WHERE`/`ORDER BY` 的列建索引。
- **忘了 `commit()` 或 `rollback()`**：改完数据不 `commit()`，程序一关修改全蒸发；中途异常不 `rollback()`，连接卡在脏状态。

#### 动笔小练习 & 参考思路

**练习**：在 `transfer()` 里改成真正的原子扣款保护：`UPDATE accounts SET balance = balance - ? WHERE id = ? AND balance >= ?`，检查 `cur.rowcount == 1`；如果 `rowcount == 0` 就抛异常并 `rollback()`，验证余额 100 元时转 120 元会安全失败且双方余额不变。
**参考思路**：用 SQLite 执行 `cur = conn.execute(...)` 后判断 `if cur.rowcount != 1: raise ValueError("余额不足")`，这是线上防超卖/防透支最稳的写法之一。

---

### 第 19 课：ORM 与表格处理（SQLAlchemy、Alembic 表升级与 Pandas 读写 Excel） `【首份工作必学】`

> **一句话记住它**：ORM 让你用熟悉的 Python 对象读写数据库表；Alembic 是数据库表结构的“存档升级器”；Pandas 是 Python 里的“全自动超级 Excel”，几行代码洗完十万行报表。
> **生活打个比方**：直接写 SQL 像亲自去仓库搬箱子，ORM（SQLAlchemy）像叫个懂 Python 的管家替你搬；以后仓库要加个新货架（加一列字段），Alembic 会记好升级说明书，随时能升能退；Pandas 则是把成摞纸质表格一秒摊开批量算总账的大师。

#### 这节课你要搞懂什么

- 用 SQLAlchemy 2.0（现代 Python ORM 标准写法）建模型、插数据、查数据，且天然防 SQL 注入
- 为什么线上改表结构不能直接删库重建，Alembic（数据库迁移工具）解决什么痛点
- 用 `pandas` 读取、筛选、清洗、汇总并导出 CSV/Excel（顺便提醒做 AI 报表时的实用套路）

#### 手把手讲解

先在已激活 `.venv` 的终端里安装所需包（Windows / macOS / Linux 统一运行：`pip install sqlalchemy alembic pandas openpyxl`）。注意 **SQLAlchemy 2.0** 推荐 `DeclarativeBase` + `Mapped` 类型标注 + `select()` 查询风格：

```python
from sqlalchemy import String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

# 1. 定义表结构 = 定义一个普通 Python 类
class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    city: Mapped[str] = mapped_column(String(50))

# 2. 连接内存 SQLite（换成 sqlite:///demo.db 就会生成真实文件，也可换 PostgreSQL）
engine = create_engine("sqlite:///:memory:", echo=False)
Base.metadata.create_all(engine)

# 3. 用 Session 管事务：自动参数化防注入，用完自动关闭
with Session(engine) as session:
    session.add_all([User(name="小李", city="上海"), User(name="小王", city="北京")])
    session.commit()

    stmt = select(User).where(User.city == "上海")
    sh_users = session.scalars(stmt).all()
    print("上海用户:", [(u.id, u.name) for u in sh_users])
```

**表结构怎么安全升级（Alembic 最小工作流）**：上线后想给 `users` 加个 `email` 列，**千万别删库重来**！Alembic 会把每次表改动变成可版本控制（能用 Git 管）的 Python 脚本：

```bash
alembic init migrations                        # 1. 初始化迁移目录（只需做一次）
alembic revision --autogenerate -m "add email" # 2. 自动对比模型变化生成升级脚本
alembic upgrade head                           # 3. 执行升级到最新版（回退用 downgrade -1）
```

**用 Pandas 清洗与汇总表格**：拿到老板扔过来的订单 CSV/Excel，三五步搞定筛选、分组和导出：

```python
import pandas as pd

df = pd.DataFrame([
    {"user": "小李", "city": "上海", "amount": 100},
    {"user": "小李", "city": "上海", "amount": 50},
    {"user": "小王", "city": "北京", "amount": None},  # 模拟缺失值
])
df["amount"] = df["amount"].fillna(0)  # 缺失金额补 0
summary = df.groupby("city", as_index=False)["amount"].sum()
print(summary)
# 导出 Excel/CSV（实际使用记得加 index=False，免得多出一列 0,1,2 行号）
summary.to_csv("city_sales.csv", index=False, encoding="utf-8-sig")
# 读取真实文件：pd.read_excel("orders.xlsx") / pd.read_csv("city_sales.csv")
```

> **Windows Excel 中文贴士**：导出 CSV 给 Windows Excel 双击打开时，用 `encoding="utf-8-sig"`（带 BOM 的 UTF-8），中文就不会变成乱码火星文！

#### 本课新词白话卡

- **ORM（对象关系映射）**：让数据库“表”对应 Python“类”，“行”对应“对象”，读写像操作普通变量一样。
- **SQLAlchemy 2.0**：Python 界最稳的 ORM，新版推荐 `Mapped` + `select()` 写法，类型提示友好。
- **Alembic（数据库迁移）**：像 Git 管理代码一样，按步骤记录数据库“加列、改列、加索引”的升级工具。
- **Pandas / DataFrame**：Python 表格分析王者，`DataFrame` 就是内存里带列名和索引的超级二维表。
- **`encoding="utf-8-sig"`**：专门照顾 Windows 版 Excel 的带签字 UTF-8 编码，避免中文乱码。

#### 新手最容易踩的坑

- **只用 ORM 不懂背后 SQL（N+1 查询问题）**：在 `for user in users:` 循环里顺手访问关联的 `user.orders`，如果没预加载，100 个用户会悄悄发 101 条 SQL 把库打慢。写完重要接口把 `echo=True` 打开看一眼到底发了几条 SQL！
- **拿 `Base.metadata.create_all()` 当上线升级工具**：它**只会创建还不存在的新表**，不会帮你给已有的线上表加上新字段！加字段必须走 Alembic。
- **用 Pandas 写 `for` 循环一行行改表**：十万行能慢几十秒，改用整列向量化操作（如 `df["amount"] * 0.9`、`df.fillna(0)`）几毫秒搞定。

#### 动笔小练习 & 参考思路

**练习**：在上面的 SQLAlchemy 模型里新增一个可选字段 `email: Mapped[str | None] = mapped_column(String(100), nullable=True)`，插入一条带邮箱和一条不带邮箱的用户记录，再把查询结果转成 Pandas `DataFrame` 并用 `fillna("未填写")` 导出为 `users.csv`。
**参考思路**：`pd.DataFrame([{"name": u.name, "city": u.city, "email": u.email} for u in session.scalars(select(User)).all()])`，然后 `df["email"] = df["email"].fillna("未填写")` 再 `to_csv("users.csv", index=False, encoding="utf-8-sig")`。

---

#### 本阶段过关自检清单

- [ ] 我能说出 `200`/`400`/`401`/`403`/`404`/`429`/`500` 分别代表谁的锅，并知道绝不能把 API Key 写死提交到 Git。
- [ ] 我能用白话讲清 DNS、HTTPS、SSE 流式输出和 WebSocket 的分工，并用 `httpx` 解析 `data: ...` SSE 行。
- [ ] 我能写出查日志（`tail -f`/`grep`）、找文件（`find`）、查端口（`ss`）、改权限（`chmod 600`/`+x`）的高频 Linux 命令。
- [ ] 我能分清进程、线程、协程的适用场景，知道不加锁改共享数据会撞车。
- [ ] 我能写出带 `asyncio.gather`、`Semaphore`、`timeout` 和指数退避重试的 Python 异步脚本，且不混入阻塞 `time.sleep`。
- [ ] 我能用 `pytest` 写出正常/边界测试，并用 Mock 拦住真实付费 API 防止真扣钱。
- [ ] 我能说出为什么在循环里查 `set`/`dict`（`O(1)`）比查 `list`（`O(n)`）快得多，以及队列该用 `deque`。
- [ ] 我能用 `LEFT JOIN`、`GROUP BY`、`HAVING`、`ORDER BY`、`LIMIT` 写出常见业务统计 SQL。
- [ ] 我知道给高频列建索引、用事务 `commit`/`rollback` 保账平，并且永远使用参数化查询防 SQL 注入。
- [ ] 我能用 SQLAlchemy 2.0 建表读写、说出 Alembic 解决什么问题，并用 Pandas 清洗表格导出不乱码的 CSV/Excel。
