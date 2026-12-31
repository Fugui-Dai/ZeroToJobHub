# 前端测试、Playwright/Vitest、A11y 与国际化实战

> **一分钟学习坐标**
> - **现行基线**：以当前受支持 Playwright、Vitest 和 Chrome/Edge/Safari/Firefox 为基线，不再测试 IE/Win7。
> - **主线范围**：测试层 → 现代矩阵 → 定位等待
> - **完成证据**：
> - **边界提醒**：浏览器自动化只访问授权测试地址，不绕过登录/验证码，不在截图和日志中保存真实隐私或令牌。

> 官方文档直链（100% 离线正文仅把链接作为参考，不加载外部资源）：[Playwright 官方文档](https://playwright.dev/docs/intro) · [Vitest 官方文档](https://vitest.dev/guide/) · [Testing Library 文档](https://testing-library.com/docs/)
>
> 版本基线：`Vitest · Playwright · WCAG 2.2 · ECMAScript Intl`（具体 API 与条款细节以官方最新文档为准）；前置建议：掌握 JavaScript/TypeScript 与至少一种组件框架，具备基础 HTML/CSS 语义概念。

测试的目标不是证明代码没有缺陷，而是用低维护成本的可复现证据保护关键用户任务。无障碍（A11y）与国际化（i18n）也不是发布前补丁，而是组件契约的一部分。

**离线学习约定**：每课先完成最小闭环，再做边界与失败分支，最后保存可复测证据。正文中的代码、命令和结论均不依赖 CDN、在线字体或远程脚本。

## 阶段一：零基础 · 测试策略与 Vitest（第 1–5 课）

### 第 1 课：测试奖杯、金字塔与风险分层`【零基础必修】`

**大白话与类比**：把前端质量防线想成机场安检——静态类型与 lint 是门口证件快检（秒级零成本），单元测试查随身单件物品，组件集成测试查真实协同流程，Playwright E2E 相当于全链路实弹演练（最真实但也最慢最贵）。

```text
         /  E2E 端到端  \        少量核心跨页任务（登录/下单/权限）   Playwright
        /   组件集成测试  \      投入产出比最高的用户交互层          Testing Library + MSW
       /     单元测试      \     纯计算/边界规则/状态机              Vitest
      /___ 静态类型与 Lint __\   低级语法与空值拦截                  TypeScript + ESLint
```

> 图解占位 `P-202`：静态检查→单元测试→集成测试→E2E 端到端测试层级比例图。目标文件 `assets/illustrations/frontend-testing-playwright-vitest/01-frontend-testing-trophy.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

#### 主流开发与测试工具

- **VS Code / WebStorm**（ESLint/Prettier/TS 扩展，勿用系统记事本）、**Node.js LTS + pnpm**、**Vitest**、**Testing Library**、**MSW**、**Playwright**、**axe DevTools / 屏幕阅读器（NVDA / VoiceOver / TalkBack）**。

<!-- WIDGET:a11y_i18n_lab -->

<details>
<summary>参考要点</summary>
优先在最低成本且能捕获真实风险的层级覆盖；关键跨页链路用少量稳定 E2E，纯逻辑用单元，组件协作多用集成。
</details>
### 第 2 课：AAA、测试替身与隔离原则`【零基础必修】`

每条测试按 **Arrange（准备输入与环境）→ Act（执行动作）→ Assert（断言可观察结果）** 三段书写。

| 替身类型 | 作用 | 适用场景 |
| :--- | :--- | :--- |
| **Stub** | 返回预设固定数据 | 固定接口响应或当前时间 |
| **Spy** | 记录调用参数与次数，保留或替换实现 | 验证回调是否被正确触发 |
| **Mock** | 替换模块/依赖并断言契约 | 隔离第三方 SDK 或外部邮件服务 |
| **Fake** | 轻量可用的内存替代实现 | 内存 Map 替代真实数据库/存储 |

**核心原则**：只替身替换真正的外部不稳定边界（网络、时钟、随机数），保留被测业务逻辑真实执行。

<details>
<summary>参考要点</summary>
时间、随机与网络须可控且用例之间互相独立；断言聚焦可观察行为结果而非私有实现调用细节。
</details>

### 第 3 课：Vitest 配置、环境与运行模型`【零基础必修】`

```typescript
// vitest.config.ts：与 Vite 复用 alias，按纯逻辑/DOM 区分运行环境
import { defineConfig } from 'vitest/config';
import path from 'node:path';

export default defineConfig({
  resolve: {
    alias: { '@': path.resolve(__dirname, 'src') },
  },
  test: {
    globals: false, // 显式导入 describe/it/expect，避免全局污染
    environment: 'jsdom',
    setupFiles: ['./tests/setup.ts'],
    include: ['src/**/*.test.{ts,tsx}', 'tests/unit/**/*.test.ts'],
    restoreMocks: true, // 每个用例后自动恢复 spy/mock，防顺序污染
    coverage: {
      provider: 'v8',
      reporter: ['text', 'html'],
      thresholds: { lines: 70, functions: 70 },
    },
  },
});
```

纯工具函数测试可通过文件顶部注释 `// @vitest-environment node` 跳过 DOM（网页文档结构树） 模拟以加快执行。

<details>
<summary>参考要点</summary>
测试环境按真实需要选择，setup 保持幂等，alias 与构建配置保持一致，避免开发正常但测试解析错包。
</details>

### 第 4 课：断言、Mock、模块替身与恢复`【零基础必修】`

```typescript
import { describe, it, expect, vi, afterEach } from 'vitest';

function calcDiscount(price: number, now: () => number) {
  const isPromoDay = new Date(now()).getUTCMonth() === 10;
  return isPromoDay ? Math.round(price * 0.9) : price;
}

describe('calcDiscount', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('促销月按九折取整', () => {
    const fixedNow = () => Date.UTC(2026, 10, 11);
    expect(calcDiscount(100, fixedNow)).toBe(90);
  });

  it('非促销月保持原价', () => {
    const spy = vi.fn(() => Date.UTC(2026, 5, 1));
    expect(calcDiscount(100, spy)).toBe(100);
    expect(spy).toHaveBeenCalledTimes(1);
  });
});
```

<details>
<summary>参考要点</summary>
替身放在 I/O 与平台边界；每次用例后清理 mock、spy 与 DOM 全局副作用，防止跨用例状态泄漏。
</details>

### 第 5 课：假定时器、异步断言与竞态`【核心必学】`

```typescript
import { describe, it, expect, vi, afterEach } from 'vitest';

describe('假定时器示例', () => {
  afterEach(() => {
    vi.useRealTimers(); // 务必恢复真实时钟
  });

  it('2 秒后触发回调', async () => {
    vi.useFakeTimers();
    const cb = vi.fn();
    setTimeout(cb, 2000);

    expect(cb).not.toHaveBeenCalled();
    await vi.advanceTimersByTimeAsync(2000); // 异步推进并 flush 微任务队列
    expect(cb).toHaveBeenCalledTimes(1);
  });
});
```

<details>
<summary>参考要点</summary>
假时钟只控制定时源，微任务链需用 async 推进方法等待；用例末尾恢复真实定时器。
</details>

## 阶段二：入门 · Testing Library、组件集成与网络（第 6–11 课）

### 第 6 课：Testing Library：按用户视角写测试`【核心必学】`

测试应像真实用户和屏幕阅读器一样寻找页面控件，而非读取组件内部 `state` 或绑定脆性样式类名：

**错误写法 vs 正确写法**：

```typescript
// 错误：紧耦合 CSS 类名，重构样式即挂，且无法发现缺少无障碍名称
container.querySelector('.btn-primary-v2')?.dispatchEvent(new MouseEvent('click'));

// 正确：按 ARIA 角色与用户可见/可访问名称查找并执行真实交互
await user.click(screen.getByRole('button', { name: '提交订单' }));
```

<details>
<summary>参考要点</summary>
查询表达用户如何定位控件；角色和名称查不到时优先修复产品语义而非堆砌 `data-testid`。
</details>

### 第 7 课：查询优先级与可访问名称`【核心必学】`

| 前缀 | 无匹配时 | 多匹配时 | 异步等待 | 典型用途 |
| :--- | :--- | :--- | :--- | :--- |
| `getBy*` | 抛错 | 抛错 | 否 | 断言元素同步存在 |
| `queryBy*` | 返回 `null` | 抛错 | 否 | 断言元素**不存在**（如弹窗已关闭） |
| `findBy*` | 超时抛错 | 抛错 | 是 | 断言异步请求完成后出现 |

定位方法推荐顺序：`getByRole` → `getByLabelText` → `getByPlaceholderText` → `getByText` → `getByTestId`（最后兜底）。

<details>
<summary>参考要点</summary>
优先角色+名称、标签与用户文本；testid 是最后手段，缺失语义时先补原生 HTML 或 label。
</details>

### 第 8 课：`userEvent`、用户事件与组件集成`【核心必学】`

`userEvent.setup()` 会模拟完整浏览器交互序列（聚焦 → 键入 → change → blur），比单发 `fireEvent` 更贴近真实用户：

```typescript
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test } from 'vitest';
import { LoginForm } from './LoginForm';

test('空密码提交显示错误，补全后可提交', async () => {
  const user = userEvent.setup();
  const onSubmit = vi.fn();
  render(<LoginForm onSubmit={onSubmit} />);

  await user.type(screen.getByLabelText('邮箱'), 'user@example.com');
  await user.click(screen.getByRole('button', { name: '登录' }));
  expect(screen.getByRole('alert')).toHaveTextContent('请输入密码');
  expect(onSubmit).not.toHaveBeenCalled();

  await user.type(screen.getByLabelText('密码'), 'TestPass123');
  await user.click(screen.getByRole('button', { name: '登录' }));
  expect(onSubmit).toHaveBeenCalledTimes(1);
});
```

<details>
<summary>参考要点</summary>
用户事件覆盖完整键盘与焦点流；集成测试尽量渲染真实子组件，仅 mock 网络与浏览器边界。
</details>

### 第 9 课：MSW：在网络边界拦截请求`【核心必学】`

MSW（Mock Service Worker）在网络协议层拦截请求，被测代码仍走真实的 `fetch` 序列化、状态码与错误处理路径：

```typescript
// tests/mocks/server.ts（MSW v2 语法，具体版本以官方文档为准）
import { http, HttpResponse } from 'msw';
import { setupServer } from 'msw/node';

export const handlers = [
  http.get('/api/items', () => HttpResponse.json([{ id: 1, title: '示例商品' }])),
];

export const server = setupServer(...handlers);

// 在 tests/setup.ts 中注册生命周期
// beforeAll(() => server.listen({ onUnhandledRequest: 'error' }));
// afterEach(() => server.resetHandlers());
// afterAll(() => server.close());
```

单条测试中模拟 500 故障：`server.use(http.get('/api/items', () => new HttpResponse(null, { status: 500 })));`。`onUnhandledRequest: 'error'` 可暴露漏声明的意外请求。

<details>
<summary>参考要点</summary>
Mock 网络协议而非业务模块；每个用例后 `resetHandlers`，禁止静默放行未声明请求。
</details>

### 第 10 课：状态、表单、路由与持久化测试`【核心必学】`

测试依赖 URL 查询参数、`localStorage` 或 `sessionStorage` 的筛选恢复逻辑时，须在 `afterEach` 清空存储并构造**损坏 JSON / 旧版本 schema** 分支，验证页面能安全回退默认状态而非白屏崩溃。

<details>
<summary>参考要点</summary>
验证用户可观察的 URL、表单与存储恢复；隔离每个用例并测试旧版本与损坏值回退。
</details>

- 状态、表单、路由和持久化要分层测试。 状态层验证 reducer/store 在加载、成功、失败和并发操作后的状态；表单层验证必填、格式、服务端错误回填、禁用态和重复提交；路由层验证未登录跳转、登录后回跳、404、参数变化和浏览器前进后退；持久化层验证刷新后草稿恢复、Token 过期退出和本地缓存版本迁移。
- 不要把所有这些都塞进一个 E2E 用例，失败后很难判断是哪一层坏了。

- 表单测试要模拟真实用户输入而不是直接改 state，Playwright 用 `getByLabel`、`fill`、`click` 操作可见控件，并断言错误提示和提交按钮状态；刷新页面后检查草稿是否恢复、旧缓存是否清理。 路由测试要覆盖直接打开深链、无权限、返回栈和查询参数变化。
- 持久化测试要清理 localStorage、IndexedDB、Cookie 和 Service Worker，避免前一条用例污染下一条；对 Token 过期用可控时钟或拦截响应模拟 401。 验收时每条用例写明“输入 → 预期存储/页面 → 清理”，并确认失败时能从 trace 中定位到具体层。
### 第 11 课：快照、视觉回归与覆盖盲区`【核心必学】`

避免给整页 DOM 打巨型快照（一次样式重构产生上千行无意义 diff 导致评审者直接盲批）。小型纯数据输出可用行内快照；视觉回归适合稳定组件矩阵（明暗主题、长文案、禁用/错误态、窄屏），且须固定浏览器、字体、时区与动画状态。

<details>
<summary>参考要点</summary>
快照不作为交互行为唯一证据；视觉相同不等于键盘可达或读屏语义正确。
</details>

- 快照测试适合锁定稳定的 DOM 结构、格式化输出或纯组件渲染结果，不适合锁定经常变化的整页。 视觉回归应该固定浏览器、字体、视口、时区、语言和动画状态，只截关键组件或页面区域，并设置合理像素阈值；动态内容、时间、随机数、广告和头像要先 mock 或遮罩。
- 快照 review 要当成代码评审：每一次差异都要问“这是预期改动还是回归”，不能因为测试失败就一键更新。

- 覆盖率是盲区地图而不是质量分数。 行覆盖高但可能没断言业务结果，视觉测试通过但可能没覆盖键盘、错误态、长文本和不同 DPR。 补盲区时列高风险交互：空列表、超长文案、权限拒绝、慢请求、失败重试、弹出层和移动端滚动；对纯逻辑用单元测试，对样式变量用组件故事或截图，对关键流程用 E2E。
- 验收产出是一份快照/视觉用例清单及更新策略，说明哪些变化应触发人工确认，避免把明显错误直接 update 成“新基线”。 每个视觉用例要固定查看的视口、语言和主题，截图差异必须由人确认而不是自动覆盖。
## 阶段三：进阶 · Playwright 与稳定 E2E（第 12–17 课）

### 第 12 课：Playwright 工程、Projects 与配置`【核心必学】`

```typescript
// playwright.config.ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0, // 仅辅助捕获失败 trace，非掩盖 flake
  reporter: [['html', { open: 'never' }], ['list']],
  use: {
    baseURL: process.env.E2E_BASE_URL || 'http://127.0.0.1:4173',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'off',
  },
  projects: [
    { name: 'desktop-chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'mobile-chromium', use: { ...devices['Pixel 7'] } },
  ],
  webServer: {
    command: 'pnpm preview --host 127.0.0.1 --port 4173',
    url: 'http://127.0.0.1:4173',
    reuseExistingServer: !process.env.CI,
  },
});
```

<details>
<summary>参考要点</summary>
BrowserContext 是隔离边界，project 是设备/环境矩阵；固定浏览器版本并自动采集失败证据。
</details>

### 第 13 课：Playwright 稳定定位器与 `getByRole``【核心必学】`

```typescript
// 错误：依赖脆弱的 DOM 顺序下标
await page.locator('.card:nth-child(2) .save').click();

// 正确：按语义容器范围 + 角色名称定位，抗布局与类名重构
const orderRow = page.getByRole('row', { name: /ORD-1024/ });
await orderRow.getByRole('button', { name: '保存' }).click();
```

<details>
<summary>参考要点</summary>
locator 惰性解析且每次动作重新校验可操作性；使用 scope 限定重复控件，禁止依赖固定 sleep。
</details>

### 第 14 课：自动等待、Web-First 断言与失败诊断`【核心必学】`

**错误写法 vs 正确写法（Flaky 偶发失败头号根因）**：

```typescript
// 错误：textContent() 立即读取快照字符串，不等待异步渲染，网络稍慢即失败
const text = await page.getByRole('status').textContent();
expect(text).toBe('保存成功');

// 正确：Web-First 断言自动重试直至超时或条件满足
await expect(page.getByRole('status')).toHaveText('保存成功');
```

禁止用 `await page.waitForTimeout(3000)` 解决竞态；超时报错须结合 Trace 检查网络、控制台与 DOM 状态。

<details>
<summary>参考要点</summary>
使用支持自动重试的 Web-First 断言；超时结合 trace 定位根因，不用盲目拉长超时掩盖竞态。
</details>

### 第 15 课：Fixtures、认证状态与测试数据`【核心必学】`

通过 `storageState` 缓存登录态可加速非认证路径用例，但**必须满足三条安全与工程约束**：
1. 独立保留专门的登录/登出/无权限用例，防止被缓存掩盖缺陷；
2. 认证状态文件加入 `.gitignore`，严禁将包含 Cookie/Token 的 `auth.json` 提交入库；
3. CI 测试账号密码仅通过 Secrets 注入，并使用最小权限专用测试租户。

<details>
<summary>参考要点</summary>
复用认证加速业务用例，关键登录独立覆盖；测试数据按唯一 ID/租户隔离并可安全清理，秘密不进仓库与 trace。
</details>

### 第 16 课：网络 Mock、下载、上传与外部依赖`【核心必学】`

```typescript
// 真实点击导出 CSV 并校验下载文件名与内容
const downloadPromise = page.waitForEvent('download');
await page.getByRole('button', { name: '导出 CSV' }).click();
const download = await downloadPromise;
expect(download.suggestedFilename()).toMatch(/^orders-.*\.csv$/);
const savePath = testInfo.outputPath(download.suggestedFilename());
await download.saveAs(savePath);
```

仅对第三方支付、短信或难以复现的 500 故障使用 `page.route` 模拟，核心自家接口保持真实集成。

<details>
<summary>参考要点</summary>
下载断言真实文件内容，上传覆盖非法类型/超大小拒绝路径，不在生产环境开测试后门。
</details>

### 第 17 课：Trace Viewer、视频与失败资料`【核心必学】`

- 使用 `await test.step('填写收货信息', async () => { ... })` 给业务阶段命名，失败 trace 会清晰呈现每步前后的 DOM 快照、网络请求与控制台日志。 CI 保存 trace artifact 时设置短期保留策略，并确保日志/请求头脱敏 Token、密码与个人隐私数据。

<details>
<summary>参考要点</summary>
Trace 是根因诊断证据包；按业务步骤命名、仅失败采集、严格脱敏并控制 CI 保留期。
</details>

- Trace Viewer 是定位失败现场的黑匣子，不要只看“测试失败”。 开启 trace 后，重放每一步截图、DOM 快照、网络请求、控制台日志和操作时间线；先看失败前一步的页面状态、元素是否可见可点击、请求返回了什么、是否有 Promise/路由错误。
- 视频用于补充视觉证据，但排查效率通常不如 trace 和请求日志；保存的 trace 要包含失败用例、浏览器、视口和测试数据批次，敏感信息要脱敏。

- 在 CI 中把 trace/截图/日志设为失败时上传，设置保留周期和访问权限；重跑时区分“偶现失败”和“第二次仍失败”。 常见错误是等待固定时间、文案定位到多语言按钮、测试间共享数据或网络桩返回旧 fixture；通过 trace 看当时 DOM 和网络比读脚本猜测更快。
- 修复后把失败原因写进用例注释或提交信息，并补一条稳定等待/唯一数据键。 验收时随机打开一条失败 trace，能在五分钟内指出是哪一步、哪个元素或哪个响应导致失败，并给出修复或隔离方案。
## 阶段四：深入 · CI 门禁与 WCAG 2.2（第 18–23 课）

### 第 18 课：CI 分片、缓存与分层的执行策略`【核心必学】`

```yaml
# GitHub Actions 片段：Playwright 2 分片并行执行并保存失败证据
jobs:
  e2e:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        shard: [1/2, 2/2]
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v4
      - uses: actions/setup-node@v4
        with: { node-version: 22, cache: pnpm }
      - run: pnpm install --frozen-lockfile
      - run: pnpm exec playwright install --with-deps chromium
      - run: pnpm exec playwright test --shard=${{ matrix.shard }}
        env:
          # 凭证仅从受控 CI Secrets 读取，严禁硬编码
          E2E_TEST_USER: ${{ secrets.E2E_TEST_USER }}
      - uses: actions/upload-artifact@v4
        if: ${{ !cancelled() }}
        with:
          name: playwright-report-${{ strategy.job-index }}
          path: playwright-report/
          retention-days: 7
```

<details>
<summary>参考要点</summary>
PR 门禁追求快速稳定，夜间定时跑全矩阵；并行依赖独立数据隔离，CI 锁版本并控制产物保留期。
</details>

### 第 19 课：Flaky 测试诊断、隔离与恢复`【核心必学】`

| 偶发根因 | 特征 | 修复动作 |
| :--- | :--- | :--- |
| 共享状态冲突 | 单跑通过、并行随机挂 | 按 worker 分配独立用户/前缀数据 |
| 任意 `waitForTimeout` | 本地快机通过、CI 慢机超时 | 改用 Web-First 断言等待可观察状态 |
| 时区/时钟依赖 | 跨午夜或不同 CI 时区失败 | 固定 `timezoneId` 与受控时钟 |
| 未等待动画稳定 | 点击偏移或被遮挡 | 等待元素稳定或测试环境遵从 `reducedMotion` |

临时 quarantine（隔离）必须指定负责人与截止日期，不可长期忽略。

<details>
<summary>参考要点</summary>
先留证据归类根因再修复；重试不能替代根因治理，隔离需带 owner、期限与替代监控。
</details>

### 第 20 课：E2E 数据合同、测试环境与清理`【核心必学】`

测试环境须与生产数据库及外部真实支付/短信通道物理隔离（使用 sandbox）。种子数据通过 API 按唯一 `testRunId` 创建并精确按 ID 清理，禁止多个并行用例共用一条全表清空脚本。

<details>
<summary>参考要点</summary>
测试数据本身有 schema 与生命周期；并行隔离、精确清理、迁移与健康检查前置。
</details>

- E2E 数据合同要明确“谁来准备、谁来清理、谁可以并行”。 前端测试不能假设数据库里有某个固定用户，而应使用测试专用账号、唯一批次号和 API/夹具准备数据；每条用例独立创建自己的订单、文件和权限，结束后在 finally 里通过专用接口清理并核对，失败时也清理。
- 环境要由测试配置显式指定，启动前检查 `baseUrl` 不是生产、数据库是测试库；破坏性用例必须单独标记和审批。

- 清理不能只删页面上的元素，还要检查关联表、对象存储、消息和缓存；对不可删除的审计数据使用唯一批次隔离而不是污染公共数据。 并行执行时避免共用同一个账号、库存或文件路径，必要时按 worker 分配账号和租户。 测试结束后汇总“创建/删除/残留”数量，残留超过阈值应让流水线失败。
- 验收产出是一份数据合同：字段、唯一键、准备接口、清理接口、并行隔离、超时与残留处理，确保用例可重复运行而不靠手工重置环境。 清理接口自身也要有权限限制，不能在公网暴露成任意删除工具。
### 第 21 课：WCAG 2.2 核心：语义、键盘、焦点与对比度`【核心必学】`

| 检查维度 | 验收标准（参考 WCAG 2.2，细则以官方为准） | 常见踩坑 |
| :--- | :--- | :--- |
| 原生语义 | 按钮用 `<button>`，跳转用 `<a>` | 用 `<div onClick>` 导致无法 Tab 聚焦与回车触发 |
| 键盘与焦点 | 所有交互可仅靠 `Tab`/`Shift+Tab`/`Enter`/`Esc` 完成，`:focus-visible` 清晰且不被粘性栏遮挡 | 全局写死 `outline: none` 却无替代焦点样式 |
| 弹窗焦点 | 打开聚焦至弹窗内，Tab 不跑出背景，`Esc` 关闭后焦点归还触发按钮 | 关闭弹窗后焦点回到页面顶部 |
| 颜色对比度 | 普通正文至少 `4.5:1`，大字与关键 UI 边界至少 `3:1` | 浅灰字配白底、仅用红绿区分状态无文字/图标 |
| 触控目标 | 关键可点控件尺寸充足，避免密集误触 | 极小 `12×12` 关闭图标 |

> 图解占位 `P-203`：键盘焦点导航秩序、高对比与多语言 RTL 镜像排版示意。目标文件 `assets/illustrations/frontend-testing-playwright-vitest/02-a11y-keyboard-focus-i18n.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

<details>
<summary>参考要点</summary>
原生优先、键盘可达、焦点可见、错误可恢复；自动扫描仅发现部分问题，须配合人工流程与读屏检查。
</details>

### 第 22 课：ARIA 模式、名称计算与 Live Region`【核心必学】`

```html
<!-- 表单错误与描述关联：屏幕阅读器聚焦时自动读出字段名与具体错误 -->
<label for="email">工作邮箱</label>
<input id="email" type="email" aria-invalid="true" aria-describedby="email-error" />
<p id="email-error" role="alert">请输入有效的邮箱地址</p>

<!-- 状态变更通知：polite 等待读屏空闲播报，避免打断当前阅读 -->
<div aria-live="polite" aria-atomic="true" class="sr-only">已筛选出 12 条结果</div>
```

<details>
<summary>参考要点</summary>
ARIA 仅补充原生 HTML 表达不了的语义；确保名称/描述关联准确，Live Region 区分 `polite` 与 `assertive`。
</details>

### 第 23 课：减少动态、表单错误与辅助技术测试`【核心必学】`

支持 `@media (prefers-reduced-motion: reduce)` 禁用大幅位移；浏览器文字缩放至 200% 不裁切关键按钮与内容。测试套件可集成自动化无障碍检查（如 axe），但最终关键路径仍需人工使用键盘与屏幕阅读器（NVDA/VoiceOver/TalkBack）走查。

<details>
<summary>参考要点</summary>
表单错误是结构、焦点、文本与状态的组合；自动与人工证据互补。
</details>

- 减少动态、表单错误和辅助技术测试关注的是“不同用户能否完成任务”。
- 打开系统的减少动态效果设置或 Playwright 的 `reducedMotion: reduce`，验证动画、自动轮播、平滑滚动和加载骨架不会影响阅读；表单错误要通过文字和 `aria-invalid`/`aria-describedby` 关联到输入，不能只用红色边框；提交失败后焦点要移到错误摘要，用户能听到并跳到对应字段。
- 用键盘 Tab/Shift+Tab 走完主流程，确认焦点可见、弹窗有焦点陷阱并在关闭后返回触发按钮。

- 辅助技术测试不能只靠 axe 自动扫描。 用屏幕阅读器走一遍登录、搜索、提交和错误恢复，检查按钮名称、图标替代文本、表格标题、动态提示的 `aria-live` 和页面标题变化；检查对比度、缩放 200% 和手机横屏。 i18n 文案变长时错误提示是否截断，RTL 方向下图标和布局是否镜像。
- 验收产出是一张辅助技术检查表：键盘路径、读屏输出、错误关联、减少动态和缩放结果；每条问题写清影响用户、期望与实际，不要只留一张自动扫描分数。
## 阶段五：精通 · 国际化、SEO 与质量毕业项目（第 24–28 课）

### 第 24 课：i18n 架构：文案抽取、键、fallback 与上下文`【核心必学】`

使用稳定语义键（如 `order.delete.confirm`）而非英文原文作 key；复数与插值交由 ICU MessageFormat 或成熟 i18n 库处理，禁止手工拼接字符串语序（不同语言主谓宾顺序与复数规则完全不同）。

<details>
<summary>参考要点</summary>
键稳定、语义可读，参数和复数由格式引擎处理；缺键回退须可观测，不向用户直接暴露原始 key。
</details>

- i18n 架构从“文案抽取”开始，而不是在 JSX 里到处写中文字符串。 把用户可见文案、错误码、日期、货币、复数和可访问标签放进有命名空间的资源文件，键名表达语义，例如 `checkout.payment.failed`，不要用中文原文当键；每个键至少给默认语言值，缺失时回退到基础语言并记录告警。
- 动态变量用参数占位而不是字符串拼接，语序、复数和性别规则交给 ICU/Intl 或成熟 i18n 库，避免不同语言语序错乱。 组件测试要检查键存在、变量齐全和 fallback 不泄露出键名。

- 上下文比翻译本身更重要。 按钮“提交”和名词“提交”可能对应不同译文，错误提示需要说明发生在哪个字段，日期要区分短格式、完整格式和相对时间，货币要保留币种与精度；长文本要测试德语/俄语等扩展语言下的换行、按钮溢出和表格布局，RTL 要验证图标方向、边距和滚动条。
- 发布前对新增键做 key 扫描、未使用键清理和伪本地化（pseudo-localization）测试，确保没有硬编码漏网。 验收产出是资源文件命名规范、回退策略和一组跨语言/跨布局截图，确保用户看到的是完整句子而不是键名或拼接碎片。
### 第 25 课：`Intl`：日期、数字、货币、复数与排序`【核心必学】`

```typescript
// 使用浏览器/Node 原生 Intl API，显式声明 locale、currency 与 timeZone 防 SSR hydration 不匹配
const amount = 1234567.89;
const date = new Date('2026-12-29T10:30:00Z');

const formatCurrency = (locale: string, currency: string) =>
  new Intl.NumberFormat(locale, { style: 'currency', currency }).format(amount);

const formatDate = (locale: string, timeZone: string) =>
  new Intl.DateTimeFormat(locale, {
    dateStyle: 'medium',
    timeStyle: 'short',
    timeZone,
  }).format(date);

const zhCollator = new Intl.Collator('zh-CN');
const sorted = ['重庆', '北京', '上海'].sort(zhCollator.compare);

// 复数规则：英语 one/other，阿拉伯语含 zero/one/two/few/many/other
const plural = new Intl.PluralRules('en-US').select(1); // 'one'
```

<details>
<summary>参考要点</summary>
按业务 locale 与明确 timeZone/currency 调用 Intl；SSR（服务端提前渲染出 HTML） 与客户端保持一致防 hydration 报错，排序使用 Collator。
</details>

### 第 26 课：RTL 镜像、文本扩展与视觉布局`【核心必学】`

支持阿拉伯语、希伯来语等从右到左（RTL）语言时，在 `<html>` 设置 `dir="rtl" lang="ar"` 并用 CSS 逻辑属性取代物理方向属性：

| 物理属性（RTL 失效） | 逻辑属性（自动随 `dir` 镜像） |
| :--- | :--- |
| `margin-left` / `margin-right` | `margin-inline-start` / `margin-inline-end` |
| `padding-left` / `padding-right` | `padding-inline-start` / `padding-inline-end` |
| `left: 0` / `right: 0` | `inset-inline-start: 0` / `inset-inline-end: 0` |
| `border-left` | `border-inline-start` |
| `text-align: left` | `text-align: start` |

布局须预留至少 30% 的译文扩展宽度（如德语通常比英文长），避免固定死高度或截断关键操作按钮文字。

<details>
<summary>参考要点</summary>
镜像遵循逻辑方向，图标按语义决定是否反转；文本扩展与换行优先于硬截断。
</details>

### 第 27 课：技术 SEO：元数据、Open Graph、结构化数据与抓取`【核心必学】`

```html
<head>
  <title>无线降噪耳机 X1 - 商城示例</title>
  <meta name="description" content="40 小时续航，支持多设备切换。" />
  <link rel="canonical" href="https://shop.example.com/en/products/x1" />
  <link rel="alternate" hreflang="en" href="https://shop.example.com/en/products/x1" />
  <link rel="alternate" hreflang="zh-CN" href="https://shop.example.com/zh/products/x1" />
  <meta property="og:title" content="无线降噪耳机 X1" />
  <meta property="og:type" content="product" />
  <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "Product",
      "name": "无线降噪耳机 X1"
    }
  </script>
</head>
```

结构化数据必须与页面真实可见内容一致，禁止伪造评分与隐藏关键词。注意安全：服务端序列化 JSON-LD 时必须转义 `<`（如替换为 `\u003c`），防止闭合 `</script>` 引发 XSS（跨站脚本攻击）。

<details>
<summary>参考要点</summary>
元数据唯一真实，canonical/hreflang 互相对应，JSON-LD 与可见事实一致并做好脚本转义防 XSS。
</details>

### 第 28 课：毕业实战：把质量门禁接到真实发布链路`【核心必学】`

为多语言电商后台搭建完整发布门禁表：
1. **PR 快速门禁**：`tsc --noEmit` + ESLint + Vitest 纯逻辑与 Testing Library/MSW 组件集成测；
2. **合并/预览门禁**：Playwright 分片覆盖核心下单与权限流，失败自动留脱敏 Trace；
3. **A11y 与 i18n 检查**：键盘走查、焦点归还、对比度、长文案/德语扩展、`dir="rtl"` 逻辑属性、固定 `timeZone` 的 `Intl` 格式化；
4. **SEO 校验**：核对关键页 `title`/`canonical`/`hreflang`/JSON-LD 转义与 `sitemap.xml`。

<details>
<summary>参考要点</summary>
门禁覆盖最高损失路径并提供快速反馈；自动测试保护回归，人工验收补辅助技术与语言质量。
</details>

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：为登录、越权接口和待办增删改补端到端断言。


#### Lv1｜零基础最小版（Node.js 20+）

**做什么**：用零依赖脚本把 Vitest 单测、Playwright 关键流程、A11y 与 i18n 结果汇总成唯一的发布判定，跑完能直接看到 `QUALITY_GATE=PASS` 或阻断原因。Node.js 20+ 自带 ESM 与 `node:fs/promises`，不需要安装额外依赖。

```bash
mkdir -p qa-gate && cd qa-gate
node --version
cat > release_quality_gate.mjs <<'JS'
// release_quality_gate.mjs：零依赖读取测试聚合结果，决定能否进入发布
import { readFile } from "node:fs/promises";

const defaultReport = {
  unit: { passed: 24, failed: 0 },
  e2e: { criticalTotal: 6, criticalPassed: 6, flaky: 0 },
  a11y: { criticalViolations: 0 },
  i18n: { missingKeys: 0 },
  seo: { checkedPages: 4, missingRequired: 0 },
};

async function loadReport() {
  // 支持在 CI 中读取真实聚合 JSON，本地默认用合成数据一键演练
  const target = process.argv[2];
  if (!target) return defaultReport;
  return JSON.parse(await readFile(target, "utf8"));
}

function decide(report) {
  const failures = [];
  // 单元测试失败或关键下单链路未全过都直接阻断，避免“只差一个用例”蒙混上线
  if (report.unit.failed > 0) failures.push(`unit_failed=${report.unit.failed}`);
  if (report.e2e.criticalPassed !== report.e2e.criticalTotal) {
    failures.push(`critical_e2e=${report.e2e.criticalPassed}/${report.e2e.criticalTotal}`);
  }
  // 重试后才通过的 flaky 用例同样视为红灯，防止把不稳定测试带进主干
  if (report.e2e.flaky > 0) failures.push(`flaky=${report.e2e.flaky}`);
  if (report.a11y.criticalViolations > 0) failures.push(`a11y=${report.a11y.criticalViolations}`);
  if (report.i18n.missingKeys > 0) failures.push(`i18n_missing=${report.i18n.missingKeys}`);
  if (report.seo.missingRequired > 0) failures.push(`seo_missing=${report.seo.missingRequired}`);
  return failures;
}

const report = await loadReport();
const failures = decide(report);
if (failures.length) {
  console.error(`QUALITY_GATE=FAIL ${failures.join(" ")}`);
  process.exit(1);
}
// 全部通过时打印可归档摘要，供发布记录引用
console.log(
  `QUALITY_GATE=PASS e2e=${report.e2e.criticalPassed}/${report.e2e.criticalTotal} ` +
    `unit=${report.unit.passed}/${report.unit.passed + report.unit.failed} a11y=0`,
);
JS
node release_quality_gate.mjs
```

预期输出：

```text
QUALITY_GATE=PASS e2e=6/6 unit=24/24 a11y=0
```

**故意改错看坑**：把 `flaky: 0` 改成 `flaky: 1` 再运行，输出 `QUALITY_GATE=FAIL flaky=1` 且退出码为 1。原因是重试后才通过的用例会掩盖竞态；修法：先修等待条件或业务竞态，确认稳定后再恢复发布门禁，不能把重试成功当绿灯。

#### Lv2｜进阶升级（正规大厂分层结构）

```text
web-release-quality/
├── src/features/checkout/          # 业务组件与纯函数
├── tests/unit/                     # Vitest 纯逻辑与边界用例
├── tests/integration/              # Testing Library + MSW 契约
├── tests/e2e/checkout.spec.ts      # 核心下单与权限流
├── tests/a11y/                     # 键盘焦点与 axe 回归
├── tests/i18n/                     # 长文案、RTL 与固定时区
├── playwright.config.js            # 分片、Trace 与本地预览
├── .github/workflows/quality.yml   # PR 快检与合并后全量门禁
├── reports/                        # 脱敏 JUnit 与 Trace 摘要
└── scripts/release_quality_gate.mjs# 发布聚合判定
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `tests/unit/` + `tests/integration/` | Vitest 覆盖纯逻辑与 MSW 契约边界 | 单测失败不得进入 E2E 阶段 |
| `tests/e2e/` + `tests/a11y/` | Playwright 覆盖核心下单、权限与键盘可达性 | 关键流程通过但 a11y 未过仍算失败 |
| `scripts/release_quality_gate.mjs` | 聚合单测、E2E、a11y 与 Flaky 结果决定发布 | 注入 `flaky=1` 或任一断言失败即阻断 |

`playwright.config.js` 让关键流程只在失败时保留脱敏 Trace，并限制 CI 重试次数，便于定位真实失败而不是反复重跑：

```javascript
// playwright.config.js：CI 分片运行核心流程，失败才保留 Trace 便于复盘
const { defineConfig, devices } = require("@playwright/test");

module.exports = defineConfig({
  testDir: "./tests/e2e",
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  // 本地不重试，CI 最多重试 1 次，防止不稳定用例被重试掩盖
  retries: process.env.CI ? 1 : 0,
  workers: process.env.CI ? 2 : undefined,
  reporter: [
    ["list"],
    ["junit", { outputFile: "reports/e2e-junit.xml" }],
  ],
  use: {
    baseURL: process.env.BASE_URL || "http://127.0.0.1:4173",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [
    { name: "chromium", use: devices["Desktop Chrome"] },
    { name: "mobile-webkit", use: devices["iPhone 13"] },
  ],
  webServer: process.env.BASE_URL
    ? undefined
    : {
        command: "npm run preview -- --host 127.0.0.1 --port 4173",
        url: "http://127.0.0.1:4173",
        reuseExistingServer: !process.env.CI,
        timeout: 60_000,
      },
});
```

运行 `npx playwright test --project=chromium --shard=1/2 --reporter=line` 时，预期看到 `passed` 计数且 `reports/e2e-junit.xml` 生成；若 6 条核心用例中有 1 条首次失败，CI 重试 1 次仍失败后任务返回非零，并只保留失败 Trace。

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：`BASE_URL`、测试账号令牌和预览环境地址全部走 CI 密钥；仓库仅提交 `.env.example`，Trace、截图与快照中不得出现真实令牌或客户数据。
- [ ] **可观测**：每次运行记录 `commit_sha`、`run_id`、分片号、失败用例名与耗时；JUnit 结果附在发布记录中，日志与报告统一脱敏手机号、邮箱与 Authorization。
- [ ] **稳定性**：`forbidOnly` 防误提交 `test.only`；CI 仅重试 1 次且记录 flaky；固定 `timeZone` 与 `locale`，所有网络等待以界面状态或响应事件为准，不用固定 `sleep`。
- [ ] **安全底线**：仅使用合成账号与本地 mock 支付；`storageState` 短期有效且不跨环境复用；外部字体、埋点与 CDN 请求在测试中被拦截或代理，避免测试污染真实服务。
- [ ] **交付与回滚**：预览环境绑定 commit SHA 与不可变构建产物；门禁失败禁止合并与发布，回滚只切回上一份已通过全部门禁的制品。
- [ ] **CI 门禁**：PR 阶段跑 `tsc --noEmit`、ESLint、Vitest 与 MSW 契约；合并后跑 Playwright 分片、A11y、i18n 与 SEO 校验，任何一类红灯都阻断发布。

**可测验收**：① 注入 1 条 flaky 或关键下单流失败，`release_quality_gate.mjs` 在 1 秒内返回非零并列出准确失败项；② Playwright 核心用例首次失败后仅重试 1 次，Trace 仅在失败时保留，检查产物中测试令牌出现次数为 0。

简历量化表述：搭建 1 套 Vitest + Playwright 发布质量门禁，串联 4 类前端检查并把关键下单流阻断反馈压到 1 分钟内，覆盖 30 条回归用例。

### 附录：速查表与自查清单（合并）

#### 附录 A：测试层级与 WCAG 清单

| 层级 | 主要保护 | 典型工具 | 成本/稳定性 | 避免 |
| --- | --- | --- | --- | --- |
| 静态与纯逻辑 | 类型、规则、边界 | TS、ESLint、Vitest | 低、稳定 | 只测内部实现细节 |
| 组件/集成 | 交互、状态、网络合同 | Testing Library、MSW、Vitest | 中 | 到处 mock 子组件 |
| 关键 E2E | 跨页用户任务 | Playwright | 高 | 固定 sleep、共享数据 |
| 人工无障碍 | 键盘、读屏、认知 | 浏览器/辅助技术 | 中 | 扫描器零违规即结束 |
| 视觉回归 | 稳定外观矩阵 | 截图/视觉工具 | 中 | 脆性全页大快照 |

#### 附录 B：常见测试与 A11y 报错排查表

| 报错 / 症状 | 高发根因 | 排查与修复 |
| :--- | :--- | :--- |
| Vitest 报 `document is not defined` | 测试文件运行在 `node` 环境 | 切换 `environment: 'jsdom'` 或文件顶部加 `@vitest-environment jsdom` |
| MSW 拦截不生效或报错 | 请求 URL 未匹配或未启动 `server.listen()` | 检查 `setupFiles` 路径并开 `onUnhandledRequest: 'error'` |
| Playwright 并行互相失败 | 多用例共享同一测试账号/商品记录 | 改用唯一 `testRunId` 数据前缀与独立测试账号 |
| React hydration 报日期文本不匹配 | 服务端与客户端运行环境时区/locale 不同 | `Intl.DateTimeFormat` 显式传入统一 `locale` 与 `timeZone` |
| 弹窗开启后键盘 `Tab` 跑回背景页 | 未实现焦点陷阱（focus trap） | 使用具备焦点管理能力的原生 `<dialog>` 或无障碍原语组件 |

### 附录 C：12 道折叠自测

<details>
<summary>1. `getByRole` 为什么优于 CSS 选择器？</summary>
它按用户与辅助技术理解的语义和名称定位控件，抗布局重构且能暴露缺失语义。
</details>
<details>
<summary>2. `queryBy*` 与 `findBy*` 有什么区别？</summary>
`queryBy*` 同步返回可空结果，常用于断言不存在；`findBy*` 等待元素异步出现。
</details>
<details>
<summary>3. 为什么到处 mock 内部模块会削弱测试价值？</summary>
会替掉真实协作与边界行为，退化为实现自证；只 mock 外部 I/O、时钟与网络边界。
</details>
<details>
<summary>4. 假定时器还需要等待异步微任务吗？</summary>
需要，应使用 `advanceTimersByTimeAsync` 等异步推进方法确保 Promise 队列执行完毕。
</details>
<details>
<summary>5. MSW 的拦截边界在哪里？</summary>
网络协议层；每个测试后重置 handler，未匹配请求明确报错暴露。
</details>
<details>
<summary>6. 为什么避免使用 `waitForTimeout`？</summary>
它假设固定时间而非可观察状态，慢环境偶发失败、快环境拖慢流水线；应使用自动等待与 Web-First 断言。
</details>
<details>
<summary>7. `storageState` 有什么安全与工程风险？</summary>
含认证凭证的文件严禁提交入库；长期复用可能掩盖登录流程缺陷，须保留独立登录用例。
</details>
<details>
<summary>8. Trace 里最先查看什么？</summary>
对照 `test.step` 步骤查看失败断言前后的 DOM 快照、网络响应与 Console 报错。
</details>
<details>
<summary>9. Flaky 测试能靠加大重试次数解决吗？</summary>
不能，重试只掩盖概率缺陷；须留 trace 修复状态、时钟或竞态根因。
</details>
<details>
<summary>10. 自动无障碍扫描能替代人工测试吗？</summary>
不能，自动工具无法完整判断键盘流顺序、焦点归还与读屏上下文连贯性。
</details>
<details>
<summary>11. 为什么 `Intl` 要显式固定 `timeZone`？</summary>
宿主系统时区差异会导致结果不一致，SSR 与客户端 hydration 也会产生文本不匹配。
</details>
<details>
<summary>12. `canonical` 与 `hreflang` 各自作用是什么？</summary>
`canonical` 指向规范主 URL，`hreflang` 声明多语言/地区替代版本，须与实际可访问页面一致。
</details>

#### R3 定向补强 · frontend-testing-playwright-vitest

##### 反适用边界：什么时候不要用
- Vite 热更新后的每个内部函数、私有样式类名和 DOM 层级都不值得写断言，它们会让重构时测试一起坏；只测用户能观察的名称、状态与导航结果。
- 能在一个进程中调用的纯计算改用 Vitest，临时错误用测试替身稳定复现；已经牵涉真实浏览器布局、文件下载、跨域 Cookie 或 Service Worker 时改用 Playwright，不要在 jsdom 里补假 API 假装端到端。
- 不要抓取在线支付、第三方地图或真实短信来跑晨间 CI，改用可控契约和独立沙箱账号。 端到端测试不是越多越好：每条关键旅程应有唯一职责，重复几十遍相同登录只增加耗时。 视觉截图也不能替代键盘和语义检查；动画场景先满足减少动态效果偏好，再截取一个稳定时刻，避免像素噪声掩盖行为缺陷。

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. 优先保护高损失用户路径（登录、权限、支付、不可逆操作），避免把大量时间耗费在脆弱的纯样式快照上。
2. 定位器优先角色与可访问名称；查不到先修 HTML 语义而不是直接堆砌 `data-testid`。
3. 失败必留 Trace、数据 ID 与版本证据；CI 认证凭证与 `storageState` 严禁进入代码仓库。

### 二、常见问题与排查顺序
- **现象**：并行测试互相删数据、`sleep` 在 CI 偶发失败、无障碍扫描零报错但键盘无法操作弹窗、翻译溢出或 RTL 方向错乱。
- **排查顺序**：① 最小层级复现确认业务还是环境问题；② 查数据隔离、时钟、网络与 Trace；③ 修语义、状态隔离或逻辑 CSS 属性；④ 补充最小回归用例与人工验收记录。

### 三、随身工具箱与工程口诀
- 工具：Vitest、Testing Library、MSW、Playwright Trace Viewer、axe DevTools、屏幕阅读器、`Intl`、伪本地化 RTL 检查。
- 口诀：语义先于选择器，合同先于快照；边界才用替身，失败先留证据；键盘读屏同走，多语内容同测。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`E2E`** | End-to-End Testing | 端到端测试：模拟真用户走完完整业务流程 |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`WCAG`** | Web Content Accessibility Guidelines | 网页无障碍标准（对比度、键盘可达、读屏支持） |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`SEO`** | Search Engine Optimization | 搜索引擎优化：提升网页在搜索结果中的自然排名 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`SSR`** | Server-Side Rendering | 服务端渲染：服务器先拼好 HTML 再下发，首屏快利 SEO |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`ARIA`** | Accessible Rich Internet Applications | 给网页组件加无障碍标签供读屏软件朗读 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`LTS`** | Long-Term Support | 长期支持稳定版，生产项目优先选它 |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`URL`** | Uniform Resource Locator | 统一资源定位符，就是浏览器地址栏里完整的网址 |

## 专题精修：前端自动化与可访问性的关键判据与可复现验收

### 现行基线

- 以当前受支持 Playwright、Vitest 和 Chrome/Edge/Safari/Firefox 为基线，不再测试 IE/Win7。

### 版本与高风险纠偏

- 兼容矩阵淘汰 IE/Win7，使用 Chrome、Edge、Safari、Firefox 现代版本与受支持系统。
- 不用任意 CSS 和固定 sleep；优先 role/label，依靠自动等待并用 trace 定位 flake。
- 可访问性不能只看自动扫描，键盘焦点、语义和读屏路径需要人工验证。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| 单元 | E2E | 单元测逻辑和组件输入输出，E2E 经真实浏览器验证集成路径 | 金字塔按成本与反馈速度分配 |
| text | getByRole | 文本定位可能随文案变化，语义角色定位更贴近用户和可访问性 | 优先稳定语义定位器 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| Playwright | browser automation framework | 跨浏览器端到端自动化工具 |
| Vitest | Vite-native test runner | 组件与单元测试运行器 |
| a11y | accessibility | 键盘、焦点、语义与读屏可用性 |
| locator | semantic element query | 按角色/标签稳定定位元素 |
| trace | recorded browser evidence | 失败时的动作、截图和网络轨迹 |
| flake | nondeterministic failure | 非产品缺陷的偶发不稳定测试 |

### 最小验证命令

```bash
npx vitest run
# 预期：组件测试汇总通过且无未处理错误
npx playwright test
# 预期：现代浏览器项目运行并保存 trace
npx playwright show-report
# 预期：打开本地离线报告定位失败步骤
```

### 结构、内存与执行链图解

#### 测试层

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 测试层                                                                         │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Vitest 验组件逻辑                                                       │
│                                       ▼                                        │
│ [处理] Playwright 验真实浏览器流程                                             │
│                                       ▼                                        │
│ [处理] 契约测试守住接口                                                        │
│                                       ▼                                        │
│ [输出] 少量关键 E2E 守主路径                                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 现代矩阵

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 现代矩阵                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Chrome/Chromium 覆盖主流量                                              │
│                                       ▼                                        │
│ [处理] Firefox 验证标准实现                                                    │
│                                       ▼                                        │
│ [处理] WebKit/Safari 验 Apple                                                  │
│                                       ▼                                        │
│ [输出] Edge 验企业环境                                                         │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 定位等待

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 定位等待                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 按 role/label 定位                                                      │
│                                       ▼                                        │
│ [处理] 等待元素达到可交互状态                                                  │
│                                       ▼                                        │
│ [处理] 自动等待网络与渲染                                                      │
│                                       ▼                                        │
│ [输出] 失败保留 trace                                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### A11y

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ A11y                                                                           │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 语义 landmark 与标题                                                    │
│                                       ▼                                        │
│ [处理] Tab 顺序和焦点可见                                                      │
│                                       ▼                                        │
│ [处理] 键盘完成主流程                                                          │
│                                       ▼                                        │
│ [输出] 自动化加人工读屏抽检                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 视觉回归

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 视觉回归                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 稳定数据与时区                                                          │
│                                       ▼                                        │
│ [处理] 冻结动态区域                                                            │
│                                       ▼                                        │
│ [处理] 比较关键视口截图                                                        │
│                                       ▼                                        │
│ [输出] 差异人工审阅再更新基线                                                  │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### CI 隔离

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ CI 隔离                                                                        │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 固定浏览器版本                                                          │
│                                       ▼                                        │
│ [处理] 并行分片避免共享状态                                                    │
│                                       ▼                                        │
│ [处理] 失败上传 trace/视频                                                     │
│                                       ▼                                        │
│ [输出] 重试只隔离 flaky 根因                                                   │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 真实报错与修复

- **strict mode violation: resolved to 2 elements**：定位器不唯一，换成角色+名称或缩小作用域，不用 first 盲选。
- **Timeout waiting for locator**：检查可见/可交互状态与网络，查看 trace 而不是加更长固定等待。

> [!WARNING]
> **安全与合规边界**：浏览器自动化只访问授权测试地址，不绕过登录/验证码，不在截图和日志中保存真实隐私或令牌。
