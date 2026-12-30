# Vite、现代前端工具链、Monorepo 与微前端实战

> 官方文档直链（100% 离线正文仅把链接作为参考，不加载外部资源）：[Vite 官方文档](https://vite.dev/guide/) · [pnpm Workspace](https://pnpm.io/workspaces) · [Turborepo 文档](https://turbo.build/repo/docs)
>
> 版本基线：`Vite · pnpm Workspace · Turborepo · Module Federation 思路`（具体 API、插件兼容与版本差异以官方最新文档为准）；前置建议：掌握现代 JavaScript、模块化与基础构建概念，建议有 Webpack 或 Vite 使用经验。

前端工具链决定代码如何被解析、转换、缓存、组合和发布。本课从原生 ESM 与 Vite 双管线起步，进入 pnpm Workspace、Turborepo、代码质量门禁，最后剖析微前端的隔离边界、选型取舍与供应链安全。

**离线学习约定**：每课先完成最小闭环，再做边界与失败分支，最后保存可复测证据。正文中的代码、命令和结论均不依赖 CDN、在线字体或远程脚本。

## 阶段一：零基础 · ESM 与 Vite 基础（第 1–5 课）

### 第 1 课：原生 ES Modules 如何改变前端构建史`【零基础必修】`

**大白话与类比**：在 ES Modules（ESM）普及前，浏览器没有统一的模块语法，开发者靠 CommonJS 或全局变量拼接脚本。ESM 相当于给每个文件装上**标准插头（`export`）与插座（`import`）**：依赖关系在运行前即可被静态分析出来，模块默认运行在独立严格作用域中，不再污染 `window`。

**ESM vs CommonJS 核心对比表**：

| 对比维度 | ES Modules（`import` / `export`） | CommonJS（`require` / `module.exports`） |
| :--- | :--- | :--- |
| 加载时机 | 编译期静态分析依赖图 | 运行期动态执行加载 |
| 导出绑定 | 值的实时只读引用 | 值的浅拷贝输出 |
| Tree Shaking | 天然友好（可静态剔除未用导出） | 困难（条件 `require` 无法静态判定） |
| 浏览器原生支持 | 现代浏览器原生支持 `<script type="module">` | 浏览器不原生支持，须打包转译 |

动态 `import('./HeavyModal')` 会返回 Promise 并形成异步分割边界，适合弹窗、图表等点击后才需要的模块。

<!-- WIDGET:build_monorepo_lab -->

**主流开发工具 / IDE**：推荐使用 **WebStorm** 或 **VS Code（ESLint / Prettier / TypeScript 扩展）**，搭配 **Node.js LTS + pnpm + Chrome DevTools**，勿用系统记事本编写代码。

<details>
<summary>参考要点</summary>
静态 import 形成可分析依赖图，动态 import 返回 Promise 并拆出异步边界；循环依赖会带来初始化时序问题，应通过拆分共享模块消除环路。
</details>

### 第 2 课：为什么传统打包器要全量打包`【零基础必修】`

Webpack 类工具启动开发服务器时，会从入口出发遍历依赖图、转换并合并成可加载 chunk，再启动监听服务。项目规模扩大到数千模块时，冷启动必须承担全图解析与转换成本；虽然增量缓存和并行构建能缓解二次改动，但“先全量装配再开服务”的结构决定了冷启动开销随代码量增长。

**传统全量打包 vs Vite 按需 ESM 开发服务流程图**：

```text
【传统打包器 dev】
入口 entry ─► 遍历全量依赖图 ─► 全量编译转换 ─► 生成内存 bundle ─► 启动 devServer ──► 浏览器访问

【Vite dev】
启动 devServer (几乎即时) ─► 仅对 node_modules 裸依赖预构建为 ESM
浏览器请求 /src/main.tsx ─► Vite 仅编译当前被请求的单个模块 ─► 按需返回 + 模块级 HMR
```

<details>
<summary>参考要点</summary>
传统管线先解析依赖图再构建可服务产物；缓存、增量编译和并行转换决定冷启动，不能只盯服务器启动进程本身。
</details>

### 第 3 课：Vite 开发服务器：esbuild 预构建与按需 ESM`【零基础必修】`

Vite 开发期执行两项关键工作：
1. **依赖预构建（optimizeDeps）**：将 `node_modules` 中的 CommonJS / UMD 依赖以及包含数百个内部小文件的 ESM 库（如 `lodash-es`）合并预构建为浏览器可直接消费的单文件 ESM 缓存（默认放在 `node_modules/.vite`），消除瀑布式请求；
2. **源码按需转换**：浏览器请求哪个 `.ts` / `.vue` / `.tsx` 文件，Vite 才即时转换哪个文件，配合 HMR 精确热替换。

```bash
# 打开调试日志观察依赖预构建与缓存命中过程
DEBUG=vite:deps pnpm dev
# 强制忽略本地预构建缓存重新优化（排查旧缓存异常）
pnpm dev --force
```

**常见误区**：预构建缓存仅服务于开发期，**不是生产产物**；新增依赖或修改 `tsconfig`/锁文件触发缓存键失效后，首次启动变慢属正常现象。

<details>
<summary>参考要点</summary>
开发服务器依赖预构建缓存与浏览器原生 ESM；缓存键受配置、锁文件与依赖变化影响，异常时优先查看 optimizeDeps 调试日志。
</details>

> 图解占位 `P-200`：先全量打包再启动 vs 按需 ESM 即开即热开发服务对比。目标文件 `assets/illustrations/vite-monorepo-microfrontends/01-webpack-vs-vite-dev-server.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 4 课：Vite 生产构建：Rollup/Rolldown 思路`【零基础必修】`

开发与生产是目标截然不同的两条管线：

| 对比维度 | 开发期（`vite dev`） | 生产期（`vite build`） |
| :--- | :--- | :--- |
| 模块加载 | 原生 ESM 按需请求（不打包） | 打包为优化后的 chunk |
| 依赖处理 | esbuild 预构建缓存 | Rollup/Rolldown 打包 + Tree Shaking |
| 代码体积 | 未压缩、含完整调试信息 | 压缩混淆、移除开发分支 |
| 文件指纹 | 无内容哈希 | 输出带 `[hash]` 的静态资源 |
| 评估指标 | 冷启动速度、HMR 响应 | 首屏传输字节、缓存命中率、CLS/LCP |

**注**：传统 Vite 生产基于 Rollup，新一代版本逐步演进至 Rolldown 统一引擎，具体版本特性与兼容细节以官方最新文档为准。切勿拿开发期未打包的请求数量判断生产性能。

<details>
<summary>参考要点</summary>
开发优化的是启动、按需与 HMR，生产优化的是传输、缓存、正确性与部署；用各自产物和指标验证，不混用结论。
</details>

### 第 5 课：Vite 配置、脚本与最小工程骨架`【核心必学】`

```typescript
// vite.config.ts：最小生产可用配置骨架
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'node:path';

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
  server: {
    host: '127.0.0.1', // 仅监听本机，防止意外暴露调试服务
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8080',
        changeOrigin: true,
      },
    },
  },
  build: {
    target: 'es2020',
    sourcemap: 'hidden', // CI 上传监控平台后删除公网 .map
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
        },
      },
    },
  },
});
```

配套 `package.json` 应至少明确 `dev`、`typecheck`（`tsc --noEmit`）、`build` 与 `preview` 四条脚本，不能跳过类型检查直接出包。

<details>
<summary>参考要点</summary>
配置与依赖锁定是构建输入；脚本对应可执行的验证动作，避免只留 dev 和 build 而漏掉类型检查与产物预览。
</details>

## 阶段二：入门 · 插件、资产、环境与缓存（第 6–11 课）

### 第 6 课：Vite/Unplugin 插件钩子：开发与构建双阶段`【核心必学】`

Vite 插件兼容 Rollup 核心钩子（`resolveId`、`load`、`transform`），并扩展了开发专有钩子（`configureServer`、`handleHotUpdate`）。使用 `apply: 'serve' | 'build'` 可限定作用阶段，避免开发与生产行为隐性分叉。

```typescript
// plugins/build-banner.ts：仅在构建期为 Markdown/特定模块注入虚拟版本信息
import type { Plugin } from 'vite';

export function virtualBuildInfoPlugin(version: string): Plugin {
  const virtualId = 'virtual:build-info';
  const resolvedId = '\0' + virtualId;
  return {
    name: 'vite-plugin-virtual-build-info',
    resolveId(id) {
      if (id === virtualId) return resolvedId;
    },
    load(id) {
      if (id === resolvedId) {
        return `export const BUILD_VERSION = ${JSON.stringify(version)};`;
      }
    },
  };
}
```

**易错点**：自定义插件遇到非法输入应通过 `this.error(...)` 明确中断构建，不要静默吞掉错误并产出损坏代码。

<details>
<summary>参考要点</summary>
插件是构建管线节点，必须声明执行环境与结果；缓存依赖文件内容和配置，错误让构建失败而不是输出坏产物。
</details>

### 第 7 课：静态资源：public、import、URL 与内联阈值`【核心必学】`

| 资源存放方式 | URL 行为 | 内容哈希指纹 | 内联优化 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| 放 `public/` 目录 | 原样复制至 `dist/` 根目录 | 无 | 无 | `robots.txt`、`favicon.ico`、外部固定引用文件 |
| 源码中 `import img from './a.png'` | 构建生成受控 URL | 有（长期强缓存） | 小于 `assetsInlineLimit`（默认 4KB）自动转 DataURL | 组件图标、业务图片 |
| `new URL('./a.png', import.meta.url).href` | 动态解析相对路径 | 有 | 按阈值处理 | 需按变量拼接有限静态图片 |

**错误写法 vs 正确写法**：
- 错误：`const src = `/assets/${name}.png``（未放 `public/` 时生产打包找不到文件）；
- 正确：使用 `import`、`import.meta.glob` 或 `new URL(..., import.meta.url)` 让构建器可追踪依赖。

<details>
<summary>参考要点</summary>
public 保持路径不参与哈希优化，import 资源参与依赖图；生产长期缓存优先内容指纹，稳定外部路径才放 public。
</details>

### 第 8 课：Vite 环境变量与客户端泄露红线`【核心必学】`

Vite 仅将匹配 `envPrefix`（默认 `VITE_`）的变量替换进客户端产物。**任何以 `VITE_` 开头的变量都会明文打包进浏览器 JS，对所有用户完全公开。**

| 变量示例 | 能否加 `VITE_` 暴露前端 | 安全结论 |
| :--- | :--- | :--- |
| `VITE_API_BASE_URL` | 可以 | 公开接口前缀，非秘密 |
| `VITE_MAP_PUBLIC_KEY` | 谨慎可以 | 须在云控制台配置域名白名单与调用配额上限 |
| `DATABASE_URL` | **严禁** | 数据库连接串，必须仅存服务端环境变量 |
| `OPENAI_API_KEY` / `AWS_SECRET` | **严禁** | 泄露即盗刷资损，必须经后端代理调用 |

`.env.local` 与含真实凭证的文件必须写入 `.gitignore`；CI 密钥仅通过受控 Secrets 注入。

<details>
<summary>参考要点</summary>
决定安全的是是否进入客户端，不是变量名听起来是否敏感；公开 key 即使设计可公开也要限域、限额和可轮换。
</details>

### 第 9 课：HMR 模块图、缓存与状态边界`【核心必学】`

HMR 更新模块时，框架插件尽量保留组件内部状态，但模块顶层创建的定时器、全局事件监听和 WebSocket 连接不会自动回收，反复热更新会造成重复触发与内存泄漏：

```typescript
// timer.ts：通过 import.meta.hot.dispose 清理副作用
const timer = window.setInterval(() => {
  console.log('heartbeat');
}, 10000);

if (import.meta.hot) {
  import.meta.hot.dispose(() => {
    window.clearInterval(timer);
  });
}
```

<details>
<summary>参考要点</summary>
HMR 更新模块并沿接受边界传播；副作用生命周期不清会造成重复，生产更新仍靠构建与缓存版本。
</details>

### 第 10 课：别名、TS Paths 与依赖预构建失效`【核心必学】`

`resolve.alias` 与 `tsconfig.json` 的 `paths` 必须指向同一真实路径，避免运行时解析与类型检查分叉。在 Monorepo 中，直接用 alias 绕过本地包的 `package.json` `exports` 去读 `src/`，容易掩盖“构建产包时漏掉文件或导出路径错误”的问题。

```json
// tsconfig.json 与 vite.config.ts 保持一致
{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": { "@/*": ["src/*"] }
  }
}
```

<details>
<summary>参考要点</summary>
开发与生产解析必须尽量一致；alias 是路径映射不是包 API，优先用 workspace 包入口，调试缓存要先确认输入变化。
</details>

### 第 11 课：构建目标、Legacy 与 Polyfill 边界`【核心必学】`

区分两件不同的事：**语法转译**（`build.target`，如把可选链 `?.` 转成旧语法）与 **API Polyfill**（如为老浏览器补齐 `structuredClone` 或 `Array.prototype.at`）。盲目兼容过旧浏览器会显著放大包体积并拖慢现代设备解析速度；目标范围应依据真实产品埋点的浏览器分布数据确定。

<details>
<summary>参考要点</summary>
语法转译与 API Polyfill 是两件事；目标由用户与合同决定，polyfill 要按实际缺口、加载范围与性能验证。
</details>

## 阶段三：进阶 · 性能工具链、pnpm 与 Monorepo（第 12–17 课）

### 第 12 课：Rspack、SWC、Oxc 与 Biome 的工具链演进`【核心必学】`

| 工具 | 语言实现 | 定位 | 迁移核查重点 |
| :--- | :--- | :--- | :--- |
| **Rspack** | Rust | 高性能兼容 Webpack 生态的打包器 | 自定义 Loader/Plugin 兼容性与产物对比 |
| **SWC** | Rust | JS/TS 转译与压缩 | 装饰器、JSX 运行时与 Babel 插件等价性 |
| **Oxc** | Rust | 解析/Lint/转换基础设施 | 规则覆盖度与 IDE 扩展成熟度 |
| **Biome** | Rust | 统一 Lint + 格式化 | 对 Vue/Svelte 等模板文件的支持边界 |

选型先验证规则等价与产物一致性，再比较构建耗时基准，不盲目追新。

<details>
<summary>参考要点</summary>
工具迁移先验证规则等价与产物行为，再比速度；生态兼容、调试、缓存和回滚成本与基准跑分同样重要。
</details>

### 第 13 课：pnpm 内容寻址存储与硬链接机制`【核心必学】`

pnpm 在全局存储（content-addressable store）中对相同版本的包只存一份实体文件，各项目 `node_modules` 通过硬链接 + 符号链接构造严格的依赖树：
- **省磁盘**：多个项目共用同一份依赖字节，而非复制多份；
- **防幽灵依赖**：未在当前包 `package.json` 显式声明的依赖无法被偶然 `import` 到，提前暴露部署缺失风险。

```ini
# .npmrc：推荐团队基线（严格模式，禁止隐式依赖提升）
shamefully-hoist=false
strict-peer-dependencies=true
save-exact=true
```

**供应链安全提示**：在 CI 统一使用 `pnpm install --frozen-lockfile`，避免未审查的新补丁版本静默混入构建。

<details>
<summary>参考要点</summary>
内容寻址减少重复内容，node_modules 链接表达依赖；构建/运行依赖必须显式声明，部署不能假设开发机链接自动存在。
</details>

### 第 14 课：`workspace:*` 协议与本地包版本边界`【核心必学】`

```yaml
# pnpm-workspace.yaml
packages:
  - 'apps/*'
  - 'packages/*'
```

```json
// packages/ui/package.json：标准共享包出口合同
{
  "name": "@repo/ui",
  "version": "1.0.0",
  "type": "module",
  "main": "./dist/index.cjs",
  "module": "./dist/index.js",
  "types": "./dist/index.d.ts",
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "import": "./dist/index.js",
      "require": "./dist/index.cjs"
    },
    "./styles.css": "./dist/styles.css"
  },
  "peerDependencies": {
    "react": "^18.0.0 || ^19.0.0"
  }
}
```

消费方在 `apps/web/package.json` 声明 `"@repo/ui": "workspace:*"`；使用 `peerDependencies` 可防止 React 等框架在多包内被重复安装导致运行时实例冲突。

<details>
<summary>参考要点</summary>
内部依赖仍要有包合同；workspace 解析不等于无边界源码共享，公开发布要考虑版本替换和 peer 合同。
</details>

### 第 15 课：Monorepo 任务图、包边界与增量影响`【核心必学】`

**允许的无环依赖方向（DAG）**：

```text
apps/web        ──► packages/ui ──► packages/utils
apps/admin      ──► packages/ui
apps/admin      ──► packages/auth ──► packages/utils

禁止方向：
× apps/web ──► apps/admin       (应用间严禁互相依赖)
× packages/utils ──► apps/web   (底层共享包严禁反向依赖业务应用)
```

可通过 ESLint 规则或依赖检查工具在 CI 阻断反向依赖与循环依赖；增量测试与构建按变更影响图（`--filter ...[origin/main]`）计算下游受影响包，而非只测试改动目录本身。

<details>
<summary>参考要点</summary>
允许依赖必须无环且表达领域所有权；增量任务基于真实输入，公共包变更影响所有消费者，不能只看当前目录。
</details>

### 第 16 课：Turborepo 任务管道与哈希输入`【核心必学】`

```json
// turbo.json：声明任务依赖图、输入哈希与产物输出
{
  "$schema": "https://turbo.build/schema.json",
  "globalDependencies": ["tsconfig.base.json", "pnpm-lock.yaml"],
  "tasks": {
    "build": {
      "dependsOn": ["^build"],
      "env": ["VITE_API_BASE_URL"],
      "outputs": ["dist/**"]
    },
    "typecheck": {
      "dependsOn": ["^build"],
      "outputs": []
    },
    "test": {
      "dependsOn": ["build"],
      "outputs": ["coverage/**"]
    },
    "dev": {
      "cache": false,
      "persistent": true
    }
  }
}
```

**易错点**：遗漏 `env` 中影响构建产物的环境变量会导致“命中旧缓存但打出了错误环境地址的包”；遗漏 `outputs` 会导致命中缓存后缺少 `dist/` 文件。

<details>
<summary>参考要点</summary>
任务图决定顺序，缓存键决定能否复用；所有可影响结果的输入与输出都要声明，环境秘密不进入可共享缓存日志。
</details>

### 第 17 课：远程缓存与 CI 产物治理`【核心必学】`

远程缓存权限设计基线：
- **本地开发者**：只读团队缓存（减少误上传污染）；
- **可信主分支 CI**：读写权限，仅构建后上传可信产物；
- **外部 fork PR CI**：完全隔离或禁止读写私有缓存（防止缓存投毒与数据泄露）。

**红线**：严禁将包含用户数据、私钥或未脱敏日志的文件放入共享构建缓存；缓存必须设计为“随时可清空并从源码完整重建”。

<details>
<summary>参考要点</summary>
远程缓存必须可丢弃、权限最小、跨分支隔离；它不能作为唯一产物来源，秘密和用户数据不得进入共享输出。
</details>

## 阶段四：深入 · 质量门禁与微前端架构（第 18–23 课）

### 第 18 课：ESLint Flat Config 与规则分层`【核心必学】`

```javascript
// eslint.config.js：Flat Config 显式数组分层示例
import js from '@eslint/js';
import tseslint from 'typescript-eslint';

export default tseslint.config(
  { ignores: ['**/dist/**', '**/coverage/**', '**/node_modules/**'] },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  {
    files: ['apps/**/*.{ts,tsx}', 'packages/ui/**/*.{ts,tsx}'],
    rules: {
      'no-console': ['warn', { allow: ['warn', 'error'] }],
      '@typescript-eslint/no-unused-vars': ['error', { argsIgnorePattern: '^_' }],
    },
  },
  {
    files: ['scripts/**/*.{js,mjs,cjs}'],
    languageOptions: { globals: { process: 'readonly', console: 'readonly' } },
  }
);
```

阻断规则聚焦真实正确性缺陷；迁移老项目新规则时制定从 `warn` 到 `error` 的分批清理计划，避免长期堆积数百条无视的警告。

<details>
<summary>参考要点</summary>
配置层表达运行环境与文件范围；自动修复优先，阻断规则要稳定高价值，警告需有清零或降级策略。
</details>

### 第 19 课：Prettier、Biome 与格式化边界`【核心必学】`

格式化工具只管缩进、引号、分号与换行；ESLint 只管逻辑缺陷与未用变量。两者同时管控同一规则会导致相互改写死循环（使用 Prettier 时配合 `eslint-config-prettier` 关闭冲突格式规则）。全库一次性格式化须单独提交并避免混入业务功能 PR，防止 diff 无法评审。

<details>
<summary>参考要点</summary>
格式规则交给单一权威工具并锁定版本；质量规则和排版尽量不重复，生成物/外部代码明确忽略。
</details>

### 第 20 课：Husky、lint-staged 与提交门禁`【核心必学】`

```json
// package.json 中的 lint-staged 分层
{
  "lint-staged": {
    "*.{ts,tsx,js,jsx}": ["eslint --fix", "prettier --write"],
    "*.{json,md,css}": ["prettier --write"]
  }
}
```

| 阶段 | 运行内容 | 目标耗时 | 角色 |
| :--- | :--- | :--- | :--- |
| `pre-commit` | `lint-staged`（仅暂存文件） | 秒级 | 快速本地反馈 |
| `pre-push` | 增量类型检查与核心单测 | 数十秒内 | 减少无效 CI 排队 |
| CI 流水线 | 全量/影响图 lint + typecheck + test + build | 分钟级 | 唯一权威合并门禁 |

本地 `--no-verify` 可被跳过，因此**真正不可绕过的质量防线在远端 CI 分支保护规则**。

<details>
<summary>参考要点</summary>
本地钩子优化反馈速度，CI 保障完整可复验；暂存文件检查不是全仓正确性，绕过要有权限和记录。
</details>

### 第 21 课：微前端的核心问题：JS 沙箱与运行时隔离`【核心必学】`

多个独立子应用共处同一浏览器页面时，易互相污染 `window` 全局属性、原型方法、未清理的 `setInterval` 及全局错误监听。qiankun 类框架利用 `Proxy` 或快照做 JS 沙箱，用于**防止意外冲突**。

**安全边界提醒**：前端 JS 沙箱**不是安全隔离边界**——同源脚本仍可读写 Cookie / `localStorage` 并绕过代理。对于不可信第三方页面或外部插件，必须使用**跨域 `iframe`（配 `sandbox` 属性）**与后端权限隔离。

<details>
<summary>参考要点</summary>
沙箱目标是限制共享全局副作用，不是完全安全隔离；第三方不受信代码应进跨域 iframe，普通团队模块优先显式 API。
</details>

### 第 22 课：CSS 隔离、路由与跨应用通信`【核心必学】`

跨应用通信避免直接共享可变全局 Store，改用有版本与来源校验的消息契约：

```typescript
// packages/contracts/src/bus.ts：主从应用最小消息契约
export interface MicroAppMessage<T = unknown> {
  version: 1;
  source: 'shell' | 'orders' | 'billing';
  type: 'auth:expired' | 'route:navigate' | 'theme:change';
  payload: T;
  timestamp: number;
}
```

CSS 隔离强度由弱到强：BEM/前缀约定 → CSS Modules / scoped → Shadow DOM（注意字体与 CSS 变量穿透）→ 跨域 `iframe`。路由须明确**唯一所有者**（通常由主应用拥有浏览器 URL 根路径，子应用仅管理各自 `basename` 下子路由）。

<details>
<summary>参考要点</summary>
跨应用通信用最小公开合同并避免共享内部对象；路由所有权唯一，CSS 隔离按信任与成本选择，订阅必须可释放。
</details>

### 第 23 课：iframe、qiankun 与 Module Federation 的取舍`【核心必学】`

| 方案 | 隔离强度 | 独立部署 | 共享依赖效率 | 典型痛点 |
| :--- | :--- | :--- | :--- | :--- |
| 普通 Monorepo 分包 | 低（构建期合并） | 否（整体发版） | 最高 | 不适合跨组织独立发版 |
| **Module Federation** | 低（需自行防样式/全局冲突） | 是（运行时拉远程模块） | 高（可配 `singleton`） | 版本协商、加载失败降级、供应链校验 |
| **qiankun / 运行时挂载** | 中（Proxy JS 沙箱 + CSS 方案） | 是 | 中 | 沙箱兼容、生命周期泄漏、弹窗层级 |
| **跨域 `iframe`** | 强（浏览器进程/同源级） | 是 | 低（资源各自加载） | 弹窗被裁切、路由同步、双滚动条、通信序列化 |

<details>
<summary>参考要点</summary>
隔离越强通常集成体验成本越高；远程代码加载需版本与完整性控制，内部页面模块多数可先共享包和路由而非微前端。
</details>

## 阶段五：精通 · 微前端落地、桌面与综合案例（第 24–28 课）

### 第 24 课：何时不该上微前端`【核心必学】`

**判断准则**：微前端解决的是**组织规模与独立发布节奏**问题，不是单纯的代码体积问题。若存在以下情况，优先使用普通 Monorepo 包 + 路由懒加载：
- 前端团队总人数少，共用同一套发布节奏；
- 页面之间高频共享复杂表单状态或事务流程；
- 尚未建立起监控、灰度、契约测试与错误边界体系。

<details>
<summary>参考要点</summary>
技术边界应服务组织边界；若发布权和契约尚不清晰，微前端会放大混乱；先用模块边界、包和工作流建立所有权。
</details>

### 第 25 课：Module Federation 与运行时共享依赖`【核心必学】`

远程子应用加载属于运行时网络请求，必须具备超时、错误边界与降级页面，避免单一子应用挂掉导致整个主壳白屏：

```tsx
// 宿主应用加载远程模块时的最小容错结构
import React, { Suspense } from 'react';

const RemoteDashboard = React.lazy(() => import('analytics/Dashboard'));

class RemoteErrorBoundary extends React.Component<
  { fallback: React.ReactNode; children: React.ReactNode },
  { hasError: boolean }
> {
  state = { hasError: false };
  static getDerivedStateFromError() {
    return { hasError: true };
  }
  render() {
    return this.state.hasError ? this.props.fallback : this.props.children;
  }
}

export function DashboardHost() {
  return (
    <RemoteErrorBoundary fallback={<div>报表子模块加载失败，请稍后重试。</div>}>
      <Suspense fallback={<div>正在加载报表模块...</div>}>
        <RemoteDashboard />
      </Suspense>
    </RemoteErrorBoundary>
  );
}
```

<details>
<summary>参考要点</summary>
共享依赖优先框架单例和明确公开库，业务状态不共享；远程加载要有版本、超时、失败隔离与可观测，任何远程故障都可降级。
</details>

### 第 26 课：Monorepo + 微前端的发布与可观测性`【核心必学】`

“同处一个 Git 仓库”不等于线上可以原子化同时替换所有用户浏览器中的子应用。共享设计系统或通信契约升级须遵循**兼容窗口发布波次**：
1. 先发布向后兼容的新版共享包 `@repo/ui` 与 `@repo/contracts`；
2. 各子应用分批灰度升级并观测错误率；
3. 主壳切换并保留独立回滚开关；
4. 所有监控事件携带 `appName`、`appVersion`、`remoteVersion`、`route` 四个维度。

<details>
<summary>参考要点</summary>
仓库原子性不等于线上原子性；先在兼容窗口内升级生产与消费，使用契约测试、灰度、版本指标和独立回滚。
</details>

> 图解占位 `P-201`：Monorepo 共享基础包依赖图与微前端主/子应用隔离壳示意。目标文件 `assets/illustrations/vite-monorepo-microfrontends/02-monorepo-pnpm-microfrontend.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 27 课：Electron 与 Tauri 桌面打包入门`【核心必学】`

| 对比维度 | Electron | Tauri |
| :--- | :--- | :--- |
| 运行时 | 内置 Chromium + Node.js | 复用操作系统 WebView + Rust 后端 |
| 安装包体积与内存 | 较大 | 明显更小 |
| 跨平台渲染一致性 | 极高（固定 Chromium 版本） | 随 Windows/macOS/Linux 系统 WebView 差异变化 |
| 核心安全底线 | 关闭 `nodeIntegration`、开启 `contextIsolation`、严格 `preload` 白名单与 CSP | 严格限制 `capabilities`/权限范围、校验全部 IPC 入参、安装包签名与自动更新校验 |

<details>
<summary>参考要点</summary>
Electron 一致性与控制力高但成本大，Tauri 更轻但依赖系统 WebView；桌面安全重点是 renderer 隔离、IPC 校验、最小权限、签名与自动更新。
</details>

### 第 28 课：毕业实战：把多包后台收敛为可维护工具链`【核心必学】`

场景：三个团队共用一套后台，包含 `ui`、`auth`、`charts`、`utils` 四个共享包，发版频繁冲突。落地验收清单：
1. **目录与依赖图**：建立 `apps/*` 与 `packages/*`，画出无环依赖图并在 CI 阻止反向导入；
2. **包与任务编排**：配置 `pnpm-workspace.yaml` + `.npmrc` 严格依赖 + `turbo.json`（完整声明 `env` 与 `outputs`）；
3. **开发与构建**：应用采用 Vite 开发与构建，共享库明确 `exports`、`types` 与 `peerDependencies`；
4. **门禁分层**：`lint-staged` 秒级拦截 + CI 影响图 `lint`/`typecheck`/`test`/`build`；
5. **微前端边界**：仅对确实需要独立发版的子模块采用远程加载，并配齐 ErrorBoundary 降级与版本号埋点。

<details>
<summary>参考要点</summary>
方案先解决依赖和发布根因，只引入能对应明确收益的工具；用构建时间、缓存命中、失败率、独立发布周期与回滚演练验收。
</details>

### 附录 A：工具链选型对照表

| 工具/方案 | 强项 | 主要边界 | 适合验证 |
| --- | --- | --- | --- |
| Vite | 开发按需 ESM、HMR、现代插件与生产打包管线 | 依赖预构建缓存、生产仍需单独分析 | 启动、HMR、chunk、部署产物 |
| Webpack | 成熟生态、复杂资源与兼容配置 | 大图冷启动与配置复杂度 | 兼容插件、资源规则、迁移等价 |
| Rspack | 高性能且兼容 Webpack 配置思路 | 插件与边界行为需迁移验证 | 构建耗时与产物一致性 |
| esbuild/SWC/Oxc | 原生速度、转换与压缩基础 | 不包办全部类型检查与生态插件 | 单任务吞吐与语法兼容 |
| pnpm Workspace | 内容寻址、严格依赖、内部包管理 | 链接结构与容器部署复制方式 | 磁盘、依赖声明、幽灵依赖排查 |
| Turborepo | 任务图、哈希缓存、远程缓存 | 动态输入/输出/秘密治理 | 命中率、CI 总时长、可清空重建 |
| iframe 微前端 | 浏览器级强隔离 | 路由、弹层、通信与性能成本 | 不受信第三方、强隔离 |
| qiankun/运行时挂载 | 现有子应用集成 | JS 沙箱与 CSS/路由边界 | 多团队独立发布、生命周期清理 |
| Module Federation | 运行时远程模块与共享 | 版本冲突、加载失败、供应链校验 | 独立部署、框架单例、降级 |

### 附录 B：常见报错排查表

| 报错 / 症状 | 高发根因 | 排查命令 / 方法 | 正确修复 |
| :--- | :--- | :--- | :--- |
| 命中 Turborepo 缓存但缺 `dist/` | `turbo.json` 未声明 `outputs` | `turbo run build --dry=json` | 补齐 `"outputs": ["dist/**"]` |
| 生产包仍指向开发 API | `turbo.json` 漏配 `env` 导致复用旧缓存 | 检查 `turbo.json` 与 CI 环境变量 | 把 `VITE_*` 公开变量加入 `env` |
| 远程组件报 `Invalid hook call` | 主/子应用打入了两份 React 实例 | 检查 Network 加载的 React 数量 | `shared` 中配 `singleton: true` |
| pnpm 安装后本地能跑、打包缺依赖 | 依赖未显式声明或幽灵依赖残留 | `pnpm why <pkg>` 检查声明位置 | 在消费包 `package.json` 显式声明 |
| 开发环境 `import` 正常、构建报路径错误 | `alias` 直接绕过包 `exports` 读 `src` | 对比 `vite.config.ts` 与 `exports` | 统一走包名与 `exports` 公开入口 |

### 附录 C：12 道折叠自测

<details>
<summary>1. Vite 开发为什么能按需请求模块？</summary>
预构建裸依赖后利用浏览器原生 ESM，按模块图请求与转换，不必每次先产出完整 bundle。
</details>
<details>
<summary>2. Vite 开发快是否等于生产包小？</summary>
不等于，生产优化、chunk、压缩、资源和真实运行成本仍需单独分析。
</details>
<details>
<summary>3. VITE_ 环境变量为什么不能放密钥？</summary>
匹配前缀的变量会替换进客户端产物，等于公开给所有用户，服务端秘密绝不能写。
</details>
<details>
<summary>4. plugin 为什么必须声明 apply/环境？</summary>
同一插件在 dev/build 钩子不同，错误作用域会造成行为分叉和缓存错误。
</details>
<details>
<summary>5. pnpm 硬链接是运行实例共享吗？</summary>
主要是磁盘内容复用与严格依赖布局，不是让两个项目共用可变运行对象。
</details>
<details>
<summary>6. workspace:* 能取消包边界吗？</summary>
不能，它只是解析内部版本；公开 exports、类型与依赖方向仍需维护。
</details>
<details>
<summary>7. Turborepo 缓存命中最怕什么？</summary>
未声明输入（文件、环境、配置）或输出，导致复用结果与真实输入不一致。
</details>
<details>
<summary>8. 远程缓存为何要做分支隔离？</summary>
防不可信代码读取私有产物或污染其他分支缓存；秘密也不能进入共享缓存。
</details>
<details>
<summary>9. ESLint 与格式化器为何要分工？</summary>
质量规则与排版规则若重叠会互相改写死循环；单一权威工具减少噪声 diff。
</details>
<details>
<summary>10. 微前端沙箱是安全边界吗？</summary>
通常不是；它仅隔离意外的全局副作用，不受信代码仍需跨域 iframe 与服务端隔离。
</details>
<details>
<summary>11. Module Federation 远程加载失败怎么办？</summary>
隔离入口、超时、错误边界与降级页面，共享框架版本协商，监控版本与失败率。
</details>
<details>
<summary>12. 什么时候普通分包比微前端好？</summary>
团队/发布边界未独立、页面强耦合或共享状态多时，包边界与路由模块化成本更低。
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. 先锁定构建输入：源码、lockfile、环境变量、配置文件、插件版本与缓存键；输入未锁住，缓存加速只会放大不确定性。
2. Monorepo 先画出无环依赖图再开任务缓存；应用反向依赖或公共包引用私有领域会造成全局耦合。
3. 微前端先确认独立发布责任方与线上故障承担方；缺少边界与降级契约时，微前端只会把单体问题拆散成分布式排障。

### 二、常见问题与排查顺序
- **现象**：alias 绕过 `exports` 导致生产缺失、Turborepo 命中缓存却混用旧环境、`VITE_*` 泄露密钥、远程 React 实例冲突。
- **排查顺序**：① 固化版本、lockfile 与最小复现命令；② 检查解析路径、依赖图与实际产物；③ 核对缓存输入/输出与环境变量；④ 验证微前端版本隔离、降级与供应链来源；⑤ 必要时回滚并补契约检查。

### 三、随身工具箱与工程口诀
- 工具：`Vite --debug`、Bundle Analyzer、`pnpm why`/`list`、`turbo --dry=json`、SourceMap、Module Federation manifest。
- 口诀：开发按需、生产有账；包有出口、图无反向；任务锁输入、缓存可重建；边界先组织、远程可降级。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`ESM`** | ECMAScript Modules | 现代 JS 官方模块语法（`import / export`） |
| **`HMR`** | Hot Module Replacement | 热模块替换：改代码保存页面局部即时更新不丢状态 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`LTS`** | Long-Term Support | 长期支持稳定版，生产项目优先选它 |
| **`LCP`** | Largest Contentful Paint | 最大内容绘制时间：衡量网页核心内容加载快慢 |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`DAG`** | Directed Acyclic Graph | 有向无环图：任务按依赖排开且不能形成死循环 |
| **`CSP`** | Content Security Policy | 网页安全响应头，限制页面只能加载可信来源资源 |
| **`CLS`** | Cumulative Layout Shift | 累积布局偏移：加载时元素乱跳的程度（越接近 0 越好） |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`URL`** | Uniform Resource Locator | 统一资源定位符，就是浏览器地址栏里完整的网址 |


### 精通级毕业验收项目与交付标准（Vite、现代前端工具链、Monorepo 与微前端实战（28 课 + 2 附录））

- **综合实战任务**：完成一次工程化构建优化：含类型校验、打包分析、首屏指标与自动化回归脚本。核心检验术语：`ESM`、`HMR`、`API`、`PR`。
- **安全与边界红线**：锁死依赖版本并核验生产产物不含源码映射敏感信息。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 产出优化前后对比数据（包体积/LCP/INP 或用例通过率） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目装一堆插件却说不清哪项改动真正降低了体积或耗时 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
