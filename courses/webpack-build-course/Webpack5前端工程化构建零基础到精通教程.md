# Webpack 5 前端工程化构建零基础到精通（24 课 + 2 附录）

> **零基础定位**：哪怕你只写过单文件 HTML/CSS/JS，也能从“为什么需要打包工具”一路打通 **Webpack 5 核心五大件、工程化拆分、代码分割与缓存、手写 Loader/Plugin、构建性能调优**，以及面试高频的 **Webpack vs Vite 选型**。  
> **官方权威入口**：[Webpack 官方文档](https://webpack.js.org/) · [Webpack 中文文档](https://webpack.docschina.org/) · [Node.js LTS 官网](https://nodejs.org/)（版本易变项以官方文档为准）。

## 阶段一：零基础破冰——构建工具到底在解决什么？（第 1–5 课）

### 第 1 课 为什么现代前端离不开打包构建工具？ `【零基础必修】`
- **大白话**：浏览器看不懂 TypeScript、JSX、SCSS，直接发 300 个零碎 `.js` 请求又慢又乱；Webpack 就像**工厂打包流水线**——把原材料（源码/图片/样式）加工、翻译、压缩、拼装成浏览器秒开且带指纹缓存的成品（`dist/`）。
- **什么时候学 Webpack vs Vite？** 新开小型现代 SPA 优先 Vite；但**企业存量中大型项目、微前端 Module Federation、精细自定义构建管线与前端求职面试**依然绕不开 Webpack 5。

### 第 2 课 环境安装与第一个最小打包（10 分钟跑通） `【零基础必修】`
```bash
mkdir wp-demo && cd wp-demo
npm init -y
npm install -D webpack webpack-cli
# 创建 src/index.js 后直接零配置执行（默认入口 src/index.js → 输出 dist/main.js）
npx webpack --mode production
```

### 第 3 课 核心五大概念一次记牢 `【零基础必修】`
| 概念 | 一句话人话 | 常见配置项 |
| :--- | :--- | :--- |
| **Entry（入口）** | 从哪个文件开始顺藤摸瓜找依赖 | `entry: './src/main.js'` |
| **Output（输出）** | 打包完放到哪个文件夹、叫啥名 | `path`, `filename`, `clean: true` |
| **Loader（翻译官）** | 把非 JS 文件（CSS/SCSS/TS/JSX）转成模块 | `module.rules` |
| **Plugin（扩展插件）** | 在构建生命周期干活（生成 HTML、抽 CSS、分析体积） | `plugins: [...]` |
| **Mode（模式）** | 一键切换开发/生产默认优化策略 | `'development' \| 'production'` |

### 第 4 课 互动实验：构建流水线与 Loader 倒序执行 `【零基础必修】`
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `webpack_pipeline_lab`。

### 第 5 课 依赖图（Dependency Graph）、Module、Chunk、Bundle 三兄弟 `【核心必学】`
- **Module**：源码里每一个被 `import/require` 的文件；
- **Chunk**：打包过程中按入口/动态导入合并出来的**逻辑代码块**；
- **Bundle**：最终落盘写入 `dist/` 的**真实物理文件**（通常 1 个 Chunk 产 1 个 JS，抽离 CSS 后产 JS+CSS 多个 Bundle）。

## 阶段二：日常开发必配全套能力（第 6–12 课）

### 第 6 课 自动生成 HTML 与清理旧产物：`HtmlWebpackPlugin` & `clean: true` `【核心必学】`
- Webpack 5 内置 `output.clean: true`，不再需要老旧的 `clean-webpack-plugin`；配 `HtmlWebpackPlugin` 自动把带哈希的 `<script>` 和 `<link>` 注入模板 HTML。

### 第 7 课 处理 CSS / SCSS / PostCSS 与自动浏览器前缀 `【核心必学】`
- **铁律**：`use` 数组**从右到左 / 从下到上执行**——`['style-loader', 'css-loader', 'postcss-loader', 'sass-loader']`。
- 生产环境把 `style-loader` 换成 `MiniCssExtractPlugin.loader`，把 CSS 抽离成独立可缓存文件，避免白屏闪无样式（FOUC）。

### 第 8 课 图片与字体资源：Webpack 5 内置 Asset Modules `【核心必学】`
- 直接用 `type: 'asset'` 配 `parser.dataUrlCondition.maxSize: 8 * 1024`，小于 8KB 内联 Base64，大于则输出独立文件；**告别过时的 `file-loader` / `url-loader`**。

### 第 9 课 Babel / SWC 转译现代 JS、JSX 与 TypeScript `【核心必学】`
- 必写 `exclude: /node_modules/` 防止把已编译依赖再扫一遍拖慢 10 倍；配合 `@babel/preset-env` + `browserslist` 精准兼容目标浏览器。
- **关键坑**：`ts-loader` 默认做类型检查较慢；常用 `babel-loader`（或 `swc-loader`）负责极速转译 + `tsc --noEmit`（或 `fork-ts-checker-webpack-plugin`）异步查类型。

### 第 10 课 本地开发服务器：`webpack-dev-server`、HMR 与代理解决跨域 `【核心必学】`
- 用 `devServer.proxy` 把 `/api` 转发到后端服务（仅本地开发生效！上线靠 Nginx 同源或正确 CORS）；启用 `hot: true`（HMR 模块热替换）改一行样式不丢页面状态。
- 单页路由（History 模式）必配 `historyApiFallback: true`，防刷新 404。

### 第 11 课 SourceMap 怎么选？既要调试准，又别泄源码！ `【核心必学】`
- 开发：`eval-cheap-module-source-map`（快且行号准）；
- 生产：**严禁直接把 `.map` 暴露到公网**！常用 `hidden-source-map` 上传至 Sentry 等监控平台离线还原报错行号，或直接 `false`。

### 第 12 课 环境变量区分与工程配置拆分（`webpack-merge`） `【核心必学】`
- 拆成 `webpack.common.js` + `webpack.dev.js` + `webpack.prod.js` 三份，用 `webpack-merge` 合并。
- `DefinePlugin` 注入的环境变量是**直接文本替换**（字符串值必须用 `JSON.stringify()` 包裹！），**严禁把后端私钥通过 DefinePlugin 打进前端包**！

## 阶段三：生产级优化——让首屏快、缓存久、包体小（第 13–18 课）

### 第 13 课 哈希缓存三兄弟：`hash` / `chunkhash` / `contenthash` `【核心必学】`
- **`[hash]`**：全局一次构建全变（改一行 CSS 连 JS 缓存也全废——别用！）；
- **`[chunkhash]`**：同 Chunk 共变；
- **`[contenthash]`**：**按单个文件内容算哈希**——JS 与 CSS 互不牵连，线上长期强缓存（`Cache-Control: immutable`）首选！

### 第 14 课 代码分割（Code Splitting）与 `splitChunks` 实战 `【核心必学】`
- 三大方式：多入口、动态懒加载 `import('./HeavyModal')`、以及 `optimization.splitChunks` 抽离 `node_modules`（`vendors`）与多处复用模块；再配 `runtimeChunk: 'single'` 稳住主包哈希。

### 第 15 课 Tree Shaking（摇树除死代码）生效的 4 个条件 `【进阶精通】`
1. 必须使用 **ES Modules（`import / export`）**，CommonJS `require` 摇不动！
2. `mode: 'production'`（启用 `usedExports` 与 Terser）；
3. `package.json` 正确标注 `"sideEffects": false`（**小心把 `*.css` 误摇掉！应写 `"sideEffects": ["*.css", "*.scss"]`**）；
4. 别用 Babel 把 ESM 提前转回 CommonJS（设 `modules: false`）。

### 第 16 课 压缩 JS / CSS 与 `webpack-bundle-analyzer` 体积体检 `【核心必学】`
- 每次优化前**先开 Bundle Analyzer 看真实占比大图**，抓出 `moment.js`（换 `dayjs`）、全量引入 `lodash`（改 `lodash-es` 按需）或重复打包的双版本依赖！

### 第 17 课 构建提速 5 板斧：持久化缓存、缩小范围、多线程与替代编译器 `【进阶精通】`
- **Webpack 5 王牌**：开启 `cache: { type: 'filesystem' }`（二次冷构建常从 30s 骤降至 2–4s！）；
- 精确配 `include / exclude`、`resolve.extensions` 精简列表、必要时替换 `babel-loader` 为 `swc-loader` / `esbuild-loader`。

### 第 18 课 路径解析（`resolve.alias`）、`externals` CDN 与 polyfill 按需注入 `【核心必学】`
- `alias` 把 `../../../../utils` 变成 `@/utils`（同时同步给 `tsconfig.json` / `jsconfig.json` 让编辑器能跳转！）。

## 阶段四：进阶架构、原理与手写扩展（第 19–24 课）

### 第 19 课 一张图读懂 Webpack 完整打包生命周期 `【进阶精通】`
- 初始化配置 → 创建 `Compiler` → 挂载 Plugins 注册 Hooks → `make` 阶段从入口递归读文件调 Loaders 转成 AST 解析依赖 → `seal` 阶段分 Chunk、优化哈希 → `emit` 输出到 `dist/`。

### 第 20 课 手写一个最小自定义 Loader（纯函数管道） `【进阶精通】`
- Loader 本质是一个接收源码字符串（或 Buffer）、返回新源码的函数；同步用 `return`，异步用 `this.async()`，记得禁止用箭头函数（会丢 `this` 上下文）。

### 第 21 课 手写一个最小自定义 Plugin（Tapable 钩子机制） `【进阶精通】`
- Plugin 是带 `apply(compiler)` 方法的类，通过 `compiler.hooks.emit.tapAsync(...)` 等 Tapable 钩子干预任意构建阶段（例如自动生成构建信息 `build-info.json`）。

### 第 22 课 跨应用微前端：Module Federation（模块联邦）入门 `【进阶精通】`
- 理解 `Host`（宿主）与 `Remote`（远程子应用）如何动态共享 React/组件且避免双份打包（版本冲突靠 `singleton: true`）。

### 第 23 课 Webpack 5 vs Vite vs Rspack：2026 企业真实选型 `【核心必学】`
| 工具 | 开发冷启动 | 生态兼容性 | 典型场景 |
| :--- | :--- | :--- | :--- |
| **Vite** | 极快（ESM 按需） | 现代新项目生态极好 | 新建 React/Vue SPA、组件库 |
| **Webpack 5** | 中等（开 filesystem cache 可大幅改善） | 最强、插件最全 | 存量中大型项目、复杂微前端 |
| **Rspack** | 极快（Rust 编写） | 高度兼容 Webpack 配置 | 老 Webpack 项目低成本平滑提速迁移 |

### 第 24 课 毕业实战：从零搭一套生产级 React + TS + Webpack 5 脚手架 `【求职考证】`
- 完整集成：开发/生产双配置、HMR、Proxy、CSS 抽离与压缩、`contenthash`、`splitChunks`、`filesystem` 缓存、`sideEffects` 保护与 `bundle-analyzer` 报告。

## 附录与自测

### 附录 A：常见报错急救表
| 报错信息 | 高发原因 | 立即排查 |
| :--- | :--- | :--- |
| `You may need an appropriate loader...` | 遇到 CSS/TS/PNG 但没配对应 rule 或 `test` 正则漏后缀 | 查 `module.rules` 正则与 `include/exclude` |
| 上线刷新子路由报 `404` | History 模式路由直打服务器静态目录 | 开发开 `historyApiFallback`，线上 Nginx 配 `try_files` |
| 打包后 CSS 样式神秘消失 | `package.json` 写了 `"sideEffects": false` 被 Tree Shaking 误删 | 改为 `"sideEffects": ["*.css", "*.scss", "*.less"]` |
| `Module not found` 大小写本地过 CI 挂 | Windows 不区分大小写而 Linux CI 严格区分 | 检查 `import` 路径与真实文件名大小写一字不差 |

### 附录 B：高频自测问答
<details><summary>自测 1：为什么 `use: ['style-loader', 'css-loader', 'sass-loader']` 不能写成正序？</summary>
因为 Webpack Loader 按**函数组合顺序从右到左（从下到上）执行**：必须先由 `sass-loader` 把 SCSS 转成标准 CSS，再由 `css-loader` 处理 `@import` 和 `url()`，最后才交 `style-loader` 插入页面 `<style>`。写反会把 SCSS 源码塞进 `style-loader` 直接报错。
</details>

<details><summary>自测 2：`hash`、`chunkhash`、`contenthash` 三个应该选哪一个给生产静态资源？</summary>
优先 **`[contenthash:8]`**！它只随当前文件自身内容变化而变化——改了某条 CSS，只有 CSS 文件名变，JS 文件的浏览器强缓存依然稳稳命中。
</details>

### 附录 C：生产可用 `webpack.config.js` + 自定义 Loader / Plugin 最小代码实验室

```javascript
// webpack.config.js（Webpack 5 生产核心骨架）
const path = require("path");
const HtmlWebpackPlugin = require("html-webpack-plugin");
const MiniCssExtractPlugin = require("mini-css-extract-plugin");

class BuildInfoPlugin {
  apply(compiler) {
    compiler.hooks.emit.tap("BuildInfoPlugin", (compilation) => {
      const text = JSON.stringify({ assets: Object.keys(compilation.assets), builtAt: new Date().toISOString() }, null, 2);
      compilation.assets["build-info.json"] = { source: () => text, size: () => Buffer.byteLength(text, "utf8") };
    });
  }
}

module.exports = (env, argv) => {
  const isProd = argv.mode === "production";
  return {
    entry: "./src/index.js",
    output: {
      path: path.resolve(__dirname, "dist"),
      filename: isProd ? "js/[name].[contenthash:8].js" : "js/[name].js",
      clean: true,
    },
    cache: { type: "filesystem" },
    devtool: isProd ? "hidden-source-map" : "eval-cheap-module-source-map",
    resolve: {
      extensions: [".tsx", ".ts", ".js"],
      alias: { "@": path.resolve(__dirname, "src") },
    },
    module: {
      rules: [
        {
          test: /\.css$/i,
          use: [isProd ? MiniCssExtractPlugin.loader : "style-loader", "css-loader"],
        },
        {
          test: /\.(png|jpe?g|webp|svg)$/i,
          type: "asset",
          parser: { dataUrlCondition: { maxSize: 8 * 1024 } },
        },
      ],
    },
    plugins: [
      new HtmlWebpackPlugin({ template: "./public/index.html" }),
      ...(isProd ? [new MiniCssExtractPlugin({ filename: "css/[name].[contenthash:8].css" })] : []),
      new BuildInfoPlugin(),
    ],
    optimization: {
      runtimeChunk: "single",
      splitChunks: { chunks: "all" },
    },
  };
};
```

```javascript
// loaders/banner-loader.js：最小同步自定义 Loader（禁用箭头函数！）
module.exports = function bannerLoader(source) {
  return `/* built-with-webpack5 */\n${source}`;
};
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. **调优化之前先打开 `webpack-bundle-analyzer` 看真凶**，别凭感觉盲配一堆插件——80% 首屏大包都是某个日期库、图表库或全量图标库一把梭哈造成的。
2. **Webpack 5 第一时间打开 `cache: { type: 'filesystem' }`** 并严格给 `babel-loader` 加 `exclude: /node_modules/`，日常构建时间常能直接砍掉 60%–80%。
3. **生产绝对别配公网可见的 `.map` SourceMap，也别在 `DefinePlugin` 里塞任何秘钥**；`package.json` 开 `sideEffects` 时永远记住把 `*.css` 列进去，不然上线样式全凭空蒸发。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：把 Loader 数组顺序写反导致 CSS 死活编不过、或者生产打开 `"sideEffects": false` 后本地好好的上线页面变成裸奔纯白无样式、或者 Windows 本地正常而 Linux CI 因路径大小写报错挂掉。救火顺序：① 先看首个真实 `Module build failed` / `Module not found` 栈首行；② 检查 `use` 数组是否从右到左倒序 + `sideEffects` 是否放行了样式；③ 用 `npx webpack --mode production` 脱离 devServer 在本地完整复现生产产物并跑 `http-server dist`。

### 三、随身工具箱与老手组合口诀
- `webpack-bundle-analyzer`（一眼揪出撑爆首屏体积的罪魁依赖）
- `webpack-merge`（开发/生产配置清晰拆分不复制粘贴）
- `cache: { type: 'filesystem' }` + `Rspack` 评估（冷启慢时的两级提速利器）

> **组合用法口诀**：先零配置跑通 `entry → output` → 补 Loader/Plugin 并盯紧倒序与 `exclude` → 生产必开 `contenthash + splitChunks + analyzer` 体检 → 严守 `.map`/密钥不外泄。

### 四、「一招验真」带徒弟自检
- **通关动作**：在本地最小工程里配好 `contenthash` + `splitChunks` + CSS 抽离，打包后**只改一行 CSS 重跑生产构建**，亲眼核对生成的 JS 文件名哈希**完全没变**而只有 CSS 文件名哈希变了。
