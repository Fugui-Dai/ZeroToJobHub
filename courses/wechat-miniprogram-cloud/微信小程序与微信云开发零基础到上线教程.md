# 微信小程序与微信云开发零基础到上线教程

> **官方下载、环境安装与权威文档直链**（适配基线：`微信稳定版开发者工具` · 核验 `2026-12`）：[微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html) · [Node.js 官网](https://nodejs.org/en/download) · [VS Code 官网](https://code.visualstudio.com/download)  
> *安全提示：一律从上方 `https://` 官网或官方 GitHub Releases 下载，拒绝第三方高速下载站与破解包；安装路径避免中文与空格，版本参数以官方最新文档为准。*

想做出一个**不用下载 App、微信扫码即用、个人开发者不用自己买服务器配域名备案就能跑后台**的小工具或商业产品？**微信小程序 + 微信云开发（CloudBase）** 就是国内门槛最低、落地最快的一条路。

> **与项目内已有课程的衔接**：前端基础看 **[HTML/CSS/JS 前端底座](../html-css-js-foundation/HTML_CSS_JS_零基础到实战教程.html)**；做微信**小游戏**看 **[Cocos Creator 3.8](../cocos-creator-38/CocosCreator3.8零基础到精通完整教程（2D+3D全38课）.html)**。

## 阶段一：小程序核心概念与界面开发（第 1–9 课）

### 第 1 课：小程序 vs 网页 H5 vs 原生 App 怎么选？`【零基础必修】`
用“餐厅”比喻：原生 App ＝ 自己盖整栋酒楼（体验最强但开发贵、获客难）；H5 网页 ＝ 发传单（打开快但调不了多少手机硬件）；小程序 ＝ 入驻商场美食广场（免安装、微信自带扫码分享生态，但必须遵守商场规矩与审核条款）。

**5 分钟练习**：思考你的第一个小产品（如记账/预约/清单），写出为什么它更适合小程序而不是先做 App。
<details>
<summary>自测：小程序运行在普通浏览器里还是微信双线程宿主环境里？</summary>
微信客户端的双线程宿主环境（逻辑层与渲染层分离），没有传统浏览器的 `window`/`document` DOM API。
</details>
### 第 2 课：注册 AppID 与微信开发者工具上手`【零基础必修】`
前往微信公众平台（`mp.weixin.qq.com`）注册小程序账号（个人/企业主体权限不同，**涉及在线支付与部分敏感类目通常要求企业/个体户主体，以微信官方最新规则为准**）。下载官方 **微信开发者工具**，先用“测试号”也能零成本跑通全部练习。

> ⚠️ **防踩坑**：个人主体上线前务必先看《小程序服务类目与运营规范》，别花一个月写完外卖点单/医疗/社交软件才发现个人号过不了审！

**5 分钟练习**：装好开发者工具，用测试号创建最小模板项目并点“预览”扫到手机看效果。
<details>
<summary>自测：为什么代码里不能用 `document.getElementById` 改文字？</summary>
小程序逻辑层无 DOM，必须通过 `this.setData({ ... })` 驱动视图更新。
</details>
### 第 3 课：看懂四文件结构与全局配置 `app.json``【零基础必修】`
每个页面由 4 个同名文件组成：`.wxml`（骨架 ≈ HTML）、`.wxss`（样式 ≈ CSS）、`.js`（逻辑）、`.json`（页面配置）。全局 **`app.json`** 管理所有页面路径 `pages`、顶部导航栏 `window` 和底部菜单 `tabBar`。

**5 分钟练习**：在 `app.json` 里新增一个 `pages/about/about` 路径并保存，看开发者工具是否自动生成 4 件套。
<details>
<summary>自测：新建页面如果忘了登记进 `app.json` 的 `pages` 数组，跳转时会怎样？</summary>
页面无法打开并报错页面不存在。
</details>
### 第 4 课：WXML 模板语法：数据绑定、条件与列表渲染`【核心必学】`
- 插值：`{{title}}`；
- 条件：`wx:if` / `wx:elif` / `wx:else`（vs `hidden`）；
- 列表：`wx:for="{{list}}" wx:key="id"`（**必写唯一 `wx:key`！**）。

**5 分钟练习**：用 `wx:for` 渲染一个 3 条学习任务清单并标记完成状态。
<details>
<summary>自测：`wx:if` 和 `hidden` 的区别（对应 Vue 哪两个指令）？</summary>
`wx:if` 真销毁重建（类 `v-if`）；`hidden` 只隐藏显示（类 `v-show`）。
</details>
### 第 5 课：WXSS 与自适应神单位 `rpx``【核心必学】`
WXSS 把任何手机屏幕宽度统一规定为 **`750rpx`**！在 375px 屏上 `1px = 2rpx`，写 `width: 300rpx` 在大小屏上自动等比缩放，彻底省心！

**5 分钟练习**：把设计稿 750 宽里一个 180px 宽的卡片标题换算成 `rpx`（答案就是 `180rpx`！）。
<details>
<summary>自测：如果某段文字希望在不同屏幕保持固定物理易读字号，可以混用 `px` 吗？</summary>
可以，正文字号常用 `14px`–`16px` 或 `28rpx`–`32rpx`，注意在大屏/平板避免字变得巨大。
</details>
### 第 6 课：事件绑定（`bindtap` vs `catchtap`）与传参 `data-*``【核心必学】`
点击用 `bindtap="onTap"`；若不想触发父容器点击（阻止冒泡），用 `catchtap`。给事件传 ID 一律通过 `data-id="{{item._id}}"`，在 JS 里从 `e.currentTarget.dataset.id` 取出！

**5 分钟练习**：解释为什么不能写成 `bindtap="onDelete(item.id)"`（小程序不支持这种内联传参！）。
<details>
<summary>自测：`e.target.dataset` 和 `e.currentTarget.dataset` 哪个拿的是绑定事件那个元素的数据？</summary>
`e.currentTarget.dataset`（更稳妥，避免点到内部图标子元素取不到值）。
</details>
### 第 7 课：`this.setData()` 性能铁律（新手卡顿头号元凶）`【核心必学】`
因为逻辑层和渲染层通过桥接通信，每次 `setData` 都会序列化数据！
- **铁律 1**：只传**真正改变的局部字段**（如 `this.setData({ "list[0].done": true })`），别每次把 500 条整表重传！
- **铁律 2**：不参与界面渲染的临时变量（如定时器 ID），直接挂 `this.timer = ...`，**绝不塞进 `data`！**
- **铁律 3**：禁止在高频 `onPageScroll` 循环里疯狂调 `setData`。

**5 分钟练习**：优化一段“改列表第 3 项标题却把整条数组塞回 `setData`”的代码。
<details>
<summary>自测：为什么单次 `setData` 数据过大（接近/超过官方限制）会导致手机发热卡顿或报错？</summary>
跨线程 JSON 传输与 Diff 开销剧增。
</details>
### 第 8 课：应用/页面生命周期与 4 种路由跳转`【核心必学】`
常用页面钩子：`onLoad`（收 URL 参数、发首屏请求）、`onShow`（每次切回页面刷新）、`onPullDownRefresh`（下拉刷新）、`onReachBottom`（上拉加载更多）、`onShareAppMessage`（分享卡片）。
路由区分：`navigateTo`（入栈可返回，注意层数上限）、`redirectTo`（替换当前页）、`switchTab`（**跳底部 Tab 页只能用它！**）、`navigateBack`。

**5 分钟练习**：区分“进详情页”和“点底部首页图标”各用哪个 API。
<details>
<summary>自测：用 `wx.navigateTo` 跳向 `app.json` 里配置的 `tabBar` 页面会怎样？</summary>
跳转失败报错；必须改用 `wx.switchTab`。
</details>
### 第 9 课：自定义组件封装与本地缓存 `wx.setStorageSync``【核心必学】`
把重复的评分条、空态页、商品卡拆进 `components/`，用 `properties`（收外部参数）、`observers` 与 `this.triggerEvent("change", val)`（向外通知）。

**5 分钟练习**：列出自定义组件与页面 `js` 文件构造器名称的区别（`Component({})` vs `Page({})`）。
<details>
<summary>自测：用户本地缓存 `Storage` 适合存登录敏感明文密码吗？</summary>
绝对不适合，只存非敏感草稿或偏好设置。
</details>
## 阶段二：微信云开发全栈零服务器（第 10–17 课）

### 第 10 课：微信云开发（CloudBase）是什么？省掉了什么？`【核心必学】`
**大白话类比**：传统后端得自己买云服务器、配 Linux、买域名、ICP 备案、配 HTTPS、写登录鉴权接口；**微信云开发**直接给你送好一套“带微信天然登录态的云端公寓”：**云函数（后端 JS）+ 云数据库（JSON 文档库）+ 云存储（文件图床）**！（注：免费/套餐配额以微信云开发最新官方资费为准。）

**5 分钟练习**：开通云开发环境并在 `app.js` 写下 `wx.cloud.init({ env: "你的环境ID" })`。
<details>
<summary>自测：在云函数里拿当前微信用户的 `OPENID` 需要自己折腾 OAuth code2Session 换吗？</summary>
通常不需要！微信私有协议自动在云函数里通过 `cloud.getWXContext()` 注入可信的 `OPENID`。
</details>
### 第 11 课：云数据库增删改查与索引`【核心必学】`
文档型 JSON 集合：客户端或云函数通过 `db.collection("todos").where(...).get()` 读写。**注意**：小程序端单次 `get()` 默认返回条数有上限（常见 20 条，云函数 100 条），分页要配合 `.skip()` / `.limit()`！

**5 分钟练习**：设计一个“打卡记录集合”的 4 个字段（`_openid`、`title`、`date`、`done`）。
<details>
<summary>自测：为什么绝不能把“谁都可以读写所有用户数据”设为云数据库权限？</summary>
极高数据泄露与被清空风险！至少设成“仅创建者可读写”或全走云函数鉴权。
</details>
### 第 12 课：云数据库权限与安全规则铁律`【核心必学】`
记住 4 档权限中最稳的默认：**“所有用户可读，仅创建者可写”**（适合公开帖子）或 **“仅创建者可读写”**（适合私密笔记/账单）。涉及余额、库存、积分修改的操作，**严禁放小程序端直改，必须放云函数里用事务处理！**

**5 分钟练习**：判断“扣减用户积分兑换礼品”应该放在小程序端还是云函数端执行。
<details>
<summary>自测：用户端能篡改小程序 JS 发来的参数吗？</summary>
能！任何来自前端的价格、角色、积分数字都不可信，必须由云函数查数据库重新核算。
</details>
### 第 13 课：云函数（Node.js）编写、调试与上传部署`【核心必学】`
在 `cloudfunctions/login/index.js` 编写 `exports.main = async (event, context) => { ... }`，右键“上传并部署：云端安装依赖”。云函数适合：**敏感逻辑、定时触发器（Cron）、调用第三方 AI/天气 API（安全藏 Key 在云端环境变量！）**。

> ⚠️ **安全红线**：调用大模型 API Key、短信密钥等，一律放**云函数环境变量**里，绝不写进小程序前端 JS！

**5 分钟练习**：画一张“小程序 → 调云函数 → 读环境变量 Key → 调第三方 API → 返回脱敏结果”的链路图。
<details>
<summary>自测：每次改完云函数代码只点保存不重新上传部署，线上生效吗？</summary>
不生效，云端运行的仍是旧版本，必须重新部署。
</details>
### 第 14 课：云存储（上传图片/压缩/防爆流量）`【核心必学】`
用 `wx.chooseMedia` 选图（**记得开启压缩 `sizeType: ['compressed']`** 省流量钱！）→ `wx.cloud.uploadFile` 上传拿 `fileID` 存进数据库，绝不要把几 MB 的原图直接塞进数据库字段里！

**5 分钟练习**：计算“1000 个用户每人传 10 张 5MB 原图”和“压缩到 300KB”之间的存储成本差。
<details>
<summary>自测：云存储上传时 `cloudPath` 如果全写死成 `"avatar.png"` 会怎样？</summary>
后一个用户上传的头像会把前一个用户的直接覆盖！必须拼入用户唯一标识与时间戳/随机串。
</details>
### 第 15 课：用户登录态、头像昵称合规获取`【核心必学】`
旧教程爱教 `wx.getUserInfo()` 一键弹窗拿真头像昵称——**已废弃！** 现代规范使用 `button open-type="chooseAvatar"` 与 `input type="nickname"` 让用户**主动选择填写**，并以 `OPENID` 作为用户唯一业务主键（多端打通用 `UNIONID`）。

**5 分钟练习**：说出 `OPENID` 和 `UNIONID` 的区别。
<details>
<summary>自测：同一微信用户在不同小程序里的 `OPENID` 是一样的吗？</summary>
不一样；同一个开放平台主体下的不同应用里 `UNIONID` 才一致。
</details>
### 第 16 课：订阅消息与定时云函数提醒`【进阶精通】`
微信严打骚扰推送。必须由用户**主动点击按钮**触发 `wx.requestSubscribeMessage` 授权后，后端/定时云函数才能在约定场景发模板通知。

**5 分钟练习**：设计一个“每日跑步提醒”的订阅触发入口与定时云函数执行时间。
<details>
<summary>自测：可以在页面 `onLoad` 里不经用户点击直接弹出订阅消息请求吗？</summary>
不行，微信强制要求由用户主动交互（如点击）触发。
</details>
### 第 17 课：传统自建后端方案对比（对接 Spring Boot / Node / Go）`【进阶精通】`
什么时候从云开发迁往自建服务器？高并发复杂事务、需要复用公司现有 MySQL/Java 系统、或需要极精细控本时，用 `wx.request` 对接 **[Node.js](../nodejs-fullstack-handbook/nodejs_fullstack_complete_handbook.html) / [Spring Boot](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html) / [Go](../go-backend-course/Go语言_高并发后端零基础到求职教程.html)**（记得在后台配置合法 HTTPS 域名并完成备案！）。

**5 分钟练习**：列出云开发和自建服务器各自适合的发展阶段。
<details>
<summary>自测：小程序正式版调用自建 `wx.request` 接口能用 `http://127.0.0.1` 或裸 IP 吗？</summary>
不能！线上正式版必须使用**已备案的 HTTPS 域名**并在后台登记白名单。
</details>
## 阶段三：性能、审核上线与商业化（第 18–22 课）

### 第 18 课：主包体积限制与分包加载`【核心必学】`
小程序有严格的主包与总包体积限制（主包通常 ≤ 2 MB，以官方最新标准为准）。大图片放云存储/CDN，非首屏页面全拆进 **`subpackages`** 分包并开启按需注入，首屏秒开！

**5 分钟练习**：在 `app.json` 脑补配置 `subpackages: [{ "root": "pkgAdmin", "pages": ["index"] }]`。
<details>
<summary>自测：超过主包体积限制会怎样？</summary>
无法上传预览和提交审核。
</details>
### 第 19 课：内容安全校验与隐私协议合规`【核心必学】`
凡是允许用户**发帖、评论、改昵称、传头像**的小程序，必须接入官方内容安全检测（防涉黄涉暴违规被封号！）并完整填写**用户隐私保护指引**，按最小必要原则申请定位/相册/摄像头权限。

**5 分钟练习**：检查你设计的工具是否真的需要“定位权限”，不需要就果断砍掉。
<details>
<summary>自测：开发一个纯文字待办清单却强制一打开就索要手机号和定位，提审大概率什么结果？</summary>
会被微信审核以“违规收集非必要隐私信息”驳回。
</details>
### 第 20 课：真机调试、体验版测试与发布上线流程`【核心必学】`
完整 5 步：开发者工具“上传” → 登录 `mp.weixin.qq.com` 设为“体验版”发给朋友 iOS + Android 双机实测 → 提交审核（如实填测试账号与演示说明）→ 审核通过 → 点“发布”！

**5 分钟练习**：列出上线前必查的 4 项（真机 Android/iOS、弱网报错兜底、空数据态、隐私协议）。
<details>
<summary>自测：为什么提审时如果页面需要登录，最好附上免审或测试说明账号？</summary>
避免审核员卡在登录页无法体验核心功能而被驳回。
</details>
### 第 21 课：小程序商业变现路径与红线`【求职考证】`
常见合规路径：① 流量主广告（达官方粉丝/UV 门槛后开通）；② 企业主体合规接微信支付（工具会员/预约/电商）；③ 给本地门店/朋友接外包定制开发。**注意：iOS 虚拟支付等规则以平台最新政策为准！**

**5 分钟练习**：给一个个人轻量工具想 1 种不伤体验的变现方式。
<details>
<summary>自测：个人主体小程序能随便接自营电商微信支付收款吗？</summary>
通常不能，需个体工商户或企业主体并开通合规商户号，以微信最新规范为准。
</details>
### 第 22 课：毕业实战：个人打卡与习惯统计小程序`【求职考证】`
使用 **小程序 + 云开发** 做出：**登录 + 云数据库增删改查（仅创建者可读写）+ 每日打卡 + 历史统计 + 分享卡片 + 云端导出摘要**。零买服务器费用，直接扫码发到简历里给面试官真机点着玩！

**5 分钟练习**：写出该项目的 3 个云集合名称与 2 个云函数名字。
<details>
<summary>自测：为什么把真实可扫码体验的小程序放进简历特别加分？</summary>
面试官掏出手机 3 秒就能验证你的工程审美、交互完整度和闭环能力。
</details>
## 附录

### 附录 A：小程序 vs 网页常用语法对照
| 网页 HTML/CSS/JS | 小程序 | 说明 |
| :--- | :--- | :--- |
| `<div>` / `<span>` | `<view>` / `<text>` | 基础容器与可选中文本 |
| `<img>` / `<a href>` | `<image>` / `<navigator>` | 图片（默认有固定宽高！）/ 跳转 |
| `px` / `vw` | `rpx` | 750rpx = 屏宽 |
| `onclick` | `bindtap` / `catchtap` | 点击与防冒泡 |
| `localStorage` | `wx.setStorageSync` | 本地存储 |

### 附录 B：高频踩坑急救卡
| 现象 | 原因 | 解决 |
| :--- | :--- | :--- |
| `image` 显示变形或空白 | 忘了设尺寸或路径错 | 明确宽高或配 `mode="widthFix"` |
| `switchTab` 参数传不过去 | `switchTab` 不支持 URL query | 用全局 `app.globalData` 或本地存储中转 |
| 云数据库查不到新增数据 | 权限设错或忘了传环境 ID | 核对 `wx.cloud.init({ env })` 与集合权限 |

### 附录 C：微信云函数安全下单校验（绝不信前端传来的金额！）

```javascript
// cloudfunctions/createOrder/index.js
const cloud = require('wx-server-sdk');
cloud.init({ env: cloud.DYNAMIC_CURRENT_ENV });
const db = cloud.database();

exports.main = async (event) => {
  const { OPENID } = cloud.getWXContext();
  const { productId, qty } = event;
  const count = Number.parseInt(qty, 10);
  if (!OPENID || !productId || !Number.isInteger(count) || count <= 0 || count > 20) {
    return { ok: false, code: 'INVALID_INPUT' };
  }

  // 从服务端数据库读取真实单价，绝不信任前端传入的 price / total
  const prod = await db.collection('products').doc(productId).get();
  const unitCents = prod.data.priceCents;
  const totalCents = unitCents * count;

  const res = await db.collection('orders').add({
    data: {
      _openid: OPENID,
      productId,
      qty: count,
      totalCents,
      status: 'PENDING',
      createdAt: db.serverDate(),
    },
  });
  return { ok: true, orderId: res._id, totalCents };
};
```

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 小程序主包硬上限 **`2MB`**（分包后总限额内），图片/视频大图一律丢 **云存储/COS + CDN**，别往本地包目录塞 PNG！
2. 性能铁律：别在循环里高频调 `this.setData()` 或一次性塞几十 KB 大数组；合并一次更新并善用局部路径更新 `setData({ 'list[2].done': true })`！
3. 微信云开发数据库默认权限要锁死！**绝对禁止“所有人可读可写”**；涉及余额/价格/VIP 的修改一律放在**云函数**服务端鉴权后执行（以 `wxContext.OPENID` 为准！）。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：云数据库权限设成“所有用户可读写”导致别人直接篡改订单金额、把 `setData` 塞进高频循环一次传几 MB 卡死真机、主包超 `2MB` 无法上传。救火顺序：① 云数据库改“仅创建者读写”或全走云函数校验；② `setData` 只传变化字段与路径语法；③ 静态大图放云存储/CDN 并拆分包。

### 三、随身工具箱与老手组合口诀
- 微信开发者工具（体验评分 + Auditis 性能体检 + 真机调试 2.0）
- vConsole（手机预览版实时看请求报错与日志）
- Skyline / 分包异步化分析器（排查首屏白屏慢）

> **组合用法口诀**：业务敏感算账/权限全放云函数 → 分包加载控主包 `<1.5MB` → 提审前过一遍真机调试（非仅模拟器）与隐私协议弹窗清单。

### 四、「一招验真」带徒弟自检
- **通关动作**：检查你的云开发集合权限，演示在前端直接改别人记录被拒绝，而经过云函数核验 `OPENID` 与价格后才正常落库。
