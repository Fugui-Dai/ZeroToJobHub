> **前置跳转**：尚未掌握 [React 19 核心](../react-core-course/React19核心编程零基础到精通教程.html)、[TypeScript 核心语言](../typescript-language-course/TypeScript零基础到类型体操与工程实战教程.html) 的同学请先学习对应课程，本课不再重复其基础内容。

# Next.js App Router 全栈与 ECharts 数据可视化看板教程

> 官方文档直链（离线正文仅作参考，不加载外部资源）：[Next.js 官方文档](https://nextjs.org/docs) · [React 官方文档](https://react.dev/learn) · [Apache ECharts 文档](https://echarts.apache.org/handbook/zh/get-started/)
>
> **版本基线**：`React 19 · Next.js App Router（缓存与 fetch 默认语义随主版本变化，以官方最新文档为准）· ECharts 5/6`；前置建议：已掌握 React 核心 Hooks、TypeScript 与基础 HTTP 概念。

- **大白话定义（餐厅前厅后厨类比）**：Next.js 把 React 组件扩展为完整应用框架，**Server Components 是后厨**（直连冷库数据库、保管秘方私钥、不把菜刀发给顾客），**Client Components 是前厅餐桌**（接管按钮点击、表单输入、动态图表与浏览器 API）。
- ECharts 可视化则是把图表生命周期、容器尺寸、大数据降采样与无障碍替代视为完整组件契约。

### 主流开发工具 / IDE 与全栈数据流

| 工具 | 职责 | 规范建议 |
| :--- | :--- | :--- |
| **VS Code（ESLint / Prettier / TypeScript 扩展）**或 **WebStorm** | 类型补全、RSC 边界报错提示、格式化 | 勿用系统记事本编写代码 |
| **Node.js LTS + pnpm** | 运行 Next.js 与管理依赖 | 提交 `pnpm-lock.yaml`，定期运行 `pnpm audit` |
| **Chrome DevTools（Network / Performance / Memory）** | 核验 RSC payload、缓存响应头、图表内存与长任务 | 切换路由复测 ECharts `dispose` |
| **React DevTools Profiler + Bundle Analyzer** | 定位多余重渲染与意外进入客户端的重型依赖 | 每次新增图表或依赖后检视客户端 chunk |

```text
浏览器请求 ──► Middleware（安全头 / 轻量预检，非唯一授权）
                    │
                    ▼
            App Router Server Component（验会话 + 租户过滤 + 最小字段投影）
                    ├──► Streaming / Suspense（先发壳与核心指标，慢图表分块补齐）
                    └──► 可序列化 Props DTO ──► Client Island（筛选 / 交互 / ECharts Canvas）
                                                       │
                                                       ▼
                     Server Action / Route Handler（二次鉴权 + Zod 校验 + 事务 + revalidateTag）
```












## 第一部分：App Router 文件与边界；数据、缓存、流与 Server Actions

### 第 1 课 Next.js 的定位与最小 App Router 工程

零基础导读：Next.js 的 App Router 把服务端组件、客户端组件、缓存、数据写入与鉴权分开；ECharts 负责把数据映射成可交互图表。它像前后厨共用的传菜窗：服务端先把能预制的菜备好，浏览器只接手需要现场互动的部分，不能把整间厨房都搬进客厅。

做运营看板时，服务端读取权限内的数据并做缓存，客户端只渲染筛选器和图表；筛选条件变化再按需请求，避免把明细全塞给浏览器。把所有组件都标成客户端最简单，却会丢掉服务端边界和缓存优势；图表每帧重算、监听不清理也会拖慢整页。

#### 0. 零基础先装环境（Node.js LTS + VS Code + 创建 Next.js 项目）

Next.js 不是双击 HTML 就能打开的静态页，需要 **Node.js（20/22 LTS）** 启动本地开发服务器，并用 **VS Code** 编写代码。

```bash
# 1. 先检查或安装 Node.js 22 LTS（Win: winget install OpenJS.NodeJS.LTS；macOS: brew install node@22）
node -v && npm -v

# 2. 在英文路径下创建第一个 Next.js 项目（一路按默认回车即可）
npx create-next-app@latest my-next-app
cd my-next-app
npm run dev
```

- **验证方式**：浏览器打开终端提示的 `http://localhost:3000`，看到 Next.js 欢迎页并能修改 `src/app/page.tsx` 保存后自动刷新，即环境通关！
- **最常见报错**：`npm install` 很慢或超时 → 切换国内镜像或检查代理；项目路径不要包含中文、空格或放在桌面 OneDrive 同步目录里。

#### 1. Next.js 的定位：对比项与选择依据

##### 1.1 Next.js 的定位：版本与演进

**Next.js** 是 Vercel 维护的全栈 React 框架，2016 年发布；

13.0 引入 App Router、Server Components 和基于文件的路由，15/16 继续完善缓存、流式渲染与 Turbopack 工作流。

**ECharts** 是 Apache 基金会的可视化库，前身来自百度。

##### 1.2 Next.js 的定位：运行机制与判断

它负责 Canvas/SVG 图表渲染，不负责服务端数据抓取；Next.js 负责页面路由、数据边界与交付，ECharts 负责浏览器端图形交互。

| 层次 | Next.js 负责 | ECharts 负责 |
| :--- | :--- | :--- |
| 数据 | Server Component、Route Handler | 消费已拿到的数据 |
| 页面 | 路由、布局、流式 HTML | 只挂载图表容器 |
| 交互 | 客户端组件边界 | tooltip、缩放、图例与点击事件 |

##### 1.3 Next.js 的定位：做法、误区与边界

传统 SPA 把整页交给浏览器渲染；App Router 默认先渲染服务端组件，再按需把交互部分切到客户端。

这样能减少首屏 JS，但也要求明确哪些模块必须写 `"use client"`。

#### 2. 第一个 App Router 页面

创建 `app/page.tsx`，先验证服务端渲染的最小页面：

```tsx
export default function DashboardPage() {
  const generatedAt = new Date().toISOString();
  return (
    <main>
      <h1>订单日报</h1>
      <p>生成时间：{generatedAt}</p>
    </main>
  );
}
```

本地运行：

```bash
npx create-next-app@latest sales-dashboard --typescript --app
cd sales-dashboard
npm run dev
```

ECharts 图表必须放进客户端组件，并在 `useEffect` 中等待容器拿到真实宽高后再初始化：

```tsx
"use client";
import { useEffect, useRef } from "react";
import * as echarts from "echarts";

export function TrendChart() {
  const host = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const chart = echarts.init(host.current!);
    chart.setOption({ xAxis: { data: ["周一", "周二"] }, yAxis: {}, series: [{ type: "line", data: [12, 18] }] });
    return () => chart.dispose();
  }, []);
  return <div ref={host} style={{ height: 320 }} />;
}
```

#### 3. 数据边界与组件树

| 位置 | 适合放什么 | 不能放什么 |
| :--- | :--- | :--- |
| **Server Component** | 数据库查询、密钥、服务端格式化 | 浏览器事件与 `window` |
| **Client Component** | 图表实例、表单事件、本地交互 | 私钥与直接数据库连接 |
| **Route Handler** | 内部 API、Webhook、文件导出 | 把外部输入直接拼接成危险查询 |

容器没有高度、父元素隐藏或重复初始化，是 ECharts 最常见的问题。

组件卸载时调用 `dispose()`，窗口变化时调用 `resize()`，否则会出现空白图和内存泄漏。

#### 4. 常见报错与排查

- **`window is not defined`**：代码在服务端执行。只有真正使用浏览器 API 的模块才加 `"use client"`，不要在 Server Component 顶层访问 `window`。
- **`Only Server Components can be async`**：不要给普通客户端组件加 `async`；数据请求放到 Server Component、Server Action 或客户端请求层。
- **图表区域高度为 0**：给容器显式高度，等待布局完成后初始化；不要把 `echarts.init` 放在 SSR 阶段。

Next.js 在 React 之上提供文件路由、嵌套布局、SSR（服务端提前渲染出 HTML）、Server Components、数据缓存、Server Actions、Route Handlers 与部署构建。

> **关于完整目录树**：`my-dashboard/src/app/` 标准目录结构已移到 **第 2 课《App Router 文件约定》** 集中讲解。



**动手验证**：初始化最小工程，区分哪些文件仅运行于 Node/边缘服务端、哪些会被打包发往浏览器。

Next 不是替代 React，而是框架层；`public/` 与 `NEXT_PUBLIC_*` 变量全部对浏览器公开。

<!-- WIDGET:nextjs_rsc_lab -->

#### 5. Next.js 16 演进：App Router、缓存与构建链

- Next.js 16 延续 App Router 作为新项目主线，同时继续调整缓存语义、异步请求 API、服务端/客户端边界与 Turbopack 构建链；具体默认值、配置键和兼容要求变化较快，以 nextjs.org 官方文档为准。
- 课程里的 Server Component 示例要先确认数据是否只在服务端读取、是否会进入客户端 bundle，再谈缓存和流式渲染；把数据库查询或密钥塞进 Client Component 是架构错误，不是性能优化。

- 升级到 Next.js 16 前，先核对 Node.js LTS、React 19.x、TypeScript 5/6/7 与 ECharts 客户端组件边界；图表组件需要 `"use client"`、动态导入或明确的服务端数据传递时，要验证水合警告、窗口对象访问和打包体积。
- 不要只照抄 `next.config` 或某个补丁号：用 `next build`、路由回归、缓存命中测试和部署后的日志指标验收。 App Router 的缓存与重验证行为应按当前版本文档设计，旧 Pages Router 教程中的 `getServerSideProps` 写法不能直接混用到新工程。

### 第 2 课 App Router 文件约定：page、layout、route 与私有目录

#### 附：Next.js App Router 标准工程目录树

App Router 以 `src/app/`（或 `app/`）为路由入口：

```text
my-dashboard/
├── src/
│   ├── app/
│   │   ├── layout.tsx        # 根布局（html / body / 全局主题）
│   │   ├── page.tsx          # "/" 首页（默认 Server Component）
│   │   └── globals.css       # 全局样式与 Tailwind 入口
│   ├── components/           # 通用 UI 与最小客户端交互岛
│   └── lib/                  # server-only 数据查询、Zod Schema、权限策略
├── public/                   # 纯静态资源（原样暴露，禁止放秘密文件）
├── next.config.ts            # 构建输出、安全头、图片域白名单
└── .env.local                # 本地环境变量（必须写入 .gitignore，禁止入库）
```



#### 1. App Router 文件约定：操作顺序与验收点

```text
src/app/
├── (dashboard)/                    # Route Group：组织布局，不进入 URL
│   ├── layout.tsx                  # 仪表盘侧栏壳
│   └── orders/
│       └── [id]/
│           ├── page.tsx            # /orders/123
│           ├── loading.tsx         # 流式加载骨架
│           ├── error.tsx           # 客户端错误恢复边界
│           ├── not-found.tsx       # 404 视图
│           └── _components/        # 私有目录（下划线前缀，不参与路由映射）
│               └── OrderChart.tsx
└── api/
    └── orders/
        └── [id]/
            └── route.ts            # HTTP API：/api/orders/123
```

硬规则：同一路由段目录内**不能同时存在 `page.tsx` 与 `route.ts`**（URL 归属冲突）；并行/拦截路由仅在确有模态路由或分栏需求时启用。

**动手验证**：写出 `/dashboard/orders/[id]` 的完整文件树，标出每个文件映射的 URL 或边界职责。

`(group)` 隐藏于 URL，`_folder` 彻底退出路由树；`page.tsx` 暴露 UI，`route.ts` 暴露 HTTP 方法。

#### 2. 嵌套 Layout、Route Groups 与状态保留

根 `layout.tsx` 渲染 `<html>` 与 `<body>`；子路由之间共享同一层 `layout.tsx` 时，导航切换**保留 Layout 实例与客户端状态**（如侧栏折叠态、搜索输入）。

若切换账号或租户，须通过路由 key 或显式状态重置清空残留弹窗、列表与筛选缓存，防止跨身份脏数据闪现。

```tsx
// src/app/layout.tsx
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: "运营看板", template: "%s — 运营看板" },
  description: "企业级订单与指标可视化平台",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body className="bg-slate-50 text-slate-900 antialiased">{children}</body>
    </html>
  );
}
```

**动手验证**：设计 `(marketing)` 与 `(admin)` 两组路由布局，并写出退出登录/切换租户时的状态清理方案。

禁止把用户专属数据放进服务端模块级全局变量（跨请求串号）；客户端 Layout 状态须绑定 `userId/tenantId` 边界。

### 第 3 课 loading、error、not-found 与错误恢复边界

`error.tsx` **必须标记 `'use client'`**，它本质是 React Error Boundary，只能捕获**子组件与同级 `page.tsx`** 的异常，无法捕获同级 `layout.tsx` 的错误（需在上一级 `layout` 外另设 `error.tsx` 或

`global-error.tsx`）。

```tsx
// src/app/orders/[id]/error.tsx
"use client";

export default function OrderError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <section role="alert" className="rounded-lg border border-red-300 bg-red-50 p-6">
      <h2 className="text-base font-semibold text-red-800">订单加载失败</h2>
      <p className="mt-1 text-sm text-red-700">请稍后重试。追踪编号：{error.digest ?? "N/A"}</p>
      <button type="button" onClick={() => reset()} className="mt-4 rounded bg-red-700 px-4 py-2 text-sm text-white">
        重试当前页面
      </button>
    </section>
  );
}
```

**错误语义分流**：资源不存在调 `notFound()`（404）；未登录重定向登录页（401）；无权限返回明确 403 提示；数据库/上游故障走 `error.tsx` 且**禁止向前端泄露堆栈或 SQL 原文**。

**动手验证**：为订单页区分 loading、404、无权限与数据库异常 4 种视图，并给出恢复动作。

`error.digest` 用于与服务端日志关联排障；避免直接渲染 `error.message` 暴露内部表名或密钥信息。

#### 1. loading：操作顺序与验收点

边界由 **import graph（导入图）** 决定，而非文件放哪个目录：

- `'use client'` 是服务端到客户端的边界入口；**从它 import 的模块都会打进客户端 JS bundle**。
- Server Component 可以直接渲染 Client Component，也可把 Server Component 作为 **`children` 插槽** 传进 Client Component 壳内。

```tsx
// 错误：整页标 'use client'，把重型解析库与不需要交互的静态正文全发给浏览器
"use client";
export default function DashboardPage() { /* ... */ }

// 正确：页面保持 Server Component，仅把需要状态/图表的叶子拆成客户端岛
import { OrderFilterBar } from "./_components/OrderFilterBar"; // 'use client'
import { getOrderSummary } from "@/lib/orders.server";

export default async function DashboardPage() {
  const summary = await getOrderSummary();
  return (
    <main>
      <h1>订单总览</h1>
      <OrderFilterBar initialRange={summary.range} />
      <p>今日总额：{summary.totalFormatted}</p>
    </main>
  );
}
```

**动手验证**：把搜索框、ECharts 图表与数据库查询拆为服务端/客户端组件，标出跨越边界的 Props 字段。

把 `'use client'` 压到最接近交互的叶子节点，避免大包与敏感模块被误卷入客户端图。

> 图解占位 `P-205`：服务端组件直连数据库与客户端交互岛边界示意图。目标文件 `assets/illustrations/react-nextjs-echarts-course/04-nextjs-rsc-client-boundary.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。


### 第 4 课 Server Components 直连数据库与最小数据投影

#### 1. Next.js App Router（第 4 课）：操作顺序与验收点

Server Component 直连 ORM 省去中间浏览器往返并隐藏数据库凭据，但**每次查询必须显式带身份与租户条件，且使用最小字段投影（Projection）**：

```ts
// 错误：查询整行并透传给 Client Component（passwordHash/costPrice 全出现在 HTML RSC payload 中）
const order = await db.order.findUnique({ where: { id } });

// 正确：同时约束 tenantId/ownerId，仅 select 页面所需公开字段
const order = await db.order.findFirst({
  where: { id, tenantId: session.tenantId, ownerId: session.userId },
  select: { id: true, status: true, totalCents: true, createdAt: true },
});
```

**动手验证**：检查浏览器 `Network` 中 HTML / RSC 响应体，确认不含 `passwordHash`、内部成本或跨租户 ID。

隐藏 UI 按钮或客户端 `.filter()` 不算授权；服务端查询才是隐私与权限底线。

#### 2. Client Components、状态与副作用边界

- Client Component 仅承担浏览器交互：输入、弹层、图表、拖拽、`localStorage`、订阅。
- 注意 SSR 阶段也会预渲染一次 Client Component 的 HTML，**直接访问 `window` / `document` 会报 `ReferenceError`**，浏览器 API 须放进 `useEffect` 或事件回调。

- 派生值直接渲染期计算，不复制进多余 `useState`。
- `useEffect` 仅同步外部系统（DOM/图表/监听/请求），卸载清理订阅与 `AbortController`。

**动手验证**：把筛选条件与 ECharts 放在客户端岛，验证 SSR 阶段零 `window is not defined` 报错且卸载时取消在途请求。

外部库生命周期与 React 解耦；若需读取浏览器尺寸，先渲染稳定骨架尺寸避免水合失配（Hydration Mismatch）。

#### 3. Props 序列化、`server-only` 与泄漏防线

#### 4. Props 序列化、`server-only` 与泄漏防线（续）

跨 Server → Client 的 Props 必须可序列化（避免传递类实例、数据库句柄、普通函数）。

在所有含密钥/数据库查询的文件首行引入 **`import "server-only"`**：

一旦被 Client Component 误导入，**构建期立即报错阻断**。

```ts
// src/lib/orders.server.ts
import "server-only";

export interface OrderDTO {
  id: string;
  status: string;
  amountYuan: string;
  createdAtIso: string; // Date 显式转为 ISO 字符串，规避时区与序列化差异
}
```

**环境变量铁律**：仅以 `NEXT_PUBLIC_` 开头的变量会内联进浏览器包；**严禁**把 API Secret、数据库 URL、JWT 签名密钥加上 `NEXT_PUBLIC_` 前缀。

**动手验证**：在某 Client Component 故意 import `orders.server.ts`，确认构建或类型检查立刻报错。

使用白名单 DTO 组装返回值，禁止把整张数据库实体对象直接透传进客户端。

#### 5. fetch 缓存、动态渲染与请求去重

Next.js 不同主版本的 `fetch` 默认缓存语义发生过调整（请以当前项目对应官方文档为准）。

无论默认行为如何，每个数据请求必须显式声明三维度：

| 数据类别 | 是否用户专属 | 缓存策略建议 | 风险警示 |
| :--- | :--- | :--- | :--- |
| **公共帮助文档 / 营销文章** | 否 | 可按 TTL 或 tag 缓存 | 更新后需失效对应 tag |
| **用户订单 / 财务报表** | 是 | **禁止公共静态缓存**（`no-store` 或按会话动态渲染） | 错配缓存会导致**跨用户串数据** |
| **实时库存 / 支付结果** | 否/是 | 动态实时读取（`cache: "no-store"`） | 强缓存会造成超卖或误报 |

React `cache()` 仅在**单次请求渲染树内**去重相同参数调用，**不是**跨请求持久缓存。

**动手验证**：列出 3 类业务接口的缓存选项与缓存键维度（身份/租户/语言/时间窗），找出 1 个可能串号的错误配置。

带 Cookie / `Authorization` 的个性化结果不得进入无身份区分的共享缓存；显式声明胜过猜测框架默认值。

### 第 5 课 revalidatePath、revalidateTag 与 ISR 失效

#### 1. revalidatePath：概念来路与适用边界

读写标签必须对称：读取时打细粒度 tag，写入成功后精确失效。

```ts
// 读取处（服务端）
const res = await fetch(`${INTERNAL_API}/products/${id}`, {
  next: { tags: ["products", `product:${id}`] },
});

// 写入成功后失效（Server Action 或 Route Handler 内）
import { revalidateTag } from "next/cache";
revalidateTag(`product:${id}`);
revalidateTag("products");
```

**易踩坑**：标签太粗（全站一个 `"all"`）会引发缓存击穿抖动；标签漏打导致更新后用户长时间看到旧价格。

权限、库存与实时账单避免依赖 ISR 兜底。

**动手验证**：为商品列表与详情设计标签命名规范，演示更新商品 #42 价格后仅失效相关缓存。

在事务提交**成功之后**再调失效函数，避免数据库回滚但缓存已写入错误状态。

#### 2. Streaming、Suspense 与渐进式首屏

`Suspense` 改变的是**交付顺序**（页头/KPI 概览先行，慢图表随后流式填回），不会让慢 SQL 本身变快。

```tsx
import { Suspense } from "react";
import { KpiCards } from "./_components/KpiCards";
import { SlowRevenueChart } from "./_components/SlowRevenueChart";

export default function AnalyticsPage() {
  return (
    <div className="space-y-6">
      <Suspense fallback={<div className="h-28 animate-pulse rounded-lg bg-slate-200" />}>
        <KpiCards />
      </Suspense>
      <Suspense fallback={<div className="h-80 animate-pulse rounded-lg bg-slate-200" />}>
        <SlowRevenueChart />
      </Suspense>
    </div>
  );
}
```

骨架屏高度必须与真实内容接近（防 CLS 布局跳动）；每个独立慢边界配合超时与错误回退，避免单个慢查询拖垮全页。

**动手验证**：给慢图表加 2 秒模拟延迟，验证首屏 KPI 先渲染且页面整体高度不跳动。

首屏核心 LCP 信息不应包裹在最慢边界里；流式 SSR 完成后客户端不要重复发起同一查询。

## 第二部分：写入、鉴权与基础设施

### 第 6 课 Server Actions 与表单写入边界

#### 1. Next.js App Router（第 6 课）：操作顺序与验收点

**一句话：Server Actions 与表单写入边界。**

Server Action（`'use server'`）本质上是一个**公开可被 HTTP POST 调用的服务端端点**，并非受保护的内部函数。

框架虽自带部分 Origin/CSRF 防护，业务代码仍须补齐 6 道关：

1. **会话鉴权**：从可信会话获取 `userId`/`tenantId`，绝不信任隐藏字段传入的 `userId` 或 `price`。
2. **授权校验**：确认当前身份有权操作目标资源。
3. **输入 Schema 校验**：用 Zod 校验类型、范围、枚举并拒绝未知字段。
4. **服务端重算**：金额、折扣、运费一律由服务端查库计算。
5. **幂等与事务**：防重复点击双重扣款。
6. **精确缓存失效与脱敏返回**：失败只返回可序列化字段错误，不泄露堆栈。

```ts
// src/app/orders/actions.ts
"use server";

import { revalidateTag } from "next/cache";
import { z } from "zod";
import { getSession } from "@/lib/auth.server";
import { db } from "@/lib/db.server";

const CreateOrderSchema = z
  .object({
    skuId: z.string().min(1),
    quantity: z.coerce.number().int().min(1).max(99),
    idempotencyKey: z.string().uuid(),
  })
  .strict();

export type ActionState =
  | { ok: true; orderId: string }
  | { ok: false; message: string; fieldErrors?: Record<string, string[]> };

export async function createOrder(_prev: ActionState | null, formData: FormData): Promise<ActionState> {
  const session = await getSession();
  if (!session) return { ok: false, message: "请先登录" };

  const parsed = CreateOrderSchema.safeParse({
    skuId: formData.get("skuId"),
    quantity: formData.get("quantity"),
    idempotencyKey: formData.get("idempotencyKey"),
  });
  if (!parsed.success) {
    return { ok: false, message: "输入有误", fieldErrors: parsed.error.flatten().fieldErrors };
  }

  // 真实业务：在数据库事务中查单价计算总额、扣库存并写入幂等键唯一约束
  const order = await db.order.create({
    data: { tenantId: session.tenantId, userId: session.userId, skuId: parsed.data.skuId, qty: parsed.data.quantity },
    select: { id: true },
  });

  revalidateTag(`orders:${session.tenantId}`);
  return { ok: true, orderId: order.id };
}
```

#### 2. 核查与边界

**动手验证**：模拟篡改表单隐藏字段传 `price=0.01` 与 `userId=admin`，验证服务端完全忽略并从会话/库取真值。

Server Action 返回值必须可序列化；切勿把 `FormData` 直接透传进 ORM `data` 对象（Mass Assignment 漏洞）。

### 第 7 课 Zod 运行时校验、`useActionState` 与表单状态

TypeScript 编译后类型擦除，无法拦截恶意 POST 载荷。

使用 React 19 `useActionState` 绑定 Server Action 并展示

`pending`

状态防止连点：

```tsx
"use client";

import { useActionState } from "react";
import { createOrder, type ActionState } from "../actions";

export function OrderForm({ skuId, idempotencyKey }: { skuId: string; idempotencyKey: string }) {
  const [state, formAction, pending] = useActionState<ActionState | null, FormData>(createOrder, null);

  return (
    <form action={formAction} className="space-y-4">
      <input type="hidden" name="skuId" value={skuId} />
      <input type="hidden" name="idempotencyKey" value={idempotencyKey} />
      <label htmlFor="qty" className="block text-sm font-medium">数量</label>
      <input
        id="qty"
        name="quantity"
        type="number"
        min={1}
        max={99}
        defaultValue={1}
        aria-invalid={state && !state.ok && state.fieldErrors?.quantity ? true : undefined}
        aria-describedby="qty-err"
        className="h-10 w-32 rounded border px-3"
      />
      {state && !state.ok && state.fieldErrors?.quantity ? (
        <p id="qty-err" role="alert" className="text-xs text-red-700">{state.fieldErrors.quantity[0]}</p>
      ) : null}
      <button type="submit" disabled={pending} className="rounded bg-blue-600 px-4 py-2 text-sm text-white disabled:opacity-50">
        {pending ? "提交中..." : "立即下单"}
      </button>
    </form>
  );
}
```

**动手验证**：测试输入 `quantity=0`、`quantity=999` 与未知字段，确认服务端返回字段级错误并绑定 `aria-describedby`。

服务端 `.strict()` 拒绝未知字段；`pending` 禁用按钮只是体验优化，并发幂等仍靠数据库唯一键兜底。

### 第 8 课 Route Handlers、REST 与流式响应

#### 1. Route Handlers：操作顺序与验收点

`route.ts` 用于第三方 Webhook、移动端 JSON API、文件下载或 SSE 流式输出：

```ts
// src/app/api/orders/route.ts
import { NextResponse } from "next/server";
import { getSession } from "@/lib/auth.server";
import { db } from "@/lib/db.server";

export async function GET() {
  const session = await getSession();
  if (!session) return NextResponse.json({ error: "UNAUTHORIZED" }, { status: 401 });

  const items = await db.order.findMany({
    where: { tenantId: session.tenantId },
    select: { id: true, status: true, createdAt: true },
    take: 50,
  });

  return NextResponse.json(
    { items },
    { headers: { "Cache-Control": "private, no-store" } },
  );
}
```

**Webhook 安全**：验签（HMAC + 原始请求体）、时间戳防重放、大小上限与幂等去重；**SSE 流**：监听 `req.signal` 中止事件释放上游资源。

**动手验证**：为 `GET /api/orders` 验证未登录返回 `401`、响应头含 `Cache-Control: private, no-store`。

Route Handler 是开放 HTTP 接口，不可假设仅同源网页调用；状态码、限流、验签与日志脱敏缺一不可。

#### 2. Middleware：边缘预检与不能承担的授权

Middleware 适合做**轻量重定向、语言协商、统一响应安全头**（CSP、HSTS、`X-Content-Type-Options: nosniff`、`Referrer-Policy`）。但不可将其当作**唯一鉴权防线**：

- 匹配器（`matcher`）易遗漏路径或因框架升级产生差异；
- 边缘运行时对数据库驱动与重依赖有限制，难以查真实权限位。

```ts
// src/middleware.ts（注：具体运行时限制以当前 Next.js 官方文档为准）
import { NextResponse, type NextRequest } from "next/server";

export function middleware(req: NextRequest) {
  const res = NextResponse.next();
  res.headers.set("X-Content-Type-Options", "nosniff");
  res.headers.set("Referrer-Policy", "strict-origin-when-cross-origin");
  res.headers.set("X-Frame-Options", "DENY");
  // 轻量体验重定向：无会话 cookie 时提前跳转登录页（后端数据层仍必须二次验权）
  if (req.nextUrl.pathname.startsWith("/dashboard") && !req.cookies.has("session_id")) {
    return NextResponse.redirect(new URL("/login", req.url));
  }
  return res;
}
```

**动手验证**：列出哪些安全工作在 Middleware 执行、哪些必须下沉至 Server Action / Route Handler / Data 层。

遵循纵深防御：Middleware 只做前置预检与安全头，敏感资源每次访问必在服务端数据层重新授权。

### 第 9 课 会话、Cookie、角色与站内授权模型

#### 1. Cookie：操作顺序与验收点

Cookie 基线：`HttpOnly`（防 JS XSS 读取）、`Secure`（仅 HTTPS）、`SameSite=Lax`（防多数跨站 CSRF）、明确过期与会话轮换。

授权逻辑集中为纯策略函数供页面、Server Action 与 Route Handler 共同复用：

```ts
// src/lib/policy.server.ts
import "server-only";

export function canEditOrder(
  user: { id: string; tenantId: string; role: "admin" | "member" },
  order: { tenantId: string; ownerId: string; locked: boolean },
): boolean {
  if (user.tenantId !== order.tenantId) return false;
  if (order.locked) return false;
  return user.role === "admin" || order.ownerId === user.id;
}
```

**XSS 补充**：看板评论/公告若需渲染富文本，严禁未消毒使用 **`dangerouslySetInnerHTML`**；纯文本一律走 React 默认转义插值。

纯文本一律走 React 默认转义插值。

**动手验证**：用 `canEditOrder` 覆盖 4 组用例（跨租户、已锁定、他人订单、管理员正常编辑）。

身份与角色绝不来自请求体/查询参数；退出与切租户必须销毁服务端会话并清理客户端缓存。

#### 2. 数据库、Prisma/Drizzle 与事务一致性

跨表写入（订单创建 + 库存扣减 + 幂等日志）必须包在**数据库事务**内，配合唯一索引与条件更新防超卖：

```ts
await db.$transaction(async (tx) => {
  const updated = await tx.inventory.updateMany({
    where: { skuId, stock: { gte: qty } },
    data: { stock: { decrement: qty } },
  });
  if (updated.count === 0) throw new Error("INSUFFICIENT_STOCK");
  await tx.order.create({ data: { tenantId, userId, skuId, qty, idempotencyKey } });
});
```

- **防 N+1 查询**：用批量 `in` 查询或 `include`/`join` 一次取回关联项。
- **零停机迁移**：Expand（先加可空新列/兼容代码）→ Backfill（回填数据）→ Contract（确认无旧代码引用后删旧列）。

**动手验证**：模拟两个并发请求同时购买最后 1 件库存，确认条件更新保证仅 1 单成功、库存不为负。

ORM 不自动解决竞态条件；并发安全靠数据库原子条件更新、唯一约束与事务隔离级别。

## 第三部分：ECharts、交互与大屏

### 第 10 课 ECharts 架构与 React 挂载生命周期

ECharts 是**命令式实例生命周期**，React 是声明式渲染。

开发期 StrictMode 会执行“挂载 → 卸载 → 再挂载”，因此 `useEffect` 清理函数必须调用 **`chart.dispose()`**，且 `init` 前先校验容器非空。

```tsx
// src/components/EChartBox.tsx
"use client";

import { useEffect, useRef } from "react";
import type { EChartsCoreOption } from "echarts/core";
import { echarts } from "@/lib/echarts-register";

export function EChartBox({ option, ariaLabel, className = "h-80 w-full" }: {
  option: EChartsCoreOption;
  ariaLabel: string;
  className?: string;
}) {
  const hostRef = useRef<HTMLDivElement | null>(null);
  const instanceRef = useRef<ReturnType<typeof echarts.init> | null>(null);

  useEffect(() => {
    const el = hostRef.current;
    if (!el) return;
    const chart = echarts.init(el);
    instanceRef.current = chart;

    const ro = new ResizeObserver(() => {
      if (el.clientWidth > 0 && el.clientHeight > 0) chart.resize();
    });
    ro.observe(el);

    return () => {
      ro.disconnect();
      chart.dispose();
      instanceRef.current = null;
    };
  }, []);

  useEffect(() => {
    instanceRef.current?.setOption(option, { notMerge: true });
  }, [option]);

  return <div ref={hostRef} role="img" aria-label={ariaLabel} className={className} />;
}
```

**动手验证**：在 StrictMode 下反复切换含图表的路由 10 次，用 DevTools Memory 确认无残留 Canvas 与监听器。

SSR 仅输出带固定高度的空占位 `<div>`，避免水合尺寸闪烁；`init` 与 `setOption` 拆分可避免数据变化反复重建实例。

### 第 11 课 按需引入与 Tree Shaking

#### 1. 按需引入：操作顺序与验收点

**错误写法**：`import * as echarts from "echarts"`（会把未使用的 3D/地图/漏斗/仪表盘全塞

进客户端包，常见增加数百 KB 至 1MB+）。

**正确写法**：通过 `echarts/core` 显式注册所需模块：

```ts
// src/lib/echarts-register.ts
import * as echarts from "echarts/core";
import { LineChart, BarChart } from "echarts/charts";
import { GridComponent, TooltipComponent, LegendComponent, DataZoomComponent } from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";

echarts.use([LineChart, BarChart, GridComponent, TooltipComponent, LegendComponent, DataZoomComponent, CanvasRenderer]);

export { echarts };
```

**动手验证**：运行 Bundle Analyzer 对比全量引入与按需注册的客户端 chunk 体积差异。

动态切换的图表类型必须全部列在 `echarts.use([...])`；GeoJSON 地图数据改为按需异步加载。

#### 2. ResizeObserver、容器尺寸与防抖

- 仅监听 `window.addEventListener("resize")` 无法响应**侧栏折叠、Tab 切换、拖拽分栏**。 须使用 `ResizeObserver` 监听图表容器并合并到 `requestAnimationFrame`（或轻量防抖），同时防御零尺寸警告（隐藏 Tab 中 `clientWidth === 0`）：

```ts
let rafId = 0;
const ro = new ResizeObserver((entries) => {
  const rect = entries[0]?.contentRect;
  if (!rect || rect.width === 0 || rect.height === 0) return;
  cancelAnimationFrame(rafId);
  rafId = requestAnimationFrame(() => chart.resize());
});
// 清理函数务必同时 cancelAnimationFrame(rafId) 与 ro.disconnect()
```

**动手验证**：将图表放进可折叠侧栏与隐藏 Tab 中切换显示，确认展开后坐标轴无挤压变形、控制台无 0px 警告。

容器必须有确定高度（如 `h-80` 或 flex/grid 约束），避免百分比高度回退成 `0px` 导致图表不可见。

### 第 12 课 大数据量、降采样与渲染像素预算

#### 1. 大数据量：操作顺序与验收点

一次向前端塞入 50 万个折线点会拖垮 JSON 序列化、内存与 GPU 绘制。处理策略按优先级递进：

1. **服务端时间桶预聚合**：年视图返回日/周粒度，缩放至 1 小时再按分钟拉取细节。
2. **保留特征抽样**：开启 ECharts `sampling: "lttb"` 或后端按桶提取 **`min / max / avg / 异常点`**，避免平均算法抹平尖峰故障。
3. **关闭大数据动画**：点数 > 5,000 时设 `animation: false`、`showSymbol: false`。
4. **渲染预算**：估算总像素/系列数，必要时使用 Web Worker 预处理排序与聚合。

```ts
const option = {
  animation: data.length < 5000,
  xAxis: { type: "time" },
  yAxis: { type: "value" },
  series: [{ type: "line", sampling: "lttb", showSymbol: false, large: true, data }],
};
```

**动手验证**：造 10 万条含 3 个异常尖峰的时序数据，对比聚合后是否仍清晰保留 3 个尖峰与流畅缩放帧率。

视觉像素宽度通常仅 1000–2000px，向屏幕渲染 50 万个不可分辨的重合点纯属浪费算力。

#### 2. 暗黑主题、响应式与可访问图表

Canvas 内部文字对读屏器与搜索引擎几乎不可见，须补齐三件套：

1. **语义标题与一句话摘要**：如 `aria-label="2026 年 1–12 月营收走势，峰值在 11 月达 480 万"`。
2. **等价数据表或 CSV 导出**：使用 `...` 提供纯 HTML 表格供键盘与读屏访问。
3. **多通道编码 + 动效偏好**：折线同时区分颜色、线型或图例标记（照顾色觉障碍），遵循 `prefers-reduced-motion` 关闭非必要入场动画；暗色模式同步切换 `tooltip` 背景/边框/坐标轴文字对比度。

**动手验证**：切至暗色模式并启用系统“减少动态效果”，验证 tooltip 可读且展开等价数据表后可纯键盘浏览。

严禁把 ECharts `tooltip.formatter` 当 HTML 字符串直接拼入不可信用户输入（XSS

风险），优先设 `renderMode: "richText"` 或在自定义 formatter 中严格转义。

#### 3. 看板数据流、空态、权限与错误恢复

将筛选条件（时间范围、渠道、状态）放进 **URL SearchParams**（如 `?range=30d&channel=web`），天然支持刷新保留、分享复现与 Server Component 直接读取。

每个图表卡片维护独立状态机：`loading` / `empty`（无数据≠报错）/ `error`（可单独重试）/ `ready` / `partial`。

缓存键必须包含 `tenantId + userId + range + filters`。

**动手验证**：让其中一个指标卡片接口返回 `500`，确认其余 3 个卡片仍正常显示，故障卡片展示局部重试按钮。

导出 Excel/CSV 与下钻明细接口必须调用与看板视图**完全一致**的权限策略函数与租户过滤。

## 第四部分：SEO、性能、部署与毕业项目

### 第 13 课 Metadata、sitemap、robots 与分享图

#### 1. Metadata：操作顺序与验收点

```tsx
// src/app/reports/[slug]/page.tsx
import type { Metadata } from "next";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const report = await getPublicReport(slug); // 仅查已公开内容
  if (!report) return { title: "报告不存在" };

  return {
    title: report.title,
    description: report.summary,
    alternates: { canonical: `https://example.com/reports/${report.slug}` },
    openGraph: { title: report.title, description: report.summary, images: [report.ogImageUrl] },
  };
}
```

使用 `app/sitemap.ts` 与 `app/robots.ts` 声明公开抓取范围，**显式排除 `/admin`、`/dashboard`、`/api` 与带筛选参数的私有页**。

**动手验证**：查看公开详情页生成 HTML 的 `<head>` 确认 `title`、`canonical` 与 `og:*` 唯一且不含用户输入未转义内容。

动态 `generateMetadata` 若查数据库，切勿将非公开草稿标题泄露给未授权爬虫。

#### 2. 图片、字体、脚本与 Next 性能预算

| 资源 | 优化手段 | 常见误区 |
| :--- | :--- | :--- |
| **首屏 LCP 主图** | `<Image priority sizes="..." />`（无懒加载） | 漏配 `sizes` 导致手机端下载 4K 桌面图 |
| **图表组件** | `next/dynamic(() => import("./EChartBox"), { ssr: false })` | 把图表库直接静态导入首页共享布局 |
| **字体** | 使用本地打包字体或 `next/font` 子集 + `font-display: swap` | 强制阻塞依赖外网字体 CDN（离线环境白屏） |
| **第三方脚本** | `<Script strategy="lazyOnload" />` | 放进 `<head>` 阻塞解析与主线程 |

**动手验证**：对比 `next/dynamic` 懒加载图表前后的首屏 JS 字节数与 LCP / INP / CLS 变化。

RSC 降低的是组件框架开销，但客户端图表库、大 JSON 与未裁剪图片仍会击穿性能预算。

### 第 14 课 Docker standalone、Nginx 与环境配置

#### 1. Next.js App Router（第 14 课）：操作顺序与验收点

在 `next.config.ts` 中启用 `output: "standalone"`（具体配置项以官方最新文档

为准），使用多阶段 Dockerfile 构建最小非 root 运行镜像：

```dockerfile
# Next.js App Router 全栈与 ECharts 数据可视化看板教程
FROM node:22-alpine AS builder
WORKDIR /app
COPY package.json pnpm-lock.yaml ./
RUN corepack enable && pnpm install --frozen-lockfile
COPY . .
RUN pnpm build

# Next.js App Router 全栈与 ECharts 数据可视化看板教程
FROM node:22-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
RUN addgroup -S app && adduser -S app -G app
COPY --from=builder --chown=app:app /app/.next/standalone ./
COPY --from=builder --chown=app:app /app/.next/static ./.next/static
COPY --from=builder --chown=app:app /app/public ./public
USER app
EXPOSE 3000
CMD ["node", "server.js"]
```

**秘密管理**：数据库密码与密钥通过容器编排运行时环境变量注入，**禁止** `COPY .env` 或用 `ARG` 烘焙进镜像层（`docker history` 可见）；Nginx 反向代理负责 TLS、静态资源强缓存（`/_next/static/*` `immutable`）、压缩、超时与健康检查。

**动手验证**：检查最终镜像不包含 `src/`、`.env`、devDependencies 且运行用户非 `root`。

自托管与无服务器平台（如 Vercel）在缓存持久化、连接池与多实例 tag 失效方面行为不同，须按部署目标验证。

#### 2. 可观测性、错误日志与 SourceMap

生产日志使用结构化 JSON，包含 `requestId`、`route`、`version`、`latencyMs` 与脱敏租户哈希，**严禁打印 Cookie、Token、密码、完整手机号/身份证或请求体秘密**。

```ts
// 安全日志字段示例
console.error(JSON.stringify({
  level: "error",
  requestId,
  route: "/api/orders",
  code: "DB_TIMEOUT",
  latencyMs,
  release: process.env.APP_RELEASE,
}));
```

**SourceMap 安全**：`productionBrowserSourceMaps` 默认保持 `false`；如需还原堆栈，仅在 CI 构建后**私密上传**至受控监控平台，严禁将 `.map` 文件暴露在公网静态目录下泄露源码。

**动手验证**：验证线上构建 `dist/_next/static` 目录不含公开可访问的 `.js.map` 文件。

客户端 ErrorBoundary 须上报采样异常并给用户可恢复界面，避免白屏无声失败。

### 第 15 课 毕业实战：全栈交互式数据看板

完成交付物清单：

1. **架构与安全边界图**：标明 RSC / Client 岛、`server-only`、Middleware、Action、Route Handler 与策略函数。
2. **读写闭环**：登录会话（HttpOnly/Secure/SameSite）、URL 筛选查询、Server Action + Zod + 幂等事务写入 + `revalidateTag`。
3. **ECharts 看板**：按需注册、StrictMode 安全 `dispose`、`ResizeObserver`、10 万点 LTTB/桶聚合、暗色主题与等价数据表。
4. **验证证据**：串租户越权返回 403/空、私有接口含 `Cache-Control: private, no-store`、非 root Docker 构建、无公开 SourceMap、依赖执行 `pnpm audit`。

**动手验证**：按上述 4 项逐条核销，附带回滚步骤与已知限制说明。

合格标准是“安全不越权、缓存不串号、图表不泄漏、异常可恢复、发布可回滚”。

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：把统计洞察改写为轻量 SVG 图表并验证数据口径。

#### 1. Next.js App Router（第 15 课）：概念来路与适用边界

**做什么**：把混合了多租户订单的明细按日期聚合成看板数据，拒绝空租户和无权限记录，得到可直接交给图表组件的时间序列。

最低版本：`Node.js 22 LTS`（以官方最新文档为准）。建目录并创建文件：

```bash
mkdir dashboard-data && cd dashboard-data
```

完整代码 `metrics.ts`：

```ts
type OrderRow = {
  tenantId: string; businessDate: string;
  amountCents: number; status: "paid" | "refunded";
};
type Point = { date: string; paidCents: number; orders: number };

const rows: OrderRow[] = [
  { tenantId: "acme", businessDate: "2026-12-29", amountCents: 12900, status: "paid" },
  { tenantId: "acme", businessDate: "2026-12-29", amountCents: 5900, status: "refunded" },
  { tenantId: "acme", businessDate: "2026-12-30", amountCents: 23800, status: "paid" },
  { tenantId: "other", businessDate: "2026-12-30", amountCents: 99000, status: "paid" },
];

function buildSeries(tenantId: string, source: OrderRow[]): Point[] {
  if (!tenantId.trim()) throw new Error("tenantId is required");
  const bucket = new Map<string, Point>();
  for (const row of source) {
    // 多租户看板先在数据层隔离，不能指望图表组件替服务端做权限过滤
    if (row.tenantId !== tenantId) continue;
    if (row.status !== "paid") continue;
    const current = bucket.get(row.businessDate) ?? {
      date: row.businessDate, paidCents: 0, orders: 0,
    };
    // 金额始终使用整数分，避免浮点累加把财务口径算歪
    current.paidCents += row.amountCents;
    current.orders += 1;
    bucket.set(row.businessDate, current);
  }
  return Array.from(bucket.values()).sort((a, b) => a.date.localeCompare(b.date));
}

const series = buildSeries("acme", rows);
console.log(JSON.stringify(series));
if (series.some(point => point.paidCents < 0)) process.exitCode = 1;
```

运行命令：`node --experimental-strip-types metrics.ts`

预期输出：

```json
[{"date":"2026-12-29","paidCents":12900,"orders":1},{"date":"2026-12-30","paidCents":23800,"orders":1}]
```

**故意改错**：把租户过滤那行删掉，`acme` 的次日金额会混入 `other` 的 `99000`；原因是聚合发生在权限校验前；修法：恢复 `row.tenantId !== tenantId` 过滤，并让接口从会话读取租户而不是查询参数。

#### 2. Lv2｜进阶升级（正规一线团队目录结构）

```text
metrics-console/
├── app/{login,dashboard}/page.tsx
├── app/api/metrics/route.ts
├── src/features/dashboard/{ui,state,api,types}/
├── src/features/tenants/{server,schemas}/
├── src/shared/{auth,cache,components}/
└── .github/workflows/web.yml
```

| 层 | 职责 | 边界 |
| :--- | :--- | :--- |
| **Server Route** | 鉴权、校验查询窗、返回 `no-store` 私有数据 | 不返回其他租户原始行 |
| **Feature State** | URL 筛选、加载/空/错状态 | 不复制服务端权限规则 |
| **Chart UI** | 数据表与 ECharts 双表达 | 不在浏览器保存访问令牌 |

关键增量 `route.ts`：用会话租户约束查询，并主动标记私有响应。

```ts
import { buildSeries } from "../../features/dashboard/api/series";
import { readSession } from "../../features/tenants/server/session";

export const dynamic = "force-dynamic";

export async function GET(request: Request) {
  const session = await readSession(request);
  if (!session) {
    return Response.json({ error: "UNAUTHENTICATED" }, { status: 401 });
  }
  const url = new URL(request.url);
  // 查询窗限制在 1-31 天，避免客户端一次拉全量历史拖垮数据库与图表渲染
  const days = Math.min(Math.max(Number(url.searchParams.get("days") ?? 7), 1), 31);
  // 查询条件由服务端会话派生，防止客户端伪造 tenantId 越权
  const rows = await session.db.orders.findMany({
    where: {
      tenantId: session.tenantId,
      businessDate: { gte: session.today.minus({ days: days - 1 }) },
    },
  });
  const series = buildSeries(session.tenantId, rows);
  return Response.json({ tenantId: session.tenantId, series }, {
    headers: { "Cache-Control": "private, no-store" },
  });
}
```

#### 3. Lv3｜准上线加固门禁（5 项）

- **会话与租户**：HttpOnly、Secure、SameSite Cookie 保存短时会话；每个 Route Handler、Action 与缓存键都带 `tenant_id`，跨租户请求统一 403/空集并记审计事件。
- **密钥与日志**：数据库地址和签名密钥只从运行环境读取，仓库提交 `.env.example` 与 `.gitignore`；日志固定 `request_id`、租户哈希与耗时，邮箱、Cookie、支付号全部脱敏。
- **图表资源与降级**：ECharts 按需注册并在卸载时 `dispose`，监听容器变化更新尺寸；同时输出可折叠数据表，WebGL 不可用或点数超过阈值时降采样。
- **写入与缓存安全**：写操作校验、幂等键与数据库事务齐全；租户数据禁用公共 CDN 缓存，发布采用非 root 镜像且不公开 SourceMap。
- **CI 与回滚**：流水线跑类型检查、单元测试、生产构建、依赖审计与越权用例；镜像按摘要发布，保留上一版本迁移反向路径和旧静态资源。
- **可测验收**： `acme` 会话请求 `other` 标识时始终只得到自身数据且响应为 `private, no-store`； 终端宽度从 1440px 调到 375px，图表与数据表均无横向溢出、卸载后无残留 ResizeObserver。
