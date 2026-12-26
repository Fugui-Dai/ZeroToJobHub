# -*- coding: utf-8 -*-
"""Hands-on Companion Pack: Error Rescue Card, Env Setup, Milestone Reference Code, Interview Q&A Bank."""

ERROR_RESCUE = [
    {
        "code": "SyntaxError: Cannot use import statement outside a module",
        "scene": "运行包含 `import ... from` 的 `.js` 文件时",
        "cause": "Node.js 默认按旧规范（CommonJS `require`）解析 `.js` 文件，没开启 ES Modules。",
        "fix": [
            "在项目根目录的 `package.json` 里加上 `\"type\": \"module\"`（没有就先跑 `npm init -y`）。",
            "或者把文件后缀从 `.js` 改成 `.mjs` 直接运行。",
            "排查确认：如果项目确实是老 CommonJS 项目，改用 `const x = require('...')`。",
        ],
    },
    {
        "code": "Error: listen EADDRINUSE: address already in use :::3000",
        "scene": "启动 Express / NestJS / 原生 HTTP 服务器时",
        "cause": "端口 `3000` 已经被另一个没关掉的 Node 进程（或别的软件）占用了。",
        "fix": [
            "先检查别的终端窗口是不是还开着上次的 `node` 服务，按 `Ctrl + C` 关掉。",
            "Windows 查占用并结束：`netstat -ano | findstr :3000` 看末尾 PID，再 `taskkill /PID <PID> /F`。",
            "macOS / Linux 查占用：`lsof -i :3000`（部分 Linux 也可用 `ss -tulpn | grep :3000`）看 PID，再 `kill -9 <PID>`；或临时改端口如 `3001`。",
        ],
    },
    {
        "code": "Cannot find module 'xxx' / ERR_MODULE_NOT_FOUND",
        "scene": "引入第三方包或自己拆分的本地文件时",
        "cause": "要么没装这个 npm 包，要么本地相对路径拼错了（ESM 下还经常漏了 `.js` 后缀！）。",
        "fix": [
            "第三方包：先 `npm install xxx`（确认终端当前目录就在有 `package.json` 的文件夹里！）。",
            "本地文件：ES Modules 引入本地 JS 必须带扩展名，写成 `import { add } from './math.js'`。",
            "核对大小写：Mac/Windows 有时不敏感，但 Linux 服务器严格区分 `User.js` 和 `user.js`！",
        ],
    },
    {
        "code": "ReferenceError: xxx is not defined",
        "scene": "运行 JS / TS 代码时",
        "cause": "变量名拼错、还没声明就先用了、或者它定义在另一个函数作用域里外面摸不到。",
        "fix": [
            "看报错行号，逐字母核对拼写与大小写（`userName` ≠ `username`）。",
            "检查变量是不是写在了 `if`/`for`/函数内部（`let`/`const` 只在花括号块内有效）。",
            "如果是 Node/浏览器特有对象（如在 Node 里用了 `document`/`window`），确认代码运行环境是否正确。",
        ],
    },
    {
        "code": "TypeError: Cannot read properties of undefined (reading 'xxx')",
        "scene": "读 `user.profile.name` 或 `res.data.list` 时（JS 第一高频报错！）",
        "cause": "点号前面那个东西是 `undefined` 或 `null`（比如接口没查到数据、路径拼错、异步还没返回）。",
        "fix": [
            "在报错行前加 `console.log(变量)`，亲眼看点号左边到底是什么。",
            "用可选链 `?.` 安全访问（如 `user?.profile?.name`），并先做空值判断 `if (!user) return;`。",
            "如果是调异步函数漏写了 `await`，拿到的是 `Promise` 而不是结果，补上 `await`！",
        ],
    },
    {
        "code": "TypeError: xxx is not a function",
        "scene": "调用某个函数或数组方法时",
        "cause": "你当成函数调用的东西其实是 `undefined`、对象、数字或字符串（常见于导错 `export default` vs `{ named }`）。",
        "fix": [
            "检查 `import` 花括号：`export const fn` 必须用 `import { fn }`；`export default fn` 才不用花括号。",
            "确认对象类型：例如对非数组调用 `.map()` 也会报这个错，用 `Array.isArray(x)` 确认。",
            "检查是否忘了传参数导致 `callback` 为 `undefined`。",
        ],
    },
    {
        "code": "PowerShell: 无法加载文件 ... 因为在此系统上禁止运行脚本",
        "scene": "Windows 上首次运行 `npm` / `pnpm` / `npx` 时",
        "cause": "Windows PowerShell 默认安全策略阻止执行 `.ps1` 脚本文件。",
        "fix": [
            "推荐稳妥做法（只放开当前用户本地脚本）：以普通用户打开 PowerShell 执行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`，输入 `Y` 回车。",
            "不想改策略时，可在终端里改用 `cmd`（命令提示符）或 Git Bash，或者输入 `npm.cmd -v`。",
            "注意：不要随便关闭系统防病毒或改成 Unrestricted。",
        ],
    },
    {
        "code": "Error: connect ECONNREFUSED 127.0.0.1:5432 / 6379",
        "scene": "Node.js 连接 PostgreSQL、MySQL 或 Redis 时",
        "cause": "目标数据库/缓存服务压根没启动，或者端口号、IP 地址写错了。",
        "fix": [
            "确认 Docker 容器或本地数据库服务已经启动（`docker ps` 看是不是 `Up` 状态）。",
            "核对 `.env` 里的端口：PostgreSQL 默认 `5432`、MySQL `3306`、Redis `6379`。",
            "如果 Node 也在 Docker 容器里跑，连别的容器要用容器服务名（如 `postgres:5432`）而不是 `127.0.0.1`！",
        ],
    },
    {
        "code": "Access to fetch at '...' has been blocked by CORS policy",
        "scene": "浏览器前端（如 5173）请求后端（如 3000）时",
        "cause": "浏览器的同源安全策略拦住了跨协议/域名/端口请求，后端没明确返回放行响应头。",
        "fix": [
            "本地开发最省事：在 `vite.config.ts` 里配置 `server.proxy` 把 `/api` 转发到后端。",
            "后端放行：Express 装 `cors` 中间件（`app.use(cors({ origin: 'http://localhost:5173', credentials: true }))`）；NestJS 用 `app.enableCors(...)`。",
            "带 Cookie 时注意：`origin` 不能写通配符 `*`，必须写具体前端域名！",
        ],
    },
    {
        "code": "HTTP 401 Unauthorized vs 403 Forbidden",
        "scene": "调用需要登录或权限的后端接口时",
        "cause": "`401` 是“没登录/Token 过期或无效”；`403` 是“知道你是谁了，但你权限不够”。",
        "fix": [
            "401：打开 F12 Network 检查请求头有没有 `Authorization: Bearer <token>`，确认 Token 没过期、后端密钥前后一致。",
            "403：检查当前用户的 `role` 角色字段以及 Guard/中间件里的权限判断逻辑。",
            "前端拦截器约定：遇到 401 走无感刷新或跳转登录页，遇到 403 提示“无权限访问”。",
        ],
    },
    {
        "code": "UnhandledPromiseRejection / 异步报错没被 try/catch 接住",
        "scene": "异步数据库查询或 fetch 失败时",
        "cause": "调用 Promise 没写 `await` 或 `.catch()`，报错直接逃出 `try/catch` 甚至让进程崩溃。",
        "fix": [
            "确认函数前有 `async`、调用 Promise 前有 `await`。",
            "用 `Promise.all` 时外层一定包 `try/catch`；不希望一个失败拖垮全部就改用 `Promise.allSettled`。",
            "Express 4 老版本不会自动捕获 async 路由异常（升级 Express 5 或用包装函数传给 `next(err)`）。",
        ],
    },
    {
        "code": "git push 被拒绝（rejected - non-fast-forward / Permission denied）",
        "scene": "往 GitHub 推送代码时",
        "cause": "远程仓库有你本地没有的新提交（比如在网页改过 README），或者没配好 Token/SSH 密钥。",
        "fix": [
            "若提示 non-fast-forward：先执行 `git pull --rebase` 把远程新提交拉下来，解决完冲突再 `git push`。",
            "若提示 Permission denied (publickey)：检查 GitHub 是否已添加本机 SSH 公钥（详见环境配置指南）。",
            "若误把 `node_modules` 或 `.env` 提交进去了：立刻移出跟踪并加到 `.gitignore`（密钥已泄露要马上去平台作废重置！）。",
        ],
    },
    {
        "code": "npm ERR! code ERESOLVE unable to resolve dependency tree",
        "scene": "安装某个老包或 React 新版本配套插件时",
        "cause": "两个包对某个共同依赖（peerDependency，如 React 18 vs 19）要求版本冲突。",
        "fix": [
            "先读报错里写明的冲突双方版本号，优先升级老包或对齐框架版本。",
            "确认安全且急着测试时，可用 `npm install --legacy-peer-deps` 临时绕过（长期项目建议根治版本匹配）。",
            "避免混用 `npm`、`yarn`、`pnpm` 产生多个锁文件，一个项目只用一种包管理器！",
        ],
    },
    {
        "code": "中文变乱码（如 `浣犲ソ` 或 `<Buffer e4 bd a0>`）",
        "scene": "读写文件、HTTP 响应或 MySQL 存中文/Emoji 时",
        "cause": "读取时没指定 `utf-8` 编码，响应头漏写 `charset=utf-8`，或数据库用了旧编码。",
        "fix": [
            "`readFile(path, 'utf-8')` 显式传入编码参数。",
            "原生 HTTP 响应头加上 `Content-Type: application/json; charset=utf-8`（或 `text/plain; charset=utf-8`）。",
            "MySQL 建库建表统一指定 `CHARACTER SET utf8mb4`（支持中文与 Emoji）。",
        ],
    },
    {
        "code": "SyntaxError: Unexpected token '<' in JSON at position 0",
        "scene": "前端调用 `await res.json()` 时",
        "cause": "你以为后端回了 JSON，其实后端回了 HTML 报错页（比如 404/500 页面开头是 `<!DOCTYPE html>`）！",
        "fix": [
            "打开浏览器 F12 -> Network -> 点开失败的请求 -> 看 **Response** 标签里到底返回了什么。",
            "检查请求 URL 有没有拼错路径、少写 `/api` 前缀、或者后端代理没生效。",
            "先判断 `if (!res.ok)` 再 `res.json()`，避免把错误 HTML 硬当 JSON 解析。",
        ],
    },
    {
        "code": "Error: EACCES: permission denied / Permission denied (macOS / Linux)",
        "scene": "macOS 或 Linux 上运行 `npm install -g`、执行脚本或 `docker ps` 时",
        "cause": "普通用户对系统全局目录、脚本执行位或 Docker socket 没有权限。",
        "fix": [
            "`npm install -g` 报错：**不要盲目加 `sudo`！** 改用 `nvm` / `fnm` 安装 Node.js（装在自己家目录下，无需 root 权限）。",
            "自己写的 `.sh` 脚本报 Permission denied：先给可执行权限 `chmod +x script.sh` 再运行 `./script.sh`。",
            "Linux 跑 `docker ps` 报权限不足：执行 `sudo usermod -aG docker $USER`，重新登录终端即可免 `sudo`。",
        ],
    },
]

ENV_SETUP = [
    {
        "title": "1. 本机基础软件检查（Windows / macOS / Linux）",
        "desc": "先用 5 分钟把干活工具对齐，避免后面每一步都在环境上卡死。",
        "steps": [
            "**Node.js**：安装 **LTS 稳定版**；多版本切换推荐 **Windows** 用 `nvm-windows`（或 `fnm`），**macOS / Linux** 用 `nvm`（或 `fnm`）。（注：当前本机已装好 `v24.15.0`！）",
            "**VS Code**：三端均可从官网免费安装（Linux 可选 `.deb` / `.rpm` 或 Snap），扩展商店搜 **Chinese (Simplified)** 可切换中文界面。",
            "**Git**：**Windows** 用官方安装包一路默认勾选（含 Git Bash）；**macOS** 终端跑 `xcode-select --install` 或 `brew install git`；**Linux** 用 `sudo apt install git`（Ubuntu/Debian）或 `sudo dnf install git`（Fedora）。",
            "**Docker（阶段五以后再装）**：**Windows / macOS** 装 Docker Desktop（Windows 推荐开启 WSL2 后端）；**Linux** 直接装 **Docker Engine + Compose 插件**，无需桌面版更省内存！",
        ],
        "code_title": "三端通用一键体检命令",
        "code_lang": "bash",
        "code": "node -v          # 应显示版本号，如 v24.15.0\nnpm -v           # 应显示 npm 版本\ngit --version    # 应显示 git 版本\ncode --version   # 能显示则说明 VS Code 命令行已就绪",
    },
    {
        "title": "2. Windows 必做的 3 个避坑设置",
        "desc": "Windows 新手 50% 的莫名报错，其实都是这 3 个默认设置惹的祸！",
        "steps": [
            "**显示文件后缀名**：打开文件资源管理器 → 顶部“查看” → “显示” → 勾选 **文件扩展名**（防止误把 `app.js` 存成 `app.js.txt`）。",
            "**项目文件夹避开中文和空格**：建一个纯英文短路径，如 `D:\\code\\learn-node` 或 `C:\\dev\\learn-node`；不要放桌面、微信接收文件夹或含中文/括号的路径里。",
            "**PowerShell 脚本权限**（若跑 `npm`/`pnpm` 报“禁止运行脚本”）：运行下方命令仅对当前用户安全放开（进阶也推荐装 **WSL2 + Ubuntu** 贴近线上 Linux 环境）。",
        ],
        "code_title": "Windows 安全放行 npm/pnpm 脚本 + 安装 pnpm",
        "code_lang": "powershell",
        "code": "Set-ExecutionPolicy -Scope CurrentUser RemoteSigned\nnpm install -g pnpm\npnpm -v",
    },
    {
        "title": "3. macOS（Mac）必做的 3 个避坑设置",
        "desc": "Apple Silicon（M1~M4）和 Intel Mac 通用，配置好后开发体验极丝滑。",
        "steps": [
            "**显示文件扩展名**：打开访达（Finder）→ 菜单栏“设置” → “高级” → 勾选 **显示所有文件扩展名**；在文件夹里按 `Cmd + Shift + .` 可显示/隐藏 `.env`、`.git` 等隐藏文件。",
            "**安装 Homebrew + `code` 命令**：Homebrew 是 Mac 必备包管家；在 VS Code 按 `Cmd + Shift + P`，搜 `Shell Command: Install 'code' command in PATH`，之后才能在终端敲 `code .`。",
            "**默认 `zsh` 与免 `sudo` 原则**：现代 Mac 默认终端是 `zsh`（环境变量配置文件是 `~/.zshrc`，改完执行 `source ~/.zshrc`）；用 **`nvm` 或 `fnm`** 装 Node，**不要用 `sudo npm install -g`** 以免引发权限混乱！",
        ],
        "code_title": "macOS 常用初始化（Homebrew + nvm + pnpm）",
        "code_lang": "bash",
        "code": "# 1) 安装 Xcode 命令行工具（含 Git、编译器）\nxcode-select --install\n\n# 2) 安装 Homebrew 后安装 git（官方脚本见 https://brew.sh）\nbrew install git\n\n# 3) 安装 Node 版本管理工具 fnm（也可用 nvm）并装 LTS\nbrew install fnm\nfnm env --use-on-cd >> ~/.zshrc && source ~/.zshrc\nfnm install --lts && npm install -g pnpm",
    },
    {
        "title": "4. Linux（Ubuntu / Debian / Fedora）必做的 3 个避坑设置",
        "desc": "Linux 桌面开发与云服务器环境完全一致，一次练熟还能顺带打通第 57 课部署！",
        "steps": [
            "**别用系统自带的老旧 Node**：Ubuntu/Debian 默认 `apt install nodejs` 版本往往很老（甚至 Node 12/18），强烈建议用 **`nvm` 或 `fnm`** 把 Node 装在当前用户家目录下，彻底告别版本过老和 `sudo npm -g` 的 `EACCES` 权限坑。",
            "**严格区分大小写**：Linux 文件系统把 `User.js` 和 `user.js` 当成两个完全不同的文件，`import` 路径大小写必须 100% 匹配。",
            "**Docker 免 `sudo` 与常见工具**：安装 `curl git build-essential`；若装 Docker Engine，把当前用户加进 `docker` 组即可免每次输密码；桌面/服务器记得用 `ufw` 防火墙（别把 5432/6379 对公网开放）。",
        ],
        "code_title": "Ubuntu / Debian 快速初始化（Git + nvm + Node LTS + pnpm）",
        "code_lang": "bash",
        "code": "# 1) 安装基础工具\nsudo apt update && sudo apt install -y curl git build-essential unzip\n\n# 2) 安装 nvm（2026-12 最新 v0.42.0），重新打开终端后装 Node LTS\ncurl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh | bash\nsource ~/.bashrc\nnvm install --lts && nvm alias default lts/*\nnpm install -g pnpm\n\n# 3) 装完 Docker Engine 后免 sudo（执行完需重新登录会话）\nsudo usermod -aG docker $USER",
    },
    {
        "title": "5. VS Code 必装 6 款高效插件（三端通用）",
        "desc": "够用、轻量、新手最友好，不要一上来装 30 个插件把编辑器卡慢。",
        "steps": [
            "**Prettier - Code formatter**：保存时自动把代码排版对齐（设置里搜 `Format On Save` 勾上）。",
            "**ESLint**：写代码时实时画线提示潜在 Bug 和坏习惯。",
            "**Error Lens**：把隐藏的红色报错文字直接显示在代码行末尾，找错快 5 倍！",
            "**GitLens**：每行代码旁边淡淡显示是谁、什么时候改的（读老项目神器）。",
            "**REST Client** 或搭配独立桌面软件 **Apifox / Postman**：直接点按钮测试你的后端接口。",
            "**Tailwind CSS IntelliSense**：学到阶段四写样式时自动提示类名。",
        ],
        "code_title": "建议放进 VS Code 的最小 user settings.json（含三端终端）",
        "code_lang": "json",
        "code": "{\n  \"editor.formatOnSave\": true,\n  \"editor.tabSize\": 2,\n  \"files.autoSave\": \"afterDelay\",\n  \"terminal.integrated.defaultProfile.windows\": \"PowerShell\",\n  \"terminal.integrated.defaultProfile.osx\": \"zsh\",\n  \"terminal.integrated.defaultProfile.linux\": \"bash\"\n}",
    },
    {
        "title": "6. npm / pnpm 国内镜像加速（三端通用）",
        "desc": "如果 `npm install` 半天不动或超时，把仓库地址切到国内淘宝/npmmirror 镜像源即可飞快下载（需要发包到官方时再切回）。",
        "steps": [
            "切换镜像源是**全局只改一次**，不会影响代码本身。",
            "一个项目选定用 **`pnpm`**（推荐）或 **`npm`** 后，就别混用其他包管理器。",
            "可以用 `npm config get registry` 随时查看当前使用的是哪个源。",
        ],
        "code_title": "配置镜像源与验证命令（Windows / macOS / Linux 通用）",
        "code_lang": "bash",
        "code": "# 切换 npm / pnpm 到国内高速镜像\nnpm config set registry https://registry.npmmirror.com\npnpm config set registry https://registry.npmmirror.com\n\n# 验证当前源\nnpm config get registry\n\n# 以后想切回官方源：\n# npm config set registry https://registry.npmjs.org",
    },
    {
        "title": "7. Git 首次配置 + 绑定 GitHub SSH 免密推送（三端通用）",
        "desc": "配好一次之后，每次 `git push` 再也不用反复输密码了！",
        "steps": [
            "先设置你的 Git 用户名和邮箱（用注册 GitHub 时的邮箱）。",
            "生成 Ed25519 SSH 密钥（一路按回车用默认路径即可），把**公钥 `.pub` 文件内容**复制贴到 GitHub → Settings → SSH and GPG keys → New SSH key。",
            "**千万别分享私钥文件**（不带 `.pub` 后缀的那个）！macOS/Linux 若提示私钥权限过宽，运行 `chmod 700 ~/.ssh && chmod 600 ~/.ssh/id_ed25519`。",
            "每个新项目第一时间建一个 `.gitignore` 文件，至少写上 `node_modules/`、`.env`、`dist/`。",
        ],
        "code_title": "Git 身份 + SSH 公钥（附 Windows / macOS / Linux 复制命令）",
        "code_lang": "bash",
        "code": "git config --global user.name \"你的名字\"\ngit config --global user.email \"你的邮箱@example.com\"\ngit config --global init.defaultBranch main\n\n# 生成 SSH 密钥（三端通用，一路回车）\nssh-keygen -t ed25519 -C \"你的邮箱@example.com\"\n\n# 复制公钥内容去 GitHub 粘贴：\n# Windows PowerShell:  cat ~\\.ssh\\id_ed25519.pub | Set-Clipboard\n# macOS (Mac):         pbcopy < ~/.ssh/id_ed25519.pub\n# Linux:               cat ~/.ssh/id_ed25519.pub   （或 xclip -sel clip < ~/.ssh/id_ed25519.pub）\n\n# 测试是否连通 GitHub（三端通用）\nssh -T git@github.com",
    },
]

MILESTONE_PROJECTS = [
    {
        "lesson_ref": "对应第 15 课（阶段一）",
        "title": "完整参考实现 1：命令行记账本（纯 JS 零依赖）",
        "goal": "串起变量、数组对象、`map/filter/reduce`、函数、参数校验、`try/catch` 和 CRUD 全部核心语法。",
        "run_cmd": "node ledger.js",
        "lang": "js",
        "code": """// 保存为 ledger.js，运行：node ledger.js
let records = [];
let nextId = 1;

function addRecord(type, amount, note = "") {
  if (type !== "in" && type !== "out") {
    throw new Error("type 只能是 'in'（收入）或 'out'（支出）");
  }
  if (typeof amount !== "number" || amount <= 0) {
    throw new Error("金额必须是大于 0 的数字");
  }
  const item = { id: nextId++, type, amountCents: Math.round(amount * 100), note };
  records.push(item);
  return item;
}

function removeById(id) {
  const before = records.length;
  records = records.filter((r) => r.id !== id);
  return records.length < before;
}

function listByType(type) {
  return type ? records.filter((r) => r.type === type) : [...records];
}

function getSummary() {
  const sum = (type) =>
    records.filter((r) => r.type === type).reduce((acc, r) => acc + r.amountCents, 0);
  const income = sum("in");
  const expense = sum("out");
  return {
    income: (income / 100).toFixed(2),
    expense: (expense / 100).toFixed(2),
    balance: ((income - expense) / 100).toFixed(2),
  };
}

// --- 测试演示 ---
try {
  addRecord("in", 5000, "工资");
  addRecord("out", 35.5, "午饭");
  addRecord("out", 19.9, "咖啡");
  console.log("所有账单：", listByType());
  console.log("仅看支出：", listByType("out"));
  console.log("汇总：", getSummary());
  console.log("删除 #2 成功？", removeById(2));
  console.log("删除后汇总：", getSummary());
} catch (err) {
  console.error("操作失败：", err.message);
}""",
    },
    {
        "lesson_ref": "对应第 19 课（阶段二）",
        "title": "完整参考实现 2：支持硬盘永久保存的 JSON 记账工具",
        "goal": "用 ES Modules、`node:path`、`node:fs/promises` 实现“关掉程序再打开，上次的数据还在！”。",
        "run_cmd": "保存为 persist-ledger.mjs，运行：node persist-ledger.mjs add out 28 晚餐",
        "lang": "js",
        "code": """// 保存为 persist-ledger.mjs（.mjs 直接支持 import），运行示例：
//   node persist-ledger.mjs add in 3000 兼职
//   node persist-ledger.mjs add out 28 晚餐
//   node persist-ledger.mjs list
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";

const DATA_FILE = path.join(import.meta.dirname, "ledger-data.json");

async function loadData() {
  try {
    const raw = await readFile(DATA_FILE, "utf-8");
    return JSON.parse(raw);
  } catch (err) {
    if (err.code === "ENOENT") return []; // 首次运行文件不存在，返回空数组
    throw err;
  }
}

async function saveData(list) {
  await writeFile(DATA_FILE, JSON.stringify(list, null, 2), "utf-8");
}

const [, , cmd, type, amountStr, ...noteParts] = process.argv;
const list = await loadData();

if (cmd === "add") {
  const amount = Number(amountStr);
  if (!["in", "out"].includes(type) || !Number.isFinite(amount) || amount <= 0) {
    console.error("用法：node persist-ledger.mjs add <in|out> <正数金额> [备注]");
    process.exit(1);
  }
  const item = {
    id: (list.at(-1)?.id ?? 0) + 1,
    type,
    amountCents: Math.round(amount * 100),
    note: noteParts.join(" "),
    createdAt: new Date().toISOString(),
  };
  list.push(item);
  await saveData(list);
  console.log("已保存到硬盘：", item);
} else if (cmd === "list") {
  console.table(list.map((x) => ({ ...x, amount: (x.amountCents / 100).toFixed(2) })));
} else {
  console.log("可用命令：add <in|out> <金额> [备注]  |  list");
}""",
    },
    {
        "lesson_ref": "对应第 22 课（阶段二）",
        "title": "完整参考实现 3：原生 Node.js 多路由迷你 HTTP 服务器",
        "goal": "不靠任何框架，亲手实现 GET / POST、JSON 响应、读取请求体和 404 处理。",
        "run_cmd": "保存为 server.mjs，运行：node server.mjs（访问 http://localhost:3000/api/health）",
        "lang": "js",
        "code": """// 保存为 server.mjs，运行：node server.mjs
import http from "node:http";

const todos = [{ id: 1, title: "跑通第一个 Node 服务器", done: false }];

function sendJson(res, status, data) {
  res.writeHead(status, { "Content-Type": "application/json; charset=utf-8" });
  res.end(JSON.stringify(data));
}

async function readJsonBody(req) {
  const chunks = [];
  for await (const chunk of req) chunks.push(chunk);
  const text = Buffer.concat(chunks).toString("utf-8");
  return text ? JSON.parse(text) : {};
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url || "/", `http://${req.headers.host}`);

  if (req.method === "GET" && url.pathname === "/api/health") {
    return sendJson(res, 200, { status: "ok", uptime: process.uptime() });
  }
  if (req.method === "GET" && url.pathname === "/api/todos") {
    return sendJson(res, 200, { code: 200, data: todos });
  }
  if (req.method === "POST" && url.pathname === "/api/todos") {
    try {
      const body = await readJsonBody(req);
      if (!body.title || typeof body.title !== "string") {
        return sendJson(res, 400, { code: 400, message: "title 不能为空" });
      }
      const item = { id: Date.now(), title: body.title.trim(), done: false };
      todos.push(item);
      return sendJson(res, 201, { code: 201, data: item });
    } catch {
      return sendJson(res, 400, { code: 400, message: "JSON 格式不正确" });
    }
  }
  return sendJson(res, 404, { code: 404, message: "接口不存在" });
});

server.listen(3000, () => console.log("已启动：http://localhost:3000/api/todos"));""",
    },
    {
        "lesson_ref": "对应第 36 / 41 课（阶段五）",
        "title": "完整参考实现 4：Express + Zod 规范 CRUD 接口骨架",
        "goal": "展示真实后端习惯：日志中间件、参数校验、统一响应结构、全局错误处理与优雅停机。",
        "run_cmd": "npm i express zod && npm i -D tsx @types/express @types/node && npx tsx watch app.ts",
        "lang": "ts",
        "code": """// 依赖：npm i express zod && npm i -D tsx @types/express @types/node
import express, { Request, Response, NextFunction } from "express";
import { z } from "zod";

const app = express();
app.use(express.json());

// 1. 简易日志中间件
app.use((req, res, next) => {
  const start = Date.now();
  res.on("finish", () => {
    console.log(`${req.method} ${req.originalUrl} -> ${res.statusCode} (${Date.now() - start}ms)`);
  });
  next();
});

const CreateTodoSchema = z.object({ title: z.string().trim().min(1, "标题不能为空").max(100) });
const UpdateTodoSchema = z.object({ title: z.string().trim().min(1).max(100).optional(), done: z.boolean().optional() });

const todos: Array<{ id: number; title: string; done: boolean }> = [];
let seq = 1;

app.get("/api/todos", (_req, res) => res.json({ code: 200, data: todos }));

app.post("/api/todos", (req, res) => {
  const parsed = CreateTodoSchema.safeParse(req.body);
  if (!parsed.success) {
    return res.status(400).json({ code: 400, message: parsed.error.issues[0].message });
  }
  const todo = { id: seq++, title: parsed.data.title, done: false };
  todos.push(todo);
  return res.status(201).json({ code: 201, data: todo });
});

app.patch("/api/todos/:id", (req, res) => {
  const todo = todos.find((t) => t.id === Number(req.params.id));
  if (!todo) return res.status(404).json({ code: 404, message: "任务不存在" });
  const parsed = UpdateTodoSchema.safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ code: 400, message: "参数错误" });
  Object.assign(todo, parsed.data);
  return res.json({ code: 200, data: todo });
});

app.delete("/api/todos/:id", (req, res) => {
  const idx = todos.findIndex((t) => t.id === Number(req.params.id));
  if (idx === -1) return res.status(404).json({ code: 404, message: "任务不存在" });
  todos.splice(idx, 1);
  return res.json({ code: 200, message: "已删除" });
});

// 2. 全局兜底错误处理（必须是 4 个参数！）
app.use((err: Error, _req: Request, res: Response, _next: NextFunction) => {
  console.error("未捕获异常：", err.message);
  res.status(500).json({ code: 500, message: "服务器开小差了" });
});

const server = app.listen(3000, () => console.log("API 运行在 http://localhost:3000"));
process.on("SIGTERM", () => server.close(() => process.exit(0)));""",
    },
    {
        "lesson_ref": "对应第 47 / 58 课（阶段五 / 七）",
        "title": "完整参考实现 5：本地开发一键启动 PostgreSQL（含 pgvector）+ Redis",
        "goal": "以后做全栈 + AI RAG 毕业项目，再也不用在本机分别安装折腾数据库了！",
        "run_cmd": "保存为 docker-compose.yml，运行：docker compose up -d",
        "lang": "yaml",
        "code": """# 保存为 docker-compose.yml（注意把密码改成 .env 注入，别提交真实密码到生产！）
services:
  postgres:
    image: pgvector/pgvector:pg17   # PostgreSQL 17 + pgvector（也可按需换 pg18；PG 19 已发布）
    container_name: my_pg
    restart: unless-stopped
    environment:
      POSTGRES_USER: dev
      POSTGRES_PASSWORD: devpassword123
      POSTGRES_DB: myapp
    ports:
      - "127.0.0.1:5432:5432"      # 只绑定本机回环地址，防局域网/公网暴露！
    volumes:
      - pg_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U dev -d myapp"]
      interval: 5s
      timeout: 3s
      retries: 5

  redis:
    image: redis:8-alpine           # Redis 8 开源版（留意 RSALv2/SSPLv1/AGPLv3 多许可协议）
    container_name: my_redis
    restart: unless-stopped
    command: ["redis-server", "--appendonly", "yes"]
    ports:
      - "127.0.0.1:6379:6379"
    volumes:
      - redis_data:/data

volumes:
  pg_data:
  redis_data:""",
    },
    {
        "lesson_ref": "对应第 66 / 67 课（阶段九）",
        "title": "完整参考实现 6：JS 面试必考 3 道手写基础题",
        "goal": "有效括号（栈）、反转链表、防抖函数——直接运行验证你的理解！",
        "run_cmd": "保存为 algo-starter.js，运行：node algo-starter.js",
        "lang": "js",
        "code": """// 1. 有效的括号（LeetCode #20 —— 栈的经典应用）
function isValidBrackets(s) {
  const stack = [];
  const pairs = { ")": "(", "]": "[", "}": "{" };
  for (const ch of s) {
    if (ch in pairs) {
      if (stack.pop() !== pairs[ch]) return false;
    } else {
      stack.push(ch);
    }
  }
  return stack.length === 0;
}

// 2. 反转链表（LeetCode #206 —— 指针移动经典题）
function reverseList(head) {
  let prev = null;
  let curr = head;
  while (curr) {
    const next = curr.next; // 先存下一节点防断链
    curr.next = prev;       // 掉头指向前一个
    prev = curr;            // 双指针往前挪
    curr = next;
  }
  return prev;
}

// 3. 限制并发数的 Promise 简易工具（Node.js 面试超爱考！）
async function runWithLimit(tasks, limit = 2) {
  const results = [];
  const executing = new Set();
  for (const task of tasks) {
    const p = Promise.resolve().then(task);
    results.push(p);
    executing.add(p);
    const clean = () => executing.delete(p);
    p.then(clean, clean);
    if (executing.size >= limit) await Promise.race(executing);
  }
  return Promise.all(results);
}

// --- 快速验证 ---
console.log("括号 ({[]})：", isValidBrackets("({[]})")); // true
console.log("括号 ([)]：  ", isValidBrackets("([)]"));   // false
const n = { val: 1, next: { val: 2, next: { val: 3, next: null } } };
console.log("反转后头节点：", reverseList(n).val);         // 3""",
    },
]

INTERVIEW_QA = [
    # JS / TS
    ("JS / TS", "1. `let`、`const`、`var` 有什么区别？",
     "`var` 是老写法，存在变量提升和函数作用域，容易意外覆盖；`let`/`const` 是块级作用域且有“暂时性死区”（声明前不能用）。`const` 不能重新赋值，但**如果装的是对象/数组，里面的属性还能改**（只是不能换盒子本身）。",
     "追问：`const obj = { a: 1 }; obj.a = 2;` 会报错吗？答：不会，因为变量存的引用地址没变；要冻结才用 `Object.freeze()`。"),
    ("JS / TS", "2. 什么是闭包（Closure）？实际开发哪用到了？",
     "当内部函数引用了外层函数的变量，并且被返回或传出去长期保存时，它背着的那块外层作用域就叫闭包。常见用途：防抖/节流函数存 `timer`、计数器、私有变量、科里化、React Hooks 底层。",
     "追问：闭包一定会导致内存泄漏吗？答：不一定，只有外层变量被无意间长期挂在全局/未卸载事件里不释放时才会泄漏。"),
    ("JS / TS", "3. `this` 的指向怎么判断？箭头函数呢？",
     "普通函数看**调用时谁点了它**：`obj.fn()` 指向 `obj`，直接调用严格模式下是 `undefined`，`new` 调用指向新实例，`call/apply/bind` 可强改。**箭头函数没有自己的 `this`**，直接继承定义时外层作用域的 `this`。",
     "追问：`bind` 能连续绑定两次覆盖第一次吗？答：不能，首次 `bind` 就锁定了。"),
    ("JS / TS", "4. 说说原型链（Prototype Chain）。",
     "每个 JS 对象内部都有个隐藏指针指向它的原型对象。访问属性时，自己身上没有就顺着原型链一层层往上找，直到 `Object.prototype`，再往上是 `null` 返回 `undefined`。这就是 `class` 和 `extends` 的底层实现。",
     "追问：怎么判断属性是对象自己的而不是原型继承的？答：`Object.hasOwn(obj, 'key')`。"),
    ("JS / TS", "5. `Promise.all`、`allSettled`、`race`、`any` 区别？",
     "`all` 全成功才返回数组，**一个失败立刻整体失败**；`allSettled` 不管成败等全部结束汇报每个状态；`race` 谁最先落定（成或败）就用谁（常做超时控制）；`any` 谁最先**成功**就用谁，全败才报错。",
     "追问：多个不互相依赖的 DB 查询该串行 `await` 还是 `Promise.all`？答：并行 `Promise.all`，总耗时约等于最慢那一个。"),
    ("JS / TS", "6. TypeScript 里 `interface` 和 `type` 有啥区别？`unknown` 和 `any` 呢？",
     "`interface` 偏描述对象结构，支持合并声明和 `extends`；`type` 更万能，能写联合类型 `A | B`、元组、工具类型映射。`any` 会彻底关闭类型检查（危险）；`unknown` 是“安全版未知类型”，**必须先缩窄判断类型才能使用它的方法**。",
     "追问：TS 编译后有运行时类型校验吗？答：**没有！** 接口传来的外部 JSON 必须靠 Zod / class-validator 在运行时校验。"),
    ("JS / TS", "7. 深拷贝和浅拷贝怎么实现？`structuredClone` 有啥限制？",
     "浅拷贝（`{...a}`/`Object.assign`）只复制第一层，嵌套对象仍共享引用。深拷贝推荐原生 `structuredClone(a)`，但它不能克隆**函数、DOM 节点、Symbol 属性**；老方法 `JSON.parse(JSON.stringify())` 还会丢 `undefined`/函数并破坏 `Date`。",
     "追问：循环引用对象 `JSON.stringify` 会怎样？答：直接报错，`structuredClone` 能正确处理循环引用！"),

    # Node.js
    ("Node.js", "8. Node.js 是单线程的，为什么还能扛高并发？",
     "JS 执行主线程确实只有一个，但 Node 依赖底层 **`libuv`（C 语言）和操作系统异步 I/O（如 Linux `epoll`）**处理网络、文件等慢操作。主线程发起后立刻去接下一批请求，等结果回来通过事件循环回调处理，极度适合 I/O 密集型业务。",
     "追问：Node 不适合做什么场景？答：CPU 密集型计算（如视频转码、同步加密、大循环），会把单线程堵死影响所有请求。"),
    ("Node.js", "9. 简述 Event Loop 与宏任务 / 微任务执行顺序。",
     "同步代码先跑完 → **立刻清空全部微任务**（`process.nextTick` 优先于 `Promise.then`/`async-await` 后续）→ 再取出一个宏任务阶段（timers `setTimeout` → poll 网络/I/O → check `setImmediate` 等）→ 每执行完回调再清微任务，如此循环。",
     "追问：`setTimeout(fn, 0)` 和 `Promise.resolve().then(fn2)` 谁先？答：`fn2` 先！因为微任务插队在宏任务之前。"),
    ("Node.js", "10. CommonJS 和 ES Modules 有什么核心区别？",
     "CJS 用 `require/module.exports`，是**运行时同步加载**，导出的是值的浅拷贝；ESM 用 `import/export`，是**编译期静态分析**（支持 Tree-shaking 瘦身和顶层 `await`），导出的是实时只读绑定。新项目推荐 ESM。",
     "追问：Node.js 里怎么让 `.js` 默认走 ESM？答：`package.json` 加 `\"type\": \"module\"`。"),
    ("Node.js", "11. 什么是 Stream（流）和背压（Backpressure）？",
     "流是把大文件/大数据切成小块边读边传，防止 `readFile` 一把塞爆内存。**背压**是指“读得飞快、写得太慢”（比如磁盘 500MB/s、用户网速 2MB/s），水管里越积越多会撑爆内存——用 `pipeline()` / `.pipe()` 会自动暂停读取等写入跟上！",
     "追问：`stream.pipe()` 和 `stream/promises` 的 `pipeline()` 选哪个？答：选 **`pipeline()`**，因为 `.pipe()` 不会自动转发错误和销毁流，容易漏内存。"),
    ("Node.js", "12. Node.js 线上遇到内存泄漏怎么排查？",
     "常见原因：全局数组/Map 无限塞缓存不清理、未移除的事件监听器、未关闭定时器、意外长生命周期闭包。排查步骤：先看监控确认内存单调上涨不回落 → 开 `node --inspect` 或 `heapdump` 拍**两次不同时间点的堆快照（Heap Snapshot）** → Chrome DevTools 用 Comparison 对比增长最快的 retained 对象和引用链。",
     "追问：Node.js 堆内存打满会报什么？答：`FATAL ERROR: JavaScript heap out of memory`（OOM）。"),
    ("Node.js", "13. `child_process`、`worker_threads`、`cluster` 怎么选？",
     "`child_process` 开独立外部进程（适合调 FFmpeg/Python 脚本）；`worker_threads` 开轻量工作线程共享内存（适合 CPU 密集型 JS 计算）；`cluster`/PM2 开多个 Node 进程共享同一端口，压榨多核 CPU 提升 HTTP 并发吞吐。",
     "追问：单机 8 核开 16 个 cluster 实例会更快吗？答：通常不会，过多反而增加上下文切换开销，一般等于 CPU 核数（或容器配额）即可。"),

    # 网络与安全
    ("网络与安全", "14. 浏览器输入 URL 回车后，到底发生了什么？",
     "1) 解析 URL → 2) DNS 查域名对应 IP → 3) TCP 三次握手建立连接 → 4) 若是 HTTPS 进行 TLS 加密握手验证证书 → 5) 发 HTTP 请求（经过 Nginx 反向代理到 Node.js）→ 6) 查库/Redis 返回 JSON 或 HTML → 7) 浏览器解析渲染画面。",
     "追问：为什么 TCP 建立是三次握手而不是两次？答：为了确认“双方发送和接收能力都正常”，防止失效的旧连接请求突然到达服务器造成误建连浪费资源。"),
    ("网络与安全", "15. HTTP/1.1 和 HTTP/2 有什么主要区别？",
     "HTTP/1.1 存在队头阻塞，同一条连接同时只能等上一个响应回来；**HTTP/2** 采用二进制帧、**多路复用**（一条连接并行传几十个文件）、头部压缩（HPACK），加载现代网页快得多。",
     "追问：HTTPS 的数据是用非对称加密还是对称加密传输的？答：**握手协商钥匙时用非对称加密（安全），正式大量传数据时用对称加密（快）！**"),
    ("网络与安全", "16. 为什么会有 CORS 跨域？怎么彻底解决？",
     "浏览器出于同源安全策略（协议/域名/端口任一不同即跨域），防止恶意网站借用户 Cookie 偷调银行 API。**解决**：本地开发用 Vite 代理；上线最优雅是 **Nginx 同域反代**（如 `/` 给前端、`/api` 给后端），或由后端正确配置 `Access-Control-Allow-Origin` 等响应头。",
     "追问：用 Postman / `curl` 调接口会有跨域问题吗？答：**不会！** 跨域只是浏览器施加的限制。"),
    ("网络与安全", "17. Cookie、Session 和 JWT（双 Token）怎么选？",
     "Session 把登录状态存服务端/Redis，浏览器只存 `HttpOnly` Cookie 里的会话号（**可随时踢人下线**，多实例需共享 Redis）；JWT 把用户信息签章放客户端，无状态免查库但**发出去难立刻作废**。实际常结合**双 Token**：短命 `accessToken`（15min）+ 长命 `refreshToken`（存库/Redis + HttpOnly Cookie）无感续期。",
     "追问：JWT 被别人抓包偷走了怎么防？答：全程 HTTPS、accessToken 有效期短、refreshToken 放 `HttpOnly + Secure + SameSite` Cookie 并做轮换。"),
    ("网络与安全", "18. 常见 Web 安全漏洞（SQL 注入、XSS、CSRF）怎么防？",
     "SQL 注入：一律用参数化查询/ORM，**绝不字符串拼 SQL**。XSS：不把用户输入当裸 HTML 渲染（React 默认转义），富文本先消毒，Token 放 HttpOnly Cookie。CSRF：Cookie 设 `SameSite=Lax/Strict` 或带 CSRF Token 并校验 Origin。",
     "追问：密码存数据库能用 MD5 吗？答：**绝对不行！** MD5 太快容易被彩虹表爆破，必须用带盐慢哈希 `bcrypt` 或 `argon2`。"),

    # 数据库与 Redis
    ("数据库 / Redis", "19. 为什么数据库索引要用 B+ 树，而不是哈希表或二叉树？",
     "B+ 树矮胖（千万级数据一般只需 **3~4 次磁盘 I/O**），且**所有真实数据都在叶子节点并用双向链表串起来**，查范围（`BETWEEN` / `ORDER BY` / 分页）极其飞快！哈希表不支持范围查询，普通二叉树太深。",
     "追问：联合索引 `(a, b, c)`，条件写 `WHERE b = 1 AND a = 2` 走索引吗？答：优化器通常会自动重排走索引！但只写 `WHERE b = 1`（缺最左列 `a`）一般不走。"),
    ("数据库 / Redis", "20. SQL 事务的 ACID 和四大隔离级别是什么？",
     "ACID：原子性、一致性、隔离性、持久性。四大隔离级别（从弱到强）：读未提交 → 读已提交（RC，PostgreSQL 默认）→ 可重复读（RR，MySQL InnoDB 默认）→ 串行化。主要解决脏读、不可重复读、幻读；底层靠 **MVCC（快照读不加锁）+ 锁机制**。",
     "追问：做电商扣库存怎么防“超卖”？答：事务 + 原子条件更新 `UPDATE products SET stock = stock - 1 WHERE id = ? AND stock >= 1`，看受影响行数是不是 1（或高并发用 Redis Lua 预扣）。"),
    ("数据库 / Redis", "21. 什么是深分页问题？怎么优化？",
     "`OFFSET 100000 LIMIT 20` 会让数据库扫描前 100020 行再丢掉前 10 万行，越来越慢。优化：改成**游标分页**（`WHERE id < lastId ORDER BY id DESC LIMIT 20`），或必须跳页时用延迟关联（先走索引只查出 20 个 id 再回表）。",
     "追问：线上怀疑一条 SQL 慢怎么查？答：在 SQL 前加 **`EXPLAIN ANALYZE`**，看是否出现全表扫描（Seq Scan / type=ALL）和实际耗时行数。"),
    ("数据库 / Redis", "22. Redis 为什么快？主要有哪些数据结构和用途？",
     "快在：① **纯内存操作**；② 单线程执行命令避免了锁竞争和上下文切换；③ 多路复用 `epoll` 高效处理网络 I/O。常用结构：`String`（缓存/验证码/计数）、`Hash`（对象）、`List`（简单队列）、`Set`（去重/共同好友）、`ZSet`（**排行榜/延时队列**）。",
     "追问：更新数据库数据时，缓存应该“先删还是先更”？答：经典推荐 **Cache-Aside：先更新数据库，再删除缓存**（减少并发读写导致长时间脏数据），删除失败再配合消息队列重试。"),
    ("数据库 / Redis", "23. 缓存穿透、击穿、雪崩分别怎么解决？",
     "**穿透**（狂查不存在的 id）：缓存短暂空值 + 布隆过滤器 + 参数校验。**击穿**（单个爆款 key 瞬间过期）：互斥锁只放一人回源查库 / 热点数据永不过期异步刷新。**雪崩**（大批 key 同时过期或 Redis 宕机）：过期时间加随机抖动 + Redis 高可用集群 + 服务限流降级。",
     "追问：Redis 宕机了数据全丢吗？答：可配置 RDB 快照和 AOF 追加日志持久化（生产通常混合开启）。"),
    ("数据库 / Redis", "24. Redis 分布式锁怎么写才安全？",
     "加锁必须是一步原子操作：`SET lockKey uniqueValue PX 30000 NX`（带过期时间防死锁 + 唯一随机值防误删别人锁）。**解锁必须用 Lua 脚本**先比对 `uniqueValue` 是自己再 `DEL`，否则刚好超时别人拿了锁会被你误删！",
     "追问：业务跑了 40 秒但锁 30 秒过期了怎么办？答：引入“看门狗”自动续期机制，或把业务拆短/加数据库状态兜底。"),

    # 工程 / 架构 / AI
    ("工程 / 架构", "25. NestJS 的请求生命周期顺序是怎样的？",
     "Middleware（中间件）→ **Guard（守卫：鉴权/角色）** → Interceptor 前置（日志/计时）→ **Pipe（管道：参数校验与类型转换）** → Controller → Service → Interceptor 后置（统一包装返回）→ 若抛错则进 Exception Filter（异常过滤器）。",
     "追问：校验 DTO 参数该放 Middleware 还是 Pipe？答：放 **`Pipe`**（NestJS 12 已默认 ESM-only，并原生支持 Standard Schema 直连 Zod 4 / Valibot！）。"),
    ("工程 / 架构", "26. 什么场景用消息队列（BullMQ / RabbitMQ / Kafka）？怎么防重复消费？",
     "三大用途：**异步解耦**（注册后后台发邮件）、**削峰填谷**（秒杀流量缓慢落库）、**延时任务**（30 分钟未付款自动关单）。消息队列通常保证“至少投递一次”，所以**消费者必须做到幂等**（靠唯一业务 ID/订单状态判断/数据库唯一索引）。",
     "追问：连续重试失败的任务怎么办？答：进**死信队列（DLQ）**并发出告警，由人工介入排查修复。"),
    ("工程 / 架构", "27. 支付回调怎么保证不被黑客伪造、也不重复发货？",
     "四步黄金法则：① 严格验证支付平台签名（防伪造）；② 校验订单号和实付金额是否与本地一致；③ 在**数据库事务**里做幂等状态判断（只有 `pending` 才能改成 `paid`，已付款直接回 success）；④ 定时跑对账任务核对差异账单。",
     "追问：能直接信前端跳回“支付成功页”时传过来的参数吗？答：绝对不行！必须以服务端验签后的异步回调或主动查单 API 为准。"),
    ("工程 / 架构", "28. 说说你们项目里最难的一个 Bug 或性能问题？（STAR 套路）",
     "准备 1 个真实故事按 **背景（S）→ 难题（T）→ 排查与行动（A）→ 量化结果（R）**讲：例如“列表页压测 P99 达 620ms，用 `EXPLAIN` 发现全表扫描且未做缓存 → 建联合索引 + Redis 缓存（加随机 TTL 防雪崩）→ 二次 `k6` 压测降至 38ms，QPS 提升至 1850”。",
     "追问：加完缓存如果数据刚改了用户看到旧数据怎么办？答：解释写库后立即删缓存 + 短 TTL 兜底，坦诚权衡最终一致性。"),
    ("AI 应用工程", "29. 说说 RAG 怎么搭建？怎么减少大模型“胡说八道”？",
     "离线：文档按语义切块（Chunk，适度重叠）→ Embedding 向量化 → 存进 `pgvector`。在线：问题向量化 → 检索最相关 Top-K（可混合关键词 BM25 + 重排 Rerank）→ 放进 Prompt 要求**仅依据资料作答并标出引用来源**、资料里没有就明确说“未找到”。",
     "追问：切块太大或太小有什么影响？答：太大杂音多且费 Token；太小上下文断句丢含义，通常结合标题层级切 300~800 字并保留 10%~15% 重叠。"),
    ("AI 应用工程", "30. 什么是 Function Calling / MCP？有什么安全风险？",
     "模型自身无法查实时库或发邮件，通过定义工具 schema，让模型返回“我想调哪个函数 + JSON 参数”，**实际执行在你的 Node.js 后端完成**；MCP 是把这套工具连接标准化的协议（2026 最新规范采用无状态 **Streamable HTTP** 单一 `/mcp` 端点）。风险是**提示词注入**——必须严控白名单权限、校验用户身份归属，涉及删改扣钱操作必须人工确认！",
     "追问：AI 对话为什么常用 SSE 而不是 WebSocket？答：AI 生成主要是服务器单向推文字，SSE 直接走标准 HTTP、简单轻量且自带重连。"),
]
