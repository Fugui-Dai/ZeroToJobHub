# 服务端认证授权与身份安全：Session / JWT / OAuth 2.1 / OIDC / RBAC / Passkey

> **官方权威文档直链**（适配基线：`OAuth 2.1 draft · OIDC Core · RFC 7519/7636 · OWASP ASVS / Cheat Sheet` · 核验 `2026-12`）：[OWASP 认证备忘录](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) · [OAuth 2.1 规范官网](https://oauth.net/2.1/) · [OpenID Connect 官网](https://openid.net/developers/how-openid-connect-works/) · [WebAuthn / Passkey 指南](https://webauthn.guide/) · [JWT.io 调试规范](https://jwt.io/introduction)
> *安全红线：本课所有示例仅用于防御性架构设计与合规授权系统；绝不自研加密算法，密码必须用 `Argon2id` / `bcrypt`，生产密钥必须由 KMS / 环境变量注入！*

> **前置知识与本课定位**：请先完成 [《服务端零基础导论》](../backend-zero-to-first-api/服务端开发零基础入门导论_从请求到上线第一个API教程.html) 与 [《现代 API 架构》](../api-grpc-graphql-course/现代API架构与跨语言通信_REST_gRPC_GraphQL_WebSocket教程.html)。**登录、鉴权、权限和防越权** 是所有后端系统的生命线——也是面试与线上事故的高发区！

## 阶段一：认证基础与密码存储铁律（第 1–5 课）

### 第 1 课 `【核心必学】` 区分 `AuthN`（认证）与 `AuthZ`（授权）与审计（Accounting）
安全系统永远围绕“**3A**”构建，混为一谈就会写出 401/403 乱飞甚至漏鉴权的漏洞：
- **`AuthN`（认证 — 你是谁？）**：密码、短信、Passkey、Google/微信/QQ 登录 → 未登录或凭据无效一律返回 **`401 Unauthorized`**；
- **`AuthZ`（授权 — 你能干什么？）**：普通用户能不能删商品、能不能偷看订单 `101`？ → 已登录但没权限一律返回 **`403 Forbidden`**；
- **`Accounting`（审计 — 你干了什么？）**：谁在何时从哪个 IP 导出了客户表或改了角色？必须写入不可篡改审计日志，出事才能查证！

### 第 2 课 `【核心必学】` 密码存储红线：为什么绝不能用 `MD5 / SHA-256`？
- **明文 / 可逆加密（AES）**：一旦拖库或密钥泄露，全站百万用户密码瞬间裸奔（连带撞库用户在别家网站的银行/邮箱！）；
- **普通快哈希（MD5 / SHA-1 / SHA-256）**：它们当初就是为了“算得越快越好”设计的！现代高端 GPU 每秒能算出上百亿次 MD5/SHA-256，配合彩虹表与社工字典，6–8 位密码几秒钟全破！
- **唯一正道（抗 GPU 慢哈希 + 每用户独立随机盐 Salt）**：首选 **`Argon2id`**（OWASP 2026 头号推荐，同时抗 GPU 算力与定制硬件内存攻击！），其次 **`bcrypt`**（cost ≥ `10–12`）或 **`scrypt`**。

### 第 3 课 `【核心必学】` 防暴力破解、防枚举与登录速率限制
- **双维度限流 + 指数退避**：不要只按“账号”锁死（黑客故意输错 5 次老板密码就能把全公司锁在门外做 DoS 攻击！），应综合 **`IP + 账号 + 设备指纹`** 分层限流并在连续失败后插入指数退避等待/行为验证码；
- **防用户枚举**：无论“手机号未注册”还是“密码输错”，登录与找回密码接口 **统一返回模糊提示**（“账号或密码错误” / “若该邮箱已注册，重置邮件已发送”），不给黑客免费提供“真实账号筛查器”！

### 第 4 课 `【核心必学】` 交互式选型器：Session vs JWT vs OAuth 2.1 怎么选？
写第一行鉴权代码前别盲目跟风吹 JWT——点下方模拟器按你的终端类型与“踢人下线”需求一键选型：

<!-- WIDGET:auth_flow_lab -->

### 第 5 课 `【核心必学】` 浏览器安全三属性：`HttpOnly`、`Secure`、`SameSite`
只要你用 Cookie 存登录态，这 3 个属性缺一个就少一层防弹衣：
- **`HttpOnly`**：禁止前端 JS（`document.cookie`）读取 Cookie → 即使页面不小心混入 XSS 漏洞，攻击脚本也偷不走会话 ID！
- **`Secure`**：浏览器仅在 **`HTTPS`** 加密连接下携带 Cookie，彻底杜绝咖啡馆明文 Wi-Fi 嗅探劫持；
- **`SameSite=Lax`（高敏银行/后台用 `Strict`）**：浏览器自动阻止跨站表单提交附带 Cookie，直接掐断绝大多数 **CSRF（跨站请求伪造）** 攻击！状态修改接口再叠加 CSRF Token / 自定义 Header 校验就是双保险。

## 阶段二：Cookie/Session 与 JWT 的真实取舍（第 6–10 课）

### 第 6 课 `【核心必学】` 服务端 Session + Redis 架构（其实远比你以为的好用！）
很多初学者被“无状态微服务”概念洗脑，觉得用 Session 很土——其实在 **PC 网站、SaaS 管理后台、电商主站** 里，**`HttpOnly Cookie + Redis Session`** 至今是最省心、最安全的主流方案：
- 浏览器只拿一个 **无任何业务含义的高熵随机字符串 `sid`**（≥ 128 位），真正的 `user_id / role / tenant_id` 全躺在后端 Redis；
- **降维打击级优势**：客户手机丢了要“**立即踢人下线**”或管理员改权限“**全端即时生效**”，只需 `DEL sess:xxx` **1 毫秒搞定**，完全不用等 JWT 熬到自然过期！

### 第 7 课 `【核心必学】` JWT 结构拆解：Base64 不是加密！
JWT 由点号分隔的三段组成：**`Header.Payload.Signature`**。
- **Header**：算法类型（如 `{"alg":"RS256","typ":"JWT"}`）；
- **Payload**：公开声明（`sub`, `iat`, `exp`, `iss`, `aud`）——**只是 Base64URL 编码，任何人复制粘贴 1 秒解码全看光！绝对禁止往里塞密码、手机号、身份证、银行卡号！**
- **Signature**：服务端私钥签出的防伪印章。**三大必查验签坑**：① **白名单锁死 `alg`**（拒收 `alg: none` 与 RS256→HS256 算法混淆伪造！）；② 必验 **`iss`（签发方）与 `aud`（受众）**；③ 必验 **`exp / nbf` 过期时间**！

### 第 8 课 `【核心必学】` Access Token + Refresh Token 轮换（Rotation）与吊销
用 JWT 既想要高性能又想要能吊销踢人？工业标准是 **双令牌机制**：
1. **`Access Token`（短命，5–15 分钟）**：每次请求携带，网关无状态毫秒验签；
2. **`Refresh Token`（长命，7–30 天）**：只存数据库/Redis 的 **SHA-256 哈希值**！每次换新 Access Token 时 **同时签发全新 Refresh Token 并把旧的标记为已使用/作废（Rotation 轮换！）**；
3. **重放泄密自爆警报**：如果某天一个已经作废的旧 Refresh Token 突然又被拿来刷令牌，说明**令牌极可能已被黑客偷走** → **立即吊销整个登录会话链（Token Family）并强制该设备重新登录！**

### 第 9 课 `【核心必学】` 多端登录与设备会话管理设计
正规互联网产品在「设置 → 安全中心」都会展示“当前已登录设备”：建一张 **`user_sessions`** 表，存 `session_id`、`user_id`、`device_name`（解析 UA 如 Chrome / iPhone 16）、`last_ip`、`refresh_hash`、`created_at`、`expires_at`、`revoked_at`。
- 既能轻松实现 **“一键踢出某台陌生设备”** 与 **“修改密码后自动失效所有其他设备”**，还能按业务需要限制“同一 VIP 账号最多同时在线 3 台设备”。

### 第 10 课 `【核心必学】` 常见 JWT 存 `localStorage` 的真相
不少前端教程图省事直接 `localStorage.setItem('token', jwt)`，每次请求放 `Authorization: Bearer ...` 头。虽然天然避开了 CSRF，但它面临 **一击致命的 XSS 风险**：只要你的页面任意一个第三方统计/评论插件存在 XSS 漏洞，攻击者一行 JS `localStorage.getItem('token')` 就能把所有在线用户的长期令牌打包偷回黑客服务器！
- **更稳做法**：Web 端优先 **`HttpOnly + Secure + SameSite=Lax` Cookie**（配合短命 `Access Token` 放内存变量）；若必须使用移动端原生 App，则存进系统硬件加密保险箱（iOS **`Keychain`** / Android **`EncryptedSharedPreferences` / Keystore**）！

<details>
<summary>自测：为什么 JWT 被很多人误用后“想踢某个恶意用户下线”却做不到？</summary>
因为纯无状态 JWT 在过期时间 exp 到达前，所有服务端只要验签合法就会放行。解决正道是：短 TTL Access Token（5-15 分钟）+ 可吊销 Refresh Token（服务端存储），或在网关层配合轻量黑名单/用户 token_version 版本号。
</details>

## 阶段三：OAuth 2.1、OIDC、SSO 与微信/GitHub 扫码登录（第 11–16 课）

### 第 11 课 `【核心必学】` 3 分钟分清 OAuth 2.1（授权）与 OIDC（认证）
- **`OAuth 2.1`（授权 — 发门禁卡）**：解决“你允许第三方 App 读取你的 GitHub 仓库或 Google 日历，但不把密码交给它”。注意：**OAuth 2.1 已明确废除了不安全的 Implicit 隐式模式与密码模式（ROPC）**，统一强制授权码 + `PKCE`！
- **`OIDC`（OpenID Connect — 发身份证）**：建在 OAuth 2.1 之上，额外多返回一张权威签名的 **`id_token`（JWT）**，精准回答“你是谁”，实现 Google / Apple / 企业微信单点登录！
- **全端接入实操**：完整 Google / 微信 / QQ 登录代码与踩坑详见配套专课 [《全端登录与第三方授权实战》](../auth-social-login-course/全端登录与第三方授权实战_账号密码_Google_微信_QQ登录教程.html)！

### 第 12 课 `【核心必学】` 授权码模式 + `PKCE` 全流程（前后端/App/CLI 通用标准）
1. 客户端生成高强度随机 **`code_verifier`**（43–128 字符），算出 **`code_challenge = BASE64URL(SHA256(code_verifier))`**，并生成防 CSRF 随机 **`state`** 存本地会话；
2. 跳转授权页 `/authorize?...&code_challenge=...&code_challenge_method=S256&state=...`；
3. 用户点击同意 → 回调 `?code=xxx&state=yyy`；
4. **先核对 `state` 一致（防 CSRF 登录劫持！）**，再用 **`code + code_verifier`（+ 机密客户端 `client_secret`）** 走后端 HTTPS 换取 `access_token / id_token`；
5. **白名单铁律**：`redirect_uri` 必须做 **字符串精确匹配**，绝不允许通配符或开放重定向漏洞！

### 第 13 课 `【核心必学】` 企业级 SSO（单点登录）：OIDC / SAML 2.0 概念与选型
公司内部有 OA、Jira、GitLab、CRM、Grafana 10 个系统，员工总不能记 10 套密码、离职时管理员还要手动逐个封 10 个号！
- **SSO（Single Sign-On）**：统一接入一个身份中心（IdP）——**新项目一律首选 `OIDC`**（轻量 JSON/JWT、对移动端和 SPA 极友好）；对接老牌海外大厂（Salesforce/Workday）时才会碰到基于 XML 断言的 **`SAML 2.0`**。开源自建首选 **`Keycloak`** 或 **`Authentik`**！

### 第 14 课 `【核心必学】` 微信/飞书/GitHub 第三方登录对接与账号绑定坑
**绝对不要在 `users` 表里塞 `wechat_openid / github_id / google_id`！**
- 建独立绑定表 **`user_identities(user_id, provider, app_scope, provider_uid, union_id, email_verified)`** + 唯一索引 `(provider, app_scope, provider_uid)`；
- **防串号生死线**：微信/QQ 跨多端打通务必用同开放平台主体下的 **`unionid`**（而非单应用 `openid`）；**绝不要仅凭“相同昵称”或“第三方未验证的邮箱 `email_verified=false`”自动合并进已有老账号！**

### 第 15 课 `【核心必学】` 服务间调用认证（M2M）：Client Credentials、API Key 与 mTLS
机器调机器没有“用户点同意”，按安全等级 3 选 1：
- **对外开放平台 `API Key`**：带清晰前缀（如 `sk_live_...` 方便扫描器防误提交 Git！），**数据库只存 SHA-256 哈希**（明文只在创建那一刻展示 1 次！），附带最小权限 `Scope`、有效期与一键轮换；
- **微服务 / Partner 后端**：走 OAuth **`client_credentials`** 模式换短期令牌；
- **金融 / 零信任内网核心服务**：直接上 **`mTLS`（双向 TLS 证书认证）**，连伪造 HTTP 头都没机会进入业务层！

### 第 16 课 `【核心必学】` 零信任、CORS 白名单与 SSRF / CSRF 防御闭环
- **CORS（跨域）配置坑**：后端需要带 Cookie（`Access-Control-Allow-Credentials: true`）时，**`Allow-Origin` 绝不能设为 `*`！** 更不能盲目把请求头里的 `Origin` 原样反射回去（等于向全世界恶意网站敞开大门！），必须走严格域名白名单匹配；
- **SSRF 与重放防御**：后端凡是按用户 URL 抓取头像/文件/Webhook，必先解析 DNS 并封禁内网 IP 与云元数据 **`169.254.169.254`**；高敏签名接口叠加 `timestamp（±5min） + nonce` 防抓包重放！

## 阶段四：权限模型设计：RBAC、ABAC、ReBAC 与多租户（第 17–21 课）

### 第 17 课 `【核心必学】` RBAC 标准五表设计（绝不要把角色写死成 `if role == "admin"`！）
新手写 `if (user.role === 'admin' || user.role === 'manager')`，半年后公司多出“财务只读实习生”“华南区督导”，全站 300 处 `if` 改到吐血！
- **经典五表**：`users` ↔ `user_roles` ↔ `roles` ↔ `role_permissions` ↔ `permissions`（原子权限点粒度如 `order:read`、`order:export`、`order:refund`）；
- **核心铁律**：业务代码永远只校验 **`hasPermission('order:refund')`**，绝不写死角色名！未来自由拼装任何新岗位只需后台勾勾权限点，**零改代码零发版！**

### 第 18 课 `【核心必学】` 头号越权漏洞 IDOR / BOLA（水平越权） 根治法
用户 A 合法登录后，打开浏览器 F12 把 `/api/orders/101` 悄悄改成 `/api/orders/102`，后端只查 `SELECT * FROM orders WHERE id = 102` 就兴高采烈吐出了陌生人 B 的姓名、住址和订单金额！**这就是 OWASP API 安全常年霸榜第一的 `BOLA / IDOR`！**
- **根治三板斧**：① **每一条查/改/删 SQL 强制带上归属条件** `WHERE id = ? AND tenant_id = ? AND user_id = ?`；② 高敏多租户系统在 PostgreSQL 启用 **RLS（Row-Level Security 行级安全策略）** 做到漏写 WHERE 也绝不串数；③ CI 自动化必写一条“拿用户 B Token 请求用户 A 资源必须返回 `403/404`”的越权测试！

### 第 19 课 `【核心必学】` ABAC（属性权限）与 ReBAC（关系权限）何时上？
别一上来过度设计！按业务演进顺滑升级：
- **ABAC（基于属性）**：规则变成“仅 **工作时间 9–18 点**、**同部门经理**、且 **报销金额 < 5 万** 才准审批”——靠静态 RBAC 角色组合会爆炸，此时引入策略引擎 **`OPA (Rego)`** 或 **`Casbin`**！
- **ReBAC（基于关系）**：类似 Google Docs / 飞书文档“文件夹共享给研发组，子文档自动继承查看/编辑权，但单篇可撤回”——参考 Google Zanzibar 思想，引入 **`OpenFGA`** 或 **`SpiceDB`** 建关系图谱！

### 第 20 课 `【核心必学】` SaaS 多租户数据隔离 3 方案对比
| 方案 | 隔离强度 | 运维/硬件成本 | 最适合场景 |
| :--- | :--- | :--- | :--- |
| **共享库共享表（`tenant_id` 列）** | 逻辑隔离（防漏写靠拦截器/RLS！） | **最低** | 90% 初创与成长型 SaaS |
| **共享库独立 Schema** | 较强（逻辑命名空间隔开） | 中（DDL 迁移需批量跑） | 百级中型 B 端企业客户 |
| **独立数据库实例** | **物理强隔离** | 最高 | 银行、政企、合规要求严苛的 VIP 大客户 |

### 第 21 课 `【核心必学】` 权限变更实时生效与前端按钮隐藏的真相
**永远记住：前端隐藏/禁用按钮仅仅是 UI 体验优化，安全度为 `0`！** 任何懂一点点抓包工具的人都能绕过页面直接 `curl -X DELETE /api/users/42`！
- **真正防线**：所有权限校验必须收口在 **后端接口层 + 数据层归属过滤** 双重守门；同时把用户权限集合缓存到 Redis 时设好版本号/Pub-Sub 失效机制——管理员一点“撤回权限”，下一秒请求立刻拦截！

## 阶段五：无密码时代与安全审计落地（第 22–24 课）

### 第 22 课 `【核心必学】` MFA（TOTP 动态码 / 恢复码）与防钓鱼
给后台管理员与资金敏感账户强制开启 **MFA 多因素认证**：
- 优先使用基于时间的一次性动态码 **`TOTP`（RFC 6238，如 Google/Microsoft Authenticator / 1Password）**；
- 绑定成功瞬间 **必须发放 `8–10` 个一次性随机恢复码（数据库只存哈希！）**——否则管理员换手机没迁移验证器，直接把自己锁死在系统门外！
- **警惕短信 MFA 缺陷**：短信容易遭遇 SIM 卡劫持与中间人转发，高危操作（大额转账、改管理员）尽量上 TOTP 或硬件密钥/Passkey！

### 第 23 课 `【核心必学】` Passkey / WebAuthn：公钥无密码登录真相
Passkey（通行密钥）正在全面替代容易泄露撞库的传统密码：
1. **注册阶段**：用户按一下指纹/Face ID，手机/电脑内置安全芯片本地生成一对 **非对称公私钥**——**私钥永远焊死在设备里不离开硬件**，服务器数据库只存 **`公钥`！**
2. **登录阶段**：服务器发来随机一次性 `challenge`，设备用本地私钥签名发回，服务器拿公钥验签放行！
3. **三大降维优势**：① **彻底防拖库**（黑客就算搬走你整个数据库，手里只有毫无用处的公钥！）；② **天然防钓鱼**（浏览器底层强校验真实域名 `RP ID`，假域名根本不触发签名！）；③ 体验丝滑如解锁手机！

### 第 24 课 `【核心必学】` 认证授权上线安全审计清单（20 条自检）
把这份清单贴在每次大版本发布评审前：
- **密码与会话（1–7）**：`Argon2id`/`bcrypt` 慢哈希 · 防爆破双维限流 · 报错防用户枚举 · 全站 HTTPS + HSTS · Cookie 标 `HttpOnly + Secure + SameSite` · JWT 锁算法白名单并验 `iss/aud/exp` · Refresh Token 轮换与重放吊销整链。
- **OAuth 与 API 安全（8–13）**：授权码强制 `PKCE (S256)` + `state` · `redirect_uri` 精确匹配 · 外部 URL 封禁内网与 `169.254.169.254` 防 SSRF · CORS 禁反射任意 Origin · API Key 仅存哈希 · 生产零硬编码 Secret。
- **权限与审计（14–20）**：校验粒度到权限点（RBAC）而非角色名 · 全量 SQL 带 `tenant_id / user_id` 防 IDOR · 自动化越权单测通过 · 管理员权限变更实时失效缓存 · 高敏账户强开 MFA/Passkey · 关键动作记脱敏审计日志 · 定期轮换签名密钥！

<details>
<summary>自测：为什么只靠“前端隐藏管理员删除按钮”绝不安全？</summary>
前端代码与页面完全运行在用户可控设备中，任何人都能通过 DevTools 或 curl 直接调用 DELETE /api/users/1。所有权限校验必须在后端接口层及数据库查询归属条件中强制执行。
</details>

## 附录 A：常见认证协议与漏洞速查表
| 攻击 | 原理 | 一句话防御 |
| :--- | :--- | :--- |
| **CSRF** | 诱导已登录用户浏览器自动带 Cookie 发请求 | `SameSite=Lax/Strict` + CSRF Token |
| **XSS** | 注入恶意 JS 偷读 `localStorage` / 改页面 | 输出转义 + CSP + `HttpOnly` Cookie |
| **IDOR / BOLA** | 改资源 ID 越权读写他人数据 | SQL 必带 `user_id / tenant_id` 归属校验 |
| **SSRF** | 让后端请求内网云元数据 `169.254.169.254` | URL 解析后校验公网 IP + 禁重定向跳转内网 |
| **Replay** | 抓包重放旧请求 | HTTPS + 短期有效期 + `nonce` 去重 |

## 附录 B：配套实战推荐
- 在 [《企业级安全工程》](../enterprise-secops-course/企业级安全工程与合法防守_SecOps云安全合规教程.html) 中深化 OWASP Top 10 与威胁建模；
- 在 [《商业合同与合规》](../business-law-ip-compliance/商业合同_知识产权与数据劳动合规通识教程.html) 中核对个人信息最小必要与隐私合规要求。

## 附录 C：可直接参考的安全密码哈希与防越权代码（Python）

### 1. 密码哈希正道（`argon2-cffi`）
```python
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()  # 默认 Argon2id，自动生成随机盐！
hashed = ph.hash("user_strong_password_!@#")

try:
    ph.verify(hashed, "user_strong_password_!@#")
    if ph.check_needs_rehash(hashed):
        pass  # 升级成本参数后无感重哈希存回 DB
except VerifyMismatchError:
    raise PermissionError("账号或密码错误")  # 统一提示，防枚举！
```

### 2. 防止 IDOR 水平越权的 SQL 黄金模板
```sql
-- ❌ 危险：只按主键查
SELECT * FROM orders WHERE id = :order_id;
-- ✅ 安全：强制同时校验租户与归属人！
SELECT id, status, amount_cents
FROM orders
WHERE id = :order_id AND tenant_id = :ctx_tenant_id AND user_id = :ctx_user_id;
```

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- **仅作自有系统的防御教学**：下面所有「攻击演示」只在本地内存脚本/你自己的系统里用于理解风险，**严禁对未授权目标做绕过、爆破或未授权测试**。
- 本附录的 **PKCE / JWT alg:none / RBAC IDOR Python 标准库脚本** 本机 Python 3 可实跑；**不是生产级 IAM/OIDC 认证审计**（真实系统还要看非对称签名、JWKS 轮换、时钟、revocation、CORS……）。本课 `需先修`。
- `OAuth 2.1 + PKCE` 的 `S256` 算法是 RFC 7636 标准示例；oidc secret 等以官方最新文档为准。

#### D2 阶梯实验（4 个递进：PKCE → JWT 伪造 → IDOR/提权 → Cookie 对照）

**实验 1（Python 直跑）：OAuth 2.1 + PKCE —— code_verifier → S256 code_challenge**

```python
# auth_lab.py（节选） — 只用标准库 base64/hashlib
import base64, hashlib
def b64u(b: bytes) -> str: return base64.urlsafe_b64encode(b).decode().rstrip("=")  # base64url 无 padding
def sha256(s: str) -> bytes: return hashlib.sha256(s.encode()).digest()
verifier = "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"   # 43–128 字符的随机串（RFC7636 示例）
challenge = b64u(sha256(verifier))
print("verifier 长度:", len(verifier), "(要求 43–128 字符)")
print("code_challenge:", challenge)
print("核验:", b64u(sha256(verifier)) == challenge)          # 授权服务器：回头拿 verifier 重算比 challenge
print("错 verifier 核验:", b64u(sha256(verifier+"x")) == challenge)
```

**预期输出（本机实跑）**：`verifier 长度: 43 (要求 43–128 字符)`；`code_challenge: E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM`；`核验: True`；`错 verifier 核验: False`。
**要点**：先由 App 生成随机 `code_verifier`（42–128 字符），把 `S256` 哈希 `code_challenge` 放授权请求；换 token 时再出示原 `code_verifier`，服务器重算比对。**失败路径**：明文存 `code_verifier` 与 challenge 相等（违背 PKCE）、把 challenge 原样当 verifier 发、用 `plain` 代替 S256 都降低防护。

**实验 2（Python 直跑）：JWT 伪造失败路径 —— `alg:none`、未验签名、过期、弱硬编码密钥**

```python
# JWT 的 header.payload.signature 都是 base64url；下面演示为什么"只读 payload 不验签"会被骗
import base64, json, hmac, hashlib
def b64u_bytes(b): return base64.urlsafe_b64encode(b).decode().rstrip("=")
def b64u_json(o): return b64u_bytes(json.dumps(o,separators=(",",":")).encode())
h = {"alg":"none","typ":"JWT"}; p = {"sub":"u1","role":"admin","exp":9999999999}
tok = b64u_json(h)+"."+b64u_json(p)+"."       # alg:none → 签名部分为空
print("攻击者拼的 alg:none token:", tok)
print("只 decode payload 的角色:", json.loads(base64.urlsafe_b64decode(tok.split(".")[1]+"=="))["role"])
def naive_accept(t):
    hh = json.loads(base64.urlsafe_b64decode(t.split(".")[0]+"=="))
    return hh.get("alg") == "none"             # ✗ 错误：把 alg:none 当合法
print("天真地接受 none:", naive_accept(tok))
def safe_verify(t, secret=b"real-secret"):
    a,b,c = t.split("."); hh=json.loads(base64.urlsafe_b64decode(a+"=="))
    if hh.get("alg") != "HS256": return False    # 只允许白名单算法，绝不允许 none
    payload=json.loads(base64.urlsafe_b64decode(b+"=="))
    if payload.get("exp",0) < 9999999998: return False   # 过期必须拒
    sig=hmac.new(secret,(a+"."+b).encode(),hashlib.sha256).digest()
    return hmac.compare_digest(sig, base64.urlsafe_b64decode(c+"==") if c else b"")
print("安全验证 alg:none:", safe_verify(tok))
```

**预期输出（本机实跑）**：`攻击者拼的 alg:none token: ...`；`只 decode payload 的角色: admin`；`天真地接受 none: True`；**`安全验证 alg:none: False`**。
**失败路径**：① `alg:none` 空签名被接受 → 直接改 `role=admin`；② 不验 `exp` → 过期 token 永久可用；③ 密钥硬编码在代码/短弱（`secret123`）→ 离线爆破后自签合法 token；④ `jwt.decode(..., verify_signature=False)` 只看 payload。**修复**：算法白名单（HS256/RS256）、验签 `compare_digest`、必查 `exp/nbf/aud/iss`、长随机密钥放 KMS、改 key id/轮换、登出黑名单。

**实验 3（sqlite3 直跑）：RBAC 水平越权 IDOR / 垂直提权最小复现与修复**

```python
import sqlite3
c=sqlite3.connect(":memory:"); c.execute("CREATE TABLE notes(id INTEGER PRIMARY KEY, owner TEXT, body TEXT)")
c.executemany("INSERT INTO notes VALUES(?,?,?)", [(1,"alice","alice日记"),(2,"bob","bob秘密")])
print("IDOR 只看id: alice 查 2 →", c.execute("SELECT body FROM notes WHERE id=?", (2,)).fetchone())
print("修复带owner: alice 查 2 →", c.execute("SELECT body FROM notes WHERE id=? AND owner=?", (2,"alice")).fetchone())
```

**预期输出**：`IDOR 只看id: alice 查 2 → ('bob秘密',)`；`修复带owner: alice 查 2 → None`。
**垂直提权对照**：普通用户直接调 `/admin/deleteUser` 没有角色校验=越权；修法：后端每个敏感接口强制 `@require_role("ADMIN")`（不能信前端隐藏按钮）。**失败路径**：只靠前端隐藏菜单（改 URL 就打）；把 `user_id` 从 body 取不校 current；只查 id 不 `AND owner_id = current_user`。**固定套路**：所有对象归属查询 `WHERE id=? AND owner_id=?` + 路由级权限 + 越权集成测试。

**实验 4：Cookie 属性 vs localStorage 风险对照（背表）**

| 存放 | 是否自动随请求带 | XSS 可读 | CSRF 风险 | 正确用法 |
|---|---|---|---|---|
| Cookie `HttpOnly; Secure; SameSite=Lax/Strict` | 是（同域） | **不可**（HttpOnly 挡） | SameSite/CSRF token 防 | 会话/refresh token 首选 |
| localStorage | 否（要 JS 手填 header） | **可被 JS 偷** | 无自动带 | 仅非敏感、短时内存态；**别存 token** |

**失败路径**：把 JWT 放 localStorage → XSS 一行 `localStorage.getItem` 全偷；Cookie 不设 HttpOnly → JS 读；不设 Secure → HTTP 明文带；不设 SameSite → 跨站被带 CSRF。Cookie 要设置 `Secure`、`HttpOnly`、`SameSite=Lax/Strict` 三件套。

#### D3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| 伪造 token 里 role=admin 生效 | 信 `alg:none`/不验签 | 解 header 看 alg；用篡改 token 测 | 算法白名单、verify 签名、拒 none |
| 过期 token 仍能访问 | 没校验 exp | 用 expired token 调接口 | 校验 exp/nbf；时钟容差 ≤60s |
| 同一接口看别人订单 | IDOR：只查 id | 用 A 的 token 改 id 请求 | `WHERE id=? AND owner_id=?`；越权测试 |
| 普通用户能删用户 | 垂直提权：无角色检查 | 用普通 token 调 admin 接口 | 服务端 RBAC `require_role`；别信前端隐藏 |
| XSS 后 token 被盗 | localStorage 存 JWT | Check Application localStorage；XSS 复现 | 换 HttpOnly+Secure+SameSite Cookie |
| PKCE 没防住截码 | 未 S256/verifier 泄漏 | 看授权请求 code_challenge_method | S256 + 随机 verifier 43–128；不重用 code |

#### D4 验收自测题（4 题，先答再看）

<details>
<summary>1. OAuth 2.1 为什么必须 PKCE？code_verifier 和 code_challenge 怎么对上的？</summary>
防授权码被截获后换 token。App 先随机 `code_verifier`（43–128 字符），发授权请求带 `code_challenge = BASE64URL(SHA256(verifier))` 与 method=S256；换 token 时交回原 verifier，服务器重算比对。依据：实验1。
</details>

<details>
<summary>2. 收到 alg:none 的 JWT，安全验证为什么必须拒？还需要验什么？</summary>
alg:none 的 signature 空，谁都能改 payload（如 role=admin），必须只 allowlist algorithm（HS256/RS256），验签 + 校验 exp/nbf/aud/iss + 密钥放 KMS 不硬编码。实验2 安全验证 none: False。
</details>

<details>
<summary>3. 水平越权和垂直提权各举一例并给修法？</summary>
水平 IDOR：A 用 `/notes/2` 看 B 的 → SQL 加 `AND owner_id=当前用户`；垂直：普通用户调 `/admin/delete` → 后端 `@require_role('ADMIN')` 角色校验（不能只信前端隐藏）。
</details>

<details>
<summary>4. 会话 token 放 Cookie 还是 localStorage？三种 Cookie 属性各防什么？</summary>
首选 Cookie：`HttpOnly` 防 JS/XSS 读；`Secure` 只在 HTTPS 发；`SameSite=Lax/Strict` 防跨站 CSRF。localStorage 会被 XSS 一行偷走；若用它就别放长期 token。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 普通 Web 管理后台优先用 **`HttpOnly; Secure; SameSite=Lax` Cookie + Redis Session**，别迷信把长效 JWT 放 `localStorage`（一个 XSS 就全偷走！）。
2. 防水平越权（IDOR/BOLA）不是靠前端藏按钮！**每一条详情/修改/删除 SQL 必须带 `AND tenant_id = ? AND user_id = ?`**，并写一个「用户 B 读用户 A 订单必须 404/403」的自动化测试！
3. JWT 验签强制**白名单锁死算法**并校验 `iss / aud / exp`，Payload 里绝不塞密码、手机号和身份证号。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：JWT 没验签名或塞了敏感信息、只做“登录校验”漏做“越权校验（IDOR）导致改 URL ID 看光别人订单”、密码用 MD5 裸哈希。救火顺序：① 所有按 ID 读写接口必验 `resource.owner_id == current_user`；② 密码立刻升级 `Argon2id`/`bcrypt`；③ JWT 设短过期 + 服务端可吊销 Refresh/Session。

### 三、随身工具箱与老手组合口诀
- jwt.io（本地离线解码核对 Header/Payload/过期时间，绝别贴生产密钥！）
- Keycloak / Casbin / OPA（成熟开源身份中心与细粒度权限策略引擎）
- OWASP ASVS 清单（上线前逐条打钩核验认证授权防线）

> **组合用法口诀**：登录认证选成熟标准（OIDC/OAuth 2.1 + PKCE）绝不自研加密协议 → Cookie 必挂 `HttpOnly + Secure + SameSite` → 敏感动作强二次验证。
