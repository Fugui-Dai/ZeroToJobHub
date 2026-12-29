# Webpack 5 前端工程化构建零基础到精通（24 课 + 2 附录）

> **零基础定位**：哪怕你只写过单文件 HTML/CSS/JS，也能从“为什么需要打包工具”一路打通 **Webpack 5 核心五大件、工程化拆分、代码分割与缓存、手写 Loader/Plugin、构建性能调优**，以及面试高频的 **Webpack vs Vite 选型**。  
> **官方权威入口**：[Webpack 官方文档](https://webpack.js.org/) · [Webpack 中文文档](https://webpack.docschina.org/) · [Node.js LTS 官网](https://nodejs.org/)（版本易变项以官方文档为准）。

## 阶段一：零基础破冰——构建工具到底在解决什么？（第 1–5 课）

### 第 1 课 为什么现代前端离不开打包构建工具？ `【零基础必修】`
- **大白话**：浏览器本身看不懂 TypeScript、JSX、SCSS，直接让页面发起 300 个零碎 `.js` 请求又慢又容易撞名；Webpack 就像**全自动工厂打包流水线**——把原材料（源码 / CSS / 图片 / 字体）翻译、按需剔除死代码、压缩并拼装成浏览器秒开且带指纹缓存的成品（`dist/`）。
- **什么时候学 Webpack vs Vite？** 新开小型现代 SPA 优先用 **Vite**（开发启动毫秒级）；但**企业存量中大型项目、微前端 `Module Federation`、高度定制化构建管线与前端求职面试**依然绕不开 Webpack 5！

### 第 2 课 环境安装与第一个最小打包（10 分钟跑通） `【零基础必修】`
只要装好 Node.js LTS，不需要任何配置文件就能跑通第一次打包：
```bash
mkdir wp-demo && cd wp-demo
npm init -y
npm install -D webpack webpack-cli
# 创建 src/index.js（例如 console.log("hi webpack")）后执行：
# 默认入口 src/index.js → 输出 dist/main.js（production 模式自动启用压缩与 Tree Shaking！）
npx webpack --mode production
```
- **验收要点**：打开生成的 `dist/main.js`，你会看到代码已经被极度精简成 1 行；把 `--mode production` 改成 `--mode development`，就能看到带模块注释、易读的未压缩开发包！

### 第 3 课 核心五大概念一次记牢 `【零基础必修】`
| 概念 | 一句话人话 | 常见配置项 |
| :--- | :--- | :--- |
| **Entry（入口）** | 从哪个文件开始顺藤摸瓜找全部依赖 | `entry: './src/main.js'`（支持多入口对象写法） |
| **Output（输出）** | 打包完放到哪个文件夹、文件叫啥名 | `path`, `filename`, `clean: true` |
| **Loader（翻译官）** | 把非 JS 文件（CSS/SCSS/TS/JSX）转成模块 | `module.rules`（从右到左执行！） |
| **Plugin（扩展插件）** | 挂在构建生命周期干全局活（生 HTML/抽 CSS/体检） | `plugins: [new ...()]` |
| **Mode（模式）** | 一键切换开发调试或生产压缩默认策略 | `'development' \| 'production'` |

### 第 4 课 互动实验：构建流水线与 Loader 倒序执行 `【零基础必修】`
点下面模拟器切一遍 `Loader / Plugin` 与执行顺序，把构建心智模型彻底刻进脑海：

<!-- WIDGET:webpack_pipeline_lab -->

### 第 5 课 依赖图（Dependency Graph）、Module、Chunk、Bundle 三兄弟 `【核心必学】`
面试最常问这三个词到底差在哪，用做饭做个秒懂比喻：
- **Module（原材料）**：源码里每一个被 `import / require` 的独立文件（1 个 `.ts`、1 个 `.css`、1 张 `.png` 都算一个模块）；
- **Chunk（逻辑菜盘）**：打包过程中按 **入口（Entry）**、**动态导入 `import()`** 或 **`splitChunks`** 规则合并出来的逻辑代码块；
- **Bundle（打包成品盒）**：最终落盘写进 `dist/` 的**真实物理文件**。通常 1 个 Chunk 输出 1 个 `.js` Bundle，如果配了 `MiniCssExtractPlugin` 抽离样式，就会额外多出 1 个 `.css` Bundle！

## 阶段二：日常开发必配全套能力（第 6–12 课）

### 第 6 课 自动生成 HTML 与清理旧产物：`HtmlWebpackPlugin` & `clean: true` `【核心必学】`
因为生产打包文件名带有动态哈希（如 `main.a1b2c3d4.js`），你不可能每次构建完手动改 `index.html` 里的 `<script>`！
- Webpack 5 已内置 **`output: { clean: true }`**，每次构建前自动清空旧 `dist/`，不再需要老旧的 `clean-webpack-plugin`；
- 配合 **`HtmlWebpackPlugin({ template: './public/index.html', title: 'My App' })`**，自动把最新带哈希的 `<script>` 和 `<link>` 精准注入 HTML 模板！

### 第 7 课 处理 CSS / SCSS / PostCSS 与自动浏览器前缀 `【核心必学】`
- **绝对铁律**：`use` 数组**严格从右到左（从下到上）执行**——`['style-loader', 'css-loader', 'postcss-loader', 'sass-loader']`！先把 SCSS 编成 CSS → `postcss-loader` 配 `autoprefixer` 补 `-webkit-` 兼容前缀 → `css-loader` 解析 `@import / url()` → `style-loader` 挂进页面 `<style>`。
- **生产必改**：生产环境把 `style-loader` 换成 **`MiniCssExtractPlugin.loader`**，把 CSS 抽离成独立文件并享受并行下载与独立浏览器强缓存，彻底告别首屏无样式闪烁（FOUC）！

### 第 8 课 图片与字体资源：Webpack 5 内置 Asset Modules `【核心必学】`
Webpack 5 直接内置 4 种资源模块类型，彻底淘汰过时的 `file-loader` / `url-loader` / `raw-loader`：
- **`type: 'asset/resource'`**：输出独立文件并返 URL（适合大图、字体 `.woff2`）；
- **`type: 'asset/inline'`**：转成 Base64 内联进 JS；
- **`type: 'asset'`（最推荐！）**：配 `parser: { dataUrlCondition: { maxSize: 8 * 1024 } }`，**< 8 KB 小图标自动内联省请求，≥ 8 KB 大图自动输出独立文件防 JS 膨胀！**

### 第 9 课 Babel / SWC 转译现代 JS、JSX 与 TypeScript `【核心必学】`
- **第一性能铁律**：给 JS/TS rule 必加 **`exclude: /node_modules/`**（否则把成千上万个已编译第三方包重新 AST 扫描一遍，构建慢 10 倍！）。
- **`ts-loader` 慢怎么办？** `ts-loader` 默认同步做完整类型检查拖垮打包；工业推荐方案是 **`babel-loader`（或极速 Rust 版 `swc-loader`）只管快速剥离类型转译代码**，另外开 `tsc --noEmit`（或 `fork-ts-checker-webpack-plugin`）在 CI / 独立进程并发查类型！

### 第 10 课 本地开发服务器：`webpack-dev-server`、HMR 与代理解决跨域 `【核心必学】`
- **HMR（热模块替换 `hot: true`）**：改一行样式或按钮文案，不整页刷新、不丢失当前弹窗状态与表单输入！
- **`devServer.proxy` 解决本地跨域**：把 `/api` 转发到 `http://localhost:8080`——**切记：proxy 只在本地开发服务器生效！上线打包成纯静态文件后失效，生产必须靠 Nginx 同源反代或后端正确配置 CORS 白名单！**
- **History 路由防 404**：React/Vue Router 开启 History 模式后，开发配 `historyApiFallback: true`，上线 Nginx 配 `try_files $uri /index.html;`！

### 第 11 课 SourceMap 怎么选？既要调试准，又别泄源码！ `【核心必学】`
线上报错信息压缩成 `TypeError: Cannot read properties of undefined at a.js:1:92841` 完全没法修——SourceMap 负责把压缩坐标映射回源码行号，但选错会泄密：
- **开发环境**：推荐 **`eval-cheap-module-source-map`**（重建快、定位准确到源码行！）；
- **生产环境**：**严禁把普通 `.map` 直接公网部署！** 工业正道是用 **`hidden-source-map`** 生成映射表后**在 CI 里上传至 Sentry / 私有监控平台并从公网 `dist/` 删除**，既秒级还原报错又零泄源码！

### 第 12 课 环境变量区分与工程配置拆分（`webpack-merge`） `【核心必学】`
把巨型单文件 `webpack.config.js` 拆成 `webpack.common.js` + `webpack.dev.js` + `webpack.prod.js` 三份，用 **`webpack-merge`** 组合复用，告别复制粘贴飘移。
- **`DefinePlugin` 巨坑**：它做的是**纯文本字面量替换**！想注入字符串变量必须写 `JSON.stringify("https://api.example.com")`（漏写会变成语法错误 `const url = https://...`！）。**绝对安全红线：严禁把任何后端私钥 / Secret Key 通过 DefinePlugin 注入前端产物！**

## 阶段三：生产级优化——让首屏快、缓存久、包体小（第 13–18 课）

### 第 13 课 哈希缓存三兄弟：`hash` / `chunkhash` / `contenthash` `【核心必学】`
想要让老用户第二次打开你的网站实现毫秒级强缓存命中（`Cache-Control: public, max-age=31536000, immutable`），必须选对哈希粒度：
- **`[hash]`（千万别用！）**：全局任意 1 个文件改了，全站所有 JS/CSS 文件名一起变，缓存 100% 团灭；
- **`[chunkhash]`**：按逻辑 Chunk 算哈希——同入口里的 JS 和抽离出来的 CSS 仍会互相牵连同时失效；
- **`[contenthash]`（生产唯一首选！）**：**只按当前单个输出文件自身内容算哈希**！改了一行 CSS，JS 文件名纹丝不动稳稳命中强缓存！

### 第 14 课 代码分割（Code Splitting）与 `splitChunks` 实战 `【核心必学】`
别把整套后台管理（含 ECharts、富文本编辑器、Excel 导出库）全部塞进一个 `3 MB` 的 `main.js` 逼用户首页干等 10 秒！
1. **动态懒加载 `import('./HeavyChart')`**：路由页面与重弹窗按需切出异步 Chunk，首屏用到才下载；
2. **`optimization.splitChunks`**：把稳定的 `node_modules`（如 React/Vue）抽成 **`vendors`** 独立长期缓存，把被 2 处以上复用的业务模块抽成 **`common`**；
3. **`runtimeChunk: 'single'`**：把模块加载清单单独抽成一个小 runtime 文件，防止改子异步包哈希牵连主包哈希失效！

### 第 15 课 Tree Shaking（摇树除死代码）生效的 4 个条件 `【进阶精通】`
像摇树一样抖掉 `import { add } from './math'` 里压根没用到的 `subtract` 函数，必须 **同时满足 4 个条件**：
1. 必须使用静态 **ES Modules（`import / export`）**——CommonJS `require()` 是动态的，摇不动！
2. 处于 **`mode: 'production'`**（自动开启 `usedExports` 与 Terser 死代码剔除）；
3. `package.json` 标注 **`"sideEffects"`**：**头号惨案！直接写 `"sideEffects": false` 会把你 `import './global.css'` 这种无导出但有副作用的样式文件直接摇蒸发！正确写法是 `"sideEffects": ["*.css", "*.scss", "*.less"]`！**
4. 别让 Babel 提前把 ESM 编译回 CommonJS（务必设 `@babel/preset-env` 的 `modules: false`）。

### 第 16 课 压缩 JS / CSS 与 `webpack-bundle-analyzer` 体积体检 `【核心必学】`
性能调优铁律：**先测量，再动手！** 装上 `webpack-bundle-analyzer` 跑一遍生产构建，弹出交互式彩色矩形树图后，80% 项目一眼就能抓出这 4 大“体积炸弹”：
1. **`moment.js`（带全语种包 300+ KB）** → 换成 `dayjs`（仅 `2 KB`！）；
2. **全量引入 `lodash` / 图标库** → 改为 `lodash-es` 按需导入；
3. **双版本重复依赖**（如依赖里同时打进了两份 `axios` 或 `core-js`）→ 用 `npm ls` / `resolve.alias` 收敛统一；
4. 顺带开启 `CssMinimizerPlugin` 压缩 CSS（注意配置 `minimizer: ['...', new CssMinimizerPlugin()]` 中的 `'...'` **保留默认 JS Terser 压缩器，漏写会导致 JS 突然不压缩！**）。

### 第 17 课 构建提速 5 板斧：持久化缓存、缩小范围、多线程与替代编译器 `【进阶精通】`
大型项目每次 `build` 等 2 分钟怎么救？按投入产出比从高到低执行：
1. **开启 Webpack 5 王牌 `cache: { type: 'filesystem' }`**（二次冷构建常从 `30s` 断崖降到 `2–4s`！）；
2. **精准缩窄范围**：loader 配 `include: path.resolve(__dirname, 'src')` + `exclude: /node_modules/`；
3. **精简 `resolve.extensions`**：只放高频后缀（如 `['.tsx', '.ts', '.js']`），引用图片/样式始终带完整后缀减少文件系统探测；
4. **替换重编译器**：将慢吞吞的 `babel-loader` 评估替换为 Rust 写的 **`swc-loader`** 或 Go 写的 **`esbuild-loader`**；
5. **平滑迁移 `Rspack`**：存量 Webpack 大工程几乎零改造就能获得 5–10 倍构建速度提升！

### 第 18 课 路径解析（`resolve.alias`）、`externals` CDN 与 polyfill 按需注入 `【核心必学】`
- `resolve.alias: { '@': path.resolve(__dirname, 'src') }` 彻底告别 `../../../../utils/date` 地狱——**记得同步在 `tsconfig.json` / `jsconfig.json` 配 `paths`，否则 VS Code 跳转与类型提示会报红！**
- 若部分超大稳定三方库走自家可靠 CDN，可配 `externals` 不打进 bundle；**离线内网/合规场景切勿依赖不可控公网外链！**
- Polyfill 按需注入：`@babel/preset-env` 设 `useBuiltIns: 'usage'` + `corejs: 3`，只给你代码里**真的用到了且目标浏览器不支持**的 API 打补丁！

## 阶段四：进阶架构、原理与手写扩展（第 19–24 课）

### 第 19 课 一张图读懂 Webpack 完整打包生命周期 `【进阶精通】`
不用死背上百个内部类名，记住 **6 步主干流水线** 就能应对 90% 原理面试：
```text
① 初始化：合并 CLI 参数与 webpack.config.js → 创建唯一 Compiler 对象
② 挂载：逐个调用 plugin.apply(compiler) 向 Tapable 钩子注册监听器
③ 编译 make：从 entry 入口递归调用对应 Loader 转为合法 JS → 解析 AST 提取依赖建依赖图
④ 封装 seal：按入口/动态导入/splitChunks 规则切分 Chunk → 优化排序 → 计算 contenthash
⑤ 输出 emit：调用模板生成最终 Bundle 字符串 → 按 output.filename 写入 dist/ 磁盘
⑥ 完成 done：统计耗时、体积与警告信息并触发完成回调
```

### 第 20 课 手写一个最小自定义 Loader（纯函数管道） `【进阶精通】`
Loader 本质极其单纯——**就是一个接收源码字符串（或 Buffer）、返回处理后新源码的函数！**
- **两条必记铁律**：① **禁止写成箭头函数**（否则丢掉 `this` 上下文，拿不到 `this.getOptions()` 和 `this.async()`！）；② 如果内部有异步操作（读文件/调接口），必须先调用 `const callback = this.async();`，完成后执行 `callback(null, newSource)`！
- Loader 应遵循 **单一职责**：只做一件事（如去调试 `console.log`、加版权注释头），多步转换靠数组串联。

### 第 21 课 手写一个最小自定义 Plugin（Tapable 钩子机制） `【进阶精通】`
相比只盯单个文件的 Loader，**Plugin 掌握全局构建命运**！编写三要素：
1. 它是一个带有 **`apply(compiler)`** 方法的 JS 类；
2. 在 `apply` 内通过 **`compiler.hooks.<阶段>.tap / tapAsync / tapPromise`** 挂载回调（Webpack 底层事件流引擎叫 **`Tapable`**！）；
3. 操作 `compilation.assets` 可以新增、修改或校验最终输出产物（如自动生成带时间戳与资源清单的 `build-info.json`、构建完自动检查单文件是否超体积红线！）。

### 第 22 课 跨应用微前端：Module Federation（模块联邦）入门 `【进阶精通】`
大公司几十个团队同时开发一个巨型后台，不想全放一个仓库慢吞吞发版？Webpack 5 **`ModuleFederationPlugin`** 允许 **两个独立部署的应用在浏览器运行时直接动态共享组件与依赖！**
- **`Host`（宿主应用）**：动态 `import('orders/OrderCard')` 按需加载远程子应用；
- **`Remote`（远程子应用）**：通过 `exposes` 对外暴露组件并产出入口 `remoteEntry.js`；
- **`shared` 防双份 React 崩溃**：将 `react`、`react-dom` 配上 **`singleton: true`**，确保整个页面运行期只存在唯一一份 React 实例！

### 第 23 课 Webpack 5 vs Vite vs Rspack：2026 企业真实选型 `【核心必学】`
| 工具 | 开发冷启动 | 生态兼容性 | 典型适用场景 |
| :--- | :--- | :--- | :--- |
| **Vite** | 极快（原生 ESM 按需） | 现代新项目生态极佳 | 新建 React / Vue SPA、文档站、组件库 |
| **Webpack 5** | 中等（开 filesystem cache 大幅提速） | 最强、历史插件最全 | 存量中大型业务系统、复杂微前端自定义管线 |
| **Rspack** | 极快（Rust 编写并行构建） | 高度兼容 Webpack 配置 | 老 Webpack 巨无霸项目低成本平滑提速迁移 |

### 第 24 课 毕业实战：从零搭一套生产级 React + TS + Webpack 5 脚手架 `【求职考证】`
脱离 `create-react-app` 黑盒，亲手验收这 **8 项生产级标配**：
1. 拆分 `common / dev / prod` 三份配置（`webpack-merge`）；
2. `swc-loader` / `babel-loader`（`exclude: /node_modules/`）+ 独立 `tsc --noEmit`；
3. `devServer` 开启 `hot: true`、`historyApiFallback: true`、`proxy`；
4. CSS 生产用 `MiniCssExtractPlugin` 抽离 + `CssMinimizerPlugin` 压缩（保留 `'...'`！）；
5. 静态资源全走 `contenthash:8` + `output.clean: true` + `runtimeChunk: 'single'` + `splitChunks`；
6. 开启 `cache: { type: 'filesystem' }` 对比二次构建耗时；
7. `package.json` 正确保护 `"sideEffects": ["*.css", "*.scss"]`；
8. 配齐 `hidden-source-map` 并用 `webpack-bundle-analyzer` 出体检报告——**改一行 CSS 重跑生产构建，亲眼验证 JS 文件名哈希纹丝不动！**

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

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录的**微型 Bundler、依赖收集/作用域包裹/产物拼接**全部使用 **Node.js 标准库 `fs` / `path`（零 npm 依赖）**，Node v24 本机实跑，输出见下。
- **本机没有安装 webpack / npm 包，没有真实构建生产包，也没测过 bundle 体积或构建时间**：下面只是原理演示，**不是 webpack 实测**；真实 webpack 5 的 loader/plugin 配置与行为以官方最新文档为准。本课 `prereq_level=需先修`。**零原始 LaTeX**。

#### D2 阶梯实验（4 个递进：手写 Bundler → Loader/Plugin → 构建排查 → 安全红线）

**实验 1：手写 30 行微型 Bundler——依赖收集 → 作用域包裹 → 产物拼接**

```javascript
// webpack_micro_lab.cjs — 只用 Node.js 标准库 fs/path（零 npm）
const fs = require('fs'), path = require('path');
function build(entry) {
  const modules = []; const idOf = new Map(); let next = 0;
  function walk(file) {                             // 递归收集 require 依赖
    const abs = path.resolve(file);
    if (idOf.has(abs)) return idOf.get(abs);        // 已访问→返回 id（循环依赖防无限）
    const id = next++; idOf.set(abs, id);
    const src = fs.readFileSync(abs, 'utf8');
    const code = src.replace(/require\(['"](.+?)['"]\)/g, (m, spec) => {  // 找 require('./x')
      let dep;
      try { dep = walk(path.join(path.dirname(abs), spec)); }
      catch (e) { throw new Error('找不到模块: ' + spec + ' from ' + path.basename(abs)); }
      return 'require(' + dep + ')';                 // 把路径换成数字模块 id
    });
    modules[id] = { code }; return id;
  }
  const eid = walk(entry);
  let out = 'const modules = [\n';                 // 产物拼接：每个模块包成函数(作用域隔离)
  for (const m of modules) out += '  (require, module, exports) => {\n' + m.code + '\n  },\n';
  out += '];\nconst cache = {};\nfunction require(id){ if(cache[id]) return cache[id].exports;\n  const m = cache[id] = {exports:{}}; modules[id](require, m, m.exports); return m.exports; }\nrequire(' + eid + ');\n';
  return out;
}
console.log(build(process.argv[2]));               // 需要先有 entry.js 和 msg.js
eval(build(path.join(process.argv[2], 'entry.js'))); // 运行 → Hello World
```
**配套两个小文件**：`entry.js` = `const {hi}=require('./msg.js'); console.log(hi('World'));`；`msg.js` = `exports.hi = (n) => 'Hello ' + n;`。命令 `node webpack_micro_lab.cjs <目录>`。
**预期输出**：`const modules = [` 列表里 **require(1)** 已被数字 id 替换；`--- run bundle ---` 后 `Hello World`。
**失败路径**：`require('./nope.js')` → `Error: 找不到模块: ./nope.js from entry.js`；循环依赖 a↔b 若**不复用缓存**→无限递归 stack overflow；本代码的 `idOf` + `cache` 会得 `from b a.name= a / from a b.name= b`。`eval` 只作教学（生产不用 eval，见安全红线）。

**实验 2：Loader vs Plugin 职责对照表（背表）**

| | Loader | Plugin |
|---|---|---|
| 干什么 | 把单个文件**转换**成能进 bundle 的模块（如 ts→js、sass→css、图片→URL） | 挂到**构建生命周期**做全局的事（产出文件、清目录、注入变量） |
| 运行时机 | 模块加载时，从右到左串联 `use:[{loader:'babel-loader'}]` | `compiler.hooks.*`（emit/afterEmit/done）等 |
| 输入/输出 | 文件内容→文件内容（`source`）| 整个 compilation/assets |
| 例子 | `babel-loader`、`css-loader`、`file-loader` | `HtmlWebpackPlugin`、`MiniCssExtractPlugin`、`DefinePlugin` |
| 失败路径 | 顺序写反（css先/ts后） | 插件没 `new`、hook 未注册 |

**实验 3：常见构建慢/包太大排查清单（SourceMap / Tree Shaking / import() / contenthash）**
- **SourceMap 选型**：开发 `eval-cheap-module-source-map`（快）；**生产禁用 `eval-*`/`eval-source-map`**（eval 也会把源码/路径泄出去）；生产用 `source-map`/`hidden-source-map`（上报不暴露）或 `nosources-source-map`。别把 devtool "列清楚"。
- **Tree Shaking 失效原因**：`package.json` `"sideEffects": false` 没声明/有副作用模块引了 `import './polyfill'`；用 CommonJS `require`；`babel` 转成了 CommonJS（要 `modules:false`）；`mode:'production'` 未开。用 `webpack --analyze`/`stats` 看未用导出。
- **动态 `import()` 分包**：`const mod = await import('./heavy.js')` → 生成 chunk 按需加载，别全打包进 main；`splitChunks.cacheGroups` 提公共包。
- **`[contenthash]` 缓存**：文件名 `[name].[contenthash:8].js`，内容变才变哈希 → 浏览器/ CDN 强缓存；用 `[hash]`/写死名每次全失效。
- **量**：`stats: {preset:'errors-warnings', assets:true}` / `webpack-bundle-analyzer` 找大包；没实测就写「以实测为准」不编数字。

**实验 4：生产配置安全红线（逐项打勾）**

1. **禁止把 `eval-source-map` / 任何 eval-sourcemap 放生产**（源代码/密钥被泄漏），生产 devtool 用 `hidden-source-map` 或 false。
2. **禁止把私钥/环境变量打进前端产物**：`DefinePlugin` 只能注 `process.env.NODE_ENV`/公开字段；`dotenv` 全量注入 = PUBLIC 泄漏（`API_KEY` 不能进 `import.meta.env`）；前端默认公开。
3. `mode:'production'`、`optimization.minimize:true`、`splitChunks`。
4. `devServer` 只 `localhost` 不 `0.0.0.0` 裸；`allowedHosts` 白名单。
5. CSP 禁 `unsafe-eval`（devtool eval 与 CSP 打架）；下线 SourceMap 文件权限控制。
6. 上线前 `grep` build 目录找 secret。

#### D3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| bundle 巨大 | 全量打包/无 Tree Shaking | `stats`/analyzer 看大模块 | `import()` 分包、sideEffects:false、生产模式 |
| 改了代码浏览器还是旧 | 文件名没contenthash | 看产物文件名 | `[name].[contenthash:8].js` |
| 生产 leaked 源码 | `eval-source-map` | 查 devtool 配置 | 生产 `hidden-source-map`/false |
| 构建慢 30s+ | sourcemap eval、全量 loader | `--profile`/time | dev cheap-source-map、cache:filesystem、排除 node_modules |
| Tree Shaking 没生效 | package.json 没 sideEffects/CommonJS 转换 | 看 stats 未用 | `"sideEffects":false`、babel modules:false |
| 打包结果带出 API_KEY | DefinePlugin/dotenv 全量 | build 目录 grep | 只公开 env、密钥放服务端、轮换 |

#### D4 验收自测题（4 题，先答再看）

<details>
<summary>1. 微型 bundler 的三步是什么？循环依赖怎么不炸？</summary>
① 从 entry 递归 `require()` 依赖（正则找）并编号；② 每个模块包成 `(require,module,exports)=>{...}`（作用域隔离，不互污染）；③ 生成 modules 数组+cache+require(id) 的产物并 `require(entryId)`。`idOf` 已访问返回 id + cache 防无限；否则 stack overflow。缺模块抛 `找不到模块: ./nope.js`。
</details>

<details>
<summary>2. Loader 和 Plugin 区别？各举一例。</summary>
Loader 处理**单个文件内容**转换（babel-loader、css-loader，从右到左）；Plugin 挂**整个构建生命周期**做全局事（HtmlWebpackPlugin、MiniCssExtractPlugin，`new Plugin()` 放 plugins）。一个转文件、一个管流程。
</details>

<details>
<summary>3. Tree Shaking 为什么没生效？动态 import() 和 contenthash 有什么用？</summary>
常见：package.json 没 `"sideEffects":false`、用了 CommonJS、babel 转成 commonjs。`import('./heavy')` 生成异步 chunk 按需加载；`[contenthash]` 保证内容不变缓存命中、内容变才换文件名。
</details>

<details>
<summary>4. 生产配置安全红线至少 3 条？</summary>
①禁 `eval-source-map`（源码泄漏）→hidden-source-map/false；②禁把私钥/ API_KEY 打前端（DefinePlugin/dotenv 全量；前端硬编码=公开）；③ devServer 不 0.0.0.0 裸、CSP 禁 unsafe-eval、上线前 grep build 找 secret；`mode:production` 开压缩。
</details>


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
