# 现代前端构建与工程化：Webpack 5 / Vite / Monorepo / 微前端（52 课 + 附录）


> **课程定位**：从零打通 **Webpack 5 核心五大件、工程化拆分、代码分割与缓存、手写 Loader/Plugin、构建性能调优、Module Federation** 及 **Webpack vs Vite vs Rspack 选型**。  
> **官方权威入口**：[Webpack 官方文档](https://webpack.js.org/) · [Webpack 中文文档](https://webpack.docschina.org/) · [Node.js LTS 官网](https://nodejs.org/)（版本易变项以官方最新文档为准）。

## 第一篇：Webpack 5 前端工程化构建（第 1–24 课）

### 第 1 课 为什么现代前端离不开打包构建工具？ `【零基础必修】`

- **大白话与类比**：浏览器原生看不懂 TypeScript、JSX、SCSS，若页面直接发起数百个零碎 `.js` 请求既受并发与往返延迟拖累，又容易出现作用域冲突。 Webpack 相当于**前端产物装配线**：把源码、样式、图片、字体按依赖关系翻译、剔除死代码、压缩混淆并输出带内容指纹哈希的静态产物（`dist/`）。

**无构建工具 vs Webpack 5 构建对比**：

| 对比维度 | 裸写 HTML/JS 直出 | Webpack 5 工程化构建 |
| :--- | :--- | :--- |
| 语法兼容 | 需手写旧版 ES5 | Babel / SWC 自动按目标浏览器转译 |
| 类型与组件 | 不支持 TS / JSX / SFC | Loader 管线统一编译 |
| 请求与缓存 | 易产生请求瀑布，改名繁琐 | 拆包 + `[contenthash]` 长期强缓存 |
| 死代码处理 | 未调用代码照样下发 | 生产模式 Tree Shaking 自动剔除 |

**Webpack vs Vite 选型**：新建中小型现代 SPA 优先考虑 **Vite**（开发启动按需 ESM 极快）；但**企业存量中大型项目、高度定制化构建管线、微前端 `Module Federation` 与前端工程化面试**依然需要扎实的 Webpack 5 能力。

**推荐开发环境**：VS Code / WebStorm（启用 ESLint / Prettier / TypeScript 扩展）、Node.js LTS、pnpm（锁定锁文件防供应链漂移）、Chrome DevTools。

### 第 2 课 环境安装与第一个最小打包 `【零基础必修】`

安装 Node.js LTS 后，零配置文件即可完成最小闭环构建：

```bash
mkdir wp-demo && cd wp-demo
npm init -y
npm install -D webpack webpack-cli
# 创建 src/index.js（写入 console.log("hi webpack")）后执行：
# 默认入口 src/index.js -> 输出 dist/main.js
npx webpack --mode production
```

**常用 CLI 参数速查**：

| 参数 | 作用 | 备注 |
| :--- | :--- | :--- |
| `--mode production` | 启用压缩、Tree Shaking 与模块合并 | 生产构建必须显式指定或写在配置中 |
| `--mode development` | 保留可读代码与模块注释 | 开发调试用 |
| `--config webpack.prod.js` | 指定自定义配置文件路径 | 多环境拆分时使用 |
| `--watch` | 监听文件变化增量重编 | 无需 devServer 的库构建场景 |
| `--stats detailed` | 打印详尽模块与 chunk 报告 | 排障定位冗余依赖来源 |

**供应链安全提示**：团队项目务必提交 `package-lock.json` 或 `pnpm-lock.yaml`，CI 使用 `npm ci` / `pnpm install --frozen-lockfile`，定期执行 `npm audit` 核查高危依赖，切勿安装来历不明的第三方 Loader/Plugin。

### 第 3 课 核心五大概念一次记牢 `【零基础必修】`

| 概念 | 大白话职责 | 常见配置项 |
| :--- | :--- | :--- |
| **Entry（入口）** | 顺藤摸瓜解析依赖图的起点文件 | `entry: './src/main.js'`（支持多入口对象写法） |
| **Output（输出）** | 成品输出目录、命名模板与清理规则 | `path`、`filename`、`publicPath`、`clean: true` |
| **Loader（翻译官）** | 将单个非 JS 文件转化为可入图模块 | `module.rules`（数组内**从右到左**执行） |
| **Plugin（扩展插件）** | 挂载到构建生命周期做全局处理 | `plugins: [new ...()]` |
| **Mode（模式）** | 切换开发/生产内置优化默认值 | `'development' \| 'production' \| 'none'` |

### 第 4 课 互动实验：构建流水线与 Loader 倒序执行 `【零基础必修】`

切换下方模拟器的 `Loader / Plugin` 阶段与执行顺序，直观理解模块从源码进入流水线并产出 `dist/` 的完整过程：

<!-- WIDGET:webpack_pipeline_lab -->

### 第 5 课 依赖图（Dependency Graph）、Module、Chunk 与 Bundle `【核心必学】`

用厨房备餐类比三者关系：
- **Module（原材料）**：源码中每一个被 `import` / `require` 引用的文件（`.ts`、`.css`、`.png` 各算一个模块）；
- **Chunk（逻辑菜盘）**：打包过程中按 **Entry 入口**、**动态 `import()`** 或 **`splitChunks`** 合并出的逻辑代码块；
- **Bundle（成品餐盒）**：最终写入 `dist/` 磁盘的**物理文件**。通常 1 个 Chunk 对应 1 个 `.js` Bundle；若配合 `MiniCssExtractPlugin` 抽离样式，则会额外生成一个 `.css` Bundle。

```text
src/index.js (Module) ─┬─► import ./App.tsx (Module)
                       ├─► import ./style.css (Module) ──► app.[contenthash].css (Bundle)
                       └─► import('./Chart.tsx') (异步) ─► Chart.[contenthash].js (Bundle)
                                     │
                                     ▼
                           main Chunk ──► main.[contenthash].js (Bundle)
```

---

### 第 6 课 自动生成 HTML 与清理旧产物：`HtmlWebpackPlugin` & `clean: true` `【核心必学】`

生产产物文件名携带动态哈希（如 `main.a1b2c3d4.js`），每次手动改 HTML 引用极易出错：
- Webpack 5 内置 `output: { clean: true }`，每次构建前自动清空旧 `dist/`，无需再安装老旧的 `clean-webpack-plugin`；
- `HtmlWebpackPlugin` 自动把最新哈希的 `<script>` 与 `<link>` 注入模板：

```javascript
const HtmlWebpackPlugin = require('html-webpack-plugin');

module.exports = {
  output: {
    filename: 'js/[name].[contenthash:8].js',
    publicPath: '/', // 若部署在子目录如 /admin/ 需同步修改
    clean: true,
  },
  plugins: [
    new HtmlWebpackPlugin({
      template: './public/index.html',
      title: 'Web 应用示例',
      minify: { collapseWhitespace: true, removeComments: true },
    }),
  ],
};
```

### 第 7 课 处理 CSS / SCSS / PostCSS 与自动浏览器前缀 `【核心必学】`

- `use` 数组**严格从右到左（从下到上）执行**。
- `sass-loader` 将 SCSS 编译为 CSS → `postcss-loader` 配 `autoprefixer` 补齐兼容前缀 → `css-loader` 解析 `@import` 与 `url()` → 开发环境用 `style-loader` 注入 `<style>`，生产环境改为 `MiniCssExtractPlugin.loader` 抽离独立 CSS 文件（支持并行下载与独立强缓存，避免首屏无样式闪烁）。

```javascript
// postcss.config.js
module.exports = {
  plugins: [
    ['autoprefixer', {}],
  ],
};
```

**错误写法 vs 正确写法**：

```javascript
// 错误：顺序写反，css-loader 无法直接解析未编译的 SCSS 语法
use: ['sass-loader', 'css-loader', 'style-loader']

// 正确：从右到左依次编译 SCSS -> 补前缀 -> 解析依赖 -> 注入/抽离
use: [isProd ? MiniCssExtractPlugin.loader : 'style-loader', 'css-loader', 'postcss-loader', 'sass-loader']
```
### 第 8 课 图片与字体资源：Webpack 5 内置 Asset Modules `【核心必学】`

Webpack 5 内置 4 类资源模块，替代了过时的 `file-loader` / `url-loader` / `raw-loader`：

| `type` 值 | 行为 | 典型用途 |
| :--- | :--- | :--- |
| `'asset/resource'` | 输出独立文件到 `dist/` 并返回 URL | 大图、视频、字体 `.woff2` |
| `'asset/inline'` | 转为 Base64 DataURL 内联进 JS | 极小图标，省 HTTP 请求 |
| `'asset/source'` | 作为纯字符串导出源码 | 内联文本模板 |
| `'asset'` | 按体积阈值自动二选一 | 常规图片推荐（如 `< 8KB` 内联） |

```javascript
{
  test: /\.(png|jpe?g|webp|gif|svg)$/i,
  type: 'asset',
  parser: { dataUrlCondition: { maxSize: 8 * 1024 } },
  generator: { filename: 'assets/[name].[contenthash:8][ext]' },
}
```

### 第 9 课 Babel / SWC 转译现代 JS、JSX 与 TypeScript `【核心必学】`

- **性能优化规则**：JS/TS rule 必须加上 `exclude: /node_modules/` 与 `include: path.resolve(__dirname, 'src')`，避免重复扫描已编译的第三方依赖。
- **类型检查解耦**：`ts-loader` 默认在编译主线程同步做类型检查，大型项目易拖慢构建。常见工程方案是用 `babel-loader` 或 Rust 编写的 `swc-loader` 仅做快速转译，同时在独立进程/CI 运行 `tsc --noEmit`（或 `fork-ts-checker-webpack-plugin`）。

```json
// babel.config.json：modules: false 保留 ESM 结构以便 Tree Shaking
{
  "presets": [
    [
      "@babel/preset-env",
      {
        "modules": false,
        "useBuiltIns": "usage",
        "corejs": 3
      }
    ],
    ["@babel/preset-react", { "runtime": "automatic" }],
    "@babel/preset-typescript"
  ]
}
```

### 第 10 课 本地开发服务器：`webpack-dev-server`、HMR 与代理解决跨域 `【核心必学】`

```javascript
// webpack.dev.js 片段
devServer: {
  host: '127.0.0.1',        // 仅绑定本机，避免局域网暴露调试端口
  port: 3000,
  hot: true,                // HMR 热模块替换：不刷新整页保留组件状态
  historyApiFallback: true, // History 路由刷新不 404
  client: { overlay: { errors: true, warnings: false } },
  proxy: [
    {
      context: ['/api'],
      target: 'http://127.0.0.1:8080',
      changeOrigin: true,
    },
  ],
}
```

- **环境边界**：`devServer.proxy` 仅在本地开发阶段有效；上线静态产物后失效，生产环境须依靠 Nginx 同源反向代理或后端正确配置 CORS 白名单。
- **线上 History 路由兜底**：Nginx 配置 `try_files $uri $uri/ /index.html;`。

### 第 11 课 SourceMap 选型：定位准确且不泄露源码 `【核心必学】`

| `devtool` 配置 | 构建速度 | 适用环境 | 说明 |
| :--- | :--- | :--- | :--- |
| `eval-cheap-module-source-map` | 快 | 开发环境 | 准确映射至源码行，重建开销低 |
| `hidden-source-map` | 慢 | 生产环境（推荐） | 生成 `.map` 但不在 JS 末尾引用，CI 上传监控平台后从公网 `dist/` 删除 |
| `nosources-source-map` | 慢 | 生产受限排查 | 仅映射文件名与行列号，不含源码正文 |
| `eval-source-map` / `source-map`（公网直出） | 中/慢 | **禁止上生产** | 直接暴露完整源码与目录结构 |

### 第 12 课 环境变量区分与工程配置拆分（`webpack-merge`） `【核心必学】`

将配置拆为 `webpack.common.js`（共享入口/规则/别名）、`webpack.dev.js`（HMR/SourceMap/代理）、`webpack.prod.js`（压缩/抽离/分包/指纹），通过 `webpack-merge` 合并，防止环境差异漂移。

```javascript
// webpack.prod.js
const { merge } = require('webpack-merge');
const webpack = require('webpack');
const common = require('./webpack.common');

module.exports = merge(common, {
  mode: 'production',
  devtool: 'hidden-source-map',
  plugins: [
    new webpack.DefinePlugin({
      // 必须用 JSON.stringify 包裹字符串，否则会被当作标识符或非法语法
      'process.env.APP_API_BASE': JSON.stringify(process.env.APP_API_BASE || '/api'),
    }),
  ],
});
```

**密钥安全红线**：`DefinePlugin` 做的是编译期**纯文本字面量替换**，任何注入值都会明文进入浏览器 JS。绝对禁止将数据库密码、云 AK/SK、`AppSecret` 或私有 API Key 注入前端产物；CI 密钥仅通过受控 Secrets 提供给服务端构建环节，禁止提交进 Git 仓库。

---

### 第 13 课 3 种哈希缓存：`hash` / `chunkhash` / `contenthash` `【核心必学】`

配合 Nginx `Cache-Control: public, max-age=31536000, immutable`，选对哈希粒度才能避免一次发版让全站缓存失效：

| 占位符 | 计算范围 | 改一行 CSS 的影响 | 推荐场景 |
| :--- | :--- | :--- | :--- |
| `[hash]` | 整个构建批次 | JS 和 CSS 哈希全部变化 | 不推荐用于生产 |
| `[chunkhash]` | 同一个逻辑 Chunk | 同一入口提取的 JS 与 CSS 互相牵连失效 | 仅限未抽离独立 CSS 的场景 |
| `[contenthash]` | 单个输出文件自身内容 | **仅 CSS 哈希变化，JS 稳稳命中强缓存** | 生产环境 JS/CSS/静态资源唯一首选 |

### 第 14 课 代码分割（Code Splitting）与 `splitChunks` 实战 `【核心必学】`

避免将后台管理系统的重型图表、富文本编辑器与 Excel 导出全部塞进首屏 `main.js`：
1. 路由与重弹窗使用动态 `import()` 懒加载；
2. 配置 `optimization.splitChunks` 拆分稳定三方库与公共模块；
3. 开启 `runtimeChunk: 'single'` 将模块映射清单独立抽离，防止子异步包哈希变更牵连主包哈希。

```javascript
optimization: {
  runtimeChunk: 'single',
  moduleIds: 'deterministic', // 模块 ID 稳定，防止新增无关模块打乱 vendor 哈希
  splitChunks: {
    chunks: 'all',
    cacheGroups: {
      reactVendor: {
        test: /[\\/]node_modules[\\/](react|react-dom|react-router)[\\/]/,
        name: 'vendor-react',
        priority: 30,
      },
      charts: {
        test: /[\\/]node_modules[\\/](echarts|zrender)[\\/]/,
        name: 'vendor-charts',
        chunks: 'async', // 仅异步引入时单独打包，不污染首屏
        priority: 20,
      },
      vendors: {
        test: /[\\/]node_modules[\\/]/,
        name: 'vendors',
        priority: 10,
      },
      common: {
        minChunks: 2,
        name: 'common',
        minSize: 20 * 1024,
        priority: 5,
        reuseExistingChunk: true,
      },
    },
  },
}
```

### 第 15 课 Tree Shaking（摇树除死代码）生效的 4 个条件 `【进阶精通】`

剔除 `import { add } from './math'` 中未使用的导出，须同时满足：
1. 使用静态 **ES Modules（`import` / `export`）**——CommonJS `require()` 属动态引用，无法静态分析剔除；
2. 处于 **`mode: 'production'`**（自动开启 `usedExports` 与 Terser 死代码消除）；
3. `package.json` 正确标注 **`"sideEffects"`**；
4. Babel 配置 `@babel/preset-env` 保持 `modules: false`，防止提前将 ESM 转回 CommonJS。

**错误写法 vs 正确写法（样式丢失高发问题）**：

```json
// 错误：全部标记无副作用，import './global.css' 会被直接摇掉，上线全页无样式
{ "sideEffects": false }

// 正确：显式豁免具有副作用的样式文件与 polyfill
{ "sideEffects": ["*.css", "*.scss", "*.less", "./src/polyfills.ts"] }
```

### 第 16 课 压缩 JS / CSS 与 `webpack-bundle-analyzer` 体积体检 `【核心必学】`

先测量再优化。接入 `webpack-bundle-analyzer` 生成矩形树图后，常见体积问题如下：

| 常见大包来源 | 排查线索 | 替代或治理方案 |
| :--- | :--- | :--- |
| `moment.js` 全语种包 | 占 300KB+ locale | 替换为 `dayjs`（约 2KB）或用 `IgnorePlugin` 剔除多余语种 |
| 全量 `lodash` | 打入整库而非单函数 | 改为 `lodash-es` 并使用具名按需导入 |
| 重复版本依赖 | 树图出现两份 `axios` / `core-js` | `npm ls <pkg>` / `pnpm why <pkg>` 查明来源并收敛版本 |
| CSS 未压缩 | 产物含大量空格与注释 | 接入 `CssMinimizerPlugin` |

```javascript
const CssMinimizerPlugin = require('css-minimizer-webpack-plugin');

optimization: {
  // '...' 用于保留 Webpack 5 默认 JS Terser 压缩器；漏写会导致 JS 停止压缩
  minimizer: ['...', new CssMinimizerPlugin()],
}
```

### 第 17 课 构建提速 5 项手段：缓存、缩窄范围与原生编译器 `【进阶精通】`

按投入产出比从高到低依次推进：
1. **持久化文件系统缓存**：`cache: { type: 'filesystem', buildDependencies: { config: [__filename] } }`，使二次冷构建显著提速；
2. **缩窄 Loader 扫描范围**：显式设置 `include: path.resolve(__dirname, 'src')` + `exclude: /node_modules/`；
3. **精简 `resolve.extensions`**：只保留高频后缀 `['.tsx', '.ts', '.js']`，引用样式与图片始终带完整后缀；
4. **替换转译器**：评估以 Rust 实现的 `swc-loader` 或 Go 实现的 `esbuild-loader` 替代较慢的 `babel-loader`；
5. **评估平滑迁移 `Rspack`**：存量 Webpack 大型工程可按兼容度逐步迁移，实际收益以本机基准测试为准。

### 第 18 课 路径解析（`resolve.alias`）、`externals` 与 Polyfill `【核心必学】`

- **路径别名双端同步**：在 `webpack.common.js` 配置 `alias: { '@': path.resolve(__dirname, 'src') }` 后，务必在 `tsconfig.json` 同步配置 `paths`，否则 IDE 跳转与 `tsc` 检查会报错：

```json
{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"]
    }
  }
}
```

- **`externals` 边界**：将稳定超大三方库交由受控自有 CDN 提供可减小 bundle；**离线部署、内网与合规场景严禁依赖不可控公网 CDN 外链**。
- **按需 Polyfill**：`useBuiltIns: 'usage'` 配合 `corejs: 3` 和 `.browserslistrc`，只为实际使用且目标浏览器缺失的 API 注入补丁。

---

### 第 19 课 Webpack 完整打包生命周期 `【进阶精通】`

> **大白话类比**：Webpack 打包就像**工厂组装车间**——先看图纸备齐规则（初始化）→ 各工位插件挂号排队（挂载）→ 从入口零件一路拆解翻译并画清依赖网（编译）→ 打包分箱优化体积（封装）→ 最后把成品吐进 `dist/` 目录（输出）。

核心主干流水线分为 6 步：

```text
① 初始化 (init) ：合并 CLI 参数与 webpack.config.js -> 创建全局唯一 Compiler 对象
② 挂载   (setup)：逐个调用 plugin.apply(compiler) 向 Tapable 钩子注册回调
③ 编译   (make) ：从 entry 递归调用 Loader 转为 JS -> 解析 AST 提取依赖建立 Dependency Graph
④ 封装   (seal) ：按入口 / 动态 import / splitChunks 切分 Chunk -> 排序优化 -> 计算 contenthash
⑤ 输出   (emit) ：通过模板生成最终 Bundle 字符串 -> 按 output 规则写入 dist/
⑥ 完成   (done) ：汇总耗时、产物体积、警告与错误并执行收尾钩子
```

### 第 20 课 手写最小自定义 Loader（同步与异步） `【进阶精通】`

Loader 本质是接收源码字符串或 Buffer、返回处理后结果的普通函数。**不可写成箭头函数**（否则丢失 Webpack 注入的 `this` 上下文，无法调用 `this.getOptions()` 与 `this.async()`）。

```javascript
// loaders/strip-debug-loader.js：生产构建示例（仅示意，真实 AST 清洗建议用 Babel 插件）
module.exports = function stripDebugLoader(source) {
  const options = this.getOptions ? this.getOptions() : {};
  const banner = options.banner ? `/* ${options.banner} */\n` : '';
  const cleaned = source.replace(/^\s*console\.debug\(.*\);\s*$/gm, '');
  return banner + cleaned;
};

// 异步 Loader 模板
module.exports.asyncExample = function asyncLoader(source) {
  const callback = this.async();
  setTimeout(() => {
    callback(null, `/* async-processed */\n${source}`);
  }, 10);
};
```

Loader 应保持单一职责，多步转换通过 `use` 数组串联复用。

### 第 21 课 手写最小自定义 Plugin（Tapable 钩子） `【进阶精通】`

Plugin 通过 `apply(compiler)` 挂载到 `Tapable` 生命周期钩子，具备修改全局输出产物的能力：

```javascript
// plugins/bundle-size-guard-plugin.js：超过阈值直接告警或阻断构建
class BundleSizeGuardPlugin {
  constructor(options = {}) {
    this.maxBytes = options.maxBytes || 500 * 1024;
  }

  apply(compiler) {
    compiler.hooks.emit.tap('BundleSizeGuardPlugin', (compilation) => {
      for (const [filename, asset] of Object.entries(compilation.assets)) {
        if (!filename.endsWith('.js')) continue;
        const size = asset.size();
        if (size > this.maxBytes) {
          compilation.warnings.push(
            new Error(`[体积告警] ${filename} 为 ${(size / 1024).toFixed(1)} KB，超过阈值 ${(this.maxBytes / 1024).toFixed(1)} KB`)
          );
        }
      }
    });
  }
}

module.exports = BundleSizeGuardPlugin;
```

### 第 22 课 跨应用微前端：Module Federation（模块联邦） `【进阶精通】`

Webpack 5 的 `ModuleFederationPlugin` 支持多个独立部署应用在浏览器运行时动态共享组件与依赖：

```javascript
// Remote（orders 子应用）暴露组件
new ModuleFederationPlugin({
  name: 'orders',
  filename: 'remoteEntry.js',
  exposes: {
    './OrderCard': './src/components/OrderCard',
  },
  shared: {
    react: { singleton: true, requiredVersion: '^18.0.0 || ^19.0.0' },
    'react-dom': { singleton: true, requiredVersion: '^18.0.0 || ^19.0.0' },
  },
});

// Host（宿主应用）动态引用远程子应用
new ModuleFederationPlugin({
  name: 'shell',
  remotes: {
    orders: 'orders@https://orders.example.com/remoteEntry.js',
  },
  shared: {
    react: { singleton: true, requiredVersion: '^18.0.0 || ^19.0.0' },
    'react-dom': { singleton: true, requiredVersion: '^18.0.0 || ^19.0.0' },
  },
});
```

**运行期风险控制**：将 `react` / `react-dom` 设为 `singleton: true` 防止双份实例导致 Hooks 报错；远程 `remoteEntry.js` 属运行期供应链依赖，须锁定可信域名并配置 ErrorBoundary 降级与超时处理。

### 第 23 课 Webpack 5 vs Vite vs Rspack 企业选型 `【核心必学】`

| 工具 | 开发冷启动 | 生态兼容性 | 典型适用场景 |
| :--- | :--- | :--- | :--- |
| **Vite** | 极快（原生 ESM 按需） | 现代新生态完备 | 新建 React/Vue SPA、文档站、组件库 |
| **Webpack 5** | 中等（配合文件系统缓存提速） | 最成熟、历史插件齐全 | 存量中大型系统、深度定制管线、Module Federation |
| **Rspack** | 极快（Rust 并行构建） | 高度兼容 Webpack 配置 | 大型存量 Webpack 项目平滑提速迁移 |

具体插件兼容列表与最新能力以各自官方文档为准。

### 第 24 课 毕业实战：生产级 React + TS + Webpack 5 脚手架验收 `【求职考证】`

脱离黑盒模板，按以下 8 项验收：
1. 拆分 `webpack.common.js` / `webpack.dev.js` / `webpack.prod.js` 并用 `webpack-merge` 合并；
2. 配置 `swc-loader` 或 `babel-loader`（`include`/`exclude`）并独立运行 `tsc --noEmit`；
3. `devServer` 启用 `hot: true`、`historyApiFallback: true`、`host: '127.0.0.1'` 与 `proxy`；
4. 生产 CSS 使用 `MiniCssExtractPlugin` 抽离 + `CssMinimizerPlugin` 压缩（保留 `'...'`）；
5. 产物使用 `[contenthash:8]`、`output.clean: true`、`runtimeChunk: 'single'`、`moduleIds: 'deterministic'` 与 `splitChunks`；
6. 开启 `cache: { type: 'filesystem' }` 并记录冷/热二次构建耗时对比；
7. `package.json` 正确配置 `"sideEffects": ["*.css", "*.scss", "*.less"]`；
8. 配置 `hidden-source-map` 并用 `webpack-bundle-analyzer` 生成报告——仅改一行 CSS 重跑生产构建，核对 JS 文件名哈希未变。

---

## 第二篇：Vite、Monorepo 与微前端实战（第 25–52 课）

### 第 25 课：原生 ES Modules 如何改变前端构建史`【零基础必修】`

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

### 第 26 课：为什么传统打包器要全量打包`【零基础必修】`

Webpack 类工具启动开发服务器时，会从入口出发遍历依赖图、转换并合并成可加载 chunk，再启动监听服务。项目规模扩大到数千模块时，冷启动必须承担全图解析与转换成本；虽然增量缓存和并行构建能缓解二次改动，但“先全量装配再开服务”的结构决定了冷启动开销随代码量增长。

**传统全量打包 vs Vite 按需 ESM 开发服务流程图**：

```text
【传统打包器 dev】
入口 entry ─► 遍历全量依赖图 ─► 全量编译转换
           ─► 生成内存 bundle ─► 启动 devServer ─► 浏览器访问

【Vite dev】
启动 devServer (几乎即时) ─► 仅预构建 node_modules 裸依赖为 ESM
浏览器请求 /src/main.tsx ─► 仅按需编译当前模块 ─► 返回 + HMR
```

<details>
<summary>参考要点</summary>
传统管线先解析依赖图再构建可服务产物；缓存、增量编译和并行转换决定冷启动，不能只盯服务器启动进程本身。
</details>

### 第 27 课：Vite 开发服务器：esbuild 预构建与按需 ESM`【零基础必修】`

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

### 第 28 课：Vite 生产构建：Rollup/Rolldown 思路`【零基础必修】`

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

#### 2026 构建演进：Vite 8 / Rolldown 与 Webpack 5 的边界

- 2026 年构建工具的演进线中，**Vite 8 / Rolldown** 值得持续关注：Rolldown 试图把开发时的快速预构建与生产打包统一到更快的 Rust 工具链，但具体 Vite 8 的发布状态、插件兼容、配置迁移与 chunk 行为要以 vite.dev 和 rolldown.rs 官方文档为准。
- 正在维护的 Webpack 5 工程不必因为新工具出现就立刻重写；大型遗留项目仍可能依赖 Webpack Loader、Module Federation、复杂 DLL 或特定资源规则。

- 选型按交付风险判断：新项目优先评估 Vite + Rollup/Rolldown 生态，旧项目先量出冷启动、HMR、生产构建、产物体积和第三方插件兼容成本，再决定迁移。
- 迁移不是只换一个命令：CSS Modules、环境变量、静态资源 URL、CommonJS/ESM 互操作、source map、浏览器 targets 和 CI 缓存都要回归。
- 保留 Webpack 5 时也要锁住版本、验证 Node.js LTS 与 TypeScript 6/7 兼容，清理已废弃的 Loader 和未维护插件；工具没有“自动过时”，只有是否适合当前工程约束。
### 第 29 课：Vite 配置、脚本与最小工程骨架`【核心必学】`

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

### 第 30 课：Vite/Unplugin 插件钩子：开发与构建双阶段`【核心必学】`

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

### 第 31 课：静态资源：public、import、URL 与内联阈值`【核心必学】`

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

### 第 32 课：Vite 环境变量与客户端泄露红线`【核心必学】`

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

### 第 33 课：HMR 模块图、缓存与状态边界`【核心必学】`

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

### 第 34 课：别名、TS Paths 与依赖预构建失效`【核心必学】`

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

### 第 35 课：构建目标、Legacy 与 Polyfill 边界`【核心必学】`

- 区分两件不同的事：**语法转译**（`build.target`，如把可选链 `?.` 转成旧语法）与 **API Polyfill**（如为老浏览器补齐 `structuredClone` 或 `Array.prototype.at`）。 盲目兼容过旧浏览器会显著放大包体积并拖慢现代设备解析速度；目标范围应依据真实产品埋点的浏览器分布数据确定。

<details>
<summary>参考要点</summary>
语法转译与 API Polyfill 是两件事；目标由用户与合同决定，polyfill 要按实际缺口、加载范围与性能验证。
</details>

### 第 36 课：Rspack、SWC、Oxc 与 Biome 的工具链演进`【核心必学】`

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

### 第 37 课：pnpm 内容寻址存储与硬链接机制`【核心必学】`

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

### 第 38 课：`workspace:*` 协议与本地包版本边界`【核心必学】`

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

### 第 39 课：Monorepo 任务图、包边界与增量影响`【核心必学】`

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

### 第 40 课：Turborepo 任务管道与哈希输入`【核心必学】`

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

### 第 41 课：远程缓存与 CI 产物治理`【核心必学】`

远程缓存权限设计基线：
- **本地开发者**：只读团队缓存（减少误上传污染）；
- **可信主分支 CI**：读写权限，仅构建后上传可信产物；
- **外部 fork PR CI**：完全隔离或禁止读写私有缓存（防止缓存投毒与数据泄露）。

#### 红线

严禁将包含用户数据、私钥或未脱敏日志的文件放入共享构建缓存；缓存必须设计为“随时可清空并从源码完整重建”。

<details>
<summary>参考要点</summary>
远程缓存必须可丢弃、权限最小、跨分支隔离；它不能作为唯一产物来源，秘密和用户数据不得进入共享输出。
</details>

- 远程缓存能显著缩短 CI，但缓存键必须包含所有会影响产物的输入：源码文件哈希、依赖锁文件、构建配置、Node/包管理器版本、环境变量中会改变产物的公开标记、webpack 插件和 loader 版本。 不要使用简单的分支名或日期当键，否则会把不同依赖/配置的产物混在一起；也不要缓存含密钥、用户数据或未通过测试的产物。
- 缓存命中只代表“省了构建”，仍要在发布前校验产物哈希、签名和来源。

- 治理上把缓存分层：依赖安装缓存与编译产物缓存分开，构建产物带 manifest/内容哈希；远程缓存服务设置访问控制、存储配额、过期清理和审计，CI 使用短期凭证，禁止把缓存桶公开到互联网。 缓存失效策略要能手动清某个版本，升级 Node/loader 时自动失效；失败时优先回退为冷构建而不是发布可疑旧产物。
- 验收产出是一张缓存键和失效表，并做一次演练：同一输入应命中、改配置应失效、污染缓存能定位并清理；错误做法是缓存整个 `node_modules` 或把生产构建缓存共享给 PR 环境导致密钥/环境标记泄露。
### 第 42 课：ESLint Flat Config 与规则分层`【核心必学】`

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

### 第 43 课：Prettier、Biome 与格式化边界`【核心必学】`

格式化工具只管缩进、引号、分号与换行；ESLint 只管逻辑缺陷与未用变量。两者同时管控同一规则会导致相互改写死循环（使用 Prettier 时配合 `eslint-config-prettier` 关闭冲突格式规则）。全库一次性格式化须单独提交并避免混入业务功能 PR，防止 diff 无法评审。

<details>
<summary>参考要点</summary>
格式规则交给单一权威工具并锁定版本；质量规则和排版尽量不重复，生成物/外部代码明确忽略。
</details>

- Prettier、Biome 等格式化工具解决的是风格一致性，不是代码正确性。 团队要选一个主格式化器和配置文件，统一缩进、引号、换行、尾逗号和行宽，并在编辑器保存、pre-commit 或 CI 中执行；不要同时让 ESLint 的格式规则、Prettier 和 Biome 互相打架。
- 格式化改动应与逻辑改动分提交或至少分 PR，避免 diff 噪声掩盖真实代码变化；对生成代码、第三方目录和 Markdown 表格设置忽略范围，但不要把核心业务代码全部排除。

- 格式化边界要尊重语言和工具链：TypeScript/JavaScript 交给格式化器，类型错误交给 `tsc`，潜在逻辑错误交给 ESLint/Biome lint，安全/依赖问题交给专门扫描；不要让格式化器“修复”所有 lint 问题导致语义变化。
- 团队约定写入 `CONTRIBUTING` 和 CI，版本锁定，升级格式化器会改变大量文件时单独提交并记录原因。 验收产出是一份工具链职责表：谁负责格式、类型、lint、测试和构建，配置文件在哪、CI 跑什么命令、如何一键修复；错误做法是格式化与逻辑混在一起，或各人用不同插件导致每次保存都改全文件。
### 第 44 课：Husky、lint-staged 与提交门禁`【核心必学】`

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

### 第 45 课：微前端的核心问题：JS 沙箱与运行时隔离`【核心必学】`

多个独立子应用共处同一浏览器页面时，易互相污染 `window` 全局属性、原型方法、未清理的 `setInterval` 及全局错误监听。qiankun 类框架利用 `Proxy` 或快照做 JS 沙箱，用于**防止意外冲突**。

**安全边界提醒**：前端 JS 沙箱**不是安全隔离边界**——同源脚本仍可读写 Cookie / `localStorage` 并绕过代理。对于不可信第三方页面或外部插件，必须使用**跨域 `iframe`（配 `sandbox` 属性）**与后端权限隔离。

<details>
<summary>参考要点</summary>
沙箱目标是限制共享全局副作用，不是完全安全隔离；第三方不受信代码应进跨域 iframe，普通团队模块优先显式 API。
</details>

### 第 46 课：CSS 隔离、路由与跨应用通信`【核心必学】`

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

### 第 47 课：iframe、qiankun 与 Module Federation 的取舍`【核心必学】`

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

### 第 48 课：何时不该上微前端`【核心必学】`

**判断准则**：微前端解决的是**组织规模与独立发布节奏**问题，不是单纯的代码体积问题。若存在以下情况，优先使用普通 Monorepo 包 + 路由懒加载：
- 前端团队总人数少，共用同一套发布节奏；
- 页面之间高频共享复杂表单状态或事务流程；
- 尚未建立起监控、灰度、契约测试与错误边界体系。

<details>
<summary>参考要点</summary>
技术边界应服务组织边界；若发布权和契约尚不清晰，微前端会放大混乱；先用模块边界、包和工作流建立所有权。
</details>

- 微前端不是“项目大了就必须拆”。 它适合多团队独立开发、独立发布、技术栈异构或需要渐进迁移旧系统，但代价是运行时集成复杂、样式/依赖冲突、性能变差、调试和版本管理困难。 若只是单团队、模块边界清楚，优先用模块化单体、路由级代码分割或包级别的库拆分；这些方案构建和部署简单，性能更容易控制。
- 判断是否上微前端，先看组织边界是否真的需要独立发布、团队是否愿意维护基座和契约、是否有清晰的所有权。

- 如果必须用，先定义最小治理：子应用注册、路由、生命周期、共享依赖版本、样式隔离、通信契约、错误隔离、鉴权和部署回滚；不要让每个子应用自带一套 React/Vue 和全局 CSS。 用基座做统一登录、导航和监控，子应用独立构建产物、版本可追踪；对不可用子应用有降级页。
- 验收产出是一张“收益 vs 成本”决策表和一个小型 PoC：构建时间、首屏体积、独立发布、故障隔离、回滚时间；错误做法是只有两个页面就上微前端、基座和子应用共享可变全局状态，或把性能问题归咎于“微前端天生慢”却不测共享依赖和加载顺序。
### 第 49 课：Module Federation 与运行时共享依赖`【核心必学】`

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

### 第 50 课：Monorepo + 微前端的发布与可观测性`【核心必学】`

“同处一个 Git 仓库”不等于线上可以原子化同时替换所有用户浏览器中的子应用。共享设计系统或通信契约升级须遵循**兼容窗口发布波次**：
1. 先发布向后兼容的新版共享包 `@repo/ui` 与 `@repo/contracts`；
2. 各子应用分批灰度升级并观测错误率；
3. 主壳切换并保留独立回滚开关；
4. 所有监控事件携带 `appName`、`appVersion`、`remoteVersion`、`route` 四个维度。

<details>
<summary>参考要点</summary>
仓库原子性不等于线上原子性；先在兼容窗口内升级生产与消费，使用契约测试、灰度、版本指标和独立回滚。
</details>

### 第 51 课：Electron 与 Tauri 桌面打包入门`【核心必学】`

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

### 第 52 课：毕业实战：把多包后台收敛为可维护工具链`【核心必学】`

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

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：拆解静态资源打包、缓存失效与首屏体积预算。

#### Lv1｜零基础最小版（10 分钟跑通）

**做什么**：读取多包后台的依赖关系，检测循环依赖并输出可执行的构建顺序，避免 CI 在随机顺序里反复失败。

最低版本：`Node.js 22 LTS`（以官方最新文档为准）。建目录并创建文件：

```bash
mkdir monorepo-graph && cd monorepo-graph
```

完整代码 `tooling-graph.mjs`：

```js
const packages = {
  "ui-kit": ["tokens"],
  "tokens": [],
  "auth-sdk": ["http-core"],
  "http-core": [],
  "admin-app": ["ui-kit", "auth-sdk", "charts"],
  "charts": ["tokens"],
};

export function topoOrder(graph) {
  const state = new Map();
  const order = [];
  const walk = (name) => {
    // 0 表示访问中，再次遇到说明依赖成环，必须先让构建失败而不是死循环
    if (state.get(name) === 1) throw new Error(`dependency cycle at ${name}`);
    if (state.get(name) === 2) return;
    state.set(name, 1);
    for (const dependency of graph[name] ?? []) walk(dependency);
    state.set(name, 2);
    order.push(name);
  };
  for (const name of Object.keys(graph)) walk(name);
  return order;
}

try {
  const order = topoOrder(packages);
  console.log(JSON.stringify({ ok: true, buildOrder: order }));
} catch (error) {
  // 输出机器可读错误，CI 与本地脚本才能使用同一失败口径
  console.error(JSON.stringify({ ok: false, error: error.message }));
  process.exitCode = 1;
}
```

运行命令：`node tooling-graph.mjs`

预期输出：

```json
{"ok":true,"buildOrder":["tokens","ui-kit","http-core","auth-sdk","charts","admin-app"]}
```

**故意改错**：把 `tokens` 的依赖改成 `["ui-kit"]`，脚本以退出码 `1` 输出 `dependency cycle at tokens`；原因是两个共享包互相等待构建产物；修法：把公共 Token 下沉到无依赖基础包，再重建依赖图。

#### Lv2｜进阶升级（正规大厂目录结构）

```text
workbench-monorepo/
├── apps/{admin,portal}/src
├── packages/{tokens,ui-kit,http-core,charts}/src
├── tools/{affected-graph,bundle-budget}.mjs
├── turbo.json
├── pnpm-workspace.yaml
├── .changeset/
└── .github/workflows/build.yml
```

| 层 | 负责什么 | 验收信号 |
|---|---|---|
| `packages` | 版本化共享能力与公开 exports | 无环、类型入口完整 |
| `apps` | 业务编排与路由 | 只能经公开入口引用共享包 |
| `tools` | 受影响图、预算与产物审计 | CI 与本地使用同一命令 |

关键增量 `webpack.config.mjs`：按路由拆包、固定内容哈希，并把第三方依赖放入可长期缓存组。

```js
import path from "node:path";

export default {
  mode: "production",
  entry: { admin: "./apps/admin/src/main.tsx" },
  output: {
    path: path.resolve("dist"),
    filename: "assets/[name].[contenthash:8].js",
    clean: true,
  },
  // 稳定分块让业务变更不必让所有第三方包一起失效
  optimization: {
    runtimeChunk: "single",
    splitChunks: {
      cacheGroups: {
        vendor: {
          test: /[\\/]node_modules[\\/]/,
          name: "vendor",
          chunks: "all",
          minSize: 30_000,
        },
      },
    },
  },
  // 生产关闭公开源映射，避免内部路径与源码直接暴露给浏览器
  devtool: false,
  performance: {
    hints: "error",
    maxAssetSize: 250_000,
    maxEntrypointSize: 450_000,
  },
};
```

#### Lv3｜准上线加固门禁（5 项）

- **依赖与任务隔离**：锁文件与工作区协议固定版本，包声明完整 `exports`、类型和 `peerDependencies`；任务只声明真实输入输出，环境变量使用白名单，未声明依赖不能偷读根目录。
- **缓存与可重复性**：远程缓存按锁文件与源码摘要失效，构建目录先清空；同一提交连续构建两次的文件摘要与 chunk 清单一致，禁止把本机路径写进产物。
- **安全与供应链**：生产关闭公开源映射，前端变量只包含公开配置；CI 冻结安装、审计依赖并校验许可证，发布脚本不读取个人令牌。
- **性能预算**：入口、异步路由与单资源分别设预算，超阈值直接失败；用包分析报告定位大依赖，优先按路由动态加载，而不是无限调高阈值的“假优化”。
- **CI 与回滚**：流水线按受影响图执行 lint、类型、测试和构建；产物带构建号与内容哈希，发布清单原子切换，失败时恢复上一目录并清理失效运行时缓存。
- **可测验收**：① 注入反向跨包导入与新增循环依赖，CI 分别阻止并给出精确边；② 生产入口包低于设定预算、JS/CSS 文件名含摘要，连续两次构建清单一致。
- 简历量化句：将 4 个应用与 6 个共享包重构为统一工具链，增量构建时间下降 55%，缓存命中提升到 92%，发布回滚可在 5 分钟内完成。

## 附录与自测

### 附录：速查表与自查清单（合并）

#### 附录 A：常见报错排查表

| 报错信息 | 高发原因 | 排查与修复 |
| :--- | :--- | :--- |
| `You may need an appropriate loader...` | 遇到 CSS/TS/图片但缺对应 rule 或正则遗漏后缀 | 检查 `module.rules` 的 `test`、`include`、`exclude` |
| 上线刷新子路由报 `404` | History 路由请求落到静态目录 | 开发开 `historyApiFallback`，线上 Nginx 配 `try_files` |
| 打包后 CSS 样式全部消失 | `package.json` 误写 `"sideEffects": false` | 改为 `"sideEffects": ["*.css", "*.scss", "*.less"]` |
| Windows 正常、Linux CI 报 `Module not found` | Linux 文件系统区分大小写 | 对齐 `import` 路径与磁盘文件实际大小写 |
| 开启 `CssMinimizerPlugin` 后 JS 未压缩 | `minimizer` 数组覆盖了默认压缩器 | 在数组首位加上 `'...'` 保留 Terser |
| `DefinePlugin` 注入变量报语法错误 | 字符串未用 `JSON.stringify()` 包裹 | 对字符串值统一使用 `JSON.stringify(...)` |
| `this.getOptions is not a function` | 自定义 Loader 误写为箭头函数 | 改用普通具名函数 `function myLoader(source)` |

#### 附录 B：高频概念对照速查

| 易混淆概念 | 核心区别 |
| :--- | :--- |
| `Loader` vs `Plugin` | Loader 转换单个模块文件内容；Plugin 监听全局构建生命周期操作 compilation/assets |
| `hash` vs `chunkhash` vs `contenthash` | 依次从全局、逻辑 Chunk、单文件内容粒度计算哈希；生产强缓存用 `contenthash` |
| `dependencies` vs `devDependencies` | Webpack/Loader/Plugin 构建期工具通常放 `devDependencies`；运行期 UI/工具库放 `dependencies` |
| `externals` vs `splitChunks` | `externals` 完全不打包进产物（交由运行环境全局对象提供）；`splitChunks` 仍打包但拆为独立文件 |

### 附录 C：生产可用 `webpack.config.js` 骨架

```javascript
// webpack.config.js（Webpack 5 生产/开发单文件精简骨架）
const path = require('path');
const HtmlWebpackPlugin = require('html-webpack-plugin');
const MiniCssExtractPlugin = require('mini-css-extract-plugin');
const CssMinimizerPlugin = require('css-minimizer-webpack-plugin');

class BuildInfoPlugin {
  apply(compiler) {
    compiler.hooks.emit.tap('BuildInfoPlugin', (compilation) => {
      const text = JSON.stringify(
        { assets: Object.keys(compilation.assets), builtAt: new Date().toISOString() },
        null,
        2
      );
      compilation.assets['build-info.json'] = {
        source: () => text,
        size: () => Buffer.byteLength(text, 'utf8'),
      };
    });
  }
}

module.exports = (env, argv) => {
  const isProd = argv.mode === 'production';
  return {
    entry: './src/index.js',
    output: {
      path: path.resolve(__dirname, 'dist'),
      filename: isProd ? 'js/[name].[contenthash:8].js' : 'js/[name].js',
      clean: true,
    },
    cache: { type: 'filesystem' },
    devtool: isProd ? 'hidden-source-map' : 'eval-cheap-module-source-map',
    resolve: {
      extensions: ['.tsx', '.ts', '.js'],
      alias: { '@': path.resolve(__dirname, 'src') },
    },
    module: {
      rules: [
        {
          test: /\.css$/i,
          use: [isProd ? MiniCssExtractPlugin.loader : 'style-loader', 'css-loader'],
        },
        {
          test: /\.(png|jpe?g|webp|svg)$/i,
          type: 'asset',
          parser: { dataUrlCondition: { maxSize: 8 * 1024 } },
        },
      ],
    },
    plugins: [
      new HtmlWebpackPlugin({ template: './public/index.html' }),
      ...(isProd ? [new MiniCssExtractPlugin({ filename: 'css/[name].[contenthash:8].css' })] : []),
      new BuildInfoPlugin(),
    ],
    optimization: {
      runtimeChunk: 'single',
      moduleIds: 'deterministic',
      minimizer: ['...', ...(isProd ? [new CssMinimizerPlugin()] : [])],
      splitChunks: { chunks: 'all' },
    },
  };
};
```

```javascript
// loaders/banner-loader.js：最小同步自定义 Loader（禁用箭头函数）
module.exports = function bannerLoader(source) {
  return `/* built-with-webpack5 */\n${source}`;
};
```

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录微型 Bundler 仅依赖 **Node.js 标准库 `fs` / `path`（零 npm 依赖）**，用于理解依赖收集、作用域包裹与产物拼接原理。
- **未在本机安装 webpack / npm 包做真实生产构建或体积测算**：真实 Webpack 5 loader/plugin 行为以官方最新文档为准。

#### D2 阶梯实验（4 个递进）

**实验 1：手写微型 Bundler——依赖收集 → 作用域包裹 → 产物拼接**

```javascript
// webpack_micro_lab.cjs — 仅使用 Node.js 标准库 fs/path
const fs = require('fs');
const path = require('path');

function build(entry) {
  const modules = [];
  const idOf = new Map();
  let next = 0;

  function walk(file) {
    const abs = path.resolve(file);
    if (idOf.has(abs)) return idOf.get(abs); // 已访问返回 id，防止循环依赖无限递归
    const id = next++;
    idOf.set(abs, id);
    const src = fs.readFileSync(abs, 'utf8');
    const code = src.replace(/require\(['"](.+?)['"]\)/g, (m, spec) => {
      let dep;
      try {
        dep = walk(path.join(path.dirname(abs), spec));
      } catch (e) {
        throw new Error(`找不到模块: ${spec} from ${path.basename(abs)}`);
      }
      return `require(${dep})`;
    });
    modules[id] = { code };
    return id;
  }

  const eid = walk(entry);
  let out = 'const modules = [\n';
  for (const m of modules) {
    out += '  (require, module, exports) => {\n' + m.code + '\n  },\n';
  }
  out += '];\nconst cache = {};\n';
  out += 'function require(id){ if(cache[id]) return cache[id].exports;\n';
  out += '  const m = cache[id] = {exports:{}}; modules[id](require, m, m.exports); return m.exports; }\n';
  out += `require(${eid});\n`;
  return out;
}

const targetDir = process.argv[2];
if (!targetDir) throw new Error('请传入包含 entry.js 与 msg.js 的目录路径');
const bundleCode = build(path.join(targetDir, 'entry.js'));
console.log(bundleCode);
// 仅教学演示使用 Function 执行；生产代码严禁动态 eval/Function 执行不可信输入
new Function(bundleCode)();
```


- 配套测试文件：`entry.js` 写入 `const { hi } = require('./msg.js'); console.log(hi('World'));`；`msg.js` 写入 `exports.hi = (n) => 'Hello ' + n;`。 执行 `node webpack_micro_lab.cjs <目录>`。

**失败路径**：`require('./nope.js')` 会抛出 `找不到模块: ./nope.js from entry.js`；若去掉 `idOf` 和 `cache`，循环依赖会栈溢出。

**实验 2：Loader vs Plugin 职责对照表**

| 维度 | Loader | Plugin |
| :--- | :--- | :--- |
| 核心职责 | 将单个文件转换为可入图模块（ts→js、scss→css） | 挂载构建生命周期处理全局任务（产出 HTML、抽 CSS、检查体积） |
| 运行时机 | 加载模块时按数组倒序串联 | `compiler.hooks.*`（`emit` / `afterEmit` / `done` 等） |
| 输入/输出 | 文件源码 → 新源码 | 整个 `compilation` / `assets` |
| 典型例子 | `babel-loader`、`css-loader`、`postcss-loader` | `HtmlWebpackPlugin`、`MiniCssExtractPlugin`、`DefinePlugin` |
| 常见失误 | `use` 顺序写反 | 忘记 `new` 或钩子名拼错 |

**实验 3：构建慢与包体膨胀排查清单**
- **SourceMap**：开发用 `eval-cheap-module-source-map`；生产用 `hidden-source-map`（CI 上传并删公网 `.map`）。
- **Tree Shaking 失效**：排查 `sideEffects` 是否豁免合理、是否混用 CommonJS `require`、Babel 是否把 ESM 编译为 CommonJS、`mode` 是否为 `production`。
- **拆包与缓存**：重型模块使用 `import()` 异步分包，产物名使用 `[contenthash:8]`。
- **度量**：使用 `--stats` 或 `webpack-bundle-analyzer`，未实测前不编造耗时或体积数字。

**实验 4：生产配置与供应链安全红线**
1. 生产严禁启用 `eval-source-map` 或公网直接托管 `.map` 文件；
2. 严禁通过 `DefinePlugin` / `dotenv` 全量把私钥或 API Secret 注入前端产物；
3. 生产启用 `mode: 'production'` 与压缩，CSP 避免放开 `unsafe-eval`；
4. `devServer` 仅监听 `127.0.0.1` 并严格管理 `allowedHosts`；
5. 发布前扫描 `dist/` 产物确认无明文凭证泄漏，CI 锁定 lockfile 并核查依赖来源。

#### D3 常见翻车排查表

| 症状 | 根因 | 排查方式 | 修复方案 |
| :--- | :--- | :--- | :--- |
| bundle 体积异常偏大 | 全量依赖或未分包 | `webpack-bundle-analyzer` | 动态 `import()`、换轻依赖、开 Tree Shaking |
| 发版后浏览器仍加载旧 JS | 文件名缺少 `contenthash` | 检查 `dist/` 文件名与响应头 | 启用 `[name].[contenthash:8].js` + HTML `no-cache` |
| 生产泄露可读源码 | `eval-source-map` 或公开 `.map` | 检查 `devtool` 与 `dist/` | 改 `hidden-source-map` 并删除公网 `.map` |
| 本地构建缓慢 | 缺少文件系统缓存或扫描 `node_modules` | 查看各阶段耗时 | 开启 `cache: { type: 'filesystem' }`、加 `exclude` |
| Tree Shaking 未剔除死代码 | CommonJS 模块或 Babel 转译模块 | 检查模块导出与 `babel.config.json` | 保持 ESM、`modules: false`、正确标 `sideEffects` |
| 产物出现服务端凭证 | `DefinePlugin`/dotenv 误注入 | 检索 `dist/` 敏感字段 | 立刻轮换凭证并移回服务端环境变量 |

#### D4 验收问题（4 题，先思考再展开）

<details>
<summary>1. 微型 Bundler 的三步是什么？如何防止循环依赖死循环？</summary>
① 从入口递归收集依赖并分配模块 id；② 将每个模块包进 `(require, module, exports) => {...}` 实现作用域隔离；③ 拼接 `modules` 数组、`cache` 与 `require` 函数启动入口。借助 `idOf` 映射与 `cache` 缓存避免重复访问与栈溢出。
</details>

<details>
<summary>2. Loader 和 Plugin 的本质区别是什么？</summary>
Loader 负责单个文件的内容转换，在模块加载期从右到左执行；Plugin 通过 `apply(compiler)` 注册 Tapable 钩子，参与整个构建生命周期并对全局资源产物生效。
</details>

<details>
<summary>3. Tree Shaking 失效的常见原因有哪些？</summary>
① 使用了动态的 CommonJS `require()`；② Babel 将 ESM 提前转成了 CommonJS（未设 `modules: false`）；③ 未开启 `mode: 'production'`；④ `package.json` 的 `sideEffects` 配置不当。
</details>

<details>
<summary>4. 至少列出 3 条 Webpack 生产安全红线。</summary>
① 禁用 `eval-source-map` 与公网 `.map` 文件；② 禁止向前端产物注入任何私钥与服务端环境变量；③ `devServer` 不裸露 `0.0.0.0`，锁死 lockfile 防供应链投毒，发布前扫描产物是否含明文凭证。
</details>

#### R3 定向补强 · webpack-build-course

##### 最小实践闭环：构建差异诊断台
- 选一个只有路由、图片、字体和一套 CSS 的小站点，制作“构建诊断台”，不继续堆新框架。
- 第一步固定 Node 与锁文件，分别启用开发源映射和带内容哈希的生产文件名；第二步故意放入未引用模块、重复大依赖、循环导入和一张超大图片，每次只改变一个因素，保存 stats 的关键摘要；第三步建立预算，只有入口体积、缓存复用和冷启动加载任一项越线才定位到具体模块。
- 切换到 Vite 对照时保持同一业务输入，记录预构建依赖与开发冷启动差异，不把两者工具链时间直接当页面速度。

完成证据是一页诊断档案：可复现命令、改动前后产物体积表、至少两份真实 source map 定位过程、一条被删除的无效插件及理由，以及“为何该项目最终保留当前打包器”的决策。若优化没有改善用户等待，而只是把文件挪到别的 chunk，必须如实标为搬运而非收益。

### 专项1·附录 A：工具链选型对照表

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

### 专项1·附录 B：常见报错排查表

| 报错 / 症状 | 高发根因 | 排查命令 / 方法 | 正确修复 |
| :--- | :--- | :--- | :--- |
| 命中 Turborepo 缓存但缺 `dist/` | `turbo.json` 未声明 `outputs` | `turbo run build --dry=json` | 补齐 `"outputs": ["dist/**"]` |
| 生产包仍指向开发 API | `turbo.json` 漏配 `env` 导致复用旧缓存 | 检查 `turbo.json` 与 CI 环境变量 | 把 `VITE_*` 公开变量加入 `env` |
| 远程组件报 `Invalid hook call` | 主/子应用打入了两份 React 实例 | 检查 Network 加载的 React 数量 | `shared` 中配 `singleton: true` |
| pnpm 安装后本地能跑、打包缺依赖 | 依赖未显式声明或幽灵依赖残留 | `pnpm why <pkg>` 检查声明位置 | 在消费包 `package.json` 显式声明 |
| 开发环境 `import` 正常、构建报路径错误 | `alias` 直接绕过包 `exports` 读 `src` | 对比 `vite.config.ts` 与 `exports` | 统一走包名与 `exports` 公开入口 |

### 专项1·附录 C：12 道折叠自测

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
1. 体积优化先运行 `webpack-bundle-analyzer` 定位大模块，避免盲目堆插件；优先治理全量日期库、工具库与重复版本依赖。
2. Webpack 5 优先开启 `cache: { type: 'filesystem' }` 并严格为转译 Loader 配置 `include` / `exclude: /node_modules/`。
3. 严守生产安全：禁止公网托管 `.map` 与向前端注入密钥；使用 `"sideEffects"` 时务必保留 `*.css` / `*.scss`。

### 二、常见问题与排查顺序
- **现象**：CSS 编译失败、生产上线样式丢失、Linux CI 路径报错、JS 体积不降反升。
- **排查顺序**：① 读首个真实 `Module build failed` / `Module not found` 栈首行；② 检查 `use` 数组倒序、`sideEffects` 与路径大小写；③ 在本地执行 `npx webpack --mode production` 并用静态服务器脱离 `devServer` 核验产物。

### 三、随身工具箱与工程口诀
- 工具：`webpack-bundle-analyzer`、`webpack-merge`、`swc-loader` / `esbuild-loader`、`cache: { type: 'filesystem' }`、`Rspack`（存量巨型项目平滑提速评估）。
- 口诀：先跑通最小 `entry → output` → 管紧 Loader 倒序与 `exclude` → 生产必配 `contenthash + splitChunks + analyzer` → 严守 `.map`、密钥与 lockfile 安全。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`ESM`** | ECMAScript Modules | 现代 JS 官方模块语法（`import / export`） |
| **`LTS`** | Long-Term Support | 长期支持稳定版，生产项目优先选它 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SPA`** | Single Page Application | 单页应用：点菜单不整页刷新，只换局部内容 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`HMR`** | Hot Module Replacement | 热模块替换：改代码保存页面局部即时更新不丢状态 |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`CSP`** | Content Security Policy | 网页安全响应头，限制页面只能加载可信来源资源 |
| **`CORS`** | Cross-Origin Resource Sharing | 浏览器同源安全放行规则，前后端不同域名常报它 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`Nginx`** | Nginx | 高性能网页服务器与反向代理网关 |
| **`URL`** | Uniform Resource Locator | 统一资源定位符，就是浏览器地址栏里完整的网址 |


### 精通级毕业验收项目与交付标准（Webpack 5 前端工程化构建（24 课））

- **综合实战任务**：完成一次工程化构建优化：含类型校验、打包分析、首屏指标与自动化回归脚本。核心检验术语：`ESM`、`LTS`、`API`、`SPA`。
- **安全与边界红线**：锁死依赖版本并核验生产产物不含源码映射敏感信息。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 产出优化前后对比数据（包体积/LCP/INP 或用例通过率） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目装一堆插件却说不清哪项改动真正降低了体积或耗时 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
