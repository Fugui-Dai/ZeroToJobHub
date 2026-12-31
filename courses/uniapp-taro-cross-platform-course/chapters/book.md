# 跨端小程序实战：uni-app（Vue 3）/ Taro（React）一套代码多端发布与性能优化（22 课 + 3 附录）


> **与现有课程的分工**：① 仅做纯微信原生小程序与云开发 → [《微信小程序与云开发》](../wechat-miniprogram-cloud/微信小程序与微信云开发零基础到上线教程.html)；② 做高性能自绘原生双端 App → [《Flutter 与 Dart 3》](../flutter-dart-course/Flutter与Dart3跨平台应用开发实战教程.html)；③ 一套前端代码覆盖多端小程序 + H5 + 轻 App → 本课。  
> **合规与版本提醒**：多端提审须遵守各平台最新隐私弹窗规范、类目资质与 iOS 端虚拟支付限制规则，严禁诱导分享、绕过审核或超范围收集个人信息。API 细节、主包/分包上限与工具参数以微信/支付宝/抖音/DCloud/Taro 官方最新文档为准。

## 阶段一：跨端选型与工程起手（第 1–5 课）

### 第 1 课 `【零基础必修】` 跨端小程序选型：原生 vs `uni-app` vs `Taro` vs `Flutter`
#### 核心内容

**一句话：原生 vs uni-app vs Taro vs Flutter。**

**大白话与类比**：跨端框架相当于“多语种同声传译工厂”——开发团队只维护一份 Vue 或 React 业务代码，由构建编译器按目标平台翻译输出微信、支付宝、抖音小程序或 H5 产物，显著降低多套仓库同步维护成本。

| 对比维度 | 纯原生小程序 | `uni-app`（Vue 3） | `Taro`（React / Vue） | `Flutter` |
| :--- | :--- | :--- | :--- | :--- |
| 团队技术栈 | WXML / WXSS / JS | Vue 3 + TypeScript | React + TypeScript | Dart（自绘渲染引擎） |
| 小程序生态 | 仅单平台 | 微信 / 支付宝 / 抖音 / 小红书 | 微信 / 支付宝 / 抖音等主流端 | 不支持微信原生小程序 |
| H5 / App 扩展 | 不支持 | 支持 H5 + App（`uni-app x`） | 支持 H5 + React Native | 主打高性能原生双端 App |
| 适用场景 | 仅维护微信且追求极致包体 | Vue 团队、电商零售与多端项目 | 中大型 React 团队与多端 SaaS | 重动画、高帧率独立 App |

**双线程运行架构（核心心智模型）**：

```text
┌─────────────────────────────┐         异步序列化 Bridge        ┌──────────────────────────┐
│  逻辑层（JS/JSCore/V8 线程） │ ◄────── setData / 事件回调 ────► │ 渲染层（WebView / Skyline）│
│  无 window / 无 document     │                                 │  解析视图模板与样式渲染    │
└─────────────────────────────┘                                 └──────────────────────────┘
```

**主流开发工具 / IDE 组合**：

| 工具 | 作用 | 使用建议 |
| :--- | :--- | :--- |
| VS Code / WebStorm | 编写 Vue/React/TS 业务代码 | 装 ESLint/Prettier/TS 扩展；勿用系统记事本 |
| Node.js LTS + pnpm | CLI 构建与锁依赖 | 提交 `pnpm-lock.yaml`，防供应链漂移 |
| HBuilderX | `uni-app` 可视化与云打包 | 仅在云打包 App 或调试原生插件时辅助使用 |
| 微信 / 支付宝 / 抖音开发者工具 | 导入编译产物预览、真机调试与上传 | 模拟器初验，最终以真机为准 |
| `rollup-plugin-visualizer` / analyzer | 包体积依赖分析 | 发版前定位膨胀依赖 |

**关联底座参考**：Vue 栈衔接 [《Vue 3 工程化实战》](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html)，React 栈衔接 [《React 19 核心》](../react-core-course/React19核心编程零基础到精通教程.html)。

#### 跨端选型基线：Vue 3 + Vite 与 Vue 2 EOL

- Vue 2 已于 **2023-12-31 EOL**，旧的 `uni-app`（Vue 2）工程只应作为迁移对象，不应作为新跨端项目的默认起点。
- 2026 年新项目以 **uni-app 的 Vue 3 + Vite** 主线或 **Taro 4（React）** 评估，还要分别核对目标小程序基础库、HBuilderX/CLI、Node.js LTS、TypeScript 与原生插件版本；具体小版本和支持矩阵以 DCloud、Taro 和小程序平台官方文档为准，不写死补丁号。

| 方案 | 适合团队 | 主要边界 |
|---|---|---|
| uni-app Vue 3 + Vite | Vue 技术栈、需多端发布 | 原生插件与平台条件编译要逐端验证 |
| Taro 4 + React | React/TypeScript 团队、多端组件化 | 构建链、运行时和第三方库适配要回归 |
| 原生小程序 | 只发单一平台、依赖最新平台 API | 跨端复用成本较高 |

老项目迁移时先盘点条件编译、页面路由、分包、原生插件、登录支付和埋点，按页面或业务域增量切换，不要一次性重写所有端；Vue 2 的安全更新和平台基础库适配风险要有明确升级窗口。验证应包含三端构建、真机预览、分包体积、授权登录、支付回调和发布回滚，而不是只在开发者工具里看到首页。
### 第 2 课 `【零基础必修】` `uni-app`（CLI + Vite vs HBuilderX）工程搭建与目录全景

团队工程化优先采用 `CLI + Vite + TypeScript`，便于接入 ESLint、Git CI/CD 与依赖锁定：

```bash
# 使用官方 Vite + Vue 3 + TS 模板创建工程（需 Node.js LTS）
npx degit dcloudio/uni-preset-vue#vite-ts my-uniapp
cd my-uniapp
pnpm install
pnpm dev:mp-weixin   # 编译输出 dist/dev/mp-weixin，用微信开发者工具导入
pnpm dev:h5          # 启动 H5 本地预览
```

**核心目录分工**：
- `src/pages/`：业务页面目录（建议仅放主包页面，子包另建 `src/sub-*/`）；
- `src/pages.json`：页面路由、导航栏样式、TabBar、`subPackages` 与 `preloadRule` 唯一配置中心；
- `src/manifest.json`：各平台 AppID、权限声明与 H5/App 基础参数；
- `src/static/`：仅存放必须本地打包的极小图标（如 TabBar 图标），大图迁 CDN。

### 第 3 课 `【零基础必修】` `Taro` 工程搭建与 React 写小程序的心智转换

从 React Web 切到 Taro，重点记住 **3 项约束**：
1. 禁止写 `<div>`、`<span>`、`<img>`，统一使用跨端基础组件 `<View>`、`<Text>`、`<Image>`；
2. 小程序逻辑层没有浏览器 DOM（`window` / `document`），测量节点宽高须使用 `Taro.createSelectorQuery()`；
3. 设计稿通常按 `750px` 宽制作：`uni-app` 使用 `rpx`，`Taro` 书写 `px` 由构建管线按端自动转换为 `rpx` 或 `rem`。

```tsx
// src/pages/index/index.tsx：Taro + React 最小跨端页面
import { View, Text, Button } from '@tarojs/components';
import Taro, { useLoad } from '@tarojs/taro';

export default function Index() {
  useLoad(() => {
    console.log('页面创建完成，对应小程序 onLoad');
  });

  return (
    <View className="page">
      <Text className="title">一套代码多端运行</Text>
      <Button onClick={() => Taro.showToast({ title: '操作成功', icon: 'none' })}>
        提示反馈
      </Button>
    </View>
  );
}
```

### 第 4 课 `【核心必学】` 跨端双生命周期彻底理顺（应用级 vs 页面级 vs 组件级）

高频 Bug：从商品详情页修改状态返回列表页后数据未刷新——原因通常是把拉取请求写在了只执行 1 次的 `onMounted` / `onLoad`，而未写在每次页面回到前台都会触发的 `onShow`。

| 生命周期 | 触发时机 | 常见职责 |
| :--- | :--- | :--- |
| `onLaunch`（App） | 小程序冷启动 1 次 | 初始化监控、监听新版本 `UpdateManager` |
| `onLoad`（页面） | 页面首次创建 1 次，携带路由参数 | 读取 `options.id`、发起首屏核心数据请求 |
| `onShow`（页面） | 每次页面进入或切回前台 | 刷新订单状态、购物车角标、登录态校验 |
| `onHide` / `onUnload` | 切后台 / 页面销毁 | 清理定时器、取消全局事件监听防泄漏 |
| `onReachBottom` / `onPullDownRefresh` | 触底 / 下拉刷新 | 列表分页加载（加请求锁防并发重复发） |

### 第 5 课 `【核心必学】` 跨端状态管理、路由传参上限与本地缓存坑点

- **状态库选型**：`uni-app`（Vue 3）首选 `Pinia`；`Taro`（React）首选 `Zustand` 或 `Redux Toolkit`。
- **路由传参红线**：不要把完整商品 JSON 拼入 URL `?data=...`。各平台对 URL 长度有限制，特殊字符（`&`、`=`、`#`、`?`）未编码会导致截断或白屏。正确做法是只传短 ID（`?id=1024`），复杂临时对象放状态库或 `eventChannel`。
- **本地存储上限**：`setStorageSync` 存在单键与总量上限（微信常见总量约 `10MB`，以官方文档为准），只存 Token 与轻量偏好，严禁塞入大列表响应或 Base64 图片。统一封装带 `try/catch` 的 JSON 读写工具：

```typescript
// src/utils/safeStorage.ts
export const safeStorage = {
  getJSON<T>(key: string, fallback: T): T {
    try {
      const raw = uni.getStorageSync(key);
      if (!raw) return fallback;
      return typeof raw === 'string' ? (JSON.parse(raw) as T) : (raw as T);
    } catch {
      return fallback;
    }
  },
  setJSON(key: string, value: unknown): boolean {
    try {
      uni.setStorageSync(key, JSON.stringify(value));
      return true;
    } catch {
      return false;
    }
  },
};
```

---

## 阶段二：抹平多端差异与核心业务闭环（第 6–11 课）

### 第 6 课 `【核心必学】` 条件编译：优雅处理各平台独有差异

避免使用运行时 `if (env === 'weixin')` 把不支持的平台 API 或标签编入其他端包体导致报错。编译期条件编译会在构建阶段直接剔除未命中分支代码，零额外包体开销。

**`uni-app` 三类位置条件编译写法**：

| 位置 | 写法示例 |
| :--- | :--- |
| JS / TS | `// #ifdef MP-WEIXIN` ... `// #endif` |
| 模板（HTML/Vue） | `<!-- #ifdef MP-WEIXIN -->` ... `<!-- #endif -->` |
| 样式（CSS/SCSS） | `/* #ifdef H5 */` ... `/* #endif */` |

```html
<!-- uni-app 模板条件编译 -->
<!-- #ifdef MP-WEIXIN -->
<button open-type="getPhoneNumber" @getphonenumber="onWxPhone">微信授权登录</button>
<!-- #endif -->

<!-- #ifdef MP-ALIPAY -->
<button open-type="getAuthorize" scope="phoneNumber" @getAuthorize="onAliPhone">支付宝授权</button>
<!-- #endif -->

<!-- #ifdef H5 -->
<button @click="showSmsLogin">短信验证码登录</button>
<!-- #endif -->
```

- **`Taro` 多端同名后缀文件适配模式**：建 `src/adapters/pay.weapp.ts`、`src/adapters/pay.alipay.ts`、`src/adapters/pay.h5.ts`，业务页面统一 `import { pay } from '@/adapters/pay'`，由 Taro 构建器自动按目标端选取实现。

### 第 7 课 `【核心必学】` 统一封装请求层：Token 无感刷新队列与防重复提交
#### 核心内容

**一句话：统一封装请求层：Token 无感刷新队列与防重复提交。**

业务页面不要到处裸写 `uni.request` / `Taro.request`。统一请求层负责环境切换、公共头注入、401 并发无感刷新锁、超时错误兜底与登录回跳：

```typescript
// src/utils/request.ts：含并发 401 单飞刷新队列（uni-app 示例）
const BASE_URL = import.meta.env.VITE_API_BASE_URL;
let isRefreshing = false;
let waitQueue: Array<(token: string | null) => void> = [];

function getAccessToken(): string {
  return String(uni.getStorageSync('access_token') || '');
}

async function refreshToken(): Promise<string | null> {
  const rt = String(uni.getStorageSync('refresh_token') || '');
  if (!rt) return null;
  try {
    const res = await uni.request({
      url: `${BASE_URL}/auth/refresh`,
      method: 'POST',
      data: { refreshToken: rt },
    });
    const body = res.data as { accessToken?: string };
    if (res.statusCode === 200 && body?.accessToken) {
      uni.setStorageSync('access_token', body.accessToken);
      return body.accessToken;
    }
  } catch {
    return null;
  }
  return null;
}

export function request<T>(options: {
  url: string;
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE';
  data?: Record<string, unknown>;
  _retried?: boolean;
}): Promise<T> {
  return new Promise((resolve, reject) => {
    const token = getAccessToken();
    uni.request({
      url: `${BASE_URL}${options.url}`,
      method: options.method || 'GET',
      data: options.data,
      timeout: 10000,
      header: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      success: async (res) => {
        if (res.statusCode === 401 && !options._retried) {
          if (!isRefreshing) {
            isRefreshing = true;
            const newToken = await refreshToken();
            isRefreshing = false;
            waitQueue.forEach((fn) => fn(newToken));
            waitQueue = [];
            if (newToken) {
              request<T>({ ...options, _retried: true }).then(resolve, reject);
            } else {
              uni.removeStorageSync('access_token');
              uni.navigateTo({ url: '/pages/login/index' });
              reject(new Error('登录已失效'));
            }
          } else {
            waitQueue.push((newToken) => {
              if (!newToken) return reject(new Error('登录已失效'));
              request<T>({ ...options, _retried: true }).then(resolve, reject);
            });
          }
          return;
        }
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data as T);
        } else {
          uni.showToast({ title: `请求失败(${res.statusCode})`, icon: 'none' });
          reject(new Error(`HTTP ${res.statusCode}`));
        }
      },
      fail: (err) => {
        uni.showToast({ title: '网络异常，请稍后重试', icon: 'none' });
        reject(err);
      },
    });
  });
}
```

#### 核查与边界

### 第 8 课 `【核心必学】` 跨端登录授权、隐私合规弹窗与 `AppSecret` 安全红线

**安全换票时序（`AppSecret` 绝不可进入前端代码包）**：

```text
[小程序客户端] ──1. wx.login() 获取临时 code──► [小程序客户端]
[小程序客户端] ──2. POST /auth/wx-login { code }─► [自家后端服务]
                                                        │ 3. 使用服务端环境变量 AppID + AppSecret
                                                        │    调微信官方接口换取 openid / unionid
[小程序客户端] ◄─4. 返回自有短效 JWT / Session ─────────┘
```

**审核与隐私合规 4 条基线**：
1. 首页、列表、搜索与详情页须支持未登录态浏览，仅在下单、收藏等需要身份的动作时引导登录；
2. 协议勾选框不得默认打勾，并在平台后台如实填报实际调用的隐私接口（定位、相机、剪贴板等）；
3. 严禁将 `AppSecret` 或云服务私钥写入前端源码或提交进 Git 仓库；
4. `openid` 仅在单个应用内唯一；打通同一主体下“小程序 + 公众号 + App”账号体系须使用 `unionid`。

### 第 9 课 `【核心必学】` 多端支付集成与防资损红线

将微信、支付宝、抖音、H5 支付封装至 `src/adapters/pay.*`，死守 4 条防资损规则：
1. **金额后端计算**：前端只传商品 ID/数量或 `orderNo`，实付金额、优惠券与运费 100% 由后端查库计算；
2. **预下单签名在后端**：由服务端调用支付平台预下单接口返回签名参数调起收银台；
3. **最终状态以服务端异步 Notify 回调与主动查单为准**：不可仅凭前端成功/失败回调修改订单已支付状态；
4. **虚拟支付合规核查**：涉及课程、会员、充值等虚拟商品时，提审前核对目标平台最新 **iOS 端虚拟支付限制规则**，严禁违规外部引导绕付。

### 第 10 课 `【核心必学】` 真机 UI 差异：安全区、胶囊对齐与滚动穿透

1. **底部安全区**：固定底栏设置 `padding-bottom: env(safe-area-inset-bottom);`，防止全面屏 Home 横条遮挡操作按钮；
2. **自定义导航栏胶囊对齐**：隐藏原生顶栏后，动态读取状态栏与胶囊位置计算顶栏高度：

```typescript
// 动态计算自定义导航栏高度（兼容不同机型灵动岛与胶囊位置）
export function getCustomNavMetrics() {
  const sys = uni.getSystemInfoSync();
  const statusBarHeight = sys.statusBarHeight || 20;
  let navBarHeight = 44;
  // #ifdef MP-WEIXIN || MP-ALIPAY || MP-TOUTIAO
  if (typeof uni.getMenuButtonBoundingClientRect === 'function') {
    const rect = uni.getMenuButtonBoundingClientRect();
    navBarHeight = (rect.top - statusBarHeight) * 2 + rect.height;
  }
  // #endif
  return { statusBarHeight, navBarHeight, totalHeight: statusBarHeight + navBarHeight };
}
```

3. **弹窗滚动穿透**：在遮罩层添加 `@touchmove.stop.prevent`（或锁根容器滚动），并在 iOS 与旧安卓真机实测。
4. **原生组件层级**：老内核下 `textarea` / `video` / `map` 可能遮挡普通弹层，重要表单与弹层须经双端真机核验。

### 第 11 课 `【进阶精通】` 跨端样式与 UI 组件库选型体检

选型核对 4 项清单：
1. 明确支持当前框架版本（如 Vue 3 / React 18+）与全部目标端矩阵；
2. 支持按需引入（`uni-app` 配 `easycom`，`Taro` 走按组件导入 Tree Shaking），禁止全量引入数十个组件撑爆主包；
3. 支持 CSS 变量定制主题；
4. 查看近半年维护频率与基础库兼容修复记录。

---

- 跨端样式选型先把“设计能力、包体、维护成本、平台差异”摆在一张表上。 原生小程序样式简单但复用难；uni-app 的组件库要确认是否同时支持 Vue 3、H5、小程序和 App，Taro 的 React 组件库要确认多端构建和主题定制；大型 UI 库能省时间，但可能带全量图标/字体、样式覆盖困难和包体超限。
- 用真实页面做体检：按钮、表单、弹窗、日期选择、列表滚动、键盘和暗色模式各测一遍，检查交互差异、焦点、滚动穿透、平台 API 不支持时是否有兜底。

- 优先级是业务主链路稳定 > 视觉一致 > 个性化。 先锁定设计令牌（颜色、间距、圆角、字号、层级）和少量基础组件，业务层只通过适配层调用平台能力；不要每个页面各写一套 CSS，也不要把 H5 的 `position:fixed`、100vh 和滚动行为直接复制到小程序/App。
- 包体检查实际构建产物，按需引入组件和图标，避免全量注册。 验收产出是一张组件库对比表和三个平台截图/录屏：主流程一致、差异点有说明、包体和性能在预算内。 错误做法是只看官网 demo 或为了统一 UI 把所有平台特性都抹平。
## 阶段三：包体积瘦身与 60fps 性能优化（第 12–16 课）

### 第 12 课 `【核心必学】` 突破 `2MB` 主包限制与分包预下载配置

微信等平台对主包体积有严格硬限制（常见主包上限约 `2MB`，总分包上限更高，具体以平台最新文档为准）。

**`uni-app` `src/pages.json` 分包与 `preloadRule` 配置示例**：

```json
{
  "pages": [
    { "path": "pages/index/index", "style": { "navigationBarTitleText": "首页" } },
    { "path": "pages/login/index", "style": { "navigationBarTitleText": "登录" } }
  ],
  "subPackages": [
    {
      "root": "sub-order",
      "pages": [
        { "path": "confirm/index", "style": { "navigationBarTitleText": "确认订单" } },
        { "path": "detail/index", "style": { "navigationBarTitleText": "订单详情" } }
      ]
    },
    {
      "root": "sub-user",
      "pages": [
        { "path": "address/index", "style": { "navigationBarTitleText": "收货地址" } }
      ]
    }
  ],
  "preloadRule": {
    "pages/index/index": {
      "network": "wifi",
      "packages": ["sub-order"]
    }
  }
}
```

**瘦身优先级**：① 拆 `subPackages`（主包仅留 TabBar、登录与轻量公共工具）；② `static/` 大图压 WebP 迁 CDN；③ 用依赖分析图找出全量 `moment.js` / `lodash` / `echarts` 换为 `dayjs` 与按需导入；④ 组件库开启按需编译。

### 第 13 课 `【核心必学】` 性能心脏：`setData` 通信瓶颈与渲染优化

**错误写法 vs 正确写法**：

| 错误写法 | 问题 | 正确写法 |
| :--- | :--- | :--- |
| `for` 循环内连续调用 50 次更新 | 跨线程通信桥高频阻塞掉帧 | 收集变更后合并 1 次批量更新 |
| 第 2 页加载完把前 100 条整表覆盖写入 | 序列化载荷随页数线性膨胀 | 仅用路径/增量追加新项 |
| 把不参与视图渲染的大字典挂入响应式 `ref`/`state` | 白白触发深度依赖追踪与序列化 | 放普通模块变量或 `shallowRef` / `markRaw` |
| 高频拖拽动画每帧走 JS 线程改坐标 | 帧率受通信延迟限制 | 改用纯 CSS `transform`、WXS/SJS 或 Skyline |

### 第 14 课 `【进阶精通】` 长列表、图片懒加载与首屏加载优化
**一句话：长列表、图片懒加载和首屏优化要针对跨端渲染差异。**

1. `<image>` 开启 `lazy-load` 并给父容器固定尺寸防布局跳动；CDN 图片加裁剪与格式参数（如缩略宽度与 WebP），避免列表加载数 MB 原图；
2. 无依赖的首屏接口使用 `Promise.allSettled([getBanners(), getGoods(), getNotice()])` 并行发起，避免串行等待；
3. 先渲染上次缓存的轻量首页框架，后台静默拉新数据替换；
4. 超长列表分页截断或采用视口虚拟化减少同时存活的节点数。

- 长列表、图片懒加载和首屏优化要针对跨端渲染差异。 小程序/App 的 `scroll-view`、页面滚动和虚拟列表能力不同，列表过长时会卡在节点数和渲染层通信；优先分页加载、复用固定高度或使用成熟虚拟列表，不要把 500 条复杂卡片一次渲染。
- 图片按设备像素比和容器尺寸生成多规格，使用 CDN/对象存储的缩放参数，首屏主图优先、屏幕外懒加载，并设置占位和固定宽高防止布局跳动；弱网时先显示文字/骨架，加载失败显示重试，不让整页空白。

- 首屏指标要分开看：白屏时间、首屏内容可见、交互可点、图片完成和列表首屏渲染；记录不同机型/平台/网络。 减少首屏请求，合并初始化配置，延后非关键 SDK，避免同步读取大缓存和在主线程做重计算；长列表滚动时不要在 `onPageScroll` 里频繁 setData，批量更新并使用节流。
- 验收时在低端安卓和 H5 限速下对比优化前后首屏、滚动帧率和内存；错误做法是只在开发者工具里看“很快”，或为图片全加懒加载却忘了首屏 LCP。
### 第 15 课 `【进阶精通】` `H5` / `App` 端兼顾策略

- **H5 端**：本地 `proxy` 仅开发有效，上线须由 Nginx 反代或后端配 CORS（跨域资源共享）；全屏高度使用 `100dvh` 渐进增强；微信内置浏览器自定义分享需接 JS-SDK 后端签名。
- **App 端**：常规表单/商城页可直接复用跨端代码；涉及重度蓝牙通讯、音视频连麦、离线 OCR 或高性能地图轨迹时，评估使用经安全审计的原生插件或 `UTS` 原生模块（`uni-app x`）。
- **顶栏差异**：通过条件编译仅在小程序端预留右上角胶囊占位，避免 H5 与 App 出现多余空白。

### 第 16 课 `【进阶精通】` 异常监控、版本更新与灰度回滚
**一句话：异常监控、版本更新与灰度回滚。**

1. 挂载 `onError` 与 `onUnhandledRejection` 上报端类型、基础库版本、页面路径与脱敏错误栈；
2. 在 `onLaunch` 监听 `getUpdateManager()`，检测到新版本就绪时引导用户重启更新；
3. 重大发版分阶段灰度（如 10% → 30% → 100%），紧盯核心下单/支付成功率并随时准备回滚。

---

- 异常监控要能覆盖小程序/App/H5 的 JS 错误、Promise 未处理、接口失败、白屏、资源加载失败和关键业务失败，并带版本、平台、设备、页面、用户批次和请求 ID；错误上报要限流、去重、脱敏，不能在 catch 里只写 `console.log`。
- 发布后监控崩溃/错误率、接口 5xx、登录失败、支付失败和首屏耗时，按版本与平台分群；告警阈值和负责人写清，异常时先停止扩量、切回旧版或关闭特性开关。

- 版本更新要设计强制/建议更新、灰度分组、兼容旧接口和回滚：小程序审核版本与线上回退有限，所以后端接口保持向后兼容，新增字段先可选；App 更新要校验包签名和完整性，避免中间人替换；WebView/H5 资源带版本，Service Worker 或 CDN 缓存能失效。
- 更新失败时用户能继续使用旧版或得到明确提示，不能卡在白屏。 验收产出是一张发布检查表：版本号、变更、兼容性、监控指标、灰度比例、停止/回滚命令和一次回滚演练；错误做法是把更新包直接全量推送、接口删字段不保留兼容期。
## 阶段四：多端提审、CI/CD 与求职实战（第 17–22 课）

### 第 17 课 `【核心必学】` 微信 / 支付宝 / 抖音 / 小红书 提审合规自检表

| 高频被拒原因 | 原因解释 | 过审修复动作 |
| :--- | :--- | :--- |
| 强制弹窗登录才能浏览 | 侵犯游客正常浏览体验 | 首页/搜索/详情允许游客访问，业务操作再引导登录 |
| 隐私指引漏填或超范围 | 后台填报与实际 API 不符 | 同步更新隐私保护指引，用户主动触发后申请权限 |
| 未获类目资质或缺少 UGC 审核 | 医疗/金融/社区发帖管控严格 | 补齐资质；带评论/发帖功能接入内容安全审核 API |
| 空按钮、占位假数据、`localhost` | 提审包未完成自检或环境未切 | 全链路走查，隐藏未完成模块并确认指向线上 HTTPS |
| 涉及 iOS 虚拟支付限制 | 平台对数字虚拟商品管控 | 按最新官方规则适配或隐藏不合规外链绕付入口 |

### 第 18 课 `【进阶精通】` 工程化与 CI/CD 自动上传体验版

```yaml
# GitHub Actions 片段：构建微信小程序、体积门禁与自动上传体验版
jobs:
  deploy-weapp:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v4
      - uses: actions/setup-node@v4
        with: { node-version: 22, cache: pnpm }
      - run: pnpm install --frozen-lockfile
      - run: pnpm typecheck && pnpm lint
      - run: pnpm build:mp-weixin
      - name: 上传体验版（上传私钥仅存 CI Secrets，严禁提交进 Git）
        env:
          WX_PRIVATE_KEY: ${{ secrets.WX_CI_PRIVATE_KEY }}
        run: node scripts/upload-weapp.mjs
```

同时可在流水线内加入主包体积检查脚本：一旦发现 `dist/build/mp-weixin` 主包体积超过预警线（如 `1.8MB`）立即阻断并告警。

### 第 19 课 `【进阶精通】` 最小闭环实战：“多端同城预约/商城”骨架验收

独立交付包含以下要素的 5 页闭环作品：
1. **技术栈**：`uni-app`（Vue 3 + TS + Pinia + Vite）或 `Taro 4`（React + TS + Zustand）；
2. **页面闭环**：首页 → 分类筛选 → 详情 → 订单确认 → 个人中心；
3. **分包结构**：1 个主包（目标 `< 1.2MB`）+ 2 个子包（`sub-order` / `sub-user`）+ `preloadRule`；
4. **适配与安全层**：`src/adapters/` 收口 `login()`/`pay()`/`safeStorage`，统一 `request.ts` 带 401 刷新锁；
5. **多端核验**：同时编出微信小程序与 H5，记录安全区、胶囊对齐与未登录游客浏览体验（未在真机测过的项目须注明“待真机复测”）。

### 第 20 课 `【进阶精通】` 老项目渐进式重构 4 步走

接手旧版 `uni-app`（Vue 2，Vue 2 已于 **2023-12-31 EOL**，仅作迁移对象）或原生小程序时，避免一次性全部重写导致长期停发新需求与遗漏老规则：
1. 记录现有主包/子包体积、核心接口清单与线上高频报错基线；
2. 优先抽离无 UI 耦合的 `utils/`、`request.ts` 与 `adapters/` 并补充 TypeScript 类型；
3. 新需求一律按子包与新规范实现，优先迁出主包最臃肿、帧率最差的 2 个老核心页；
4. 每迁完 1 个子包立即做双端真机与体积回归验证。

### 第 21 课 `【进阶精通】` 跨端小程序面试高频 6 问

1. **为什么选 `uni-app` / `Taro` 而非纯原生或 `Flutter`？** → 按技术栈复用、多小程序平台刚需与重动画/硬件性能边界回答。
2. **解释双线程架构及为何频繁大包 `setData` 会掉帧。** → 逻辑与渲染隔离靠通信桥序列化传递数据，无浏览器 DOM，载荷过大/过频直接阻塞传输与渲染。
3. **主包超 `2MB` 有哪些瘦身手段？** → `subPackages` + `preloadRule`、静态大图压 WebP 上 CDN、依赖分析替换胖包（如 `moment`→`dayjs`）、组件库按需引入。
4. **条件编译与运行时 `if` 的区别？** → 编译期直接剔除未命中分支代码，零额外包体且不引入跨端报错引用。
5. **简述 `wx.login` → `code` → 后端换票流程与 `AppSecret` 安全性。** → 临时 `code` 发后端由保管在服务器环境变量的 `AppSecret` 换取 `openid`/`unionid`，防反编译泄密。
6. **分享一次真机兼容性排查实例** → 准备 1 个完整闭环案例（如底部安全区、胶囊动态对齐、弹窗滚动穿透或隐私指引被拒整改）。

### 第 22 课 `【核心必学】` 跨端小程序工程师五级进阶总表
**一句话：跨端小程序工程师的五级进阶要能对应可验证产物。**

| 阶段 | 里程碑 | 验收动作 |
| :--- | :--- | :--- |
| ① 零基础 | 理解双线程、分清各跨端框架边界 | 跑通 CLI 工程并完成微信模拟器与 H5 预览 |
| ② 入门 | 掌握双生命周期、状态库与单位换算 | 实现分页列表、详情回刷与安全区适配 |
| ③ 进阶 | 掌握条件编译、请求队列、换票登录与支付策略 | 画通前后端安全登录与支付异步验签链路 |
| ④ 深入 | 掌握分包预下载、包体瘦身与 `setData` 优化 | 主包控制在 `1.2MB` 内并在真机实测流畅度 |
| ⑤ 精通 | 掌握提审合规、异常监控、灰度与 CI 自动上传 | 主导一套代码多端稳定交付与回滚演练 |

- 跨端小程序工程师的五级进阶要能对应可验证产物。
- 零基础：能写出页面、组件、事件和数据绑定，完成一个小程序上架流程；入门：会用请求、路由、状态、表单校验和本地存储，能定位常见白屏/权限/包体问题；进阶：掌握多端构建差异、组件库选型、性能优化、自动化测试、错误监控和灰度发布；深入：能设计跨端架构、抽象平台适配层、做缓存/离线/登录体系与 CI/CD，能处理原生插件和 WebView 边界；精通：能对业务做技术和成本取舍，建立质量门禁、容量与安全规范，并带动团队复盘和演进。

- 每一级都别只写“熟悉框架”。 给自己配可验收证据：一个可运行项目、一份性能或故障报告、一次跨端发布、一个可复用模块、一次评审/分享或带新人的记录。
- 跨端能力的关键是知道哪些逻辑共享、哪些必须分平台实现：共享层放业务模型、请求、校验和状态，平台层封装登录、支付、定位、存储、推送和 UI 交互；不要把平台判断散落在每个页面。
- 验收产出是一张能力矩阵：能力、当前证据、下一级缺口、练习项目和截止日期；错误做法是把“会写页面”直接写成“精通多端”，却说不清包体、审核、回滚、原生能力差异和线上监控。

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：把跨端请求层接到统一 API 契约与 Bearer Token。
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用一套 TypeScript 报价核心同时生成微信小程序和 H5 的装修报价结果，并验证平台存储缺失、未授权和非法面积时页面仍给出可解释状态。

**Lv1｜零基础最小版**

**要求**：Node.js 24+；Taro 4 或 uni-app 4 均可运行同一份“核心逻辑 + adapter”示范。先建目录：

```powershell
mkdir cross-platform-quote
cd cross-platform-quote
```

保存为 `quote-demo.ts`，核心不引用 `wx`、`Taro` 或 `window`，因此双端可以共用：

```ts
type Platform = "weapp" | "h5";

interface StorageAdapter {
  get(key: string): string | null;
  set(key: string, value: string): void;
}

interface QuoteInput {
  areaM2: number;
  roomCount: number;
  grade: "basic" | "standard" | "premium";
}

interface Quote {
  totalCents: number;
  itemized: Array<{ name: string; cents: number }>;
}

const unitPriceCents: Record<QuoteInput["grade"], number> = {
  basic: 69900,
  standard: 99900,
  premium: 149900,
};

function validateInput(input: QuoteInput): string | null {
  if (!Number.isFinite(input.areaM2) || input.areaM2 < 20 || input.areaM2 > 500) {
    return "面积须在 20 到 500 平方米之间";
  }
  if (!Number.isInteger(input.roomCount) || input.roomCount < 1 || input.roomCount > 12) {
    return "房间数须为 1 到 12 的整数";
  }
  return null;
}

function calculateQuote(input: QuoteInput): Quote {
  const base = Math.round(input.areaM2 * unitPriceCents[input.grade]); // 金额先按分取整，避免浮点小数进入报价和持久化
  const kitchen = input.roomCount * 80000;
  return {
    totalCents: base + kitchen,
    itemized: [
      { name: "基础施工", cents: base },
      { name: "房间水电", cents: kitchen },
    ],
  };
}

const storage = new Map<string, string>(); // 用内存 Map 模拟端侧存储，示例不依赖真实 wx 或 localStorage
const memoryAdapter: StorageAdapter = {
  get: (key) => storage.get(key) ?? null,
  set: (key, value) => {
    storage.set(key, value);
  },
};

const input: QuoteInput = { areaM2: 89.5, roomCount: 3, grade: "standard" };
const error = validateInput(input);
if (error) throw new Error(error); // 先通过统一输入校验，脏数据不得继续计算或写缓存
const quote = calculateQuote(input);
memoryAdapter.set("last-quote", JSON.stringify(quote));
console.log({ platform: "h5" as Platform, totalYuan: quote.totalCents / 100 });
```

**运行**：

```powershell
node quote-demo.ts
```

**预期输出**：

```text
{ platform: 'h5', totalYuan: 91810.5 }
```

**真实报错**：在 H5 页面直接写 `wx.setStorageSync(key, value)` 会看到 `ReferenceError: wx is not defined`，因为 `wx` 只存在微信小程序运行时。**修法**：页面只依赖 `StorageAdapter`，微信端注入 `wx.setStorageSync`，H5 端注入 `localStorage` 或内存降级，业务代码不出现平台全局变量。

**Lv2｜进阶升级**

**目录**（平台差异全部收在 `adapters`，页面只调服务）：

```text
cross-platform-quote/
├── src/core/quote.ts
├── src/core/validation.ts
├── src/adapters/weapp.ts
├── src/adapters/h5.ts
├── src/services/quote-service.ts
└── src/pages/quote/index.vue
```

关键增量是“授权失败可降级”的平台能力封装。下面导出双端统一接口，微信拒绝授权时不抛白屏异常：

```ts
export interface PlatformBridge {
  getStorage(key: string): string | null;
  setStorage(key: string, value: string): boolean;
  getLocation(): Promise<{ latitude: number; longitude: number } | null>;
}

export function createWeappBridge(): PlatformBridge {
  return {
    getStorage: (key) => {
      try {
        return wx.getStorageSync(key) || null; // 空串按未命中处理，让页面能自然进入首次报价流程
      } catch {
        return null;
      }
    },
    setStorage: (key, value) => {
      try {
        wx.setStorageSync(key, value);
        return true;
      } catch {
        return false;
      }
    },
    getLocation: () =>
      new Promise((resolve) => {
        wx.getLocation({
          type: "gcj02", // 显式声明微信使用 gcj02，后续地图转换时不能与 WGS84 混用
          success: (res) => resolve({ latitude: res.latitude, longitude: res.longitude }),
          fail: () => resolve(null), // 用户拒绝授权或定位失败时返回空值，由业务降级而不是抛未处理异常
        });
      }),
  };
}

export function createH5Bridge(): PlatformBridge {
  return {
    getStorage: (key) => localStorage.getItem(key),
    setStorage: (key, value) => {
      localStorage.setItem(key, value);
      return true;
    },
    getLocation: async () => null, // H5 演示不触发浏览器定位授权，统一返回不可用供上层降级
  };
}
```

`quote-service.ts` 在读取缓存失败时重新计算，在定位被拒或 H5 不支持定位时展示手动城市选择；小程序 `privacy` 配置只在用户主动点击“使用定位”后调用，不在启动时偷偷申请。构建时用条件编译或 Taro 平台别名选择 bridge，页面不得散落 `if (process.env.TARO_ENV)`。

**Lv3｜准上线加固**

- 用 `.env.example` 管理 `API_BASE_URL`，生产域名只走 HTTPS 并在各平台后台配置白名单；`.gitignore` 排除证书、私钥、构建产物和真机日志，不把测试账号写入包内。
- 页面操作与接口调用带 `request_id`，错误日志 JSON 化并脱敏手机号、地址；监控启动失败率、授权拒绝率与接口耗时，发布健康检查使用只读 `/healthz`。
- 所有报价请求设置 5 秒超时；提交按钮点击后立即置灰并使用客户端幂等键，网络抖动最多重试 2 次；退出页面时取消未完成请求。
- 面积、房型、优惠码全部在客户端先校验、服务端再校验；定位和相册仅在用户主动触发时请求最小权限，拒绝后仍能手动完成报价，不把拒绝授权当成登录失败。
- CI 分别构建 `mp-weixin` 与 `h5`，对主包体积、未引用平台 API、文案和隐私接口做门禁；固定依赖锁文件与构建号，静态资源带回滚版本，禁止把不同平台产物混传。
- **验收 1**：H5 与微信小程序输入 `89.5㎡ / 3 室 / standard`，分项与总价均为 `91810.5` 元且请求参数一致。**验收 2**：模拟定位拒绝、存储异常、接口超时后页面仍能手动改城市并重新报价，控制台无未捕获异常。
- **简历**：示例目标：共享 1 套报价领域层覆盖 uni-app/Taro 2 端，冲突率降至 0，拒绝定位授权时主流程完成率仍为 100%。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A 跨端 API 与条件编译速查表

| 场景 | `uni-app`（Vue 3） | `Taro`（React） |
| :--- | :--- | :--- |
| 编译期分支 | `// #ifdef MP-WEIXIN` | `process.env.TARO_ENV === 'weapp'` / `.weapp.ts` |
| 节点宽高测量 | `uni.createSelectorQuery()` | `Taro.createSelectorQuery()` |
| 请求 / 轻提示 | `uni.request` / `uni.showToast` | `Taro.request` / `Taro.showToast` |
| 底部安全区 CSS | `padding-bottom: env(safe-area-inset-bottom);` | 同左 |
| 路由与分包配置 | `src/pages.json` | `src/app.config.ts` |

#### 附录 B 常见报错与排查表

| 症状 / 报错 | 高发根因 | 排查与修复 |
| :--- | :--- | :--- |
| 上传提示主包超 `2MB` | `static/` 放了大图或三方库全量打入主包 | 跑体积分析图、大图迁 CDN、业务拆 `subPackages` |
| 返回列表页状态未更新 | 请求仅写在 `onLoad`/`onMounted` | 移至 `onShow` 或经状态库精确同步单条状态 |
| 路由跳转参数被截断或乱码 | URL 拼入过长 JSON 或未编码特殊字符 | 仅传短 `?id=`，复杂数据走状态库/`eventChannel` |
| iPhone 底部按钮被横条遮挡 | 未加安全区内边距 | 添加 `padding-bottom: env(safe-area-inset-bottom);` |
| 提审因“未同意前获取信息”被拒 | 打开即弹窗授权或默认勾选隐私协议 | 支持游客浏览，协议不默认勾选并同步更新隐私指引 |
| 微信报错 `request:fail url not in domain list` | 未在后台配置 HTTPS 合法域名 | 开发期临时关校验调试，上线前补齐备案 HTTPS 域名 |

#### 附录 C 高频自测 4 问

<details>
<summary>1. 为什么条件编译比普通 `if (platform === 'weapp')` 更适合跨端小程序？</summary>
条件编译在构建期即剔除未命中平台的代码与引用，既节省主包体积，又防止其他端编译到平台专属标签或 API 时报错。
</details>

<details>
<summary>2. 商品详情页修改收藏状态后返回列表页未刷新，优先检查什么？</summary>
检查是否把刷新逻辑错放在只执行一次的 `onLoad` / `onMounted`；按需改用 `onShow` 或通过状态库 `Pinia`/`Zustand` 精准同步状态。
</details>

<details>
<summary>3. 前端能否直接把计算好的支付金额传给后端下单？</summary>
不能。前端参数可被抓包篡改，前端只传商品 ID/数量/订单号，金额与优惠须 100% 由后端查库计算并签名，最终状态以异步 Notify 与查单为准。
</details>

<details>
<summary>4. 打包提示主包超限无法上传时，排查顺序是什么？</summary>
① 检查 `static/` 移除未压缩大图并迁 CDN；② 运行依赖分析工具替换胖依赖（如 `moment`→`dayjs`）并按需引入组件库；③ 将非首页/TabBar 页面拆分至 `subPackages` 并配置 `preloadRule`。
</details>

#### R3 定向补强 · uniapp-taro-cross-platform-course

##### 反适用边界：什么时候不要用
- 延迟敏感的手势画板、复杂原生相机或无法绕开的平台能力，应改用平台原生页面或原生插件，不要为了九成复用强把三端差封装成同一组件。 只有一处页面且只发一个端时，直接选该端官方框架往往更少构建层与排障成本；跨端适用于页面结构和业务规则确实相同、差异能收敛为少量适配器的项目。
- 不要把条件编译散落每个 `.vue`/`.tsx` 文件：平台差异集中到登录、支付、存储、导航等适配层，业务层只依赖稳定接口。 小程序登录不能假定拿到头像昵称，支付结论必须由服务端验签和查单确认，客户端成功回调不构成到账证据。

##### 最小实践闭环：一处签到表单，两端行为一致
- 先写“首次授权、拒绝授权、弱网提交、重复提交”四条业务规则，再分别落到所学的 uni-app 与 Taro 工程。 账号适配层只返回 `userId + session`，页面层不接触各端原始凭据；网络层生成幂等键，断网时保存草稿，恢复后只提交一次。 隐私说明应在触发相机/定位前展示，用户拒绝后保留手工输入路径。
- 完成证据包括两端打包产物、四条场景各一段操作记录、同一输入产生同一业务状态的状态表，以及超出核心页面的原生能力清单；清单说明哪些能力故意不跨端，避免把“代码复用率”当唯一成绩。

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. 工程起步即锁定 `static/` 规范并把主包预算控制在 `1.2MB` 内，避免上线前才拆包返工。
2. 关键页面须做双端真机核验（刘海屏 iOS + 旧安卓机），集中排查安全区、胶囊对齐、软键盘与滚动穿透。
3. 平台差异统一收口进 `src/adapters/` 目录，业务页仅调用抽象接口（`pay()` / `login()` / `share()`）。

### 二、常见问题与排查顺序
- **现象**：`AppSecret` 误入前端、金额信前端传参、强制登录弹窗被拒、本地大图撑爆主包、大数组频繁 `setData` 卡顿。
- **排查顺序**：① 提审被拒逐条对照平台隐私指引、类目与游客浏览规范整改；② 卡顿排查 `setData` 载荷与频率及图片尺寸；③ 登录/支付异常前后端联合核查签名与异步回调日志。

### 三、随身工具箱与工程口诀
- 工具：`Node.js LTS`、`pnpm`、微信/支付宝/抖音开发者工具、`miniprogram-ci`、`rollup-plugin-visualizer`、`dayjs`。
- 关联课程：[《微信小程序与云开发》](../wechat-miniprogram-cloud/微信小程序与微信云开发零基础到上线教程.html) + [《Vue 3 工程化实战》](../typescript-vue3-course/TypeScript_Vue3_工程化求职教程.html) + [《React 19 核心》](../react-core-course/React19核心编程零基础到精通教程.html)。
- 口诀：主包控瘦早分包 → 差异收口适配层 → 游客浏览过隐私 → 后端算钱验回调 → 真机双测再灰度。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`CDN`** | Content Delivery Network | 内容分发网络：把静态资源缓存到离用户最近的节点加速 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`CLI`** | Command Line Interface | 命令行界面：在黑框/终端里敲指令操作电脑或工具 |
| **`WebP`** | Web Picture Format | 体积小加载快的现代网页图片格式 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`CI/CD`** | Continuous Integration / Delivery | 自动化构建、测试、打包与发布流水线 |
| **`LTS`** | Long-Term Support | 长期支持稳定版，生产项目优先选它 |
| **`DOM`** | Document Object Model | 浏览器把网页 HTML 变成的节点树，JS 靠改它更新页面 |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`OCR`** | Optical Character Recognition | 光学字符识别：把图片/扫描 PDF 文字转成可复制文本 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`CORS`** | Cross-Origin Resource Sharing | 浏览器同源安全放行规则，前后端不同域名常报它 |


### 精通级毕业验收项目与交付标准（跨端小程序实战：uni-app（Vue 3）/ Taro（React）一套代码多端发布与性能优化（22 课 + 2 附录））

- **综合实战任务**：完成一次工程化构建优化：含类型校验、打包分析、首屏指标与自动化回归脚本。核心检验术语：`CDN`、`API`、`CLI`、`WebP`。
- **安全与边界红线**：锁死依赖版本并核验生产产物不含源码映射敏感信息。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 产出优化前后对比数据（包体积/LCP/INP 或用例通过率） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目装一堆插件却说不清哪项改动真正降低了体积或耗时 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
