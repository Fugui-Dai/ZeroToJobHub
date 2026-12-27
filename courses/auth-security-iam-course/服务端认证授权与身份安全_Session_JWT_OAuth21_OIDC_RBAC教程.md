# 服务端认证授权与身份安全：Session / JWT / OAuth 2.1 / OIDC / RBAC / Passkey

> **官方权威文档直链**（适配基线：`OAuth 2.1 draft · OIDC Core · RFC 7519/7636 · OWASP ASVS / Cheat Sheet` · 核验 `2026-12`）：[OWASP 认证备忘录](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) · [OAuth 2.1 规范官网](https://oauth.net/2.1/) · [OpenID Connect 官网](https://openid.net/developers/how-openid-connect-works/) · [WebAuthn / Passkey 指南](https://webauthn.guide/) · [JWT.io 调试规范](https://jwt.io/introduction)
> *安全红线：本课所有示例仅用于防御性架构设计与合规授权系统；绝不自研加密算法，密码必须用 `Argon2id` / `bcrypt`，生产密钥必须由 KMS / 环境变量注入！*

> **前置知识与本课定位**：请先完成 [《服务端零基础导论》](../backend-zero-to-first-api/服务端开发零基础入门导论_从请求到上线第一个API教程.html) 与 [《现代 API 架构》](../api-grpc-graphql-course/现代API架构与跨语言通信_REST_gRPC_GraphQL_WebSocket教程.html)。**登录、鉴权、权限和防越权** 是所有后端系统的生命线——也是面试与线上事故的高发区！

## 阶段一：认证基础与密码存储铁律（第 1–5 课）

### 第 1 课 `【核心必学】` 区分 `AuthN`（认证）与 `AuthZ`（授权）与审计（Accounting）
- **AuthN（你是谁）**：密码、短信、OAuth、Passkey → 失败返回 **`401 Unauthorized`**。
- **AuthZ（你能干什么）**：能不能看订单 101？能不能点删除用户？→ 失败返回 **`403 Forbidden`**。
- **审计（干了什么）**：谁在何时从哪个 IP 改了权限/导出了数据？必须记录不可篡改日志。

### 第 2 课 `【核心必学】` 密码存储红线：为什么绝不能用 `MD5 / SHA-256`？
- **明文 / 可逆加密（AES）**：拖库即团灭！
- **普通快哈希（MD5 / SHA-256）**：现代 GPU 每秒可算出百亿次，彩虹表+暴力破解秒破！
- **正确姿势**：使用**抗 GPU 慢哈希 + 随机每用户盐（Salt）**：首选 **`Argon2id`**（OWASP 首推），其次 **`bcrypt`**（cost ≥ 10–12）或 `scrypt`。

### 第 3 课 `【核心必学】` 防暴力破解、防枚举与登录速率限制
- 同一 IP + 同一账号双维度限流 + 指数退避锁定（别只锁账号，否则攻击者能恶意锁死老板账号！）。
- 登录失败统一提示 **“账号或密码错误”**，绝不要区分“用户不存在”还是“密码错误”（防撞库枚举）。

### 第 4 课 `【核心必学】` 交互式选型器：Session vs JWT vs OAuth 2.1 怎么选？
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `auth_flow_lab`。

### 第 5 课 `【核心必学】` 浏览器安全三属性：`HttpOnly`、`Secure`、`SameSite`
- **`HttpOnly`**：JS（`document.cookie`）读不到 → 极大降低 XSS 偷 Cookie 风险！
- **`Secure`**：只允许通过 HTTPS 发送，防明文抓包。
- **`SameSite=Lax`（或严格场景 `Strict`）**：浏览器自动拦截大部分跨站 CSRF 攻击；状态修改接口（`POST/PUT/DELETE`）配合 CSRF Token 或自定义头双重加固。

## 阶段二：Cookie/Session 与 JWT 的真实取舍（第 6–10 课）

### 第 6 课 `【核心必学】` 服务端 Session + Redis 架构（其实远比你以为的好用！）
浏览器只拿一个**无意义的随机高熵 ID（`sid`）**，真正用户信息存 Redis。**优点**：管理员点“踢人下线 / 改密码全端失效” **1 毫秒立刻生效**！对普通 Web / 管理后台，**`HttpOnly Cookie + Redis Session` 往往比纯 JWT 更安全、更省心！**

### 第 7 课 `【核心必学】` JWT 结构拆解：Base64 不是加密！
`JWT = Header.Payload.Signature`：
- **Header**：算法与类型（如 `{"alg":"RS256","typ":"JWT"}`）。
- **Payload**：公开声明（`sub`, `iat`, `exp`, `iss`, `aud`）——**任何人解码就能看懂，绝不能放手机号、密码、身份证号！**
- **Signature**：用密钥签出的防篡改印章。**致命陷阱**：务必**白名单校验 `alg`**（防止 `alg: none` 或 RS256 降级 HS256 伪造攻击！），且必须校验 `iss` 与 `aud`！

### 第 8 课 `【核心必学】` Access Token + Refresh Token 轮换（Rotation）与吊销
- **Access Token**：短命（`5–15 分钟`），放内存或 `HttpOnly Cookie`，无状态快速验签。
- **Refresh Token**：长命（`7–30 天`），**必须存数据库/Redis 哈希值**，支持每次刷新**轮换（旧的立即作废）**；若检测到已作废的旧 Refresh Token 被重放，说明可能泄漏 → **立刻吊销整个登录家族（Token Family）并强制重登！**

### 第 9 课 `【核心必学】` 多端登录与设备会话管理设计
设计 `user_sessions` 表记录 `session_id`、`user_id`、`device_name`、`ip`、`refresh_hash`、`expires_at`、`revoked_at`；支持“查看当前已登录设备”和“一键下线其他设备”。

### 第 10 课 `【核心必学】` 常见 JWT 存 `localStorage` 的真相
把 JWT 塞进 `localStorage` 看似方便，但只要页面任意一个第三方脚本或富文本出现 **XSS 漏洞**，`localStorage.getItem('token')` 一行就被偷走。能用 `HttpOnly; Secure; SameSite=Lax` Cookie 就别放 `localStorage`！

<details>
<summary>自测：为什么 JWT 被很多人误用后“想踢某个恶意用户下线”却做不到？</summary>
因为纯无状态 JWT 在过期时间 exp 到达前，所有服务端只要验签合法就会放行。解决正道是：短 TTL Access Token（5-15 分钟）+ 可吊销 Refresh Token（服务端存储），或在网关层配合轻量黑名单/用户 token_version 版本号。
</details>

## 阶段三：OAuth 2.1、OIDC、SSO 与微信/GitHub 扫码登录（第 11–16 课）

### 第 11 课 `【核心必学】` 3 分钟分清 OAuth 2.1（授权）与 OIDC（认证）
- **OAuth 2.1**：发**门禁卡**（“允许第三方 App 读取我的 GitHub 仓库列表”，但不告诉你你是谁）。已彻底废弃不安全的 Implicit 模式与密码模式（ROPC）！
- **OIDC（OpenID Connect）**：在 OAuth 2.1 上加了一张签名 **`id_token`（身份证）**，实现“用 Google / 企业微信 / Keycloak 登录我的网站”。

### 第 12 课 `【核心必学】` 授权码模式 + `PKCE` 全流程（前后端/App/CLI 通用标准）
1. 客户端生成随机 `code_verifier`，算出 `code_challenge = BASE64URL(SHA256(verifier))` + 随机防 CSRF 的 `state`。
2. 浏览器跳授权服务器 `/authorize` → 用户同意 → 回调 `?code=xxx&state=yyy`。
3. **后端**校验 `state` 一致，用 `code` + `code_verifier` + `client_secret` 换取 `access_token` / `id_token`。
4. **防线**：必须严格精确匹配 `redirect_uri` 白名单（禁止开放重定向！）。

### 第 13 课 `【核心必学】` 企业级 SSO（单点登录）：OIDC / SAML 2.0 概念与选型
一套账号登录 OA、CRM、内部 Wiki、Grafana 全部免再输密码；新项目首选 **OIDC**（轻量 JSON/JWT），老派海外大企业集成才碰 **SAML 2.0**（XML 断言）。开源自建 IdP 首推 **Keycloak** / **Authentik**。

### 第 14 课 `【核心必学】` 微信/飞书/GitHub 第三方登录对接与账号绑定坑
用 `(provider, provider_uid)`（如微信 `unionid` 而非仅 `openid`）建立独立的 `user_identities` 关联表；**绝不要**仅仅靠“第三方返回的 email 相同”就自动合并已有管理员账号（除非邮箱已验证！）。

### 第 15 课 `【核心必学】` 服务间调用认证（M2M）：Client Credentials、API Key 与 mTLS
- **API Key**：带清晰前缀（如 `sk_live_...`），后端**只存哈希**（创建时展示一次！），支持作用域 Scope、过期与一键轮换。
- **OAuth Client Credentials**：微服务/Partner 后台换短期 Token。
- **mTLS（双向 TLS）**：高安全内网服务间（金融 / K8s Service Mesh）双方互验客户端证书。

### 第 16 课 `【核心必学】` 零信任、CORS 白名单与 SSRF / CSRF 防御闭环
- 后端拉取用户输入的 URL（头像/Webhook/导入）时，务必**禁止内网 IP 段**（`127.0.0.1`、`10.0.0.0/8`、`169.254.169.254` 云元数据！）防 SSRF。
- 检查 `Content-Type` 与防重放 `timestamp + nonce` 签名（见 [《业务后端实战》](../backend-business-patterns-course/业务后端核心实战_支付对账_异步任务_Webhook_导出_多租户教程.html)）。

## 阶段四：权限模型设计：RBAC、ABAC、ReBAC 与多租户（第 17–21 课）

### 第 17 课 `【核心必学】` RBAC 标准五表设计（绝不要把角色写死成 `if role == "admin"`！）
`users` ↔ `user_roles` ↔ `roles` ↔ `role_permissions` ↔ `permissions`（权限点粒度如 `order:read`、`order:refund`）。代码里永远校验**权限点（Permission）**而非写死角色名，以后新增“财务实习生”零改代码！

### 第 18 课 `【核心必学】` **头号越权漏洞 IDOR / BOLA（水平越权）** 根治法
用户 A 登录后把 URL `/api/orders/101` 改成 `/api/orders/102`，后端只查了 `WHERE id = 102` 就返回了用户 B 的订单！
**根治姿势**：**每一条 SQL 与资源操作都必须带上归属条件** `WHERE id = ? AND tenant_id = ? AND user_id = ?`（或 PostgreSQL **RLS 行级安全**兜底！），并写自动化越权单测。

### 第 19 课 `【核心必学】` ABAC（属性权限）与 ReBAC（关系权限）何时上？
- **ABAC**：当规则是“仅工作时间内、本部门经理、且金额 < 5 万可审批”时，用策略引擎（**OPA / Casbin**）。
- **ReBAC**：Google Docs / 飞书式“文件夹共享给团队、子文档继承权限”，参考 Google Zanzibar 思想（OpenFGA / SpiceDB）。

### 第 20 课 `【核心必学】` SaaS 多租户数据隔离 3 方案对比
| 方案 | 隔离度 | 成本与运维 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **共享库共享表（`tenant_id`）** | 逻辑隔离（需防漏写！） | 最低 | 90% 初创/中小企业 SaaS |
| **共享库独立 Schema** | 较强 | 中 | 百级企业客户 |
| **独立数据库实例** | 物理强隔离 | 最高 | 银行/政企/VIP 大客户 |

### 第 21 课 `【核心必学】` 权限变更实时生效与前端按钮隐藏的真相
**前端隐藏按钮 = 体验优化，不是安全！** 任何黑客都能直接发 `curl` 请求绕过 UI。真正安全永远在**后端接口 + 数据查询层**双重校验；权限变更后要立刻失效该用户权限缓存。

## 阶段五：无密码时代与安全审计落地（第 22–24 课）

### 第 22 课 `【核心必学】` MFA（TOTP 动态码 / 恢复码）与防钓鱼
用标准 RFC 6238 **TOTP**（Google/Microsoft Authenticator），同时发 8–10 个一次性哈希存储的**恢复码**（防止丢手机永久锁死！），并尽量少依赖可被 SIM 劫持的短信验证码做高危操作确认。

### 第 23 课 `【核心必学】` Passkey / WebAuthn：公钥无密码登录真相
设备本地安全芯片生成公私钥对：私钥永不离开手机/电脑指纹芯片，服务器只存**公钥**。登录时服务器发随机 `challenge`，设备签名返回——**天然防钓鱼、防拖库、无密码可猜！**

### 第 24 课 `【核心必学】` 认证授权上线安全审计清单（20 条自检）
包含：`Argon2id`、HTTPS 强制 HSTS、Cookie 三属性、JWT 算法白名单 + 短 TTL、Refresh 轮换与重放吊销、`state` + `PKCE`、`redirect_uri` 精确匹配、水平越权 IDOR 单测、SSRF 内网屏蔽、敏感操作二次验证与全链路审计日志。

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

### 四、「一招验真」带徒弟自检
- **通关动作**：开两个测试账号 A 和 B，亲自拿 A 的有效 Token 去请求/修改 B 的订单 ID，验证服务器明确返回 `403` 或 `404` 而非泄出数据。
