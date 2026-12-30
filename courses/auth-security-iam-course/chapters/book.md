# 服务端认证授权与身份安全：Session / JWT / OAuth 2.1 / OIDC / RBAC / Passkey

> *安全红线：本课全部示例仅用于自有系统防御性架构设计与合法授权测试。不自研加密算法；密码必须使用 `Argon2id` 或 `bcrypt` 慢哈希；生产签名密钥、数据库口令与 OAuth `client_secret` 必须由 KMS / Vault / 环境变量注入，严禁硬编码入库或提交 Git。RFC、库版本与参数基线以 OWASP 及官方最新文档为准。*

> **前置知识与本课定位**：请先完成 [《服务端零基础导论》](../backend-zero-to-first-api/服务端开发零基础入门导论_从请求到上线第一个API教程.html) 与 [《现代 API 架构》](../api-grpc-graphql-course/现代API架构与跨语言通信_REST_gRPC_GraphQL_WebSocket教程.html)。登录、鉴权、权限隔离与防越权是所有后端系统的核心防线。

> **主流开发工具与安全核验环境**：代码与策略编写使用 **VS Code（REST Client / YAML / Docker / Git 扩展）** 或 **JetBrains 系列（IntelliJ IDEA / GoLand / PyCharm）**，不用系统记事本。调试与审计配合 **Bruno / Postman**、**Keycloak / Authentik**、**jwt-cli（本地离线解码，绝不将生产密钥粘贴至在线网站）** 与 **OWASP ASVS 清单**。

## 阶段一：认证基础与密码存储铁律（第 1–5 课）

### 核心身份安全术语与类比速查

| 术语 | 大白话定义与类比 | 常见状态码 / 载体 |
| :--- | :--- | :--- |
| **AuthN（认证）** | 核实“你是谁”，好比机场安检核验身份证原件 | 失败返 `401 Unauthorized` |
| **AuthZ（授权）** | 核实“你能做什么”，好比持登机牌能否进头等舱休息室 | 失败返 `403 Forbidden` |
| **Accounting（审计）** | 记录“谁在何时从哪做了什么”，好比进出闸机监控与操作底稿 | 不可篡改审计日志表 |
| **Salt（随机盐）** | 每个用户独立生成的随机字符串，混入密码哈希彻底瓦解彩虹表预计算 | 内嵌于 Argon2/bcrypt 字符串中 |
| **Pepper（全局胡椒）** | 存放在 KMS 中的服务端附加密钥，与密码 HMAC 后再哈希（拖库也无法离线破解） | KMS / 环境变量注入 |
| **IDOR / BOLA（水平越权）** | 用户 A 修改 URL 或参数里的订单 ID，非法读写陌生人 B 的私有资源 | OWASP API Top 10 常年第一 |

### 第 1 课 `【核心必学】` 区分 `AuthN`（认证）、`AuthZ`（授权）与审计（Accounting）

安全体系围绕 **3A 模型** 运转，混用状态码或漏掉任一环都会制造漏洞：

```text
HTTP 请求 ──► [1. AuthN 认证：你是谁?] ──无效/未登录──► 401 Unauthorized
                     │ (解析出可信 user_id + tenant_id)
                     ▼
              [2. AuthZ 授权：你能干嘛?] ──无权限/非归属──► 403 Forbidden (或防枚举 404)
                     │
                     ▼
              [3. 业务执行] ──► [4. Accounting 审计：脱敏落盘操作记录]
```

- **401 vs 403 分工**：未登录、Token 过期或签名非法一律返回 `401`（提醒重新登录）；已识别合法身份但角色权限不足或访问他人资源返回 `403`（对高敏私有资源也可返回 `404`，防止攻击者枚举有效资源 ID 是否存在）。
- **审计必须不可篡改且脱敏**：关键操作记录 `actor_id / actor_ip / action / target / request_id / created_at(UTC)`，严禁记录明文密码、完整 Cookie、JWT 原文、身份证号或银行卡号。

### 第 2 课 `【核心必学】` 密码存储红线：为什么绝不能用 `MD5 / SHA-256`？

| 存储方案 | 安全性 | 拖库后果 | 结论 |
| :--- | :--- | :--- | :--- |
| **明文 / 可逆加密（AES）** | 极低 | 数据库或密钥泄露即全站密码明文暴露 | **严禁** |
| **MD5 / SHA-1 / SHA-256** | 低 | 现代 GPU 每秒算百亿次，配合字典与彩虹表数秒破解弱口令 | **严禁用于密码** |
| **`bcrypt`（cost ≥ 10–12）** | 高 | 抗 GPU 算力，但有 72 字节密码截断限制 | 可用（推荐预校验或 SHA-512 预摘要慎用） |
| **`scrypt`** | 高 | 内存硬化抗定制硬件 | 可用 |
| **`Argon2id`（推荐）** | **最高** | 同时抗 GPU 并行与侧信道内存攻击 | **OWASP 首选** |

*(OWASP 参数基线随硬件算力提升定期调整，选定 `memory_cost / time_cost / parallelism` 前请以 OWASP Password Storage Cheat Sheet 最新文档为准)*

**错误写法 vs 正确写法（Python 密码校验与防 `bcrypt` 截断坑）**：

```python
import hashlib
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# ❌ 错误：裸 SHA-256 无慢哈希、无独立盐、直接 == 比较易受时序侧信道攻击
def bad_hash(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()

# ✅ 正确：Argon2id 自带随机盐 + 内存硬化 + 恒定时间比对 + 平滑参数升级
ph = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2)

def hash_password(plain: str) -> str:
    return ph.hash(plain)

def verify_and_upgrade(stored_hash: str, plain: str) -> tuple[bool, str | None]:
    try:
        ph.verify(stored_hash, plain)
    except VerifyMismatchError:
        return False, None
    new_hash = ph.hash(plain) if ph.check_needs_rehash(stored_hash) else None
    return True, new_hash
```

### 第 3 课 `【核心必学】` 防暴力破解、防枚举与登录速率限制

- **多维限流 + 指数退避**：仅按“账号”锁定会被攻击者利用——故意输错 5 次高管邮箱即可把对方锁在门外（账号锁定型 DoS）。生产采用 **`(IP, 账号)` 组合键 + 全局 IP 频控 + 设备指纹**，连续失败后触发指数退避延迟与图形/行为验证，而非直接永久封锁真实用户。
- **防用户枚举**：无论“账号不存在”还是“密码错误”，登录接口统一返回 `"账号或密码错误"`；找回密码接口统一返回 `"若该邮箱已注册，重置链接已发送"`，并尽量保持相近响应耗时（账号不存在时可执行一次虚拟 `Argon2` 校验以防时序侧信道枚举）。

**防爆破多维限流与防时序枚举示例（Python）**：

```python
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2)
# 启动时预计算一次假哈希，避免“用户不存在”分支瞬间返回暴露账号存在性
DUMMY_HASH = ph.hash("constant-time-dummy-placeholder-!@#")

def authenticate_user(user_row: dict | None, plain_password: str, ip: str) -> dict:
    # 1. 先检查 Redis 限流键（例如 rl:login:ip:{ip} 与 rl:login:acct:{email_hash}:{ip}）
    #    连续失败 5 次进入指数退避或要求行为验证码，避免永久锁死正常用户账号
    if user_row is None:
        try:
            ph.verify(DUMMY_HASH, plain_password)  # 消耗相近 CPU/内存时间
        except VerifyMismatchError:
            pass
        raise PermissionError("账号或密码错误")
    try:
        ph.verify(user_row["password_hash"], plain_password)
    except VerifyMismatchError:
        raise PermissionError("账号或密码错误")
    return user_row
```

### 第 4 课 `【核心必学】` 交互式选型器：Session vs JWT vs OAuth 2.1 怎么选？

先按客户端形态、跨域需求与“即时踢人下线”要求完成架构选型：

<!-- WIDGET:auth_flow_lab -->

### 第 5 课 `【核心必学】` 浏览器安全三属性：`HttpOnly`、`Secure`、`SameSite`

使用 Cookie 承载登录态时，三项响应属性缺一不可：

```http
Set-Cookie: sid=c9f8...random_256bit...; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=604800
```

| 属性 | 防御目标 | 缺失风险 |
| :--- | :--- | :--- |
| **`HttpOnly`** | 阻止 JS 通过 `document.cookie` 读取 | 页面一旦出现 XSS，攻击脚本一行代码偷走会话 ID |
| **`Secure`** | 仅在 HTTPS 加密信道传输 | 明文 HTTP 嗅探、公共 Wi-Fi 中间人劫持 |
| **`SameSite=Lax` / `Strict`** | 限制跨站请求自动附带 Cookie | 跨站表单自动携带 Cookie 触发 CSRF 伪造操作 |

高敏后台（如财务、权限管理）建议设为 `SameSite=Strict` 并叠加 **CSRF Token**（Synchronizer Token）或强制校验 `Origin` / `Referer` 请求头与自定义请求头双保险。

---

## 阶段二：Cookie/Session 与 JWT 的真实取舍（第 6–10 课）

### 第 6 课 `【核心必学】` 服务端 Session + Redis 架构

对于 PC Web、SaaS 后台与电商主站，**`HttpOnly Cookie + Redis Session`** 仍是可控性最高、撤销最彻底的工业标准：
- 浏览器仅持有至少 `128–256 位` CSPRNG 生成的不透明随机 `sid`，真实用户上下文（`user_id / tenant_id / role_ver`）全部存放于后端 Redis。
- **即时吊销优势**：用户挂失设备或管理员撤回权限时，`DEL sess:<sid>` 1 毫秒内全端生效，无需等待令牌自然过期。
- **防会话固定攻击（Session Fixation）**：登录成功或提权瞬间必须**销毁旧 `sid` 并签发全新 `sid`**。

**Redis Session 与无状态 JWT 取舍对比表**：

| 维度 | Redis Session + Cookie | JWT（Access + Refresh） |
| :--- | :--- | :--- |
| **主动踢人/立刻撤权** | **极易（删 Key 即失效）** | 需靠短 Access TTL + Refresh 吊销链或版本号 |
| **跨多语言微服务验签** | 需查中心 Redis 或网关代验 | 网关/服务本地凭 JWKS 公钥零 IO 验签 |
| **Payload 数据暴露** | 客户端零业务数据 | Base64 可直接解码，严禁存敏感字段 |
| **典型主场** | 同域 Web / SaaS / 管理后台 | 原生 App / 开放 API / 跨域微服务 |

### 第 7 课 `【核心必学】` JWT 结构拆解：Base64 不是加密

JWT 由点号分隔的三段组成：**`Header.Payload.Signature`**。
- **Header**：声明算法与密钥编号（`{"alg":"RS256","typ":"JWT","kid":"key-2026-q4"}`）。
- **Payload**：公开声明（`sub / iss / aud / iat / nbf / exp / jti`）。**Base64URL 是编码而非加密**，任何人复制粘贴即可读取，严禁放入密码、手机号、身份证号、邮箱隐私或银行卡号。
- **Signature**：防伪签名。

**JWT 验签必守 5 条铁律**：
1. **算法白名单**：硬编码只允许预期的 `RS256` / `ES256`（或内网 `HS256`），拒绝 `alg: "none"` 与非对称→对称算法混淆攻击（RS256 公钥被当成 HS256 密钥）。
2. **核验 `iss`（签发方）与 `aud`（受众）**：防止将服务 A 签发的合法令牌拿去冒充访问服务 B。
3. **核验 `exp` 与 `nbf`**：设置合理时钟偏移容差（如 `leeway ≤ 30~60s`）。
4. **通过 `kid` 支持密钥无感轮换（JWKS）**：在 `/.well-known/jwks.json` 同时暴露新旧公钥过渡，轮换期不踢掉在线用户。
5. **不信前端 `decode()` 结果**：前端仅用于展示昵称，后端必须用标准库（如 `python-jose / PyJWT / jjwt / golang-jwt`）执行完整验签。

**RS256 签发、验证与 `kid` 密钥轮换时序（JWKS）**：

```text
认证中心私钥轮换流程（零停机、不踢在线用户）：
Day 0:   JWKS 暴露 [kid=k1(active)]              ── 签发新 JWT 使用 k1
Day 1:   JWKS 暴露 [kid=k1, kid=k2(new)]         ── 等待下游缓存刷新 JWKS (如 1 小时)
Day 2:   JWKS 暴露 [kid=k1(verify), kid=k2(sign)]── 切为 k2 签发；老 k1 令牌仍可验签！
Day 2+T: k1 签发的最长 Access TTL 已全部过期      ── 安全从 JWKS 下线并销毁 k1 私钥
```

**Python `PyJWT` 严格验签模板（锁算法白名单 + 核声明）**：

```python
import jwt  # pip install PyJWT[crypto]

def verify_access_token(token: str, jwks_by_kid: dict[str, str]) -> dict:
    unverified_header = jwt.get_unverified_header(token)
    if unverified_header.get("alg") != "RS256":
        raise ValueError("unexpected jwt alg")  # 拒绝 alg:none 与 HS256 算法混淆
    kid = unverified_header.get("kid")
    public_key = jwks_by_kid.get(kid)
    if not public_key:
        raise ValueError("unknown kid")
    return jwt.decode(
        token,
        public_key,
        algorithms=["RS256"],         # 二次强约束白名单
        issuer="https://auth.example.com",
        audience="api.example.com",
        leeway=30,                    # 允许 ≤30s 时钟偏移
        options={"require": ["sub", "iss", "aud", "exp", "iat"]},
    )
```

*(提示：库 API 签名与安全通告随版本变化，安装与升级请以 PyJWT 官方最新文档为准)*

### 第 8 课 `【核心必学】` Access Token + Refresh Token 轮换（Rotation）与吊销

```text
登录成功 ──► 下发短命 Access Token (5~15 分钟) + 长命 Refresh Token (7~30 天，DB 仅存 SHA-256 哈希)
                                   │
Access 过期 ──► 携 Refresh RT-1 请求 /auth/refresh
                   ├─ 检查 RT-1 哈希：未过期且未被使用 (revoked_at IS NULL)
                   │    ├─ 原子标记 RT-1 为已轮换使用
                   │    └─ 同 family_id 下签发全新 Access + RT-2!
                   └─ 若发现 RT-1 已被标记使用过 (重放!)
                        └─ 疑似令牌泄露 → 立即作废整个 family_id 会话链，强制重新登录!
```

**PostgreSQL 会话链设计要点**：为每次登录分配唯一 `family_id`，记录 `token_hash`（`CHAR(64)`）、`replaced_by`、`revoked_at` 与 `expires_at`。并发两个前端标签页同时刷新时，可设置极短宽限窗口（如 `5~10s`）或由前端互斥锁串行刷新，避免误触发整链吊销。

**Refresh Token 原子轮换与重放自爆 SQL 逻辑**：

```sql
-- 1. 尝试原子消费当前提交的旧 Refresh Token 哈希
UPDATE user_sessions
SET revoked_at = NOW()
WHERE refresh_hash = $1
  AND revoked_at IS NULL
  AND expires_at > NOW()
RETURNING id, user_id, tenant_id, family_id;

-- 2a. 若返回 1 行：立即在同一事务插入新行（同 family_id，全新 random refresh_hash）并签发新 Access Token
-- 2b. 若返回 0 行：再查该 hash 是否存在于历史记录中：
--     - 若存在且 revoked_at IS NOT NULL（已轮换过的旧令牌被重放！）
--       → 立即执行整链吊销：
UPDATE user_sessions
SET revoked_at = NOW()
WHERE family_id = (SELECT family_id FROM user_sessions WHERE refresh_hash = $1)
  AND revoked_at IS NULL;
-- 并记录安全告警事件，强制用户重新认证！
```

### 第 9 课 `【核心必学】` 多端登录与设备会话管理设计

```sql
CREATE TABLE user_sessions (
    id            UUID PRIMARY KEY,
    user_id       BIGINT      NOT NULL,
    tenant_id     BIGINT      NOT NULL,
    family_id     UUID        NOT NULL,
    refresh_hash  CHAR(64)    NOT NULL UNIQUE,
    device_name   VARCHAR(128),
    last_ip       INET,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_used_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at    TIMESTAMPTZ NOT NULL,
    revoked_at    TIMESTAMPTZ
);
CREATE INDEX idx_user_sessions_active ON user_sessions (user_id, revoked_at) WHERE revoked_at IS NULL;
```

基于该表可无痛支持：“查看当前已登录设备”、“一键踢出陌生设备”、“修改密码后使除当前外所有设备失效”以及“同一 VIP 账号最多 3 台同时在线”。

### 第 10 课 `【核心必学】` JWT 存 `localStorage` 的风险与替代方案

将长效令牌放入 `localStorage` 并手动附加 `Authorization: Bearer ...` 虽然避开了 CSRF，但只要页面任意依赖脚本存在 XSS 漏洞，`localStorage.getItem('token')` 即可在 1 毫秒内将令牌窃走。

| 客户端类型 | 推荐存放位置 | 配套防护 |
| :--- | :--- | :--- |
| **Web / SaaS** | Refresh 存 `HttpOnly; Secure; SameSite=Lax` Cookie；短 Access 放 JS 内存变量 | CSP 内容安全策略 + 输出转义 |
| **iOS 原生 App** | 系统硬件加密 **Keychain** | 生物识别解锁访问策略 |
| **Android 原生 App** | **Android Keystore / EncryptedSharedPreferences** | 禁止明文 `SharedPreferences` |

---

## 阶段三：OAuth 2.1、OIDC、SSO 与微信/GitHub 扫码登录（第 11–16 课）

### 第 11 课 `【核心必学】` 3 分钟分清 OAuth 2.1（授权）与 OIDC（认证）

- **OAuth 2.1（授权 — 发门禁卡）**：解决“允许第三方 App 读取你的日历/仓库，而不交出密码”。**重要变化**：OAuth 2.1 草案废除了不安全的 **Implicit 隐式模式** 与 **密码模式（ROPC）**，统一强制授权码模式 + **PKCE**。
- **OIDC（OpenID Connect — 发身份证）**：构建在 OAuth 2.1 之上，多签发一张 **`id_token`（JWT）**，精确证明当前登录者身份，是 Google / Apple / 企业微信单点登录的标准协议。
- 配套代码实战详见 [《全端登录与第三方授权实战》](../auth-social-login-course/全端登录与第三方授权实战_账号密码_Google_微信_QQ登录教程.html)。

### 第 12 课 `【核心必学】` 授权码模式 + `PKCE` 全流程

```text
客户端 (App/SPA/Web)                授权服务器 (IdP)                 后端 / 资源服务
  ├─ 1. 生成随机 code_verifier (43~128 字符)
  ├─ 2. 计算 code_challenge = B64URL(SHA256(verifier))
  ├─ 3. 生成防 CSRF 随机 state 存入本地会话
  │ ─── GET /authorize?response_type=code&code_challenge=...
  │         &code_challenge_method=S256&state=... ──►
  │                                     (用户登录并同意授权)
  │ ◄── 302 redirect_uri?code=AUTH_CODE&state=... ───
  ├─ 4. 校验回调 state == 本地保存 state (防登录劫持!)
  │ ─── POST /token (code + code_verifier + client_secret) ──►
  │                                     (重算 S256 并核对 redirect_uri 精确匹配)
  │ ◄── access_token + id_token (+ refresh_token) ────────────
```

**白名单红线**：`redirect_uri` 必须做**完整字符串精确匹配**，禁止使用前缀匹配、通配符或允许用户输入任意回调地址，避免授权码被开放重定向窃取。

**`state` 缺失导致登录 CSRF 劫持的攻击链与防御**：

```text
攻击场景（无 state 校验）：
1. 攻击者在自己手机发起 OAuth 登录，拿到自己的合法回调链接 /callback?code=ATTACKER_CODE
2. 攻击者诱骗受害者点击该链接 → 受害者浏览器把受害者会话绑定到了攻击者账号！
3. 受害者在不知情下录入银行卡或上传私有数据，攻击者登录即可查看！

防御方式：发起授权前在受害者浏览器 HttpOnly Cookie / Session 存入高熵随机 state；
回调时校验 query.state == session.state（恒定时间比对），不匹配直接丢弃返回 403！
```

**常见 OAuth 2.1 授权模式选型速查**：

| 模式 | 是否推荐 | 典型场景 |
| :--- | :--- | :--- |
| **Authorization Code + PKCE (`S256`)** | **推荐（通用标准）** | Web、SPA、iOS/Android App、桌面 CLI |
| **Client Credentials** | **推荐（M2M）** | 服务端到服务端、后台批任务 |
| **Device Authorization Grant** | 推荐（无输入设备） | 智能电视、终端 CLI 工具登录 |
| **Implicit (`response_type=token`)** | **已废除（OAuth 2.1 移除）** | 令牌直接暴露于 URL fragment 与历史记录 |
| **Password Grant (ROPC)** | **已废除（OAuth 2.1 移除）** | 第三方直接收集用户明文密码，扩大泄露面 |

### 第 13 课 `【核心必学】` 企业级 SSO（单点登录）：OIDC / SAML 2.0 选型

多套内部系统（OA / GitLab / Jira / Grafana）统一接入中心 IdP，实现“一处登录全站通行，离职一键封禁全部账号”。
- **新系统首选 `OIDC`**（轻量 JSON/JWT，适配 SPA、移动端与 CLI）。
- **对接传统海外政企/SaaS（Salesforce / Workday）** 时才使用基于 XML 断言的 **`SAML 2.0`**（注意防 XML 签名包装攻击与 XXE 注入）。
- **开源自建 IdP**：常见选择 **`Keycloak`**（生态全、企业特性强）与 **`Authentik`**（界面现代、配置轻快）。

### 第 14 课 `【核心必学】` 微信/飞书/GitHub 第三方登录与账号绑定坑

**反模式**：在 `users` 主表横向堆砌 `wechat_openid / github_id / google_id` 字段。

**正道设计**：建立独立身份绑定表 `user_identities`：

```sql
CREATE TABLE user_identities (
    id              BIGSERIAL PRIMARY KEY,
    user_id         BIGINT       NOT NULL REFERENCES users(id),
    provider        VARCHAR(32)  NOT NULL,  -- 'wechat', 'github', 'google'
    app_scope       VARCHAR(64)  NOT NULL,  -- 区分小程序/公众号/网页应用
    provider_uid    VARCHAR(128) NOT NULL,  -- openid 或第三方 user id
    union_id        VARCHAR(128),           -- 同主体跨端打通优先使用 unionid
    email_verified  BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    UNIQUE (provider, app_scope, provider_uid)
);
```

**防串号红线**：严禁仅凭“相同昵称”或第三方返回的 **`email_verified = false` 未验证邮箱** 自动合并绑定到已有老账号，否则攻击者可抢注他人未验证邮箱直接接管账户。

### 第 15 课 `【核心必学】` 服务间调用认证（M2M）：Client Credentials、API Key 与 mTLS

| 场景 | 推荐机制 | 关键安全措施 |
| :--- | :--- | :--- |
| **开放平台外部开发者** | 带前缀 **API Key**（如 `sk_live_...`） | DB 仅存 SHA-256 哈希；明文仅创建时展示 1 次；附带最小 `Scope` 与到期轮换 |
| **Partner / 微服务后端** | OAuth **`client_credentials`** | 短期 Access Token + 按租户限流 |
| **金融 / 零信任核心内网** | **mTLS 双向 TLS 证书** | 自动化短有效期证书签发与轮换 |

### 第 16 课 `【核心必学】` 零信任、CORS 白名单与 SSRF / CSRF 防御闭环

**错误写法 vs 正确写法（CORS 配置与 SSRF IP 校验）**：

```python
import ipaddress
import socket
from urllib.parse import urlparse

# ❌ 错误 CORS：带 Credentials 时反射任意 Origin，等于对全网恶意站点敞开会话
# response.headers["Access-Control-Allow-Origin"] = request.headers.get("Origin")
# response.headers["Access-Control-Allow-Credentials"] = "true"

# ✅ 正确 CORS：严格白名单匹配
ALLOWED_ORIGINS = {"https://app.example.com", "https://admin.example.com"}

def apply_cors(origin: str | None) -> dict[str, str]:
    if origin and origin in ALLOWED_ORIGINS:
        return {
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true",
            "Vary": "Origin",
        }
    return {}

# ✅ SSRF 防护：解析 DNS 并拒绝全部私网、回环、链路本地（含 169.254.169.254）地址
def is_safe_public_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return False
    try:
        infos = socket.getaddrinfo(parsed.hostname, parsed.port or 443, proto=socket.IPPROTO_TCP)
    except socket.gaierror:
        return False
    for _, _, _, _, sockaddr in infos:
        ip = ipaddress.ip_address(sockaddr[0])
        if not ip.is_global:  # 拦截私网、回环、保留、多播与云元数据 169.254.169.254
            return False
    return True
```

*(工程进阶注意：实际发起请求时还需禁用 HTTP 自动重定向，并防范 DNS Rebinding——在连接钩子中绑定校验过的 IP 地址)*

---

## 阶段四：权限模型设计：RBAC、ABAC、ReBAC 与多租户（第 17–21 课）

### 第 17 课 `【核心必学】` RBAC 标准五表设计

在业务代码里硬编码 `if user.role in ("admin", "manager")` 会导致每新增一个岗位都要全仓搜索发版。标准 RBAC 采用五表解耦：`users` ↔ `user_roles` ↔ `roles` ↔ `role_permissions` ↔ `permissions`。

```sql
CREATE TABLE roles (
    id        BIGSERIAL PRIMARY KEY,
    tenant_id BIGINT      NOT NULL,
    code      VARCHAR(64) NOT NULL,  -- 例如 'finance_viewer'
    UNIQUE (tenant_id, code)
);
CREATE TABLE permissions (
    id   BIGSERIAL PRIMARY KEY,
    code VARCHAR(128) NOT NULL UNIQUE  -- 原子权限点，如 'order:refund'
);
CREATE TABLE user_roles (
    user_id BIGINT NOT NULL,
    role_id BIGINT NOT NULL REFERENCES roles(id),
    PRIMARY KEY (user_id, role_id)
);
CREATE TABLE role_permissions (
    role_id       BIGINT NOT NULL REFERENCES roles(id),
    permission_id BIGINT NOT NULL REFERENCES permissions(id),
    PRIMARY KEY (role_id, permission_id)
);
```

业务层始终校验原子权限点 **`requirePermission("order:refund")`**，而不是判断角色名称。

### 第 18 课 `【核心必学】` 头号越权漏洞 IDOR / BOLA（水平越权）根治法

用户 A 把请求 `/api/orders/101` 改为 `/api/orders/102`，若后端仅执行 `SELECT * FROM orders WHERE id = 102` 就会把陌生人 B 的订单泄漏出去。

**三层根治防线**：
1. **数据查询层强制归属约束**：所有读写删 SQL 必带 `WHERE id = ? AND tenant_id = ? AND user_id = ?`（管理后台按租户和数据域范围限制）。
2. **PostgreSQL 行级安全策略（RLS）兜底**：
   ```sql
   ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
   CREATE POLICY tenant_isolation ON orders
       USING (tenant_id = current_setting('app.current_tenant_id')::bigint);
   ```
   即使业务 SQL 意外漏写 `WHERE tenant_id = ...`，数据库引擎也会自动过滤掉跨租户数据（注意避免应用使用 `SUPERUSER` 或 `BYPASSRLS` 角色连接）。
3. **CI 自动化越权测试**：针对每个资源接口保留一条“以用户 B Token 请求用户 A ID 必须返回 `403/404`”的回归用例。

### 第 19 课 `【核心必学】` ABAC（属性权限）与 ReBAC（关系权限）何时上？

| 模型 | 适用规则形态 | 典型工具 / 引擎 |
| :--- | :--- | :--- |
| **RBAC** | 谁拥有哪些固定菜单/动作权限（如 `order:export`） | 自建五表 + Redis 缓存 |
| **ABAC** | 动态条件组合（“工作时间 + 同部门 + 金额 < 5 万”） | **OPA（Rego）** / **Casbin** |
| **ReBAC** | 层级共享与对象关系图谱（飞书/Notion 文档继承共享） | **OpenFGA** / **SpiceDB**（Zanzibar 思想） |

切忌在初创阶段过度设计引入复杂图引擎；当静态角色数量超过业务可管理上限时再平滑演进至 ABAC 或 ReBAC。

**策略表达直观对比（OPA Rego ABAC vs Zanzibar ReBAC 元组）**：

```rego
# OPA (Rego) 示例：ABAC 属性策略 —— 仅同部门经理且报销额 < 50000 元允许审批
package authz.expense

default allow := false

allow if {
    input.user.role == "manager"
    input.user.department == input.expense.department
    input.expense.amount_fen < 5000000
    input.context.hour >= 9
    input.context.hour < 18
}
```

```text
OpenFGA / Zanzibar 关系元组示例（ReBAC 文档继承权限）：
(folder:engineering, viewer, team:backend#member)
(doc:rfc-042, parent, folder:engineering)
(team:backend, member, user:alice)
查询 check(user:alice, viewer, doc:rfc-042) ──► 沿图谱推导返回 true！
```

### 第 20 课 `【核心必学】` SaaS 多租户数据隔离 3 方案对比

| 方案 | 隔离强度 | 运维/硬件成本 | 迁移与连接池复杂度 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| **共享库共享表（`tenant_id` 列）** | 逻辑隔离（依赖统一拦截器/RLS） | **最低** | 低 | 90% 中小与成长型 SaaS |
| **共享库独立 Schema** | 命名空间隔离 | 中 | 中（DDL 需逐 Schema 跑） | 百级中型 B 端企业客户 |
| **独立数据库实例** | **物理强隔离** | 最高 | 高（需多路由连接池） | 银行、政企、强合规大客户 |

### 第 21 课 `【核心必学】` 权限变更实时生效与前端按钮隐藏的真相

**前端隐藏/禁用按钮的安全度为 `0`**，攻击者可绕过 UI 直接发送 `curl -X DELETE /api/users/42`。真正防线在服务端接口鉴权与 SQL 归属约束。同时，缓存用户权限集合时应引入 `perm_version` 版本号或通过 Redis Pub/Sub 失效通知，确保管理员收回权限后下一次请求立即被拦截。

---

## 阶段五：无密码时代与安全审计落地（第 22–24 课）

### 第 22 课 `【核心必学】` MFA（TOTP 动态码 / 恢复码）与防钓鱼

后台管理员与资金敏感账户应强制启用 **MFA（多因素认证）**：
- **首选 `TOTP`（RFC 6238）**：绑定 Google / Microsoft Authenticator 或 1Password 等验证器；同时生成 `8–10` 个一次性随机恢复码（**数据库仅存哈希**，防管理员丢失手机导致锁死）。
- **警惕短信验证码风险**：短信面临 SIM 卡交换与通道拦截风险，高危操作（改管理员、大额提现）优先采用 TOTP、FIDO2 硬件密钥或 Passkey。

### 第 23 课 `【核心必学】` Passkey / WebAuthn：公钥无密码登录真相

```text
注册：用户按指纹/FaceID ──► 设备安全芯片生成非对称密钥对 (私钥永不离开设备)
                               └──► 仅上传 [公钥 + credential_id] 存服务端 DB

登录：服务端下发随机 challenge ──► 浏览器强校验真实域名 (RP ID，天然防钓鱼!)
                               └──► 设备私钥签名 challenge ──► 服务端公钥验签放行
```

**三大优势**：① 彻底防拖库（数据库只含公钥）；② 原生防钓鱼（假域名不会触发浏览器签名）；③ 兼容指纹/面容快速解锁。

**Passkey 服务端防重放与克隆核验清单（WebAuthn 后端必查）**：
1. `challenge` 必须由 CSPRNG 生成至少 16–32 字节、绑定当前会话并单次消费（使用后立即删除）。
2. 严格校验 `clientDataJSON.type`（注册为 `webauthn.create`，登录为 `webauthn.get`）。
3. 严格校验 `clientDataJSON.origin` 与允许域名一致，`rpIdHash == SHA256(expected_rp_id)`。
4. 持续校验并单调递增保存 `signCount`；若发现回退异常则标记凭证疑似被克隆并触发风控。

**TOTP（RFC 6238）恢复码安全设计**：

```python
import hashlib
import secrets

def generate_recovery_codes(count: int = 8) -> tuple[list[str], list[str]]:
    """返回 (展示给用户一次的明文码列表, 存入数据库的 SHA-256 哈希列表)。"""
    plain_codes = [f"{secrets.token_hex(3)}-{secrets.token_hex(3)}" for _ in range(count)]
    hashed_codes = [hashlib.sha256(c.encode("utf-8")).hexdigest() for c in plain_codes]
    return plain_codes, hashed_codes
```

*(高熵随机恢复码无需 Argon2 慢哈希，SHA-256 哈希存储即可抵御拖库；每次使用后立即标记已消耗防止二次复用)*

### 第 24 课 `【核心必学】` 认证授权上线安全审计清单（20 条自检）

- **密码与会话（1–7）**：① `Argon2id` / `bcrypt` 慢哈希 + 随机盐；② IP+账号多维限流与指数退避；③ 登录/找回统一模糊提示防枚举；④ 全站 HTTPS + HSTS；⑤ Cookie 配 `HttpOnly + Secure + SameSite`；⑥ JWT 算法白名单 + 校验 `iss/aud/exp/nbf`；⑦ Refresh Token 哈希存储 + 轮换与重放整链吊销。
- **OAuth 与 API 安全（8–13）**：⑧ 授权码强开 `PKCE (S256)` + `state`；⑨ `redirect_uri` 精确匹配；⑩ 外部抓取/Webhook 校验公网 IP 防 SSRF；⑪ CORS 白名单禁反射任意 Origin；⑫ API Key 仅存哈希；⑬ 生产零硬编码 Secret（KMS/环境变量注入）。
- **权限与审计（14–20）**：⑭ 校验粒度至原子权限点（RBAC）；⑮ 全量 SQL 带 `tenant_id / user_id`（可配 PG RLS）；⑯ CI 自动化越权测试通过；⑰ 权限变更实时失效缓存；⑱ 高敏账户强开 MFA/Passkey；⑲ 敏感动作写入脱敏审计日志；⑳ 签名密钥支持 `kid`/JWKS 定期轮换。

---

## 附录 A：常见认证协议与漏洞速查表

| 攻击 | 原理 | 核心防御措施 |
| :--- | :--- | :--- |
| **CSRF** | 诱导已登录浏览器跨站自动带 Cookie 发请求 | `SameSite=Lax/Strict` + CSRF Token + `Origin` 校验 |
| **XSS** | 注入恶意 JS 读取 `localStorage` 或劫持操作 | 输出转义 + CSP + `HttpOnly` Cookie |
| **IDOR / BOLA** | 篡改请求参数 ID 越权读写他人资源 | SQL 必带 `user_id / tenant_id` + RLS + 越权回归测 |
| **SSRF** | 诱导后端请求内网或 `169.254.169.254` 元数据 | DNS 解析校验 `ip.is_global` + 禁自动重定向 |
| **Replay** | 截获并重放合法旧请求 | HTTPS + 短 TTL + `timestamp(±5min)` + `nonce` 去重 |
| **Alg Confusion** | 将非对称 RS256 改为对称 HS256 或 `none` 伪造 | 验签库算法白名单强约束，严禁依赖 Header 自述 |

## 附录 B：配套实战推荐

- [《企业级安全工程》](../enterprise-secops-course/企业级安全工程与合法防守_SecOps云安全合规教程.html)：深化 OWASP Top 10 与威胁建模。
- [《商业合同与合规》](../business-law-ip-compliance/商业合同_知识产权与数据劳动合规通识教程.html)：核对个人信息最小必要与隐私合规要求。

## 附录 C：可直接参考的安全密码哈希与防越权代码（Python）

### 1. 密码哈希正道（`argon2-cffi`）
```python
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()  # 默认 Argon2id，自动生成独立随机盐
hashed = ph.hash("user_strong_password_!@#")

try:
    ph.verify(hashed, "user_strong_password_!@#")
    if ph.check_needs_rehash(hashed):
        pass  # 升级成本参数后无感重哈希存回 DB
except VerifyMismatchError:
    raise PermissionError("账号或密码错误")  # 统一提示，防枚举
```

### 2. 防止 IDOR 水平越权的 SQL 模板
```sql
-- ❌ 危险：只按主键查
SELECT * FROM orders WHERE id = :order_id;
-- ✅ 安全：强制同时校验租户与归属人
SELECT id, status, amount_cents
FROM orders
WHERE id = :order_id AND tenant_id = :ctx_tenant_id AND user_id = :ctx_user_id;
```

## 附录 D：可运行阶梯实验与验收指南（含失败路径）

### D1 诚实证据边界声明

- 以下演示仅用于自有系统的防御性理解，**严禁对未授权目标执行爆破、绕过或测试**。
- 本附录的 **PKCE / JWT `alg:none` / RBAC IDOR Python 标准库脚本** 可在本地 Python 3 运行，不等同于生产级 IAM/OIDC 认证审计（生产还须涵盖非对称签名、JWKS 轮换、时钟容差、撤销链、CORS 等）。
- `OAuth 2.1 + PKCE` 的 `S256` 源自 RFC 7636 标准示例；具体参数与配置以官方最新文档为准。

### D2 阶梯实验（PKCE → JWT 伪造 → IDOR/提权 → Cookie 对照）

**实验 1（Python 直跑）：OAuth 2.1 + PKCE —— `code_verifier` → `S256 code_challenge`**

```python
import base64, hashlib

def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")

def sha256(s: str) -> bytes:
    return hashlib.sha256(s.encode()).digest()

verifier = "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"  # 43–128 字符随机串（RFC7636 示例）
challenge = b64u(sha256(verifier))
print("verifier 长度:", len(verifier), "(要求 43–128 字符)")
print("code_challenge:", challenge)
print("核验:", b64u(sha256(verifier)) == challenge)
print("错 verifier 核验:", b64u(sha256(verifier + "x")) == challenge)
```

预期输出：`verifier 长度: 43 (要求 43–128 字符)`；`code_challenge: E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM`；`核验: True`；`错 verifier 核验: False`。
失败路径：明文令 `verifier == challenge` 或使用 `plain` 替代 `S256` 均会削弱防截获能力。

**实验 2（Python 直跑）：JWT 伪造失败路径 —— `alg:none`、未验签、过期与弱密钥**

```python
import base64, json, hmac, hashlib

def b64u_bytes(b): return base64.urlsafe_b64encode(b).decode().rstrip("=")
def b64u_json(o): return b64u_bytes(json.dumps(o, separators=(",", ":")).encode())

h = {"alg": "none", "typ": "JWT"}
p = {"sub": "u1", "role": "admin", "exp": 9999999999}
tok = b64u_json(h) + "." + b64u_json(p) + "."  # alg:none 签名空置
print("攻击者拼的 alg:none token:", tok)
print("只 decode payload 的角色:", json.loads(base64.urlsafe_b64decode(tok.split(".")[1] + "=="))["role"])

def naive_accept(t):
    hh = json.loads(base64.urlsafe_b64decode(t.split(".")[0] + "=="))
    return hh.get("alg") == "none"

print("天真地接受 none:", naive_accept(tok))

def safe_verify(t, secret=b"real-secret"):
    a, b, c = t.split(".")
    hh = json.loads(base64.urlsafe_b64decode(a + "=="))
    if hh.get("alg") != "HS256":
        return False  # 算法白名单，拒绝 none
    payload = json.loads(base64.urlsafe_b64decode(b + "=="))
    if payload.get("exp", 0) < 9999999998:
        return False
    sig = hmac.new(secret, (a + "." + b).encode(), hashlib.sha256).digest()
    return hmac.compare_digest(sig, base64.urlsafe_b64decode(c + "==") if c else b"")

print("安全验证 alg:none:", safe_verify(tok))
```

预期输出：`天真地接受 none: True`；`安全验证 alg:none: False`。

**实验 3（sqlite3 直跑）：RBAC 水平越权 IDOR / 垂直提权复现与修复**

```python
import sqlite3

c = sqlite3.connect(":memory:")
c.execute("CREATE TABLE notes(id INTEGER PRIMARY KEY, owner TEXT, body TEXT)")
c.executemany("INSERT INTO notes VALUES(?,?,?)", [(1, "alice", "alice日记"), (2, "bob", "bob秘密")])
print("IDOR 只看id: alice 查 2 ->", c.execute("SELECT body FROM notes WHERE id=?", (2,)).fetchone())
print("修复带owner: alice 查 2 ->", c.execute("SELECT body FROM notes WHERE id=? AND owner=?", (2, "alice")).fetchone())
```

预期输出：`IDOR 只看id` 返回 `('bob秘密',)`；修复带 `owner` 返回 `None`。

**实验 4：Cookie 属性 vs `localStorage` 风险对照**

| 存放 | 是否自动随请求带 | XSS 可读 | CSRF 风险 | 正确用法 |
| :--- | :--- | :--- | :--- | :--- |
| Cookie `HttpOnly; Secure; SameSite=Lax/Strict` | 是（同域） | **不可**（`HttpOnly` 拦截） | `SameSite` / CSRF Token 防护 | 会话 / Refresh Token 首选 |
| `localStorage` | 否（需 JS 手动填头） | **可被 JS 窃取** | 无自动携带 | 禁止存长期凭证或敏感 Token |

### D3 常见翻车排查表

| 症状 | 根因 | 排查方向 | 修复措施 |
| :--- | :--- | :--- | :--- |
| 伪造 `role=admin` 生效 | 接受 `alg:none` 或未验签 | 解码 Header 看 `alg` 并测篡改签名 | 算法白名单 + 恒定时间验签 |
| 过期 Token 仍可访问 | 未校验 `exp` | 用过期 Token 调接口 | 必校 `exp/nbf`，时钟容差 ≤ 60s |
| 改 ID 可看他人订单 | IDOR 漏归属过滤 | 用 A Token 改 ID 测 | SQL 必带 `owner_id/tenant_id` |
| 普通用户调通删库接口 | 仅靠前端隐藏按钮 | 直调管理接口 | 服务端强制权限点校验 |
| XSS 后长期登录态失窃 | Token 存 `localStorage` | 核查前端存储位置 | 换用 `HttpOnly+Secure+SameSite` Cookie |

### D4 验收题（4 题，先作答再展开）

<details>
<summary>1. OAuth 2.1 为什么必须 PKCE？code_verifier 和 code_challenge 如何匹配？</summary>
防止授权码在回调途中被拦截换取 Token。客户端生成随机 `code_verifier`（43–128 字符），授权请求传 `code_challenge = BASE64URL(SHA256(verifier))` 与 `S256`；换 Token 时提交原 `verifier` 由服务端重算比对。
</details>

<details>
<summary>2. 收到 `alg:none` 的 JWT 为何必须拒收？还需校验哪些声明？</summary>
`alg:none` 无有效签名，任意攻击者可伪造 Payload。必须锁死算法白名单（如 `RS256/ES256`）、验签并核对 `iss / aud / exp / nbf`，密钥经 KMS 管理与轮换。
</details>

<details>
<summary>3. 水平越权和垂直提权各举一例并给出修法？</summary>
水平越权 IDOR：A 请求 `/notes/2` 读取 B 笔记 → SQL 增加 `AND owner_id = current_user`；垂直提权：普通用户直调 `/admin/delete` → 后端接口层强制校验原子权限点。
</details>

<details>
<summary>4. 会话 Token 放 Cookie 还是 `localStorage`？三种 Cookie 属性各自防什么？</summary>
优先 Cookie：`HttpOnly` 防 JS/XSS 读取；`Secure` 限 HTTPS 传输；`SameSite=Lax/Strict` 缓解跨站 CSRF。`localStorage` 遇 XSS 会被直接读走。
</details>

---

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. Web / SaaS 后台优先采用 **`HttpOnly; Secure; SameSite=Lax` Cookie + Redis Session**，避免把长效 JWT 存入 `localStorage`。
2. 防水平越权（IDOR/BOLA）依赖服务端与数据层：每条读写删 SQL 必带 `tenant_id / user_id` 归属条件（或叠加 PG RLS），并保留越权自动化用例。
3. JWT 强制算法白名单与 `kid` 密钥轮换，校验 `iss / aud / exp / nbf`，Payload 不存隐私数据。

### 二、新人高频故障与排查顺序
> ⚠️ 典型事故：JWT 未验签或接收 `alg:none`；只校登录态漏校对象归属引发 IDOR；密码使用 MD5/SHA-256 裸哈希；CORS 在带凭证时反射任意 Origin。排查顺序：① 核查所有按 ID 访问接口的归属 SQL；② 密码算法升级 `Argon2id/bcrypt`；③ 启用短 Access + 可吊销 Refresh 轮换链。

### 三、随身工具箱与组合用法
- `jwt-cli` / **本地离线脚本**（解析 Header/Payload/过期时间，绝不向第三方网页粘贴生产密钥）
- **Keycloak** / **Authentik** / **Casbin** / **OPA**（成熟开源 IdP 与策略引擎）
- **OWASP ASVS 清单**（上线前逐条核验认证授权防线）

> **组合口诀**：认证采用成熟标准（OIDC/OAuth 2.1 + PKCE）→ 会话 Cookie 挂齐三属性 → 越权防线钉死在 SQL 与自动化回归测。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`JWT`** | JSON Web Token | 带签名防篡改的电子通行证，常保存登录态 |
| **`OAuth`** | Open Authorization | 第三方授权协议（如微信/GitHub 登录而不交出密码） |
| **`PKCE`** | Proof Key for Code Exchange | 给手机端/前端 OAuth 登录加的一次一密防拦截保护 |
| **`CSRF`** | Cross-Site Request Forgery | 跨站请求伪造：坏网站借已登录浏览器偷发请求 |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`RBAC`** | Role-Based Access Control | 基于角色的权限控制：权限挂角色，人进角色 |
| **`OWASP`** | Open Worldwide App. Security Project | 权威 Web 安全组织，每年发布常见漏洞清单 Top 10 |
| **`OIDC`** | OpenID Connect | 在 OAuth 2.0 之上提供身份认证的现代登录协议 |
| **`XSS`** | Cross-Site Scripting | 跨站脚本攻击：往网页塞恶意 JS 偷凭证或冒充操作 |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`SHA-256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对安装包是否被篡改 |
| **`Passkey`** | Passkey（通行密钥） | 用指纹/面容替代密码的防钓鱼登录技术 |
| **`KMS`** | Key Management Service | 密钥管理服务：集中保管、轮换和审计加密主密钥 |
| **`CORS`** | Cross-Origin Resource Sharing | 浏览器同源安全放行规则，前后端不同域名常报它 |


### 精通级毕业验收项目与交付标准（服务端认证授权与身份安全：Session / JWT / OAuth 2.1 / OIDC / RBAC / Passkey）

- **综合实战任务**：针对本课核心场景设计完整契约与状态机（含幂等、权限归属、对账或限流方案）。核心检验术语：`JWT`、`OAuth`、`PKCE`、`CSRF`。
- **安全与边界红线**：涉及资金与身份严格保留可追溯审计流水。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 任何重试、越权参数或部分失败都不会造成重复扣费或越权泄密 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只靠前端隐藏按钮防越权，或未做唯一幂等键防并发重放 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
