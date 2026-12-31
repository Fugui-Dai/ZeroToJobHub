# Electron / Tauri 2 跨平台桌面开发：架构、IPC 安全、原生能力与打包签名（15 课 + 3 附录）


> **边界与合规/安全提示**：桌面客户端拥有高于浏览器的本地文件系统、进程启动与系统凭证访问权限。严禁在渲染层直接暴露 Node/Shell 原生权限，严禁加载未校验的远端可执行脚本或未签名的更新包；涉及用户文件、剪切板、诊断日志与本地数据库时，须遵循最小权限与本地优先脱敏原则。跨语言与前置基础可参考 [《TypeScript 核心语言》](../typescript-language-course/TypeScript零基础到类型体操与工程实战教程.html) 与 [《Rust 系统开发》](../rust-systems-course/Rust与内存安全系统开发实战教程.html)。
> **主流开发工具 / IDE**：推荐使用 **VS Code（搭配 Volar / ESLint / rust-analyzer 插件）** 或 **RustRover / WebStorm**（勿用系统记事本编写代码）。

## 阶段一：选型全景与桌面应用架构底座（第 1–3 课）

### 第 1 课 Electron vs Tauri 2 vs Qt 6：打包体积、内存与生态选型对比等 2 个连续主题

#### 1. Electron vs Tauri 2 vs Qt 6：打包体积、内存与生态选型对比

做跨平台桌面端不是“哪个火选哪个”，而是把渲染引擎成本、原生能力深度和团队技能栈摆到桌面上做工程权衡。下面这张对照表是立项评审的基准线：

| 维度 | Electron | Tauri 2 | Qt 6 (Widgets / QML) |
| --- | --- | --- | --- |
| 渲染内核 | 内置 Chromium + Node.js | 系统 WebView（WebView2 / WKWebView / WebKitGTK） | 自绘引擎 / QML |
| 空白安装包体积 | ~90–150 MB | ~3–12 MB | ~25–60 MB |
| 典型常驻内存（单窗口） | ~120–260 MB | ~40–90 MB | ~30–80 MB |
| 后端/核心语言 | TypeScript / Node.js | Rust（可挂载 Sidecar） | C++ / Python (PySide6) |
| 渲染一致性 | 三端像素级完全一致 | 受系统 WebView 版本差异影响 | 三端高度一致 |
| 移动端扩展 | 不支持 | 支持 iOS / Android（Tauri 2） | 支持 iOS / Android |
| 典型适用场景 | 重型 IDE、协作工具、强依赖 Node 生态 | 轻量效率工具、系统驻留客户端、安全敏感应用 | 工业控制、音视频专业软件、CAD/3D |

> **生产避坑**：如果你的产品目标用户运行在老旧 Windows 7 或内网无 WebView2 运行时的机器上，Electron 内置运行时更省心；若追求低内存常驻、小包分发且团队愿意维护少量 Rust 胶水代码，优先选 Tauri 2。

#### 2. Electron 三层进程模型：Main / Preload / Renderer 职责边界

Electron 本质上是“一个主协调进程 + 多个隔离的网页渲染进程”，中间靠受控的 Preload 脚本搭桥：

```text
+-------------------------------------------------------------------+
| Main Process (Node.js + Electron 原生 API)                         |
|  - 窗口/托盘/菜单/全局快捷键   - 文件系统/SQLite/子进程/自动更新       |
+------------------------------^------------------------------------+
                               | ipcMain.handle / webContents.send
+------------------------------v------------------------------------+
| Preload Script (受限上下文，contextBridge.exposeInMainWorld)        |
|  - 仅暴露最小语义化方法（如 window.appApi.openFile()）               |
+------------------------------^------------------------------------+
                               | 严禁直接暴露 ipcRenderer 对象
+------------------------------v------------------------------------+
| Renderer Process (Chromium 沙箱，React / Vue / Svelte)             |
|  - 纯 UI 状态、交互渲染，视为“不可信浏览器环境”                       |
+-------------------------------------------------------------------+
```

> **生产避坑**：永远不要把渲染进程当成“可以随便读磁盘的本地代码”。一旦 UI 引入的某个第三方富文本组件、Markdown 预览器或广告位出现 XSS（跨站脚本攻击），攻击者只能影响沙箱内的 DOM（网页文档结构树），无法穿透到主进程拿系统权限。

### 第 2 课 Tauri 2 核心架构：Rust Core + 系统 WebView + 前后端解耦等 2 个连续主题

#### 1. Tauri 2 核心架构：Rust Core + 系统 WebView + 前后端解耦

Tauri 2 彻底移除了内置 Chromium 与 Node.js 运行时，改由操作系统原生 WebView 承担界面渲染，由编译为本地机器码的 Rust Core 掌管系统能力与权限校验：

```text
+-------------------------------------------------------------+
| Rust Core (src-tauri)                                       |
|  - Commands 业务接口   - Plugins 插件生态   - Capabilities ACL |
|  - Tokio 异步运行时    - SQLite / 文件 / Sidecar 子进程       |
+-----------------------------^-------------------------------+
                              | 序列化 JSON / 二进制 Channel IPC
+-----------------------------v-------------------------------+
| OS WebView (Windows WebView2 / macOS WKWebView / Linux GTK) |
|  - 标准前端构建产物 (dist/)，零 Node 运行时依赖               |
+-------------------------------------------------------------+
```

> **生产避坑**：Linux 发行版上的 WebKitGTK 对部分新 CSS 特性（如复杂 `backdrop-filter` 与 WebGL 混合）表现与 Chromium 略有差异，跨端测试阶段必须在目标系统实机验收排版与字体回退。

#### 2. 初始化跨平台工程：Electron Vite 与 Tauri 2 目录骨架

无论选哪条路线，第一天就要把**主逻辑、桥接层、前端 UI 与共享契约**物理隔离，避免后期代码缠成一团。

```text
# Electron (electron-vite 推荐骨架)
desktop-electron/
├── src/main/          # 主进程入口、窗口管理、IPC handler、SQLite
├── src/preload/       # contextBridge 最小暴露面
├── src/renderer/      # 前端 UI（React/Vue + TS）
├── src/shared/        # IPC 通道常量、Zod 校验与 DTO 类型
└── electron-builder.yml

# Tauri 2 推荐骨架
desktop-tauri/
├── src/               # 前端 UI（Vite + TS）
├── src-tauri/
│   ├── src/           # lib.rs / commands/ / state.rs
│   ├── capabilities/  # ACL 最小权限 JSON 声明
│   ├── icons/         # 多分辨率图标与托盘图标
│   └── tauri.conf.json
└── package.json
```

> **生产避坑**：在 Tauri 2 中把主要初始化逻辑放在 `src-tauri/src/lib.rs` 并暴露 `run()` 函数，`main.rs` 仅调用它——这是 Tauri 2 同时兼容桌面端与移动端编译入口的标准约定。

### 第 3 课 `【核心必学】` 跨平台差异基线：macOS / Windows / Linux 路径、窗口与快捷键习惯

跨平台最容易踩的不是内核 Bug，而是“在一个平台写爽了，到另一个平台处处别扭”。上线前对照以下基线做一次适配：

| 差异点 | Windows | macOS | Linux |
| --- | --- | --- | --- |
| 应用配置/数据目录 | `%APPDATA%\<App>` | `~/Library/Application Support/<App>` | `~/.config/<App>` / `~/.local/share/<App>` |
| 常用操作修饰键 | `Ctrl` | `Cmd`（`CommandOrControl`） | `Ctrl` |
| 关闭最后一个窗口 | 默认退出进程 | 通常保留 Dock 驻留，点击再激活 | 默认退出进程 |
| 路径分隔符与大小写 | `\`，默认大小写不敏感 | `/`，APFS 默认不敏感 | `/`，ext4 大小写敏感 |
| 可执行文件后缀 | `.exe` / `.msi` | `.app` / `.dmg` | 无后缀 / `.AppImage` / `.deb` |

> **生产避坑**：永远不要手写 `"data/" + name` 拼接用户数据路径，也不要把数据写进安装目录（Windows `Program Files` 普通用户只读）。一律通过 Electron `app.getPath('userData')` 或 Tauri `app.path().app_data_dir()` 获取平台合规目录。

---

## 阶段二：Electron 安全铁律与类型安全 IPC（第 4–7 课）

### 第 4 课 安全铁律 #1：禁用 `nodeIntegration`、强制 `contextIsolation` 与 `sandbox等 2 个连续主题

#### 1. 安全铁律 #1：禁用 `nodeIntegration`、强制 `contextIsolation` 与 `sandbox

Electron 安全漏洞绝大多数源于“为了图省事在渲染层直接 `require('fs')`”。创建 `BrowserWindow` 时必须锁定以下 `webPreferences` 基线：

```ts
// src/main/windows/mainWindow.ts
import { BrowserWindow } from 'electron';
import path from 'node:path';

export function createMainWindow(): BrowserWindow {
  return new BrowserWindow({
    width: 1200,
    height: 780,
    show: false,
    webPreferences: {
      preload: path.join(__dirname, '../preload/index.js'),
      nodeIntegration: false,       // 绝对禁止渲染层访问 Node
      nodeIntegrationInWorker: false,
      contextIsolation: true,       // 隔离 Preload 与页面全局作用域
      sandbox: true,                // 开启 Chromium OS 级沙箱
      webSecurity: true,            // 严禁关闭同源策略
      allowRunningInsecureContent: false,
    },
  });
}
```

> **生产避坑**：开启 `sandbox: true` 后，Preload 脚本里不能随便 `require` 任意第三方 npm 包，只允许使用 Electron 沙箱允许的少量内置能力与打包后的纯 JS 工具函数——这正是逼你保持 Preload 极简的好约束。

#### 2. 安全铁律 #2：CSP 内容安全策略、外链白名单与拦截 `will-navigate

即便关掉了 `nodeIntegration`，若允许窗口随意跳转到第三方页面或执行内联脚本，仍可能造成凭证窃取与钓鱼伪装。在主进程同时加上 CSP 响应头与导航拦截：

```ts
// src/main/security.ts
import { app, session, shell } from 'electron';

const ALLOWED_EXTERNAL_HOSTS = new Set(['docs.example.invalid']);

export function installSecurityGuards(): void {
  session.defaultSession.webRequest.onHeadersReceived((details, callback) => {
    callback({
      responseHeaders: {
        ...details.responseHeaders,
        'Content-Security-Policy': [
          "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: app:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
        ],
      },
    });
  });

  app.on('web-contents-created', (_event, contents) => {
    contents.on('will-navigate', (event, targetUrl) => {
      if (!targetUrl.startsWith('app://')) event.preventDefault();
    });

    contents.setWindowOpenHandler(({ url }) => {
      try {
        const parsed = new URL(url);
        if (parsed.protocol === 'https:' && ALLOWED_EXTERNAL_HOSTS.has(parsed.host)) {
          void shell.openExternal(url);
        }
      } catch {
        // 忽略非法 URL
      }
      return { action: 'deny' };
    });
  });
}
```

> **生产避坑**：调用 `shell.openExternal(url)` 前必须校验协议与域名白名单！不加校验直接把渲染层传来的字符串丢给 `openExternal`，在 Windows/macOS 上可能触发 `file:` 或自定义协议链式执行风险。

### 第 5 课 Preload 桥梁设计：用 `contextBridge.exposeInMainWorld` 暴露最小 API等 2 个连续主题

#### 1. Preload 桥梁设计：用 `contextBridge.exposeInMainWorld` 暴露最小 API

Preload 的设计原则是**暴露“业务意图”，而不是暴露“底层能力”**。绝不能把 `ipcRenderer.invoke` 原封不动挂到 `window` 上，否则页面脚本能任意调用所有内部通道。

```ts
// src/preload/index.ts
import { contextBridge, ipcRenderer } from 'electron';
import { IPC_CHANNELS } from '../shared/ipc-contract';

const desktopApi = {
  readNote: (id: string) => ipcRenderer.invoke(IPC_CHANNELS.NOTE_READ, { id }),
  saveNote: (id: string, body: string) =>
    ipcRenderer.invoke(IPC_CHANNELS.NOTE_SAVE, { id, body }),
  onSyncStatus: (cb: (status: string) => void) => {
    const listener = (_event: Electron.IpcRendererEvent, status: string) => cb(status);
    ipcRenderer.on(IPC_CHANNELS.SYNC_STATUS, listener);
    return () => ipcRenderer.removeListener(IPC_CHANNELS.SYNC_STATUS, listener);
  },
};

contextBridge.exposeInMainWorld('desktopApi', Object.freeze(desktopApi));
```

> **生产避坑**：事件订阅函数务必返回取消订阅的 `cleanup` 闭包（如上例 `removeListener`），并且不要把 `Electron.IpcRendererEvent` 原对象透传给渲染层，否则渲染层会顺藤摸瓜拿到 `event.sender`。

#### 2. IPC 通信模式：`invoke/handle` 双向异步 vs `send/on` 单向通知

Electron IPC 分为两类典型语义，混用会导致异常吞没或内存泄漏：

| 模式 | 方向 | 是否返回 Promise | 适用场景 |
| --- | --- | --- | --- |
| `ipcRenderer.invoke` + `ipcMain.handle` | 渲染 → 主 | 是（含异常序列化） | 读写数据库、弹出文件框、查询系统状态 |
| `webContents.send` + `ipcRenderer.on` | 主 → 渲染 | 否（推送流） | 下载进度、托盘点击、更新就绪提示 |
| `ipcRenderer.send` + `ipcMain.on` | 渲染 → 主 | 否（发后即忘） | 窗口最小化/最大化、纯 UI 埋点通知 |
| `ipcRenderer.sendSync` | 渲染 → 主 | 同步阻塞渲染线程 | **生产禁用**：易造成界面卡死与死锁 |

> **生产避坑**：在 `ipcMain.handle` 注册前先核验 `event.senderFrame?.url` 是否来自受信任的本地页面源，防止未来接入多标签页或 iframe 时被非预期子框架调用。

### 第 6 课 `【核心必学】` 类型安全 IPC 封装：共享契约 Schema 与参数运行时校验

TypeScript 的类型只在编译期生效，IPC 边界传输的是结构化克隆后的运行时数据。推荐用“通道常量 + Zod Schema”双保险：

```ts
// src/shared/ipc-contract.ts
import { z } from 'zod';

export const IPC_CHANNELS = {
  NOTE_READ: 'note:read',
  NOTE_SAVE: 'note:save',
  SYNC_STATUS: 'sync:status',
} as const;

export const SaveNoteSchema = z.object({
  id: z.string().regex(/^[a-zA-Z0-9_-]{1,64}$/),
  body: z.string().max(512_000),
});
export type SaveNoteInput = z.infer<typeof SaveNoteSchema>;

// src/main/ipc/registerNoteHandlers.ts
import { ipcMain } from 'electron';
import { IPC_CHANNELS, SaveNoteSchema } from '../../shared/ipc-contract';

export function registerNoteHandlers(saveToDb: (input: SaveNoteInput) => Promise<void>): void {
  ipcMain.handle(IPC_CHANNELS.NOTE_SAVE, async (event, rawInput: unknown) => {
    if (!event.senderFrame?.url.startsWith('app://local/')) {
      throw new Error('Unauthorized IPC sender');
    }
    const parsed = SaveNoteSchema.parse(rawInput); // 越界或畸形输入直接拒绝
    await saveToDb(parsed);
    return { ok: true };
  });
}
```

> **生产避坑**：给所有字符串/数组字段加上 `.max()` 上限，防止渲染层异常死循环发来数百 MB 字符串把主进程内存撑爆。

### 第 7 课 `【核心必学】` Electron 文件、对话框与协议安全：自定义 `app://` 协议防目录穿越

打包后避免直接用 `file://` 加载本地静态资源（`file://` 同源限制混乱且易受相对路径攻击），改用 `protocol.handle` 注册自定义 `app://` 协议并严格防目录穿越（`../`）：

```ts
// src/main/protocol.ts
import { net, protocol } from 'electron';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

export function registerAppProtocol(rendererDistDir: string): void {
  const safeRoot = path.resolve(rendererDistDir);
  protocol.handle('app', (request) => {
    const { pathname } = new URL(request.url);
    const relativePath = pathname === '/' ? 'index.html' : decodeURIComponent(pathname).slice(1);
    const resolved = path.resolve(safeRoot, relativePath);
    if (!resolved.startsWith(safeRoot + path.sep)) {
      return new Response('Forbidden', { status: 403 });
    }
    return net.fetch(pathToFileURL(resolved).toString());
  });
}
```

> **生产避坑**：`resolved.startsWith(safeRoot)` 不加 `path.sep` 是经典漏洞——攻击者请求 `../dist-secret/key.txt` 也会通过前缀匹配！务必拼接 `+ path.sep` 或使用 `path.relative()` 判断不以 `..` 开头。

---

## 阶段三：Tauri 2 Commands 与 Capabilities 权限模型（第 8–10 课）

### 第 8 课 Tauri 2 `#[tauri::command]` 与异步状态管理 `tauri::State等 2 个连续主题

#### 1. Tauri 2 `#[tauri::command]` 与异步状态管理 `tauri::State

Tauri 2 的每个后端接口都是一个带 `#[tauri::command]` 宏的 Rust 函数，共享连接池或配置通过 `tauri::State` 安全注入：

```rust
// src-tauri/src/commands/notes.rs
use std::sync::Arc;
use tokio::sync::Mutex;
use tauri::State;

pub struct AppState {
    pub db_path: String,
    pub write_lock: Arc<Mutex<()>>,
}

#[derive(serde::Serialize)]
pub struct NoteDto {
    pub id: String,
    pub title: String,
}

#[tauri::command]
pub async fn get_note(id: String, state: State<'_, AppState>) -> Result<NoteDto, String> {
    if id.is_empty() || id.len() > 64 {
        return Err("invalid note id".into());
    }
    let _guard = state.write_lock.lock().await;
    Ok(NoteDto {
        id,
        title: format!("Loaded from {}", state.db_path),
    })
}
```

> **生产避坑**：只要命令内部涉及磁盘 IO、SQLite 查询或网络请求，就必须声明为 `async fn`（或在同步命令里用 `spawn_blocking`），否则会直接阻塞主线程导致整个桌面窗口无响应。

#### 2. 前端调用与事件双向通信：`invoke`、`listen` 与 `Channel` 流式输出

Tauri 2 除了传统的 `invoke` 与全局 `listen` 事件外，还引入了高性能的 **`Channel<T>`**，专门用于文件下载进度、AI Token 流式输出、日志尾部推送等高频单向流：

```ts
// src/services/tauriBridge.ts
import { Channel, invoke } from '@tauri-apps/api/core';

export interface ProgressEvent {
  phase: 'started' | 'chunk' | 'done';
  bytes: number;
}

export async function runExportTask(
  targetName: string,
  onProgress: (ev: ProgressEvent) => void,
): Promise<string> {
  const channel = new Channel<ProgressEvent>();
  channel.onmessage = onProgress;
  return invoke<string>('export_report', { targetName, onProgress: channel });
}
```

> **生产避坑**：高频进度（如每秒上百次）切忌用全局 `app.emit()` 广播，改用 `Channel<T>` 点对点回传，避免无谓的 JSON 跨窗口广播开销。

### 第 9 课 Tauri 2 Capabilities 权限系统：最小权限声明与 ACL 隔离等 2 个连续主题

#### 1. Tauri 2 Capabilities 权限系统：最小权限声明与 ACL 隔离

Tauri 2 相比 Tauri 1 最大的安全升级就是 **Capabilities 声明式 ACL**：每个窗口默认零权限，必须显式列出允许调用的插件能力与作用域（scope）：

```json
{
  "$schema": "../gen/schemas/desktop-schema.json",
  "identifier": "main-window-cap",
  "description": "主窗口仅允许读取自身应用数据目录内的报告文件",
  "windows": ["main"],
  "permissions": [
    "core:default",
    "dialog:allow-open",
    {
      "identifier": "fs:allow-read-text-file",
      "allow": [{ "path": "$APPDATA/reports/**" }]
    }
  ]
}
```

> **生产避坑**：永远不要为了省事给生产窗口写 `"fs:default"` 或 `"shell:allow-execute"` 无参数通配符；精确到子窗口（`"windows": ["settings"]`）和目录通配（`$APPDATA/reports/**`）才是 Capabilities 的正确用法。

#### 2. Rust 端错误处理与类型契约：`thiserror` 序列化给 TypeScript

把所有错误都 `.map_err(|e| e.to_string())` 会让前端只能靠正则匹配错误文案决定弹什么提示。生产项目推荐使用结构化错误枚举：

```rust
// src-tauri/src/error.rs
use serde::Serialize;

#[derive(Debug, thiserror::Error)]
pub enum AppError {
    #[error("输入参数不合法: {0}")]
    InvalidInput(String),
    #[error("文件未找到")]
    NotFound,
    #[error("内部存储错误")]
    Storage,
}

impl Serialize for AppError {
    fn serialize<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: serde::Serializer,
    {
        #[derive(Serialize)]
        struct WireError<'a> {
            code: &'static str,
            message: &'a str,
        }
        let code = match self {
            AppError::InvalidInput(_) => "INVALID_INPUT",
            AppError::NotFound => "NOT_FOUND",
            AppError::Storage => "STORAGE_ERROR",
        };
        let msg = self.to_string();
        WireError { code, message: &msg }.serialize(serializer)
    }
}
```

> **生产避坑**：永远不要把数据库表结构、绝对磁盘路径或完整堆栈直接透传给 UI 提示框；原始错误写入本地滚动日志文件，向前端返回稳定的 `code` 与友好 `message`。

### 第 10 课 安全边界审计：拒绝任意 Shell 执行、路径规范化与 CSP 锁定等 2 个连续主题

#### 1. 安全边界审计：拒绝任意 Shell 执行、路径规范化与 CSP 锁定

即使后端是内存安全的 Rust，只要开放了不加校验的文件路径或命令行参数，一样会出现命令注入与任意文件覆盖：

- **禁止拼接 Shell**：不要写 `Command::new("sh").arg("-c").arg(user_input)`；一律使用参数数组传参，或用纯 Rust 库替代外部命令。
- **规范化防软链越界**：写文件前先校验目标目录经过 `dunce::canonicalize`（或去除软链）后仍位于授权根目录之内。
- **锁死 `tauri.conf.json` 中的 CSP**：设置 `app.security.csp`，禁止随意加载未知脚本源。

> **生产避坑**：Tauri 的 `shell` 插件在 Windows 上打开 `.bat` / `.cmd` 时同样存在参数转义注入风险；只允许执行预编译、绝对路径可控且通过白名单验证的 Sidecar 二进制。

#### 2. 从 Electron 渐进迁移至 Tauri 2：Web 层复用与能力替换清单

成熟项目不需要一次性推倒重写，可先抽离前端层里所有直接引用 `window.require` / `ipcRenderer` 的代码为统一的 `DesktopAdapter` 接口，再逐项替换实现：

| Electron 能力 | Tauri 2 对应方案 | 迁移注意事项 |
| --- | --- | --- |
| `ipcMain.handle` / `ipcRenderer.invoke` | `#[tauri::command]` + `invoke()` | 参数名默认 camelCase / snake_case 自动映射 |
| `better-sqlite3`（主进程） | `rusqlite` 或 `tauri-plugin-sql` | 推荐 Rust 侧封装仓储层，避免裸 SQL 暴露前端 |
| `electron-store` | `tauri-plugin-store` | 敏感令牌改用系统钥匙串（Keyring） |
| `electron-updater` | `tauri-plugin-updater` | 需重新生成 Minisign 公私钥对 |
| Node 原生工具库 | Rust Crate 或独立 Sidecar | 评估纯前端 WASM 是否可替代以减重 |

> **生产避坑**：迁移阶段最容易忽略的是系统托盘图标和字体缩放差异；建议先用 MVP 分支跑通主流程和安装包签名链路，再决定全量切换。

---

## 阶段四：原生系统能力与本地数据持久化（第 11–13 课）

### 第 11 课 本地 SQLite 嵌入式存储：WAL、迁移脚本与防多窗口写锁等 2 个连续主题

#### 1. 本地 SQLite 嵌入式存储：WAL、迁移脚本与防多窗口写锁

桌面端本地数据存储首选 SQLite（深入原理与调优见 [《SQLite 与本地优先》](../sqlite-local-first-course/SQLite嵌入式数据库与LocalFirst应用实战教程.html)）。无论在 Electron 主进程还是 Tauri Rust 核心，连接建立时都必须执行这组生产 `PRAGMA`：

```sql
PRAGMA journal_mode = WAL;          -- 读写并发不阻塞
PRAGMA synchronous = NORMAL;        -- 兼顾断电安全与写入吞吐
PRAGMA foreign_keys = ON;           -- 每个连接必须显式开启
PRAGMA busy_timeout = 5000;         -- 遇锁等待 5 秒避免瞬时报错
```

> **生产避坑**：多窗口桌面应用绝不能让每个窗口各自开直连写 SQLite！务必统一收敛到主进程 / Rust Core 的单个仓储服务（单一写队列），版本升级用 `PRAGMA user_version` 驱动幂等迁移脚本，并在迁移前自动备份 `.db` 文件。

#### 2. 文件系统与监听：安全读写应用目录、原子落盘与防数据损坏

桌面软件随时可能遇到笔记本断电、强杀进程或杀毒软件短暂占用文件。直接 `writeFileSync(configPath, json)` 一旦写到一半崩了，配置文件就会变成 0 字节导致下次打不开软件。标准做法是**原子落盘（写临时文件 → `fsync` → 原子重命名覆盖）**：

```ts
// src/main/fsAtomic.ts
import fs from 'node:fs/promises';
import path from 'node:path';

export async function writeFileAtomic(targetPath: string, content: string): Promise<void> {
  const dir = path.dirname(targetPath);
  await fs.mkdir(dir, { recursive: true });
  const tempPath = `${targetPath}.${process.pid}.${Date.now()}.tmp`;
  const handle = await fs.open(tempPath, 'w');
  try {
    await handle.writeFile(content, 'utf8');
    await handle.sync(); // 确保刷盘后再替换
  } finally {
    await handle.close();
  }
  await fs.rename(tempPath, targetPath);
}
```

> **生产避坑**：Windows 下杀毒软件扫描或旧句柄未释放可能导致 `fs.rename` 偶发 `EPERM` / `EBUSY`，建议封装 3 次短间隔退避重试；同时将临时文件建在目标文件**同一目录**，保证在同一磁盘分区内完成原子移动。

### 第 12 课 多窗口管理：单实例锁、主/子窗口生命周期与窗口状态持久化等 2 个连续主题

#### 1. 多窗口管理：单实例锁、主/子窗口生命周期与窗口状态持久化

双击两次桌面图标不该弹出两个互抢数据库的进程。桌面应用启动第一件事是抢占**单实例锁（Single Instance Lock）**：

```ts
// src/main/singleInstance.ts
import { app, BrowserWindow } from 'electron';

export function ensureSingleInstance(getMainWindow: () => BrowserWindow | null): boolean {
  const gotLock = app.requestSingleInstanceLock();
  if (!gotLock) {
    app.quit();
    return false;
  }
  app.on('second-instance', () => {
    const win = getMainWindow();
    if (!win) return;
    if (win.isMinimized()) win.restore();
    win.show();
    win.focus();
  });
  return true;
}
```

> **生产避坑**：持久化窗口宽高与位置 `(x, y, width, height)` 后，下次启动必须校验该坐标是否仍在当前连接的任意显示器 `workArea` 范围内——用户拔掉外接副屏后直接按旧坐标恢复，窗口会跑到屏幕外面“凭空消失”。

#### 2. 系统托盘、应用菜单与上下文菜单跨平台适配

托盘与菜单直接决定了桌面应用“像不像原生软件”：

- **Windows / Linux 托盘图标**：常使用彩色 `.ico` / `.png`（16×16 / 32×32），支持左键唤醒主窗口、右键弹出精简菜单。
- **macOS 菜单栏图标**：使用纯黑透明模板图（Template Image，`isTemplate: true`），自动适配浅色/深色菜单栏。
- **隐藏到托盘 vs 彻底退出**：点击关闭按钮（`close`）时若开启“最小化到托盘”，需用全局标志位 `isQuitting` 区分用户主动点“退出”菜单与仅关闭窗口。

> **生产避坑**：在 macOS 上删除应用菜单中的“编辑（复制/粘贴/全选）”角色（`role: 'copy'` 等）会导致输入框内 `Cmd+C` / `Cmd+V` 失效！自定义菜单时务必保留标准 Edit 角色。

### 第 13 课 全局快捷键、原生通知、剪贴板与深色模式联动等 2 个连续主题

#### 1. 全局快捷键、原生通知、剪贴板与深色模式联动

系统级交互要遵循“克制且可撤销”的礼仪：

- **全局快捷键**：注册前检查返回值（可能与其他软件冲突），允许用户在设置页自定义或一键关闭；应用退出前务必 `unregisterAll()`。
- **原生通知**：仅用于高价值后台完成事件，避免高频弹打扰；Windows 通知需要正确配置 `AppUserModelId`（与安装器一致）。
- **剪贴板**：只读用户主动触发的操作（如点击“从剪贴板导入”），**严禁后台轮询监听用户剪贴板内容**（隐私与合规高危红线）。
- **主题联动**：监听 `nativeTheme.on('updated')`（Electron）或 `window.theme()`（Tauri）即时切换亮暗主题。

> **生产避坑**：在 macOS 上发送原生通知或访问屏幕录制/辅助功能权限前，务必先检测系统授权状态并给出清晰引导文案，避免弹窗被拒绝后功能静默失效。

#### 2. 桌面端 AI Sidecar 架构：挂载 Python / llama.cpp 子进程与健康回收

想把本地模型推理（`llama.cpp`）、文档解析或 Python 自动化引擎（参考 [《Python 零基础到就业》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)）打包进桌面端，主流方案是 **Sidecar（伴生子进程）架构**：

```text
+-------------------------------------------------------+
| Desktop Core (Electron Main / Tauri Rust)             |
|  1. 动态分配空闲本机端口 127.0.0.1:0                    |
|  2. 生成一次性随机 Bearer Token 注入子进程 env          |
|  3. 周期健康检查 /health + 超时重启限次                  |
|  4. 退出或崩溃时强制杀死子进程树，零孤儿进程残留          |
+----------------------------^--------------------------+
                             | Loopback 私有鉴权调用
+----------------------------v--------------------------+
| Sidecar Process (pyinstaller / llama-server)          |
|  - 仅绑定 127.0.0.1，严禁监听 0.0.0.0 暴露到局域网       |
+-------------------------------------------------------+
```

> **生产避坑**：Sidecar 监听端口必须同时满足两个硬条件：**仅绑定 `127.0.0.1` 回环地址** + **校验每次启动随机生成的 Token**。否则同一局域网设备或恶意网页脚本可以通过 localhost 跨站调用你的本地推理接口。另外退出时必须清理子进程组（Windows Job Object / Unix PGID），防止残留几 GB 显存的僵尸进程。

---

## 阶段五：打包、代码签名、自动更新与性能监控（第 14–15 课）

### 第 14 课 打包与安装器实战：`electron-builder` 与 Tauri Bundler（NSIS/DMG/AppImage）等 2 个连续主题

#### 1. 打包与安装器实战：`electron-builder` 与 Tauri Bundler（NSIS/DMG/AppImage）

打包脚本必须进版本库并可在 CI 中稳定复现，严禁依赖某台开发机桌面的手工拖拽打包：

```yaml
# electron-builder.yml（精简生产骨架）
appId: com.example.desktoptodo
productName: DesktopTodo
directories:
  output: release
files:
  - out/**/*
  - package.json
win:
  target:
    - target: nsis
      arch: [x64, arm64]
nsis:
  oneClick: false
  perMachine: false
  allowToChangeInstallationDirectory: true
mac:
  target: [dmg, zip]
  hardenedRuntime: true
  entitlements: build/entitlements.mac.plist
  entitlementsInherit: build/entitlements.mac.plist
linux:
  target: [AppImage, deb]
  category: Utility
```

> **生产避坑**：macOS 发布的自动更新必须同时产出 **`zip`（更新器解压替换用）** 与 **`dmg`（首次安装分发用）**；Windows 推荐 `perMachine: false` 按当前用户目录安装，既减少 UAC 弹窗拦截，也降低更新权限失败率。

#### 2. Windows Authenticode 与 macOS Developer ID 代码签名 + 公证

未签名的安装包在 Windows 会弹刺眼的 SmartScreen 拦截框，在 macOS 会直接提示“已损坏，无法打开”。签名流程如下：

```text
CI 构建产物 (.exe/.msi/.app/.dmg)
   ├── Windows: Authenticode (EV 证书 / Azure Trusted Signing / 硬件令牌 + 时间戳服务)
   │      -> 校验 signtool verify /pa /v app.exe
   └── macOS: Developer ID Application 签名 (启用 Hardened Runtime)
          -> 提交 notarytool 公证 -> stapler staple 装订票据
          -> 校验 spctl --assess --type execute --verbose App.app
```

> **生产避坑**：签名时**务必附加 RFC 3161 时间戳服务器**。否则证书一旦到期，以前发布过的所有历史版本安装包都会突然变成“签名已失效”。另外证书私钥（`.pfx` / `.p12`）只能存在 CI 加密 Secret 或硬件密钥库中，绝不能提交进 Git 仓库。

### 第 15 课 自动更新安全校验：签名验签、增量更新与灰度回滚防篡改等 3 个连续主题

#### 1. 自动更新安全校验：签名验签、增量更新与灰度回滚防篡改

自动更新本质上是“让软件自动下载并执行一段远端代码”，一旦渠道被劫持后果极其严重。安全底线如下：

1. **强签名校验**：Tauri Updater 强制使用 Minisign 非对称公钥验签（私钥离线托管）；Electron 须校验安装包签名与发布清单 SHA-512 摘要一致。
2. **仅接受 HTTPS 与受控发布源**：清单文件与安装包必须经过加密传输，并在 CI 发布时自动生成 `latest.json` / `latest.yml`。
3. **分阶段灰度与紧急止血**：按 `5% -> 25% -> 100%` 放量；预留“最小兼容版本”与停更开关，一旦崩溃率飙升立刻撤回清单指针。

> **生产避坑**：在用户正在编辑文档或写 SQLite 事务时，绝不能静默强制重启！统一采用“后台下载完成 → 校验通过 → 顶部非阻塞提示‘重启以应用更新’”，等用户确认或下次退出时替换。

#### 2. 内存与冷启动性能优化：懒加载、WebView 复用与包体积裁剪

桌面端用户对“双击到看见首屏”的耗时极其敏感。按收益排序抓这四件事：

- **首屏先出壳**：窗口先 `show: true` 呈现骨架或轻量背景，重型插件、SQLite 历史索引与 Sidecar 在首屏渲染后再异步预热。
- **裁剪包体积**：Electron 审查 `node_modules` 是否把测试库/源码误打进 `asar`；Tauri Rust 发布配置开启 `lto = true`、`codegen-units = 1`、`strip = true`、`opt-level = "s"`。
- **减少多余进程与常驻窗口**：设置页、关于页按需创建并在关闭时销毁，不要启动时把 5 个隐藏窗口全建好占内存。
- **回归测试自动化**：桌面渲染层 UI 与关键交互流可结合 [《前端测试 Playwright/Vitest》](../frontend-testing-playwright-vitest/前端测试_Playwright_Vitest_A11y与国际化实战教程.html) 做无回归护栏。

> **生产避坑**：Rust 发布优化开启 `strip = true` 会剔除崩溃堆栈符号；上线前务必在 CI 把带符号的二进制或 PDB/dSYM 归档到私有符号库，便于事后还原线上崩溃栈。

#### 3. 崩溃日志、离线诊断包、隐私合规与反恶意注入 Checklist

桌面客户端运行在千奇百怪的终端环境里，**可控的离线诊断包**是排障效率倍增器：

- **本地滚动日志**：按天/按大小切分（如单文件 10 MB、最多保留 5 份），严禁无限追加撑满用户 C 盘。
- **一键导出脱敏诊断包**：仅打包应用版本、OS 版本、WebView 版本、最近错误日志摘要；导出前正则脱敏用户名、路径中的敏感标识、Token 与业务正文，且**仅在用户明确点击时上传或保存**。
- **隐私政策与卸载清理**：提供清晰的本地数据目录说明与彻底退出/卸载选项；严禁隐藏进程驻留、严禁静默修改系统启动项或挟持文件关联。

> **生产避坑**：Electron 默认未捕获异常会导致弹窗卡死或白屏；在主进程入口注册 `process.on('uncaughtException')` 与渲染进程 `render-process-gone` 事件，记录日志后引导用户安全重启或导出诊断报告。

---

##### 毕业最小交付（1 个能拿出手的作品）

**做什么**：做一个本地笔记桌面端的 IPC 安全内核：只允许白名单命令，拒绝目录穿越与畸形输入，并给出 Tauri 2 的落盘命令骨架。

**Lv1｜零基础最小版（Node 24 LTS 主机验证 + Electron/Tauri 2 工程；本机无 Rust/Cargo，Tauri 未实机编译）**

1. **建目录与最低版本**：准备 Node 24 LTS；开发桌面壳另装官方 Rust stable 与 Tauri 2 CLI。执行：
   - Windows PowerShell：`New-Item -ItemType Directory -Force desktop-ipc; Set-Location desktop-ipc`
   - macOS/Linux：`mkdir -p desktop-ipc && cd desktop-ipc`
2. **写入完整代码**：保存为 `ipc_guard.mts`，以下 51 行先在主机验证 Renderer 到主进程的白名单边界：

```typescript
import assert from 'node:assert/strict';
import { resolve, sep } from 'node:path';

type SaveNote = { title: string; body: string };
const ROOT = resolve('notes');
const allowedCommands = new Set(['note:save', 'note:read']);

function cleanPath(title: string): string {
  // resolve 后必须仍在 notes 根目录，不能只做字符串 startsWith。
  const target = resolve(ROOT, title + '.json');
  if (!target.startsWith(ROOT + sep)) throw new Error('E_PATH');
  return target;
}

function validate(raw: unknown): SaveNote {
  if (typeof raw !== 'object' || raw === null) throw new Error('E_SCHEMA');
  const value = raw as Partial<SaveNote>;
  if (typeof value.title !== 'string' || !/^[a-z0-9-]{1,40}$/.test(value.title)) {
    throw new Error('E_SCHEMA');
  }
  if (typeof value.body !== 'string' || value.body.length > 10_000) {
    throw new Error('E_SCHEMA');
  }
  return { title: value.title, body: value.body };
}

function invoke(cmd: string, raw: unknown): { path: string; note: SaveNote } {
  // IPC 入口先验命令白名单，任何 Renderer 都不能临时申请浏览器未声明能力。
  if (!allowedCommands.has(cmd)) throw new Error('E_IPC_DENIED');
  const note = validate(raw);
  return { path: cleanPath(note.title), note };
}

let blocked = 0;
function expectError(action: () => unknown, code: string): void {
  try {
    action();
  } catch (error) {
    assert.equal((error as Error).message, code);
    blocked++;
    return;
  }
  throw new Error(`expected ${code}`);
}

const accepted = invoke('note:save', { title: 'note-1', body: '离线笔记' });
expectError(() => invoke('fs:read', '/etc/passwd'), 'E_IPC_DENIED');
expectError(() => cleanPath('../secret'), 'E_PATH');
expectError(() => invoke('note:save', { title: '', body: 'x' }), 'E_SCHEMA');
expectError(() => invoke('note:save', { title: 'note-1', body: 'x'.repeat(10001) }), 'E_SCHEMA');
const escaped = !accepted.path.startsWith(ROOT + sep);
console.log(`allowed=${accepted.note.title} blocked=${blocked} escaped=${escaped}`);
```

3. **运行命令与预期输出**：执行 `node ipc_guard.mts`，预期输出：
`allowed=note-1 blocked=4 escaped=false`
4. **真实报错与修法**：若错误暴露 `Error: E_IPC_DENIED` 并伴随 `fs:read` 调用，说明 Renderer 试图访问裸文件系统接口；修法是一行从 preload 删除 `/etc/passwd` 所属的通用 `fs:read` 通道，只保留声明式白名单命令与 Schema 校验。

**Lv2｜进阶升级（Tauri 2 command + 应用沙箱目录 + 标准分层）**

目录树（≤72 列）：
```text
tauri-notes/
├── src/renderer/{App.tsx,api.ts}
├── src-tauri/src/{lib.rs,commands/note.rs,fs/guard.rs}
├── src-tauri/Cargo.toml
├── src-tauri/tauri.conf.json
├── src-tauri/capabilities/default.json
├── migrations/001_notes.sql
├── release/{signing.README.md,rollback.json}
└── .github/workflows/desktop-release.yml
```

在 `src-tauri/src/commands/note.rs` 增加 30 行，用 `app_data_dir` 和字符白名单完成落盘：
```rust
use tauri::Manager;

#[derive(serde::Deserialize)]
struct SaveNote {
    title: String,
    body: String,
}

#[tauri::command]
fn save_note(app: tauri::AppHandle, input: SaveNote) -> Result<String, String> {
    // 入参先限长，避免超大正文拖垮 WebView 与磁盘。
    if input.title.is_empty() || input.title.len() > 80 || input.body.len() > 100_000 {
        return Err("E_SCHEMA".into());
    }
    let root = app.path().app_data_dir().map_err(|_| "E_PATH")?;
    std::fs::create_dir_all(&root).map_err(|_| "E_IO")?;
    // 白名单校验必须“拒绝”非法字符；过滤后继续会把 ../../secret 静默改成 secret。
    if !input
        .title
        .chars()
        .all(|ch| ch.is_ascii_alphanumeric() || ch == '-')
    {
        return Err("E_PATH".into());
    }
    let path = root.join(format!("{}.json", input.title));
    let bytes = serde_json::to_vec(&input).map_err(|_| "E_JSON")?;
    std::fs::write(&path, bytes).map_err(|_| "E_IO")?;
    Ok(path.to_string_lossy().into_owned())
}
```
预期接入后 `cargo tauri build` 生成签名包并输出 `Built application at <OUTPUT_PATH>`；本机无 Rust/Cargo 与图形桌面环境，未实机编译。

**Lv3｜准上线加固**
- **配置与密钥**：签名私钥、公证书口令与更新源 Token 放 CI Secret，仓库只留 `.env.example` 与权限模板，源码零密钥，Tauri capability 按窗口最小授权。
- **日志、追踪与健康**：结构化日志带 `trace_id/command/duration_ms`，笔记标题与路径脱敏；`app_health` 命令检查数据库可写、schema 版本和磁盘余量。
- **稳定性**：保存写临时文件后原子重命名，按笔记 id 幂等；网络同步 3 秒超时、指数退避；退出事件先落盘并释放数据库锁，避免半写文件。
- **进程与请求安全**：Electron 强制 `contextIsolation=true`、`nodeIntegration=false`、CSP 禁 `unsafe-eval`；Tauri 只暴露命令白名单，禁用任意路径与 shell 权限。
- **CI 与回滚**：CI 跑 Node 安全用例、Rust clippy、签名及 SBOM 校验；保留上一版安装包与数据库迁移回滚脚本，签名失败禁止发布。
- **可测验收**：`contextIsolation=true`、CSP 无 `unsafe-eval`、路径穿越请求 100% 拒绝；安装包签名校验通过，冷启动与安装包体积达门槛。
- **简历句**：完成 Tauri 笔记应用，安全用例 3/3、路径穿越 0 通过，安装包不超过 20MB、冷启动不超过 800ms。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：Electron / Tauri 2 上线前安全与合规红线清单

- [ ] Electron 确认 `nodeIntegration: false`、`contextIsolation: true`、`sandbox: true`、`webSecurity: true`
- [ ] Preload 仅暴露最小语义方法，未直接暴露 `ipcRenderer` 或 Node 模块
- [ ] 已配置严格 CSP、`will-navigate` 拦截与 `shell.openExternal` 协议域名白名单
- [ ] 自定义协议（`app://`）及文件读写接口均已校验规范化路径防 `../` 目录穿越
- [ ] Tauri 2 Capabilities 按窗口划分最小权限，无全局泛通配 `fs` / `shell` 权限
- [ ] 所有 IPC / Command 入参均通过运行时校验与长度上限约束
- [ ] Sidecar 仅监听 `127.0.0.1` 且校验随机启动 Token，退出时清理进程树
- [ ] 自动更新开启强签名验签与灰度止血，证书私钥未进入代码仓库
- [ ] 本地 SQLite 已开启 `WAL`、`foreign_keys = ON`、`busy_timeout` 并支持升级前备份
- [ ] 诊断日志已脱敏且限制容量上限，无后台偷读剪贴板等越界行为

#### 附录 B：打包签名与跨平台常见故障排查表

| 现象 | 常见根因 | 排查与修复方向 |
| --- | --- | --- |
| 打包后白屏 / 静态资源 404 | 路由用了 BrowserRouter 或资源路径是绝对 `/assets` | 改用 Hash 路由或配置 Vite `base: './'` 并核验 `app://` 协议 |
| Windows 报 SmartScreen 未知发布者 | 安装包未做 Authenticode 签名或新证书信誉未积累 | 接入正式签名与时间戳，确认主程序与安装器均已签名 |
| macOS 提示“已损坏，无法打开” | 缺少 Developer ID 签名、未公证或票据未装订 | 执行 `spctl --assess` 与 `xcrun stapler validate` 逐项检查 |
| SQLite 报 `database is locked` | 多连接/多窗口并发写且未开 WAL 或 `busy_timeout` | 收敛到单一写者服务，补齐连接初始化 `PRAGMA` |
| Sidecar 退出后依然占端口/内存 | 主进程未在 `before-quit` 杀死子进程树 | 使用进程组 / Job Object 绑定生命周期并加启动残留清理 |
| Linux 下 AppImage 无法启动 | 缺少 `libfuse2` 或 WebKitGTK 版本过低 | 同步提供 `.deb` / `.rpm` 包，文档标注系统依赖 |

#### 附录 C：桌面端高频 API 与 CLI 速查卡

| 场景 | Electron | Tauri 2 |
| --- | --- | --- |
| 获取应用数据目录 | `app.getPath('userData')` | `app.path().app_data_dir()` |
| 单实例锁 | `app.requestSingleInstanceLock()` | `tauri-plugin-single-instance` |
| 安全存储密钥/Token | `safeStorage.encryptString()` | `keyring` Crate / 系统钥匙串 |
| 全局快捷键 | `globalShortcut.register()` | `tauri-plugin-global-shortcut` |
| 调试与构建打包 | `electron-vite build && electron-builder` | `cargo tauri dev` / `cargo tauri build` |
| 校验 macOS 签名公证 | `codesign -dvv` / `spctl --assess` | `codesign -dvv` / `xcrun stapler validate` |
| 校验 Windows 签名 | `signtool verify /pa /v app.exe` | `signtool verify /pa /v app.exe` |


#### R3 定向补强 · electron-tauri-desktop-course

##### 反适用边界：什么时候不要用
只是给本机命令行工具加进度和几条设置，原生 GUI 或一个本地 Web 服务页面可能比完整 Chromium 桌面包更轻，此时改用本机窗口工具或轻量 WebView 壳；包体不是唯一标准，还要看系统 WebView 版本碎片与需要调用的原生能力。Electron 也不因使用 `preload` 就自动安全：页面仍能加载远程内容时，必须限制导航、窗口创建和权限。开发模式 `http://localhost` 能跨域，不代表打包后的自定义协议、绝对路径与 CSP 行为相同；文件访问能力也不应全部暴露给渲染器。签名的用途是完整性和用户识别，不是代码无漏洞的证明。

##### 学习方法：沿 IPC 与进程边界验收
先画主进程、预加载脚本、渲染页面三层，再列每个通道允许的参数、返回值和错误。实现一个“选择文件后仅显示文件名”的功能，故意传入含 `..` 的路径、超长字符串、非预期对象和重复调用，检查是否在进入文件 API 前被拒绝。每次都在开发版和已打包安装版各验证一次，并检查 DevTools 是否在正式版错误开放。假学习是把 Node API 直接挂到 `window`；完成标准是撤销某个通道后功能明确失败、其余通道不受影响，并能解释为何权限没有扩大。

##### 闭卷自测：桌面安全边界
<details class="qa-box">
<summary>1. 为什么 `contextIsolation: true` 还要限制 preload 暴露的方法？</summary>
<p>隔离防止页面直接改 Electron 对象，但暴露的桥仍可成为任意调用入口。桥必须只提供窄语义动作，并验证参数。</p>
</details>
<details class="qa-box">
<summary>2. 用户选择了文件，为何主进程还要检查路径？</summary>
<p>渲染输入可能被篡改，选择器只证明用户曾经操作。主进程仍校验路径范围、类型、长度与当前会话授权。</p>
</details>
<details class="qa-box">
<summary>3. 更新包下载后何时替换？</summary>
<p>先校验签名与来源，保留失败回退；写入和重启不能在文档保存一半时强行进行，必要时先提示关闭或延迟安装。</p>
</details>

### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`CSP`** | Content Security Policy | 网页安全响应头，限制页面只能加载可信来源资源 |
| **`WAL`** | Write-Ahead Logging | 预写日志：改数据前先写顺序日志，防断电丢数据 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`WebGL`** | Web Graphics Library | 浏览器调显卡画 3D 的标准接口 |
| **`MVP`** | Minimum Viable Product | 最小可行产品：花最少成本先做出核心能用版本去验证 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`SQLite`** | SQLite | 免装服务器的单文件轻型数据库 |
| **`SQL`** | Structured Query Language | 结构化查询语言：跟关系型数据库查数改数的通用语言 |
| **`Git`** | Git | 分布式版本控制工具：记录代码历史、支持分支协作和回滚 |


### 精通级毕业验收项目与交付标准（Electron / Tauri 2 跨平台桌面开发：架构、IPC 安全、原生能力与打包签名（28 课 + 3 附录））

- **综合实战任务**：完成一次工程化构建优化：含类型校验、打包分析、首屏指标与自动化回归脚本。核心检验术语：`CSP`、`WAL`、`IDE`、`API`。
- **安全与边界红线**：锁死依赖版本并核验生产产物不含源码映射敏感信息。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 产出优化前后对比数据（包体积/LCP/INP 或用例通过率） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目装一堆插件却说不清哪项改动真正降低了体积或耗时 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
