# 全端登录与第三方授权实战：账号密码 / Google / 微信 / QQ 登录（24 课 + 2 附录）

> **与现有课程的分工**：① 认证授权协议与 RBAC 通识 → [《服务端认证授权与身份安全》](../auth-security-iam-course/服务端认证授权与身份安全_Session_JWT_OAuth21_OIDC_RBAC教程.html)；② 小程序端开发 → [《微信小程序与云开发》](../wechat-miniprogram-cloud/微信小程序与微信云开发零基础到上线教程.html)；③ App 隐私合规与上架规范 → [《App 与 PC 软件上架实战》](../app-pc-store-publishing-course/App与PC软件上架发布全流程实战_GooglePlay_AppStore_华米OV_Win_macOS教程.html)；④ 登录后收款闭环 → [《微信支付与支付宝支付全端接入实战》](../wechat-alipay-payment-course/微信支付与支付宝支付全端接入实战_手机端_电脑端_验签_退款与对账教程.html)。  
> **安全与合规红线**：所有 **`Client Secret` / `AppSecret` / `AppKey` 严禁写入前端、App 安装包或 Git 仓库**；绝不信任前端直传的 `user_id`、`openid` 或未验证邮箱；涉及第三方登录的国内 App 必须在用户同意隐私政策后再初始化 SDK，iOS App Store 上架需核对苹果 **Guideline 4.8**（通常需同步提供 Sign in with Apple）并支持账号注销；具体接口字段、费率与审核规则请以 **[Google OIDC 文档](https://developers.google.com/identity/protocols/OpenIDConnect)**、**[微信开放平台](https://open.weixin.qq.com/)** 与 **[QQ 互联官网](https://connect.qq.com/)** 最新公告为准。

## 阶段一：登录底层全景与安全基石（第 1–5 课）

### 第 1 课 `【零基础必修】` 登录到底在解决什么？（认证 AuthN vs 授权 AuthZ）
很多新手把“登录”和“权限”混为一谈，写出各种漏洞。先用门禁卡做个生活比喻，1 分钟分清两个词：
- **认证（Authentication / AuthN）**：回答 **“你是谁？”** —— 例如你用账号密码、短信验证码、刷脸、Google / 微信 / QQ 登录证明身份；
- **授权（Authorization / AuthZ）**：回答 **“你能干什么？”** —— 例如普通用户只能看自己的订单，管理员才能删商品、退款。

**为什么现在几乎所有网站和 App 都要加第三方登录（Google / 微信 / QQ）？**
1. **零门槛转化**：新用户最讨厌填表注册设密码，点一下“微信登录 / Continue with Google” 2 秒进首页，留存率大幅提高；
2. **减少密码托管风险**：用户密码由 Google/腾讯的大厂安全团队保管，你的小站少存一份密码就少一份撞库泄露风险；
3. **跨端串联身份**：借助手机号、`UnionID` 或已验证邮箱，能把 PC 网页、手机 H5、小程序、App 里的同一位用户无缝认出来。

> **大白话口诀**：第三方登录本质是 **“你找个大家都信的大厂开介绍信（签名的令牌/临时授权码），后端核验介绍信是真的之后，再给你自家系统发一张门禁卡（Session / Token）！”**


#### 全端登录与第三方授权核心文件/配置清单

- **必备配置**：回调域名（Redirect URI 白名单）、`AppID / AppSecret`（仅存服务端环境变量，严禁进前端）、`state` 防 CSRF 随机数、JWT/Session 存储表与账号绑定关联表（`user_oauth_identities`）。


> **主流开发工具 / IDE**：推荐使用 **VS Code（Remote-SSH / YAML / Docker / Git 扩展）** 或 **JetBrains 系列 IDE**，**勿用系统记事本编写代码与配置**。

### 第 2 课 `【零基础必修】` 四种登录底座一表看懂：Session、JWT、OAuth 2.0 与 OIDC
写第三方登录前，先把这 4 个高频英文词翻译成人话，以后看任何官方文档都不再发懵：

| 术语 | 一句话人话解释 | 典型用途 | 最常见误区 |
| :--- | :--- | :--- | :--- |
| **Session + Cookie** | 后端内存/Redis 记一张名册，浏览器只拿随机编号 `sid`（存 Cookie） | 传统 PC 网站、后台管理系统、需要“立即踢人下线”的业务 | 以为跨子域或手机 App 不能用 |
| **JWT（Access Token）** | 后端把用户 ID 和过期时间打包签名成一串字符串发给客户端，每次请求自带 | 移动端 App、前后端分离 API、微服务间鉴权 | 把敏感密码放 Payload（**Base64 明文，谁都能解码看！**）；没设计吊销机制 |
| **OAuth 2.0（授权码）** | **“授权协议”**——用户去 Google/微信/QQ 同意授权后，带一个一次性短命 `code` 回你后端换 `access_token` | 微信登录、QQ 登录、GitHub 登录、读取第三方昵称/头像 | 把 `client_secret` 放前端，直接从浏览器换 `access_token` |
| **OIDC（OpenID Connect）** | 在 OAuth 2.0 之上加了一层 **“身份证明”**——额外返回一个大厂私钥签名的 **`ID Token`（JWT）** | **Google 登录**、Apple 登录、企业单点登录（SSO） | 拿到 `ID Token` 不在后端验签，直接解码 `sub`/`email` 就登录 |

**核心流程时序图（所有 OAuth 2.0 授权码模式通用）：**
```text
用户浏览器/App ──①点击"微信/QQ/Google 登录"──▶ 第三方授权页（带 appid + redirect_uri + state）
                                                     │
                                              ②用户点击同意授权
                                                     ▼
你的业务后端 ◀──③带一次性 code + state 回调────── 第三方重定向回 redirect_uri
     │
     ├──④后端核对 state 防伪 + 用 code + client_secret 换 access_token / id_token（走服务端 HTTPS！）
     ├──⑤查 user_identities 表找本地用户（没有就建新号）
     └──⑥签发自家系统登录态（HttpOnly Cookie 或自家 JWT + Refresh Token）
```

### 第 3 课 `【核心必学】` 防串号的用户表设计（避免在 `users` 表堆砌第三方字段）
新手最爱这样建表：`users(id, phone, google_id, wechat_openid, wechat_unionid, qq_openid, qq_unionid, ...)`——接第 4 个渠道（比如 Apple、GitHub、飞书）就要改表结构，而且同一用户绑两个渠道极易写乱。

**生产级标准设计永远拆成 2 张核心表（+ 1 张刷新令牌表）：**

```sql
-- 1. 自家核心用户表：只存业务属性，和具体登录渠道彻底解耦！
CREATE TABLE users (
  id              BIGINT PRIMARY KEY,
  nickname        VARCHAR(64) NOT NULL,
  avatar_url      VARCHAR(512) NULL,
  primary_email   VARCHAR(190) NULL UNIQUE,   -- 仅在验证通过后才填入！
  email_verified  TINYINT(1) NOT NULL DEFAULT 0,
  primary_phone   VARCHAR(32) NULL UNIQUE,    -- 仅在短信验证码校验后填入！
  status          VARCHAR(16) NOT NULL DEFAULT 'ACTIVE', -- ACTIVE / BANNED / DELETED
  created_at      DATETIME NOT NULL
);

-- 2. 第三方身份绑定表：一个 user 可以绑 Google + 微信 + QQ + 密码！
CREATE TABLE user_identities (
  id                BIGINT PRIMARY KEY,
  user_id           BIGINT NOT NULL,
  provider          VARCHAR(24) NOT NULL,     -- 'google' / 'wechat_open' / 'wechat_mp' / 'qq' / 'password'
  provider_uid      VARCHAR(128) NOT NULL,    -- Google 用 sub；微信/QQ 优先用 unionid，单应用用 openid
  app_scope         VARCHAR(64) NOT NULL DEFAULT 'global', -- 区分同平台不同 AppID 的 openid
  union_id          VARCHAR(128) NULL,        -- 微信/QQ 跨应用统一标识（若有）
  password_hash     VARCHAR(255) NULL,        -- 仅 provider='password' 时存 Argon2id/bcrypt 哈希
  provider_email    VARCHAR(190) NULL,
  email_verified    TINYINT(1) NOT NULL DEFAULT 0,
  raw_profile_json  JSON NULL,                -- 脱敏留痕，绝不存明文 access_token！
  created_at        DATETIME NOT NULL,
  UNIQUE KEY uk_provider_uid (provider, app_scope, provider_uid),
  INDEX idx_user_id (user_id)
);
```

- **设计精髓**：以后再加 Apple、GitHub、抖音登录，**`users` 表一行字段都不用改**，只在 `user_identities` 多插一种 `provider`。

### 第 4 课 `【核心必学】` 基础账号密码 & 短信/邮箱验证码登录安全底线
即使接了 Google / 微信 / QQ，很多产品仍然保留“手机号验证码”或“邮箱 + 密码”兜底。别让兜底入口成为全站最弱木板：
1. **密码存储严禁明文或 MD5/SHA1/SHA256！** 必须使用带随机盐的抗暴力慢哈希算法：**`Argon2id`（首选）** 或 **`bcrypt`（成本因子 ≥ 10）**，同时对常见弱密码（如 `123456`、`qwerty`）做注册拦截；
2. **短信验证码防刷“6 件套”**（没做防刷，一夜被黑产刷爆 5 万块短信费！）：
   - 单个手机号 **60 秒**冷却 + 每日上限（如 5–10 条）；
   - 同 IP 每小时/每日限流 + 同设备指纹限流；
   - 发短信前必过 **行为/图形验证码**（极验/Turnstile 等，按真实业务风控等级开启）；
   - 验证码存 Redis 设 **5 分钟过期**、**一次性销毁**（校验成功立刻 `DEL`）、**连续输错 5 次立即作废**；
   - 比较验证码时防时序泄露，且严禁在前端响应或日志里明文打印验证码！
3. **邮箱登录与找回密码**：重置密码链接必须用高强度随机 Token（≥ 32 字节），设 15–30 分钟过期且用完即失效；**绝不在报错里提示“该邮箱不存在”**（改为统一“若邮箱已注册，我们已发送验证邮件”，防止黑客批量枚举用户！）。

### 第 5 课 `【核心必学】` 登录系统防攻击 5 条铁律（漏 1 条就可能被盗号）
1. **CSRF 防护——必校验 `state`**：发起跳转授权前，后端生成加密随机 `state` 存入当前浏览器 `HttpOnly Cookie`（或绑定会话的 Redis，TTL 5 分钟）；回调时比对 URL 的 `state` 是否完全一致，不一致直接拒收并一次性销毁。
2. **拦截劫持——移动端/SPA 必开 `PKCE`**：客户端生成随机 `code_verifier`，只把它的 `SHA256` 摘要 `code_challenge` 发给授权页；后端换 Token 时传回原 `code_verifier`，哪怕授权码 `code` 在半路被恶意 App 拦截也换不到令牌。
3. **`redirect_uri` 严格精确匹配白名单**：绝不允许动态拼接用户传的 `?redirect=http://evil.com`（开放重定向漏洞），只在自家合法路径内跳转。
4. **浏览器登录态优先存 `HttpOnly + Secure + SameSite=Lax` Cookie**：别把长期有效的 `Refresh Token` 直接裸放进 `localStorage`（一旦出现 XSS 漏洞，一行 JS 就能把全站用户 Token 偷走）；
5. **用短命 `Access Token`（15 分钟–2 小时）+ 轮换 `Refresh Token`（7–30 天）**：每次刷新签发新 `Refresh Token` 并作废旧的，一旦发现旧令牌被重复使用，说明可能泄露，立刻冻结整个会话链强制重新登录。

## 阶段二：Google 登录全端实战（OAuth 2.0 + OIDC）（第 6–10 课）

### 第 6 课 `【核心必学】` Google Cloud Console 配置全景：三端 Client ID 与发布状态
打开 [Google Cloud Console](https://console.cloud.google.com/) → 新建项目 → `APIs & Services` → 配置 **`OAuth consent screen`（OAuth 同意屏幕）** 与 **`Credentials`（凭据）**，新手最容易踩 3 个坑：
1. **Consent Screen 选“外部（External）”时注意状态**：
   - 处于 **`Testing`（测试状态）** 时，**只有你在控制台手动添加的 Test users（最多 100 个 Gmail）能登录**，别人点了直接报 `Access blocked: app has not completed Google verification process`。
   - 正式上线要切到 **`In production`（已发布）**：如果只申请基础身份权限 **`openid email profile`**（非敏感范围），通常无需漫长的安全审计即可直接供全球用户登录；若申请 Gmail/Drive 读写等敏感/受限权限则必须走 Google 官方审核。
2. **按端分别创建 Client ID**：
   - **Web application**（PC 网站与后端验签用）：填写 `Authorized JavaScript origins`（如 `https://yourdomain.com`，本地调试允许 `http://localhost:3000`）和 `Authorized redirect URIs`；
   - **Android**：填写 `Package name` + **`SHA-1` 签名指纹**（注意：**Debug 签名、本地 Release 签名、Google Play App Signing 上架签名，3 个 SHA-1 往往不一样！** 必须全配齐否则上线后登录必挂）；
   - **iOS**：填写 `Bundle ID`，并拿到对应的 `REVERSED_CLIENT_ID` 用于配置 URL Scheme。
3. **关键技巧**：移动端最终要把 `ID Token` 发给你**自家后端**验签时，Android 和 iOS 端申请 `ID Token` 必须传入 **`Web Client ID`（即 `serverClientID`）**，这样后端 `aud` 统一核对这一个 Web Client ID 就行。

### 第 7 课 `【核心必学】` PC 网页端 Google 登录：GIS（Google Identity Services）实战
Google 已全面推荐使用新版 **GIS（Google Identity Services）** 替代老旧的 `gapi.auth2` 库，接入极简，支持经典“Sign in with Google”按钮与 **One Tap** 浮层：

- **前端引入官方脚本（注意：仅你自己的线上/联网项目引入；本离线学习中心绝不加载外链）**：
```html
<!-- 联网项目示例：由 Google 官方托管，按需使用 popup 或 redirect 模式 -->
<script src="https://accounts.google.com/gsi/client" async></script>
<div id="g_id_onload"
     data-client_id="YOUR_WEB_CLIENT_ID.apps.googleusercontent.com"
     data-context="signin"
     data-ux_mode="popup"
     data-callback="handleGoogleCredential">
</div>
<div class="g_id_signin" data-type="standard" data-size="large"></div>
<script>
  // callback 会收到 response.credential —— 这是一串 Google 签名的 OIDC ID Token (JWT)！
  async function handleGoogleCredential(response) {
    const res = await fetch('/api/auth/google', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include', // 让后端能种下 HttpOnly Cookie！
      body: JSON.stringify({ id_token: response.credential })
    });
    if (!res.ok) throw new Error('登录验签失败');
    location.href = '/dashboard';
  }
</script>
```

- **若采用 `data-login_uri`（HTML 表单 POST 跳转模式）**：Google 会向你后端 POST `credential` 和 **`g_csrf_token`**，此时后端 **必须校验请求体里的 `g_csrf_token` 等于 Cookie 里的 `g_csrf_token`**，缺此校验存在 CSRF 登录劫持风险。

### 第 8 课 `【核心必学】` 移动端 Google 登录：Android Credential Manager 与 iOS SDK
1. **Android 端（官方推荐新版 `Credential Manager API`）**：
   - 旧的 `GoogleSignInClient` 已逐步废弃！新版统一用 Jetpack **`androidx.credentials:credentials`** + `com.google.android.libraries.identity.googleid:googleid`，同时兼容 Google 账号一键登录与 **Passkey（通行密钥）**；
   - 构造 `GetGoogleIdOption` 时把 **`setServerClientId(WEB_CLIENT_ID)`** 传进去，并建议传入后端下发的随机 **`setNonce(nonce)`** 防重放；
   - 拿到 `GoogleIdTokenCredential.idToken` 后立刻 `POST` 给自家后端验签，**绝不在 Android 本地解码直接进主页！**
2. **iOS / macOS 端（Google Sign-In for iOS SDK）**：
   - 在 `Info.plist` 配好 `GIDClientID`（iOS Client ID）和 `GIDServerClientID`（Web Client ID），以及 URL Schemes（`REVERSED_CLIENT_ID`）；
   - 调用 `GIDSignIn.sharedInstance.signIn(withPresenting:)`，从 `result.user.idToken?.tokenString` 取出 ID Token 发后端验签。
   - **重要上架提醒**：只要你的 iOS App 放了 Google 登录，提交 App Store 审核时通常需要**同步提供 Sign in with Apple**（详见第 22 课）。

### 第 9 课 `【核心必学】` 后端验真 Google ID Token 核心 5 步（附 Node / Python / Java / Go）
**前端传来的 `id_token` 有可能是黑客伪造的字符串！** 后端必须用 Google 官方公钥（JWKS，来自 `https://accounts.google.com/.well-known/openid-configuration`）完成 **5 项硬核验真**：
1. **验证签名（Signature）**：用 Google JWKS 对应 `kid` 的公钥验证 JWT 签名（官方库自动缓存并轮换公钥）；
2. **核对签发者（`iss`）**：必须是 `https://accounts.google.com` 或 `accounts.google.com`；
3. **核对受众（`aud`）**：必须**精确等于你自己的 Web Client ID**（防黑客拿别家网站的合法 Google Token 来撞你的站）；
4. **核对有效期（`exp`）**：未过期（`now < exp`，允许极小几秒时钟偏移）；
5. **核对 `email_verified` 与唯一 ID `sub`**：**主键绑定永远用 `sub`（全球永久不变的数字串）**，绝不能拿 `email` 当主键（用户可能会改邮箱），且只有 `email_verified === true` 时才可信赖该邮箱。

```python
# Python 示例：使用官方 google-auth 库（一行完成 JWKS 拉取缓存 + 签名 + iss + aud + exp 校验！）
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

def verify_google_login(raw_id_token: str, web_client_id: str) -> dict:
    payload = id_token.verify_oauth2_token(
        raw_id_token,
        google_requests.Request(),
        audience=web_client_id,
    )
    # 额外核对签发者与邮箱验证状态
    if payload.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
        raise ValueError("Invalid Google token issuer")
    return {
        "provider": "google",
        "provider_uid": payload["sub"],                # 永久唯一标识！
        "email": payload.get("email"),
        "email_verified": bool(payload.get("email_verified")),
        "name": payload.get("name", "Google 用户"),
        "picture": payload.get("picture"),
    }
```

- **其他语言对应官方库**（绝不要自己手搓 JWT 验签）：
  - **Node.js / TS**：`google-auth-library` → `new OAuth2Client().verifyIdToken({ idToken, audience })`
  - **Java**：`google-api-client` → `GoogleIdTokenVerifier`
  - **Go**：`google.golang.org/api/idtoken` → `idtoken.Validate(ctx, rawToken, clientId)`

### 第 10 课 `【进阶精通】` Google 登录常见坑位 & 国内用户网络现实提醒
1. **坑 1：本地 `localhost` 登录弹窗闪退或报 `origin_mismatch`** → 在 Cloud Console 的 `Authorized JavaScript origins` 同时加上 `http://localhost` 和 `http://localhost:5173`（**注意端口和协议都要完全匹配！**）；
2. **坑 2：Android Debug 包能登录，上传 Google Play 后点登录报 `10 / DEVELOPER_ERROR`** → 忘了把 **Google Play Console → App Signing 里的 `App signing key certificate` 的 SHA-1** 加到 Google Cloud Console 的 Android 凭据里。
3. **坑 3：中国大陆网络可达性现实** → Google 账号服务在中国大陆网络环境下通常无法直连；面向**纯国内用户**的产品应以**微信 / 手机号 / QQ** 为主；面向**出海 / 跨境 / 海外 App** 的产品则必须把 **Google + Apple 登录** 放第一位！后端服务器若部署在海外云机房，可直接连 Google JWKS 校验接口。

## 阶段三：微信登录全端实战（第 11–15 课）

### 第 11 课 `【核心必学】` 微信开放平台 vs 公众平台：彻底搞懂 `OpenID` 与 `UnionID`。
刚接微信的人 90% 会晕在“开放平台、公众号、小程序、商户平台”4 个后台里，这张图帮你 30 秒分清：
- **微信公众平台（`mp.weixin.qq.com`）**：管理 **公众号** 和 **小程序**（各有一个独立 `AppID` / `AppSecret`）；
- **微信开放平台（`open.weixin.qq.com`）**：管理 **PC 网站应用** 和 **移动 App**（通常需企业/个体户资质并完成开发者认证，参考费用约 300 元/年，以官网最新标准为准），**最重要的作用是绑定所有公众号+小程序+App+网站，打通 `UnionID`！**

**`OpenID` vs `UnionID` 生死区别：**
- **`OpenID`**：同一用户在你**某一个具体 `AppID` 下**的唯一编号。你的小程序和你的 PC 网站 `AppID` 不同 → 同一用户拿到的 `openid` **完全不同！**
- **`UnionID`**：同一用户在你**同一个微信开放平台账号下所有已绑定应用**里的**全局唯一编号**！无论用户先在小程序点登录，还是后来在 App、PC 网站扫码，只要绑定了同一个开放平台，拿到的 **`unionid` 一模一样**，天然打通全端资产。

> **重要提醒**：如果项目早期先上线了小程序，**在有用户数据之前就尽早把小程序绑定到微信开放平台！** 晚绑虽然也能拿到 `unionid`，但老用户历史表里只存了 `openid`，迁移合并时会非常痛苦。

### 第 12 课 `【核心必学】` PC 电脑网站：微信扫码登录（`qrconnect` 与内嵌 `wxLogin.js`）
前置条件：在 [微信开放平台](https://open.weixin.qq.com/) 创建 **网站应用**，审核通过并配好 **已 ICP 备案的授权回调域**（如 `auth.example.com`，不要带 `https://` 和路径）。
1. **方式 A：整页跳转式扫码（最简单稳定）**
   前端把用户重定向到微信官方扫码页：
   ```text
   https://open.weixin.qq.com/connect/qrconnect?appid=APPID&redirect_uri=URL_ENCODED_URI&response_type=code&scope=snsapi_login&state=RANDOM_STATE#wechat_redirect
   ```
2. **方式 B：内嵌二维码（体验更好，用户不离开你的登录弹窗）**
   按微信官方说明在自己网站引入 `wxLogin.js`，调用 `new WxLogin({ id: "wx_qr", appid, scope: "snsapi_login", redirect_uri, state, self_redirect: false })` 即可在页面容器里渲染官方二维码。
3. **后端收到 `code` 和 `state` 后（先验 `state`）**：
   - 调 `GET https://api.weixin.qq.com/sns/oauth2/access_token?appid=APPID&secret=SECRET&code=CODE&grant_type=authorization_code`；
   - 返回包含 `access_token`、`openid`、**`unionid`**（以及 `refresh_token`）；
   - 按需调 `GET https://api.weixin.qq.com/sns/userinfo?access_token=TOKEN&openid=OPENID&lang=zh_CN` 拉取昵称与头像（**建议把头像转存到自家 OSS/CDN，别长期外链防防盗链失效！**）；
   - 写入/关联 `user_identities`，种下自家 `HttpOnly Cookie` 或签发 JWT。

### 第 13 课 `【核心必学】` 微信内 H5 / 公众号网页授权（`snsapi_base` vs `snsapi_userinfo`）
当用户在**手机微信里面点开你的 H5 网页链接**时，不需要弹出二维码，可以直接唤起公众号网页授权。
- **两种 `scope` 授权范围**：
  1. **`snsapi_base`（静默授权）**：用户完全无感知，直接重定向回来带 `code`，**只能拿到 `openid`**（适合仅识别老用户身份或拿 `openid` 发起 JSAPI 支付）；
  2. **`snsapi_userinfo`（显式授权）**：会弹出“确认登录”授权页（未关注公众号也能用！），可进一步拉取昵称/头像，且绑定开放平台后可拿到 **`unionid`**。
- **高频 3 大坑位**：
  - 公众号后台 **“网页授权域名”** 必须精确配好（不带 `http://` 且需放验证 `.txt` 文件到域名根目录）；
  - **绝不能用 `snsapi_userinfo` 无限循环跳转**：若用户点了“拒绝”，重定向回来**没有 `code`**，你的页面要友好提示“取消登录”而不是再次跳回授权页死循环！
  - 在 **微信外部手机浏览器**（Safari/Chrome）里，公众号网页授权**调不起来**——应改用短信登录或引导回微信打开（网站应用 `qrconnect` 也主要是 PC 扫码场景）。

### 第 14 课 `【核心必学】` 微信小程序登录：`wx.login()` + 后端 `code2Session` 完整闭环
微信小程序登录体验丝滑到极致，**前后端配合 4 步就搞定**：
1. 小程序端调用 `wx.login()` 拿到**一次性临时凭证 `code`（默认有效期仅 5 分钟，用过立刻作废）**；
2. 小程序通过 `wx.request` 把 `code` 发给自家 HTTPS 后端；
3. 后端携带 **`AppID` + `AppSecret` + `js_code`** 请求微信官方接口：
   ```text
   GET https://api.weixin.qq.com/sns/jscode2session?appid=APPID&secret=SECRET&js_code=CODE&grant_type=authorization_code
   ```
4. 微信返回 `{ openid, session_key, unionid }`（已绑开放平台且满足条件时返回 `unionid`）。

**两条保命安全铁律：**
- **绝不把 `session_key` 下发给小程序前端！** 它是微信用来解密敏感数据和校验签名的服务器机密，只在后端加密保管（或用完即丢）；
- **也绝不要让小程序直接把 `openid` 传给后端当登录凭证！** 必须由后端亲自用 `code` 去问微信服务器。
- **关于手机号快捷登录**：如需获取用户手机号，应使用微信官方 **`button open-type="getPhoneNumber"`**（需企业认证小程序）拿到动态 `code` 后由后端调用 `phonenumber.getPhoneNumber` 接口换取（注意该能力按微信最新规则可能有调用额度/收费政策，以官方公告为准）。
- **关于头像昵称**：新版小程序已不再通过旧 `getUserInfo` 默默返回真实头像昵称，规范做法是提供 **`button open-type="chooseAvatar"`** + **`input type="nickname"`** 让用户自愿填写。

### 第 15 课 `【进阶精通】` 移动 App 微信登录（Android / iOS OpenSDK）要点
在微信开放平台创建 **移动应用** 并审核通过后，接官方 OpenSDK 唤起微信 App 授权：
- **Android 端**：必须核对微信后台填的 **`包名（ApplicationId）`** 和 **发布签名 MD5/小写签名值**（改了 Debug/Release 签名立刻无法拉起）；在 `AndroidManifest.xml` 中配 `<queries><package android:name="com.tencent.mm" /></queries>` 兼容 Android 11+ 包可见性，并按约定包路径放置 `WXEntryActivity` 接收回调的 `code`；
- **iOS 端**：**必须配置并验证 `Universal Links`（通用链接）**！域名要支持 HTTPS 且在根目录部署 `apple-app-site-association`（无 `.json` 后缀），配置有误时微信跳回 App 会反复弹“由于应用 universal link 校验不通过，无法完成微信登录”；
- **未安装微信兜底**：调用前检测 `isWXAppInstalled()`，若用户没装微信（尤其海外或 iPad 用户），必须隐藏或降级提示改用手机号/邮箱/Apple/Google 登录——**否则 iOS App Store 审核极易以“无替代登录方式”打回！**

## 阶段四：QQ 互联登录全端实战（第 16–19 课）

### 第 16 课 `【核心必学】` QQ 互联平台准备：`AppID` / `AppKey`、备案域与 `UnionID` 开通
打开 [QQ 互联官网](https://connect.qq.com/) 完成开发者注册与实名认证，创建“网站应用”或“移动应用”，重点确认 3 件事：
1. **ICP 备案强制要求**：PC 网站回调域必须已完成工信部 ICP 备案，且网站页脚备案号与主体信息可正常访问审核（测试期间记得准备清晰可打开的页面截图）；
2. **分清 `AppID` 与 `AppKey`**：`AppID` 公开放在前端跳授权页；**`AppKey`（等效 `client_secret`）是最高机密，绝对只能留在后端服务器上！**
3. **跨端必备——主动申请 `UnionID` 权限**：默认情况下 QQ 互联接口只返回 **`openid`**（不同 AppID 不一样）。如果你同时有 PC 网站 + Android + iOS 多个应用，务必在 **QQ 互联管理中心对应应用详情页自助申请开通 `UnionID` 权限**，开通后才能把多端 QQ 用户统一归并。

### 第 17 课 `【核心必学】` PC 网站 QQ 登录标准 OAuth 2.0 四步走（注意 JSONP 响应格式坑）
QQ 互联授权接口统一走 **`https://graph.qq.com`**（确保自家后端服务器防火墙可正常出站访问 `graph.qq.com`）。

```text
Step 1  前端引导用户跳转授权页（拿一次性 code）：
  https://graph.qq.com/oauth2.0/authorize?response_type=code&client_id=APPID&redirect_uri=ENCODED_URI&scope=get_user_info&state=RANDOM_STATE

Step 2  后端用 code + AppKey 换 access_token（注意默认返回 query string 格式，可加 &fmt=json！）：
  https://graph.qq.com/oauth2.0/token?grant_type=authorization_code&client_id=APPID&client_secret=APPKEY&code=CODE&redirect_uri=ENCODED_URI&fmt=json

Step 3  后端用 access_token 换 OpenID + UnionID（务必带上 &unionid=1&fmt=json！）：
  https://graph.qq.com/oauth2.0/me?access_token=ACCESS_TOKEN&unionid=1&fmt=json

Step 4  后端拉取昵称与头像（按需）：
  https://graph.qq.com/user/get_user_info?access_token=ACCESS_TOKEN&oauth_consumer_key=APPID&openid=OPENID
```

- **超经典踩坑：老版 `callback(...)` JSONP 包装格式！** 如果忘记加 `&fmt=json`，QQ 的 `/oauth2.0/me` 和部分错误响应会返回 `callback( {"client_id":"...","openid":"..."} );`，直接 `JSON.parse()` 立刻崩报错。
- **稳妥兼容解析（Python 示例）**：
```python
import json, re

def parse_qq_response(raw_text: str) -> dict:
    text = raw_text.strip()
    if text.startswith("callback("):
        m = re.search(r"callback\(\s*(\{.*\})\s*\)", text, re.S)
        if not m:
            raise ValueError(f"Unexpected QQ JSONP response: {text[:120]}")
        return json.loads(m.group(1))
    return json.loads(text)
```

### 第 18 课 `【核心必学】` 移动端 QQ 登录（Android / iOS / 鸿蒙 SDK）
移动端不建议用 WebView 手拼 PC OAuth 链接，优先接 QQ 互联官方 SDK（支持一键拉起手机 QQ 客户端免输密码，未安装时自动降级网页授权）：
- **Android 11+ 必踩坑**：在 `AndroidManifest.xml` 中添加 `<queries>` 声明对手 Q 包名的可见性，否则系统会误判“未安装 QQ”：
  ```xml
  <queries>
    <package android:name="com.tencent.mobileqq" />
    <package android:name="com.tencent.tim" />
  </queries>
  ```
  同时确认 `AuthActivity` 的 `<data android:scheme="tencent你的APPID" />` 写对，并在隐私政策同意后再调用 `Tencent.setIsPermissionGranted(true)` 初始化 SDK。
- **iOS 端**：配置 `URL Types`（`tencent你的APPID`）与 `LSApplicationQueriesSchemes`（`mqq`、`mqqapi`、`mqqopensdkapiV2` 等官方清单项），并按需配好 `Universal Links`；
- **鸿蒙（HarmonyOS）端**：按 QQ 互联最新 `HarmonyOS_SDK` 文档配好 `module.json5` 中的 `querySchemes` 与回调 Ability。
- **后端验证原则不变**：客户端拿到 `access_token`（或官方授权结果）后**必须传给后端亲自请求 `graph.qq.com/oauth2.0/me?unionid=1&fmt=json` 核验真实 `openid` / `unionid`**，绝不信任客户端直接传的 `openid`。

### 第 19 课 `【进阶精通】` QQ 登录 3 大禁忌与高频报错速查
1. **严禁使用 `iframe` 嵌入 QQ 登录页！** 浏览器第三方 Cookie 隔离（SameSite / ITP）会导致授权完登录态丢失或白屏，官方也明确禁止——统一使用整页跳转或新窗口弹窗！
2. **Access Token 有效期与刷新**：QQ `access_token` 有效期通常较长（常见约 60 天，且随平台规则变化），但**不要把第三方 `access_token` 当成你自家网站的会话凭证**！正确做法是登录时用一次拿到 `openid`/`unionid` 后立即发自家短命 `Session`/`JWT`；
3. **常见报错 3 秒定位**：
   - `100010`：`redirect_uri` 与后台配置域名/协议不匹配（检查 `http` vs `https`、是否多余末尾斜杠）；
   - `100019`：`code` 已过期或被重复使用（检查前端是否把请求发了两次）；
   - `100030`：应用没有相应接口权限（如未申请开通 `UnionID` 权限就传了 `unionid=1`）；
   - `100048`：回调域未通过或未正确配置（核对后台审核状态与备案域名）。

## 阶段五：多渠道统一账号体系、绑定合并与合规（第 20–22 课）

### 第 20 课 `【核心必学】` 账号绑定、换绑与合并策略（最容易出严重串号事故的地方）
真实业务一定会碰到：“**我先在电脑用 Google 登录买了会员，第二天在手机用微信登录，怎么会员没了？**” 怎么设计既丝滑又绝对不串号？

- **三条绝对铁律**：
  1. **严禁按“相同昵称”自动合并！** 世界上叫“张三”“Alex”的用户有几万个，按昵称合并 = 送号给陌生人！
  2. **严禁按“未验证邮箱”自动合并！** 只有在第三方明确返回 **`email_verified === true`**（且你的业务允许）时，才可提示“检测到该邮箱已注册，请验证原账号密码/短信后一键绑定”，**推荐显式确认合并而非静默吞并！**
  3. **多端绑定必须要求“先登录当前账号 → 在设置页安全中心发起绑定”**：绑定新微信/QQ/Google 前，先查 `user_identities` 该 `provider_uid` 是否已被别人占用——**若已被占用，提示“该微信已绑定其他账号，请先解绑或走人工申诉合并”，绝不直接抢绑！**
- **防锁定底线**：用户在安全中心**解绑**某个登录方式时，**必须校验至少还保留 1 个有效登录方式**（如手机/邮箱/其他第三方），否则用户把自己锁死在门外。

### 第 21 课 `【进阶精通】` 多端统一登录适配器架构（策略模式告别 500 行 `if-else`）
像支付网关一样，给所有登录渠道抽一个干净的 `OAuthProvider` 接口：

```text
OAuthProvider
  ├── buildAuthUrl(state, codeChallenge, redirectUri)   // 生成带防伪参数的跳转地址
  ├── exchangeAndVerify(payload)                        // 用 code/id_token 换取并验真！
  │     └── 统一返回：{ provider, providerUid, unionId, appScope, email, emailVerified, nickname, avatar }
  └── (可扩展) AppleProvider / GoogleProvider / WeChatOpenProvider / WeChatMiniProvider / QQProvider
```

- **统一后置登录函数 `completeLogin(identity)`**：
  1. 在数据库事务内按 `(provider, app_scope, provider_uid)` 或已有的 `union_id` 查找 `user_identities`；
  2. 命中 → 查 `users`（若状态 `BANNED` / `DELETED` 则拒绝登录并友好提示）；
  3. 未命中 → 自动创建新 `users` + `user_identities` 记录（注意捕获唯一键冲突 `Duplicate Key` 防用户连点两次建出双号）；
  4. 签发自家 **`HttpOnly` Session 或 `Access Token + Refresh Token`**，记录登录审计日志（时间、IP、设备、渠道，方便用户查看“近期登录设备”并一键踢下线！）。

### 第 22 课 `【核心必学】` 隐私合规与 App 商店上架 3 大红线（不做好必被拒审！）
1. **苹果 iOS App Store `Guideline 4.8`（必踩红线！）**：
   - 如果你的 iOS App 集成了 **Google、微信或 QQ 登录**（且主要用于创建/登录自家账号），提交审核时苹果通常强制要求你 **同步提供 Sign in with Apple（苹果登录）**（或符合规定的同等隐私保护登录方案）。
2. **国内 App 隐私弹窗红线（工信部 & 华米 OV 商店严查！）**：
   - 用户首次打开 App **点击“同意隐私政策”之前，绝对禁止初始化微信 OpenSDK、QQ SDK、获取设备 IMEI/OAID 或静默联网上报！** 必须在用户点完同意后再调用初始化方法；
   - 登录按钮下方必须清晰放置 **《用户协议》与《隐私政策》勾选确认**（不要默认替用户悄悄勾上并隐瞒）。
3. **强制支持“账号注销（Delete Account）”**：
   - 无论是 Apple App Store、Google Play 还是国内各大应用商店，**只要 App 支持注册/登录账号，就必须提供明显、可自助完成（不设人工刁难）的账号注销入口**！注销时不仅要清理 `users` / `user_identities` 与所有活跃 Token，还要按协议撤销对应第三方授权（如 Apple 需调用 revoke 接口）。

## 阶段六：上线验收与进阶总表（第 23–24 课）

### 第 23 课 `【进阶精通】` 上线前 12 条验收清单 & 面试高频 6 问
**12 条登录上线验收清单（缺 1 条不准发布）：**
1. PC 网页 Google（GIS）、微信扫码、QQ 跳转各自完整走通注册 + 二次登录；
2. 移动端（Android/iOS/小程序/H5 按需）各自在**正式 Release 签名包**上实测登录（不只测 Debug）；
3. 篡改回调 URL 的 `state` 参数，确认后端 **403 拒收**（CSRF 拦截生效）；
4. 重复提交同一条 `code`，确认第二次被拦截不报错崩溃；
5. 伪造/过期/别家 `aud` 的 Google `id_token`，确认后端全部拒绝；
6. 用未经验证的 `email` 或相同昵称登录，确认**不会**自动串号合并进老用户；
7. 微信小程序抓包确认响应中 **绝对没有 `session_key`**；
8. 模拟双端同时点击同一微信号首次登录，确认唯一键生效**只建 1 个用户**；
9. 测试“取消授权 / 拒绝登录”分支，确认页面友好提示且**不死循环跳转**；
10. 安全中心测试“绑定已占用账号拒绑 + 解绑最后 1 个登录方式拦截”；
11. 测试账号注销 + 登出后旧 `Refresh Token` 立即失效；
12. 确认代码库、前端打包产物和 APK/IPA 反编译字符串中 **零 `Client Secret` / `AppSecret` / `AppKey`**。

**面试高频 6 问：**
1. *OAuth 2.0 和 OIDC 有什么区别？Google 登录用到了哪一层？*（OAuth 2.0 管授权拿资源，OIDC 在其上增加了带签名的 `ID Token` 管身份认证）
2. *微信和 QQ 里的 `OpenID` 和 `UnionID` 分别怎么用？*（单应用用 `OpenID`，跨网站/App/小程序打通同一用户必须靠同主体下的 `UnionID`）
3. *为什么绝对不能信前端直接传来的 `openid` 或解码后的 Google `email`？*（可被抓包任意篡改冒充任何人，必须由后端用 `code` 换或验签官方 `ID Token`）
4. *OAuth 登录回调里的 `state` 和 `PKCE` 各自防什么攻击？*（`state` 防 CSRF 登录劫持，`PKCE` 防授权码 `code` 在半路被拦截盗用）
5. *浏览器里登录态放 `HttpOnly Cookie` 还是 `localStorage`？*（优先 `HttpOnly + Secure + SameSite` Cookie，避免 XSS 一行 JS 偷走长期 Token）
6. *用户先用微信后用 Google 登录，怎么设计账号绑定既不丢资产也不串号？*（`users` + `user_identities` 双表解耦；严禁按昵称/未验证邮箱自动合并；通过已验证凭证或登录态内安全中心显式绑定）

### 第 24 课 `【核心必学】` 登录系统「零基础 → 精通」五级进阶总表

| 阶段 | 核心里程碑 | 验收动作 |
| :--- | :--- | :--- |
| **① 零基础** | 分清 AuthN/AuthZ，理解 Session/JWT/OAuth 2.0/OIDC 四种底座 | 画出 `users` + `user_identities` 解耦双表结构 |
| **② 入门** | 做好安全密码（Argon2id/bcrypt）与防刷短信登录，跑通本地单渠道登录 | 在本地用 `state` + 后端验签跑通 Google GIS 或 QQ 测试回调 |
| **③ 进阶** | 打通微信全端（PC 扫码 / H5 / 小程序 `wx.login` / App）与 QQ 互联 `unionid=1` | 掌握 `OpenID` vs `UnionID`、JSONP 解析、Android `<queries>` 与 iOS Universal Links |
| **④ 深入** | 做好多端统一 `OAuthProvider` 适配器、防串号绑定合并、Token 轮换与踢下线 | 通过 12 条登录安全验收单（含 Release 签名实测与零密钥泄漏扫描） |
| **⑤ 精通** | 满足全球与国内双重合规（iOS Guideline 4.8 Apple 登录、隐私弹窗前禁初始化、自助注销） | 长期运营零撞库、零串号、零短信盗刷、一次通过苹果/Google/华米 OV 审核 |

## 附录

### 附录 A Google / 微信 / QQ 登录核心端点与差异速查表

| 对比维度 | **Google 登录（OIDC）** | **微信登录（开放/公众平台）** | **QQ 登录（QQ 互联）** |
| :--- | :--- | :--- | :--- |
| 核心协议 | OAuth 2.0 + **OIDC（`ID Token`）** | OAuth 2.0 授权码 / `code2Session` | OAuth 2.0 授权码 |
| 全局唯一用户主键 | **`sub`**（永不变；非邮箱） | 跨端 **`unionid`** / 单端 `openid` | 跨端 **`unionid`**（需申请）/ 单端 `openid` |
| PC 网站方案 | **GIS 按钮 / One Tap** | `qrconnect` 跳转或 `wxLogin.js` 内嵌扫码 | `graph.qq.com/oauth2.0/authorize`（**禁 iframe**） |
| 移动端方案 | Android **Credential Manager** / iOS SDK | OpenSDK（App）/ `wx.login`（小程序） | 官方 Android / iOS / 鸿蒙 SDK |
| 后端核心验真动作 | 官方库验证 JWKS 签名、`iss`、`aud`、`exp` | 后端用 `code` + `AppSecret` 调官方换身份 | 后端用 `code` + `AppKey` 换 token 再调 `/me?unionid=1&fmt=json` |
| 高频大坑 | `Testing` 仅限 100 人、Release SHA-1 漏配、大陆网络可达性 | 晚绑开放平台、`session_key` 外泄、iOS Universal Links | 漏加 `fmt=json` 返回 JSONP、Android 11+ 漏 `<queries>`、域名未备案 |

### 附录 B 高频自测 4 问

<details>
<summary>1. 小程序里 `wx.login()` 拿到 `code` 后，后端换回的 `session_key` 可以直接返回给前端存起来吗？</summary>
**绝对不行！** `session_key` 是微信与你后端之间的对称加密会话密钥，暴露给前端会导致敏感数据校验与签名被伪造。正确做法是只在后端缓存（绑定自家登录态或加密存储），发给前端的只有你自己系统生成的 Session/JWT。
</details>

<details>
<summary>2. 为什么 Google 登录一定要拿 `sub` 当 `provider_uid`，不能直接拿 `email` 当唯一主键？</summary>
因为用户**可以更换 Google 邮箱地址或注销后重新注册**，而 **`sub`** 是 Google 为该账号分配的全球唯一、永久不变的身份标识；同时若 `email_verified` 为 `false`，贸然按邮箱合并用户会导致严重冒充串号。
</details>

<details>
<summary>3. QQ 互联调 `/oauth2.0/me` 接口直接 `JSON.parse()` 报错 `Unexpected token 'c'` 是怎么回事？</summary>
因为 QQ 接口默认返回 **JSONP 包装文本** `callback( {"client_id":"...","openid":"..."} );`！最优雅的解法是在请求参数里加上 **`&fmt=json`**，同时在解析层做好 `callback(...)` 剥离兜底。
</details>

<details>
<summary>4. 我只在 iOS App 里放了“Google 登录 / 微信登录”没放苹果登录，能过 App Store 审核吗？</summary>
**极大概率会被打回！** 根据苹果 **App Store Guideline 4.8**，当 App 提供主流第三方社交登录来创建或管理自家主账号时，通常必须同步提供 **Sign in with Apple**（或满足苹果条件的同等隐私保护登录方案）。另外也别忘了提供自助账号注销入口。
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. **双表解耦从第一天就定死（`users` + `user_identities`）**：无论今天先接密码还是先接微信，绝不在 `users` 塞渠道字段；跨端早点绑好开放平台拿 `UnionID`，Google 一律用 `sub` 做主键。
2. **验真永远放后端 + 密钥永远不进客户端**：前端只准交“一次性 `code` 或未改动的签名 `ID Token`”，后端亲自验签/`code2Session`/查 `/me?unionid=1&fmt=json` 再签发自家 `HttpOnly Cookie` 或双 Token。
3. **上线前必测正式签名包与合规 3 件套**：Release SHA-1（Android）、Universal Links（iOS）、隐私同意前禁初始化 SDK、iOS `Guideline 4.8` Apple 登录、自助账号注销——这 5 样提前检查能省下至少 3 轮拒审。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：`AppSecret` / `AppKey` 打进前端 JS 或 APK 被反编译盗刷、忘了验 `state` 遭 CSRF 登录劫持、把 `session_key` 下发前端、按昵称或未验证邮箱自动合并导致客户串号看到别人订单、短信接口没限流一夜烧光几千块、iOS 漏接 Sign in with Apple 被拒审。排查顺序：① 发现密钥泄露立刻去对应开放平台**轮换重置 Secret/Key** 并吊销受影响会话；② 疑似串号立刻暂停自动合并逻辑、用审计日志定位受影响 `user_identities` 人工拆分修复；③ 短信遭刷立刻拉高风控限流并临时开启强制图形验证码。

### 三、随身工具箱与老手组合口诀
- 官方入口：[Google OIDC 文档](https://developers.google.com/identity/protocols/OpenIDConnect) · [微信开放平台](https://open.weixin.qq.com/) · [QQ 互联官网](https://connect.qq.com/)
- 关联课程：[《服务端认证授权与身份安全》](../auth-security-iam-course/服务端认证授权与身份安全_Session_JWT_OAuth21_OIDC_RBAC教程.html) + [《App 与 PC 软件上架实战》](../app-pc-store-publishing-course/App与PC软件上架发布全流程实战_GooglePlay_AppStore_华米OV_Win_macOS教程.html) + [《微信支付与支付宝支付全端接入实战》](../wechat-alipay-payment-course/微信支付与支付宝支付全端接入实战_手机端_电脑端_验签_退款与对账教程.html)

> **组合用法口诀**：双表解耦存身份 → state/PKCE 防劫持 → 后端验签换令牌 → UnionID/sub 定唯一 → 合规注销稳上架。

<!-- WIDGET:social_login_lab -->


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`OAuth`** | Open Authorization | 第三方授权协议（如微信/GitHub 登录而不交出密码） |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`OIDC`** | OpenID Connect | 在 OAuth 2.0 之上提供身份认证的现代登录协议 |
| **`JWT`** | JSON Web Token | 带签名防篡改的电子通行证，常保存登录态 |
| **`CSRF`** | Cross-Site Request Forgery | 跨站请求伪造：坏网站借已登录浏览器偷发请求 |
| **`PKCE`** | Proof Key for Code Exchange | 给手机端/前端 OAuth 登录加的一次一密防拦截保护 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`MD5`** | Message-Digest Algorithm 5 | 老旧指纹算法，易碰撞伪造，禁用于密码或安全签名 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
