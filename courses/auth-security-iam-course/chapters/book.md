# 认证授权、身份安全与全端登录实战（48 课 + 附录）


> *安全红线：本课全部示例仅用于自有系统防御性架构设计与合法授权测试。不自研加密算法；密码必须使用 `Argon2id` 或 `bcrypt` 慢哈希；生产签名密钥、数据库口令与 OAuth（第三方授权登录框架） `client_secret` 必须由 KMS / Vault / 环境变量注入，严禁硬编码入库或提交 Git。RFC、库版本与参数基线以 OWASP 及官方最新文档为准。*

> **前置知识与本课定位**：请先完成 [《服务端零基础导论》](../backend-zero-to-first-api/服务端开发零基础入门导论_从请求到上线第一个API教程.html) 与 [《现代 API 架构》](../api-grpc-graphql-course/现代API架构与跨语言通信_REST_gRPC_GraphQL_WebSocket教程.html)。登录、鉴权、权限隔离与防越权是所有后端系统的核心防线。

> **主流开发工具与安全核验环境**：代码与策略编写使用 **VS Code（REST Client / YAML / Docker / Git 扩展）** 或 **JetBrains 系列（IntelliJ IDEA / GoLand / PyCharm）**，不用系统记事本。调试与审计配合 **Bruno / Postman**、**Keycloak / Authentik**、**jwt-cli（本地离线解码，绝不将生产密钥粘贴至在线网站）** 与 **OWASP ASVS 清单**。

## 第一篇：服务端认证授权与身份安全（IAM）（第 1–24 课）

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
**一句话：交互式选型器：Session vs JWT vs OAuth 2.1 怎么选。**

先按客户端形态、跨域需求与“即时踢人下线”要求完成架构选型：

<!-- WIDGET:auth_flow_lab -->

- Session、JWT 和 OAuth 2.1 解决的不是同一个问题。 Session 适合浏览器单体或需要立即撤销的登录态：浏览器只拿随机 Session ID，服务器保存会话，退出、封禁和权限变更可通过删除/更新会话即时生效，代价是需要共享会话存储并处理过期清理。
- JWT 适合服务间传递短期身份声明或跨域 API，优点是无需每次查库，但撤销困难，必须短有效期、密钥轮换和黑名单/版本号机制；不要把用户密码、手机号等敏感信息直接塞进 payload。
- OAuth 2.1 是授权委托框架，不是“登录协议”的同义词，适用于第三方应用代表用户访问 API；OIDC 才是在其上做身份认证的常用层。

- 选型先问四件事：客户端是浏览器、移动端还是服务；是否需要单点登录和第三方授权；退出/封禁是否要求秒级生效；是否有多服务共享身份。
- 常见错误是“前后端分离就必须 JWT”，结果 Token 无法撤销、刷新 Token 泄露、前端把 Token 放 localStorage 被 XSS 读取；更稳的是 BFF 或 HttpOnly Cookie + 服务端会话，或短 Access Token + 可轮换 Refresh Token，并明确 CSRF、XSS 和 CORS 防护。
- 验收时画出登录/刷新/退出/撤销流程，列出每种方案的状态存哪、谁签发、有效期、撤销方式和失败时用户体验，不能只写一个“我们用了 JWT”。
### 第 5 课 `【核心必学】` 浏览器安全三属性：`HttpOnly`、`Secure`、`SameSite`

使用 Cookie 承载登录态时，三项响应属性缺一不可：

```http
Set-Cookie: sid=c9f8...random_256bit...; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=604800
```

| 属性 | 防御目标 | 缺失风险 |
| :--- | :--- | :--- |
| **`HttpOnly`** | 阻止 JS 通过 `document.cookie` 读取 | 页面一旦出现 XSS（跨站脚本攻击），攻击脚本一行代码偷走会话 ID |
| **`Secure`** | 仅在 HTTPS 加密信道传输 | 明文 HTTP 嗅探、公共 Wi-Fi 中间人劫持 |
| **`SameSite=Lax` / `Strict`** | 限制跨站请求自动附带 Cookie | 跨站表单自动携带 Cookie 触发 CSRF 伪造操作 |

高敏后台（如财务、权限管理）建议设为 `SameSite=Strict` 并叠加 **CSRF Token**（Synchronizer Token）或强制校验 `Origin` / `Referer` 请求头与自定义请求头双保险。

---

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
#### 核心内容

**一句话：JWT 结构拆解：Base64 不是加密。**

JWT 由点号分隔的三段组成：**`Header.Payload.Signature`**。
- **Header**：声明算法与密钥编号（`{"alg":"RS256","typ":"JWT","kid":"key-2026-q4"}`）。
- **Payload**：公开声明（`sub / iss / aud / iat / nbf / exp / jti`）。**Base64URL 是编码而非加密**，任何人复制粘贴即可读取，严禁放入密码、手机号、身份证号、邮箱隐私或银行卡号。
#### 核查与边界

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
登录成功 ──► 下发短命 Access Token (5~15 分钟) + 长命 Refresh Token
  (7~30 天，DB 仅存 SHA-256 哈希)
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

-- 2a. 若返回 1 行：立即在同一事务插入新行（同 family_id，全新 rando
  m refresh_hash）并签发新 Access Token
-- 2b. 若返回 0 行：再查该 hash 是否存在于历史记录中：
--     - 若存在且 revoked_at IS NOT NULL（已轮换过的旧令牌被重放！）
--       → 立即执行整链吊销：
UPDATE user_sessions
SET revoked_at = NOW()
WHERE family_id = (SELECT family_id FROM user_sessions WHERE refresh
  _hash = $1)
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

### 第 11 课 `【核心必学】` 3 分钟分清 OAuth 2.1（授权）与 OIDC（认证）

- **OAuth 2.1（授权 — 发门禁卡）**：解决“允许第三方 App 读取你的日历/仓库，而不交出密码”。**重要变化**：OAuth 2.1 草案废除了不安全的 **Implicit 隐式模式** 与 **密码模式（ROPC）**，统一强制授权码模式 + **PKCE**。
- **OIDC（OpenID Connect — 发身份证）**：构建在 OAuth 2.1 之上，多签发一张 **`id_token`（JWT）**，精确证明当前登录者身份，是 Google / Apple / 企业微信单点登录的标准协议。
- 配套代码实战详见 [《全端登录与第三方授权实战》](../auth-security-iam-course/服务端认证授权与身份安全_Session_JWT_OAuth21_OIDC_RBAC教程.html)。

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
**一句话：Client Credentials、API Key 与 mTLS。**

| 场景 | 推荐机制 | 关键安全措施 |
| :--- | :--- | :--- |
| **开放平台外部开发者** | 带前缀 **API Key**（如 `sk_live_...`） | DB 仅存 SHA-256 哈希；明文仅创建时展示 1 次；附带最小 `Scope` 与到期轮换 |
| **Partner / 微服务后端** | OAuth **`client_credentials`** | 短期 Access Token + 按租户限流 |
| **金融 / 零信任核心内网** | **mTLS 双向 TLS 证书** | 自动化短有效期证书签发与轮换 |

- 服务间认证（M2M）要让机器身份可轮换、可审计、最小权限，而不是复制一个长期 API Key 给所有服务。
- Client Credentials 适合服务向授权服务器换取短期 Access Token，可带 audience、scope 和过期时间；API Key 实现简单但容易泄露、难以细粒度授权，适合低风险或作为辅助标识，必须按服务独立、可轮换、限制来源 IP/环境并禁止写进日志；mTLS 用双方证书建立强身份，适合内网高敏链路，但要处理证书签发、轮换、吊销和时钟。
- 最终按风险选择或组合，不要只凭“内网所以安全”。

- 落地时给每个调用方独立 `client_id`、密钥/证书和作用域，按环境隔离，Token 只发最小 audience 和 scope；接收方校验签名、issuer、audience、过期时间和重放保护，不能只解码不验签。
- 密钥放密钥管理器，支持双密钥轮换；日志只记录调用方 ID 和结果，不打印 Token、私钥和完整请求头。 监控异常调用量、失败率和地理位置/来源变化。 验收时验证：一个服务的凭证不能访问另一个服务的数据；旧凭证轮换后按窗口失效；服务下线能立即吊销。
- 错误做法是共享万能密钥、把 Key 写进源码或把“能连通”当作认证通过。
### 第 16 课 `【核心必学】` 零信任、CORS（跨域资源共享） 白名单与 SSRF / CSRF 防御闭环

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

### 第 17 课 `【核心必学】` RBAC（基于角色的权限控制） 标准五表设计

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
**一句话：SaaS 多租户数据隔离 3 方案对比。**

| 方案 | 隔离强度 | 运维/硬件成本 | 迁移与连接池复杂度 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| **共享库共享表（`tenant_id` 列）** | 逻辑隔离（依赖统一拦截器/RLS） | **最低** | 低 | 90% 中小与成长型 SaaS |
| **共享库独立 Schema** | 命名空间隔离 | 中 | 中（DDL 需逐 Schema 跑） | 百级中型 B 端企业客户 |
| **独立数据库实例** | **物理强隔离** | 最高 | 高（需多路由连接池） | 银行、政企、强合规大客户 |

- SaaS 多租户隔离有三种常见路线：独立数据库（每租户一套库，隔离最强但成本和迁移复杂）、共享数据库独立 schema（中等隔离，适合租户数量可控且需要独立备份/权限）、共享表加 `tenant_id` 行级过滤（成本低，适合大量中小租户，但所有查询、缓存、消息、文件路径和后台任务都必须带租户条件）。
- 没有一种方案天然安全，关键是把“租户上下文”从请求入口绑定到数据库访问层，不能靠每个开发者记得写 WHERE。

- 共享表方案要在数据库访问层统一注入租户条件，配合行级安全/唯一约束（如 `(tenant_id, email)`）、跨租户 ID 校验和管理员审计；异步任务、导出、缓存键、对象存储路径和日志也要带租户隔离，否则一个后台查询就可能泄露全量数据。
- 租户迁移/备份恢复要有校验，缓存穿透和 IDOR 测试必须覆盖普通用户、租户管理员和平台管理员。 验收产出是一张隔离矩阵：数据库、缓存、对象存储、消息、搜索、导出和日志各自的租户字段、强制点与测试证据；错误做法是前端传 `tenantId` 就相信它，或在应用层偶尔漏写过滤条件。
### 第 21 课 `【核心必学】` 权限变更实时生效与前端按钮隐藏的真相
**一句话：权限变更实时生效与前端按钮隐藏的真相。**

- **前端隐藏/禁用按钮的安全度为 `0`**，攻击者可绕过 UI 直接发送 `curl -X DELETE /api/users/42`。 真正防线在服务端接口鉴权与 SQL 归属约束。
- 同时，缓存用户权限集合时应引入 `perm_version` 版本号或通过 Redis Pub/Sub 失效通知，确保管理员收回权限后下一次请求立即被拦截。

---

- 权限变更要区分“服务端立即生效”和“前端按钮是否隐藏”。 服务端必须每次请求校验当前权限或校验可撤销的权限版本；只在前端隐藏按钮不是安全措施，用户可以用旧页面、接口控制器或重放请求绕过。
- 若使用 JWT 内嵌角色，权限变更要等 Token 过期，必要时提高刷新频率、维护版本号/黑名单或对高风险操作回源查询；缓存权限也要设短 TTL 或主动失效。 前端按钮隐藏只是减少误操作和改善体验，真正阻断要在 API 与数据访问层。

- 实现上可以给用户/会话维护 `permission_version`，角色或策略变更时递增，网关或服务发现版本不匹配就要求刷新/拒绝；WebSocket、SSE 和表单提交也要重新校验，不能只验证连接建立时身份。 测试要覆盖：移除权限后旧页面点击、刷新页面、直接调用接口、并发请求和权限恢复；后台任务不能继承过期的用户权限。
- 验收时记录权限变更时间、生效时间和各渠道行为，确保高风险动作（导出、退款、删除、管理设置）在服务端即时拒绝，并且前端在收到 403 后能清理缓存、提示重新登录或隐藏入口。
### 第 22 课 `【核心必学】` MFA（TOTP 动态码 / 恢复码）与防钓鱼

后台管理员与资金敏感账户应强制启用 **MFA（多因素认证）**：
- **首选 `TOTP`（RFC 6238）**：绑定 Google / Microsoft Authenticator 或 1Password 等验证器；同时生成 `8–10` 个一次性随机恢复码（**数据库仅存哈希**，防管理员丢失手机导致锁死）。
- **警惕短信验证码风险**：短信面临 SIM 卡交换与通道拦截风险，高危操作（改管理员、大额提现）优先采用 TOTP、FIDO2 硬件密钥或 Passkey。

- MFA 的核心是“密码之外再证明一次你持有某物”，TOTP 动态码、WebAuthn/Passkey、推送确认和安全密钥都属于不同强度。
- TOTP 的实现要注意：密钥只在注册时本地生成或安全分发并加密存储，验证时允许有限时钟偏移但防重放（同一时间窗的验证码只能使用一次），限制尝试次数并延后/锁定暴力尝试；恢复码必须一次性使用、哈希存储、数量有限、展示后不再明文保存。 MFA 不能通过短信作为唯一高强度方案，短信可被换卡/拦截，应提供更强选项或明确风险。

- 防钓鱼要看注册、登录和重置流程：不要在邮件/短信里让用户把验证码发给客服；MFA 重置需要有身份核验、冷却期和通知；新设备登录、批量导密钥、修改 MFA 方式应要求再次验证，并给原设备发送安全通知。
- 前端不要把 TOTP secret 放进 URL/localStorage 或日志，后端校验失败返回统一错误，避免枚举账号状态。
- 验收产出是 MFA 状态机：未绑定、验证中、已绑定、恢复码使用、丢失设备重置，每一步有权限、冷却、审计和测试；错误做法是只用 6 位码但没有防重放、没有恢复方案，或把“设置 MFA”当作不会被绕过的绝对保证。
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

## 第二篇：全端登录与第三方授权实战（Google/微信/QQ）（第 25–48 课）

### 第 25 课 `【零基础必修】` 登录到底在解决什么？（认证 AuthN vs 授权 AuthZ）
很多新手把“登录”和“权限”混为一谈，写出各种漏洞。先用门禁卡做个生活比喻，1 分钟分清两个词：
- **认证（Authentication / AuthN）**：回答 **“你是谁？”** —— 例如你用账号密码、短信验证码、刷脸、Google / 微信 / QQ 登录证明身份；
- **授权（Authorization / AuthZ）**：回答 **“你能干什么？”** —— 例如普通用户只能看自己的订单，管理员才能删商品、退款。

**为什么现在几乎所有网站和 App 都要加第三方登录（Google / 微信 / QQ）？**
1. **零门槛转化**：新用户最讨厌填表注册设密码，点一下“微信登录 / Continue with Google” 2 秒进首页，留存率大幅提高；
2. **减少密码托管风险**：用户密码由 Google/腾讯的大厂安全团队保管，你的小站少存一份密码就少一份撞库泄露风险；
3. **跨端串联身份**：借助手机号、`UnionID` 或已验证邮箱，能把 PC 网页、手机 H5、小程序、App 里的同一位用户无缝认出来。

> **大白话口诀**：第三方登录本质是 **“你找个大家都信的大厂开介绍信（签名的令牌/临时授权码），后端核验介绍信是真的之后，再给你自家系统发一张门禁卡（Session / Token）！”**


#### 全端登录与第三方授权核心文件/配置清单

- **必备配置**：回调域名（Redirect URI 白名单）、`AppID / AppSecret`（仅存服务端环境变量，严禁进前端）、`state` 防 CSRF（跨站请求伪造） 随机数、JWT/Session 存储表与账号绑定关联表（`user_oauth_identities`）。


> **主流开发工具 / IDE**：推荐使用 **VS Code（Remote-SSH / YAML / Docker / Git 扩展）** 或 **JetBrains 系列 IDE**，**勿用系统记事本编写代码与配置**。

### 第 26 课 `【零基础必修】` 四种登录底座一表看懂：Session、JWT、OAuth 2.0 与 OIDC
写第三方登录前，先把这 4 个高频英文词翻译成人话，以后看任何官方文档都不再发懵：

| 术语 | 一句话人话解释 | 典型用途 | 最常见误区 |
| :--- | :--- | :--- | :--- |
| **Session + Cookie** | 后端内存/Redis 记一张名册，浏览器只拿随机编号 `sid`（存 Cookie） | 传统 PC 网站、后台管理系统、需要“立即踢人下线”的业务 | 以为跨子域或手机 App 不能用 |
| **JWT（Access Token）** | 后端把用户 ID 和过期时间打包签名成一串字符串发给客户端，每次请求自带 | 移动端 App、前后端分离 API、微服务间鉴权 | 把敏感密码放 Payload（**Base64 明文，谁都能解码看！**）；没设计吊销机制 |
| **OAuth 2.0（授权码）** | **“授权协议”**——用户去 Google/微信/QQ 同意授权后，带一个一次性短命 `code` 回你后端换 `access_token` | 微信登录、QQ 登录、GitHub 登录、读取第三方昵称/头像 | 把 `client_secret` 放前端，直接从浏览器换 `access_token` |
| **OIDC（OpenID Connect）** | 在 OAuth 2.0 之上加了一层 **“身份证明”**——额外返回一个大厂私钥签名的 **`ID Token`（JWT）** | **Google 登录**、Apple 登录、企业单点登录（SSO） | 拿到 `ID Token` 不在后端验签，直接解码 `sub`/`email` 就登录 |

**核心流程时序图（所有 OAuth 2.0 授权码模式通用）：**
```text
用户浏览器/App ──①点击"微信/QQ/Google 登录"──▶ 第三方授权页（带 appi
  d + redirect_uri + state）
                                                     │
                                              ②用户点击同意授权
                                                     ▼
你的业务后端 ◀──③带一次性 code + state 回调────── 第三方重定向回 red
  irect_uri
     │
├──④后端核对 state 防伪 + 用 code + client_secret 换 access_token /
  id_token（走服务端 HTTPS！）
     ├──⑤查 user_identities 表找本地用户（没有就建新号）
└──⑥签发自家系统登录态（HttpOnly Cookie 或自家 JWT + Refresh Token）
```

### 第 27 课 `【核心必学】` 防串号的用户表设计（避免在 `users` 表堆砌第三方字段）
#### 核心内容

**一句话：防串号的用户表设计（避免在 users 表堆砌第三方字段）。**

新手最爱这样建表：`users(id, phone, google_id, wechat_openid, wechat_unionid, qq_openid, qq_unionid, ...)`——接第 4 个渠道（比如 Apple、GitHub、飞书）就要改表结构，而且同一用户绑两个渠道极易写乱。

**生产级标准设计永远拆成 2 张核心表（+ 1 张刷新令牌表）：**

```sql
-- 1. 自家核心用户表：只存业务属性，和具体登录渠道彻底解耦！
CREATE TABLE users (
  id              BIGINT PRIMARY KEY,
  nickname        VARCHAR(64) NOT NULL,
  avatar_url      VARCHAR(512) NULL,
primary_email VARCHAR(190) NULL UNIQUE, -- 仅在验证通过后才填入！
  email_verified  TINYINT(1) NOT NULL DEFAULT 0,
primary_phone VARCHAR(32) NULL UNIQUE, -- 仅在短信验证码校验后填入！
status VARCHAR(16) NOT NULL DEFAULT 'ACTIVE', -- ACTIVE / BANNED / D
  ELETED
  created_at      DATETIME NOT NULL
);

-- 2. 第三方身份绑定表：一个 user 可以绑 Google + 微信 + QQ + 密码！
CREATE TABLE user_identities (
  id                BIGINT PRIMARY KEY,
  user_id           BIGINT NOT NULL,
provider VARCHAR(24) NOT NULL, -- 'google' / 'wechat_open' / 'wechat
  _mp' / 'qq' / 'password'
provider_uid VARCHAR(128) NOT NULL, -- Google 用 sub；微信/QQ 优先用
  unionid，单应用用 openid
app_scope VARCHAR(64) NOT NULL DEFAULT 'global', -- 区分同平台不同 A
  ppID 的 openid
union_id VARCHAR(128) NULL, -- 微信/QQ 跨应用统一标识（若有）
password_hash VARCHAR(255) NULL, -- 仅 provider='password' 时存 Argo
  n2id/bcrypt 哈希
  provider_email    VARCHAR(190) NULL,
  email_verified    TINYINT(1) NOT NULL DEFAULT 0,
raw_profile_json JSON NULL, -- 脱敏留痕，绝不存明文 access_token！
  created_at        DATETIME NOT NULL,
  UNIQUE KEY uk_provider_uid (provider, app_scope, provider_uid),
  INDEX idx_user_id (user_id)
);
```

#### 核查与边界

- **设计精髓**：以后再加 Apple、GitHub、抖音登录，**`users` 表一行字段都不用改**，只在 `user_identities` 多插一种 `provider`。
### 第 28 课 `【核心必学】` 基础账号密码 & 短信/邮箱验证码登录安全底线
即使接了 Google / 微信 / QQ，很多产品仍然保留“手机号验证码”或“邮箱 + 密码”兜底。别让兜底入口成为全站最弱木板：
1. **密码存储严禁明文或 MD5/SHA1/SHA256！** 必须使用带随机盐的抗暴力慢哈希算法：**`Argon2id`（首选）** 或 **`bcrypt`（成本因子 ≥ 10）**，同时对常见弱密码（如 `123456`、`qwerty`）做注册拦截；
2. **短信验证码防刷“6 件套”**（没做防刷，一夜被黑产刷爆 5 万块短信费！）：
   - 单个手机号 **60 秒**冷却 + 每日上限（如 5–10 条）；
   - 同 IP 每小时/每日限流 + 同设备指纹限流；
   - 发短信前必过 **行为/图形验证码**（极验/Turnstile 等，按真实业务风控等级开启）；
   - 验证码存 Redis 设 **5 分钟过期**、**一次性销毁**（校验成功立刻 `DEL`）、**连续输错 5 次立即作废**；
   - 比较验证码时防时序泄露，且严禁在前端响应或日志里明文打印验证码！
3. **邮箱登录与找回密码**：重置密码链接必须用高强度随机 Token（≥ 32 字节），设 15–30 分钟过期且用完即失效；**绝不在报错里提示“该邮箱不存在”**（改为统一“若邮箱已注册，我们已发送验证邮件”，防止黑客批量枚举用户！）。

### 第 29 课 `【核心必学】` 登录系统防攻击 5 条铁律（漏 1 条就可能被盗号）
1. **CSRF 防护——必校验 `state`**：发起跳转授权前，后端生成加密随机 `state` 存入当前浏览器 `HttpOnly Cookie`（或绑定会话的 Redis，TTL 5 分钟）；回调时比对 URL 的 `state` 是否完全一致，不一致直接拒收并一次性销毁。
2. **拦截劫持——移动端/SPA 必开 `PKCE`**：客户端生成随机 `code_verifier`，只把它的 `SHA256` 摘要 `code_challenge` 发给授权页；后端换 Token 时传回原 `code_verifier`，哪怕授权码 `code` 在半路被恶意 App 拦截也换不到令牌。
3. **`redirect_uri` 严格精确匹配白名单**：绝不允许动态拼接用户传的 `?redirect=http://evil.com`（开放重定向漏洞），只在自家合法路径内跳转。
4. **浏览器登录态优先存 `HttpOnly + Secure + SameSite=Lax` Cookie**：别把长期有效的 `Refresh Token` 直接裸放进 `localStorage`（一旦出现 XSS 漏洞，一行 JS 就能把全站用户 Token 偷走）；
5. **用短命 `Access Token`（15 分钟–2 小时）+ 轮换 `Refresh Token`（7–30 天）**：每次刷新签发新 `Refresh Token` 并作废旧的，一旦发现旧令牌被重复使用，说明可能泄露，立刻冻结整个会话链强制重新登录。

### 第 30 课 `【核心必学】` Google Cloud Console 配置全景：三端 Client ID 与发布状态
打开 [Google Cloud Console](https://console.cloud.google.com/) → 新建项目 → `APIs & Services` → 配置 **`OAuth consent screen`（OAuth 同意屏幕）** 与 **`Credentials`（凭据）**，新手最容易踩 3 个坑：
1. **Consent Screen 选“外部（External）”时注意状态**：
   - 处于 **`Testing`（测试状态）** 时，**只有你在控制台手动添加的 Test users（最多 100 个 Gmail）能登录**，别人点了直接报 `Access blocked: app has not completed Google verification process`。
   - 正式上线要切到 **`In production`（已发布）**：如果只申请基础身份权限 **`openid email profile`**（非敏感范围），通常无需漫长的安全审计即可直接供全球用户登录；若申请 Gmail/Drive 读写等敏感/受限权限则必须走 Google 官方审核。
2. **按端分别创建 Client ID**：
   - **Web application**（PC 网站与后端验签用）：填写 `Authorized JavaScript origins`（如 `https://yourdomain.com`，本地调试允许 `http://localhost:3000`）和 `Authorized redirect URIs`；
   - **Android**：填写 `Package name` + **`SHA-1` 签名指纹**（注意：**Debug 签名、本地 Release 签名、Google Play App Signing 上架签名，3 个 SHA-1 往往不一样！** 必须全配齐否则上线后登录必挂）；
   - **iOS**：填写 `Bundle ID`，并拿到对应的 `REVERSED_CLIENT_ID` 用于配置 URL Scheme。
3. **关键技巧**：移动端最终要把 `ID Token` 发给你**自家后端**验签时，Android 和 iOS 端申请 `ID Token` 必须传入 **`Web Client ID`（即 `serverClientID`）**，这样后端 `aud` 统一核对这一个 Web Client ID 就行。

### 第 31 课 `【核心必学】` PC 网页端 Google 登录：GIS（Google Identity Services）实战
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

### 第 32 课 `【核心必学】` 移动端 Google 登录：Android Credential Manager 与 iOS SDK
1. **Android 端（官方推荐新版 `Credential Manager API`）**：
   - 旧的 `GoogleSignInClient` 已逐步废弃！新版统一用 Jetpack **`androidx.credentials:credentials`** + `com.google.android.libraries.identity.googleid:googleid`，同时兼容 Google 账号一键登录与 **Passkey（通行密钥）**；
   - 构造 `GetGoogleIdOption` 时把 **`setServerClientId(WEB_CLIENT_ID)`** 传进去，并建议传入后端下发的随机 **`setNonce(nonce)`** 防重放；
   - 拿到 `GoogleIdTokenCredential.idToken` 后立刻 `POST` 给自家后端验签，**绝不在 Android 本地解码直接进主页！**
2. **iOS / macOS 端（Google Sign-In for iOS SDK）**：
   - 在 `Info.plist` 配好 `GIDClientID`（iOS Client ID）和 `GIDServerClientID`（Web Client ID），以及 URL Schemes（`REVERSED_CLIENT_ID`）；
   - 调用 `GIDSignIn.sharedInstance.signIn(withPresenting:)`，从 `result.user.idToken?.tokenString` 取出 ID Token 发后端验签。
   - **重要上架提醒**：只要你的 iOS App 放了 Google 登录，提交 App Store 审核时通常需要**同步提供 Sign in with Apple**（详见第 22 课）。

### 第 33 课 `【核心必学】` 后端验真 Google ID Token 核心 5 步（附 Node / Python / Java / Go）
#### 核心内容

**一句话：后端验真 Google ID Token 核心 5 步（附 Node。**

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
#### 核查与边界

  - **Go**：`google.golang.org/api/idtoken` → `idtoken.Validate(ctx, rawToken, clientId)`
### 第 34 课 `【进阶精通】` Google 登录常见坑位 & 国内用户网络现实提醒
1. **坑 1：本地 `localhost` 登录弹窗闪退或报 `origin_mismatch`** → 在 Cloud Console 的 `Authorized JavaScript origins` 同时加上 `http://localhost` 和 `http://localhost:5173`（**注意端口和协议都要完全匹配！**）；
2. **坑 2：Android Debug 包能登录，上传 Google Play 后点登录报 `10 / DEVELOPER_ERROR`** → 忘了把 **Google Play Console → App Signing 里的 `App signing key certificate` 的 SHA-1** 加到 Google Cloud Console 的 Android 凭据里。
3. **坑 3：中国大陆网络可达性现实** → Google 账号服务在中国大陆网络环境下通常无法直连；面向**纯国内用户**的产品应以**微信 / 手机号 / QQ** 为主；面向**出海 / 跨境 / 海外 App** 的产品则必须把 **Google + Apple 登录** 放第一位！后端服务器若部署在海外云机房，可直接连 Google JWKS 校验接口。

### 第 35 课 `【核心必学】` 微信开放平台 vs 公众平台：彻底搞懂 `OpenID` 与 `UnionID`。
刚接微信的人 90% 会晕在“开放平台、公众号、小程序、商户平台”4 个后台里，这张图帮你 30 秒分清：
- **微信公众平台（`mp.weixin.qq.com`）**：管理 **公众号** 和 **小程序**（各有一个独立 `AppID` / `AppSecret`）；
- **微信开放平台（`open.weixin.qq.com`）**：管理 **PC 网站应用** 和 **移动 App**（通常需企业/个体户资质并完成开发者认证，参考费用约 300 元/年，以官网最新标准为准），**最重要的作用是绑定所有公众号+小程序+App+网站，打通 `UnionID`！**

**`OpenID` vs `UnionID` 生死区别：**
- **`OpenID`**：同一用户在你**某一个具体 `AppID` 下**的唯一编号。你的小程序和你的 PC 网站 `AppID` 不同 → 同一用户拿到的 `openid` **完全不同！**
- **`UnionID`**：同一用户在你**同一个微信开放平台账号下所有已绑定应用**里的**全局唯一编号**！无论用户先在小程序点登录，还是后来在 App、PC 网站扫码，只要绑定了同一个开放平台，拿到的 **`unionid` 一模一样**，天然打通全端资产。

> **重要提醒**：如果项目早期先上线了小程序，**在有用户数据之前就尽早把小程序绑定到微信开放平台！** 晚绑虽然也能拿到 `unionid`，但老用户历史表里只存了 `openid`，迁移合并时会非常痛苦。

### 第 36 课 `【核心必学】` PC 电脑网站：微信扫码登录（`qrconnect` 与内嵌 `wxLogin.js`）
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

### 第 37 课 `【核心必学】` 微信内 H5 / 公众号网页授权（`snsapi_base` vs `snsapi_userinfo`）
当用户在**手机微信里面点开你的 H5 网页链接**时，不需要弹出二维码，可以直接唤起公众号网页授权。
- **两种 `scope` 授权范围**：
  1. **`snsapi_base`（静默授权）**：用户完全无感知，直接重定向回来带 `code`，**只能拿到 `openid`**（适合仅识别老用户身份或拿 `openid` 发起 JSAPI 支付）；
  2. **`snsapi_userinfo`（显式授权）**：会弹出“确认登录”授权页（未关注公众号也能用！），可进一步拉取昵称/头像，且绑定开放平台后可拿到 **`unionid`**。
- **高频 3 大坑位**：
  - 公众号后台 **“网页授权域名”** 必须精确配好（不带 `http://` 且需放验证 `.txt` 文件到域名根目录）；
  - **绝不能用 `snsapi_userinfo` 无限循环跳转**：若用户点了“拒绝”，重定向回来**没有 `code`**，你的页面要友好提示“取消登录”而不是再次跳回授权页死循环！
  - 在 **微信外部手机浏览器**（Safari/Chrome）里，公众号网页授权**调不起来**——应改用短信登录或引导回微信打开（网站应用 `qrconnect` 也主要是 PC 扫码场景）。

### 第 38 课 `【核心必学】` 微信小程序登录：`wx.login()` + 后端 `code2Session` 完整闭环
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

### 第 39 课 `【进阶精通】` 移动 App 微信登录（Android / iOS OpenSDK）要点
在微信开放平台创建 **移动应用** 并审核通过后，接官方 OpenSDK 唤起微信 App 授权：
- **Android 端**：必须核对微信后台填的 **`包名（ApplicationId）`** 和 **发布签名 MD5/小写签名值**（改了 Debug/Release 签名立刻无法拉起）；在 `AndroidManifest.xml` 中配 `<queries><package android:name="com.tencent.mm" /></queries>` 兼容 Android 11+ 包可见性，并按约定包路径放置 `WXEntryActivity` 接收回调的 `code`；
- **iOS 端**：**必须配置并验证 `Universal Links`（通用链接）**！域名要支持 HTTPS 且在根目录部署 `apple-app-site-association`（无 `.json` 后缀），配置有误时微信跳回 App 会反复弹“由于应用 universal link 校验不通过，无法完成微信登录”；
- **未安装微信兜底**：调用前检测 `isWXAppInstalled()`，若用户没装微信（尤其海外或 iPad 用户），必须隐藏或降级提示改用手机号/邮箱/Apple/Google 登录——**否则 iOS App Store 审核极易以“无替代登录方式”打回！**

### 第 40 课 `【核心必学】` QQ 互联平台准备：`AppID` / `AppKey`、备案域与 `UnionID` 开通
打开 [QQ 互联官网](https://connect.qq.com/) 完成开发者注册与实名认证，创建“网站应用”或“移动应用”，重点确认 3 件事：
1. **ICP 备案强制要求**：PC 网站回调域必须已完成工信部 ICP 备案，且网站页脚备案号与主体信息可正常访问审核（测试期间记得准备清晰可打开的页面截图）；
2. **分清 `AppID` 与 `AppKey`**：`AppID` 公开放在前端跳授权页；**`AppKey`（等效 `client_secret`）是最高机密，绝对只能留在后端服务器上！**
3. **跨端必备——主动申请 `UnionID` 权限**：默认情况下 QQ 互联接口只返回 **`openid`**（不同 AppID 不一样）。如果你同时有 PC 网站 + Android + iOS 多个应用，务必在 **QQ 互联管理中心对应应用详情页自助申请开通 `UnionID` 权限**，开通后才能把多端 QQ 用户统一归并。

### 第 41 课 `【核心必学】` PC 网站 QQ 登录标准 OAuth 2.0 四步走（注意 JSONP 响应格式坑）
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

### 第 42 课 `【核心必学】` 移动端 QQ 登录（Android / iOS / 鸿蒙 SDK）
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

### 第 43 课 `【进阶精通】` QQ 登录 3 大禁忌与高频报错速查
1. **严禁使用 `iframe` 嵌入 QQ 登录页！** 浏览器第三方 Cookie 隔离（SameSite / ITP）会导致授权完登录态丢失或白屏，官方也明确禁止——统一使用整页跳转或新窗口弹窗！
2. **Access Token 有效期与刷新**：QQ `access_token` 有效期通常较长（常见约 60 天，且随平台规则变化），但**不要把第三方 `access_token` 当成你自家网站的会话凭证**！正确做法是登录时用一次拿到 `openid`/`unionid` 后立即发自家短命 `Session`/`JWT`；
3. **常见报错 3 秒定位**：
   - `100010`：`redirect_uri` 与后台配置域名/协议不匹配（检查 `http` vs `https`、是否多余末尾斜杠）；
   - `100019`：`code` 已过期或被重复使用（检查前端是否把请求发了两次）；
   - `100030`：应用没有相应接口权限（如未申请开通 `UnionID` 权限就传了 `unionid=1`）；
   - `100048`：回调域未通过或未正确配置（核对后台审核状态与备案域名）。

### 第 44 课 `【核心必学】` 账号绑定、换绑与合并策略（最容易出严重串号事故的地方）
真实业务一定会碰到：“**我先在电脑用 Google 登录买了会员，第二天在手机用微信登录，怎么会员没了？**” 怎么设计既丝滑又绝对不串号？

- **三条绝对铁律**：
  1. **严禁按“相同昵称”自动合并！** 世界上叫“张三”“Alex”的用户有几万个，按昵称合并 = 送号给陌生人！
  2. **严禁按“未验证邮箱”自动合并！** 只有在第三方明确返回 **`email_verified === true`**（且你的业务允许）时，才可提示“检测到该邮箱已注册，请验证原账号密码/短信后一键绑定”，**推荐显式确认合并而非静默吞并！**
  3. **多端绑定必须要求“先登录当前账号 → 在设置页安全中心发起绑定”**：绑定新微信/QQ/Google 前，先查 `user_identities` 该 `provider_uid` 是否已被别人占用——**若已被占用，提示“该微信已绑定其他账号，请先解绑或走人工申诉合并”，绝不直接抢绑！**
- **防锁定底线**：用户在安全中心**解绑**某个登录方式时，**必须校验至少还保留 1 个有效登录方式**（如手机/邮箱/其他第三方），否则用户把自己锁死在门外。

### 第 45 课 `【进阶精通】` 多端统一登录适配器架构（策略模式告别 500 行 `if-else`）
像支付网关一样，给所有登录渠道抽一个干净的 `OAuthProvider` 接口：

```text
OAuthProvider
├── buildAuthUrl(state, codeChallenge, redirectUri) // 生成带防伪参
  数的跳转地址
├── exchangeAndVerify(payload) // 用 code/id_token 换取并验真！
│ └── 统一返回：{ provider, providerUid, unionId, appScope, email, e
  mailVerified, nickname, avatar }
└── (可扩展) AppleProvider / GoogleProvider / WeChatOpenProvider / W
  eChatMiniProvider / QQProvider
```

- **统一后置登录函数 `completeLogin(identity)`**：
  1. 在数据库事务内按 `(provider, app_scope, provider_uid)` 或已有的 `union_id` 查找 `user_identities`；
  2. 命中 → 查 `users`（若状态 `BANNED` / `DELETED` 则拒绝登录并友好提示）；
  3. 未命中 → 自动创建新 `users` + `user_identities` 记录（注意捕获唯一键冲突 `Duplicate Key` 防用户连点两次建出双号）；
  4. 签发自家 **`HttpOnly` Session 或 `Access Token + Refresh Token`**，记录登录审计日志（时间、IP、设备、渠道，方便用户查看“近期登录设备”并一键踢下线！）。

### 第 46 课 `【核心必学】` 隐私合规与 App 商店上架 3 大红线（不做好必被拒审！）
1. **苹果 iOS App Store `Guideline 4.8`（必踩红线！）**：
   - 如果你的 iOS App 集成了 **Google、微信或 QQ 登录**（且主要用于创建/登录自家账号），提交审核时苹果通常强制要求你 **同步提供 Sign in with Apple（苹果登录）**（或符合规定的同等隐私保护登录方案）。
2. **国内 App 隐私弹窗红线（工信部 & 华米 OV 商店严查！）**：
   - 用户首次打开 App **点击“同意隐私政策”之前，绝对禁止初始化微信 OpenSDK、QQ SDK、获取设备 IMEI/OAID 或静默联网上报！** 必须在用户点完同意后再调用初始化方法；
   - 登录按钮下方必须清晰放置 **《用户协议》与《隐私政策》勾选确认**（不要默认替用户悄悄勾上并隐瞒）。
3. **强制支持“账号注销（Delete Account）”**：
   - 无论是 Apple App Store、Google Play 还是国内各大应用商店，**只要 App 支持注册/登录账号，就必须提供明显、可自助完成（不设人工刁难）的账号注销入口**！注销时不仅要清理 `users` / `user_identities` 与所有活跃 Token，还要按协议撤销对应第三方授权（如 Apple 需调用 revoke 接口）。

### 第 47 课 `【进阶精通】` 上线前 12 条验收清单 & 面试高频 6 问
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

### 第 48 课 `【核心必学】` 登录系统「零基础 → 精通」五级进阶总表

| 阶段 | 核心里程碑 | 验收动作 |
| :--- | :--- | :--- |
| **① 零基础** | 分清 AuthN/AuthZ，理解 Session/JWT/OAuth 2.0/OIDC 四种底座 | 画出 `users` + `user_identities` 解耦双表结构 |
| **② 入门** | 做好安全密码（Argon2id/bcrypt）与防刷短信登录，跑通本地单渠道登录 | 在本地用 `state` + 后端验签跑通 Google GIS 或 QQ 测试回调 |
| **③ 进阶** | 打通微信全端（PC 扫码 / H5 / 小程序 `wx.login` / App）与 QQ 互联 `unionid=1` | 掌握 `OpenID` vs `UnionID`、JSONP 解析、Android `<queries>` 与 iOS Universal Links |
| **④ 深入** | 做好多端统一 `OAuthProvider` 适配器、防串号绑定合并、Token 轮换与踢下线 | 通过 12 条登录安全验收单（含 Release 签名实测与零密钥泄漏扫描） |
| **⑤ 精通** | 满足全球与国内双重合规（iOS Guideline 4.8 Apple 登录、隐私弹窗前禁初始化、自助注销） | 长期运营零撞库、零串号、零短信盗刷、一次通过苹果/Google/华米 OV 审核 |

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：逐行核对密码哈希、Session 哈希、吊销与 IDOR 防护。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：用 Node 标准库跑通 PKCE、JWT 验签与租户隔离策略，看到合法令牌通过、篡改令牌被拒、跨租户资源返回 403 的完整证据。

**Lv1｜零基础最小版**

**要求**：Node.js 24+。先建目录：

```powershell
mkdir iam-offline-lab
cd iam-offline-lab
```

保存为 `auth-demo.ts`。演示密钥仅存在当前进程内存，签发后立即验证，不写进文件：

```ts
import { createHash, createHmac, randomBytes, timingSafeEqual } from "node:crypto";

type Claims = { sub: string; tenant: string; role: "member" | "admin"; exp: number };
type Resource = { tenant: string; owner: string; recordId: string };

const signingKey = randomBytes(32); // 每次演示随机生成签名密钥，禁止把固定密钥写进源码

function b64url(input: Buffer | string): string {
  return Buffer.from(input).toString("base64url");
}

function parseJson(part: string): unknown {
  try { return JSON.parse(Buffer.from(part, "base64url").toString("utf8")); }
  catch { return null; }
}

function signJwt(claims: Claims): string {
  const head = b64url(JSON.stringify({ alg: "HS256", typ: "JWT" }));
  const body = b64url(JSON.stringify(claims));
  const signature = createHmac("sha256", signingKey).update(`${head}.${body}`).digest();
  return `${head}.${body}.${b64url(signature)}`;
}

function verifyJwt(token: string, nowSeconds: number): Claims | null {
  const parts = token.split(".");
  if (parts.length !== 3) return null;
  const [head, body, signature] = parts;
  const header = parseJson(head) as { alg?: unknown } | null;
  if (!header || header.alg !== "HS256") return null;
  const expected = createHmac("sha256", signingKey).update(`${head}.${body}`).digest();
  const actual = Buffer.from(signature, "base64url");
  if (expected.length !== actual.length || !timingSafeEqual(expected, actual)) return null; // 先比长度再用常量时间比较，降低 HMAC 被时序侧信道猜测的风险
  const claims = parseJson(body) as Claims | null;
  if (!claims || typeof claims.exp !== "number" || claims.exp <= nowSeconds) return null;
  return claims;
}

function can(user: Claims, action: "read" | "write", resource: Resource): boolean {
  if (user.tenant !== resource.tenant) return false; // 租户隔离先于角色判断，管理员也不能跨租户越权
  if (user.role === "admin") return true;
  return action === "read" && resource.owner === user.sub;
}

const verifier = randomBytes(32).toString("base64url");
const challenge = b64url(createHash("sha256").update(verifier).digest()); // PKCE 只发送哈希 challenge，授权码泄漏时无法反推 verifier
const now = 1_800_000_000;
const user: Claims = { sub: "u-1001", tenant: "t-alpha", role: "member", exp: now + 300 };
const token = signJwt(user);
const tampered = `${token}x`;
const resource: Resource = { tenant: "t-beta", owner: "u-1001", recordId: "inv-9" };
console.log({
  pkceLength: verifier.length,
  challengeLength: challenge.length,
  tokenOk: verifyJwt(token, now)?.sub === "u-1001",
  tamperedRejected: verifyJwt(tampered, now) === null,
  malformedRejected: verifyJwt("not-a-jwt", now) === null,
  crossTenantAllowed: can(user, "read", resource),
});
```

**运行**：

```powershell
node auth-demo.ts
```

**预期输出**：

```text
{
  pkceLength: 43,
  challengeLength: 43,
  tokenOk: true,
  tamperedRejected: true,
  malformedRejected: true,
  crossTenantAllowed: false
}
```

本段用 HS256 自签自验方便离线观察；真实 OIDC 用 RS256/ES256 公钥验签，必须固定允许算法并拒绝 `alg=none`。

**真实报错**：给 `verifyJwt` 传入被篡改的 token 会得到 `null`；若中间件只把 `jwt_signature_invalid` 写进日志却忘了 `return 401`，请求仍会进入 `/invoices/inv-9`，甚至返回 200 数据。**修法**：验签、`alg`、`exp`、issuer、audience 任一不满足立刻返回 401；策略层再单独做租户与所有权检查，绝不把 401 和 403 混为一谈。

**Lv2｜进阶升级**

**目录**（OIDC、JWT 中间件、策略决策与审计分目录，权限逻辑集中测试）：

```text
iam-offline-lab/
├── src/oidc/pkce.ts
├── src/auth/jwt-verifier.ts
├── src/policy/authorize.ts
├── src/http/with-auth.ts
├── src/audit/redact.ts
└── fixtures/authorization-cases.json
```

把 RBAC 与资源属性组合成默认拒绝的 ABAC 决策。下面的增量函数先匹配租户，再检查角色、动作和资源归属，任何显式 deny 都优先：

```ts
export type Action = "invoice:read" | "invoice:write" | "invoice:export";
export interface Subject { id: string; tenant: string; roles: string[] }
export interface Resource { tenant: string; ownerId: string; status: "draft" | "issued" }
export interface PolicyRule {
  role: string;
  action: Action;
  effect: "allow" | "deny";
  ownerOnly?: boolean;
  statuses?: Resource["status"][];
}

export function authorize(
  subject: Subject, action: Action, resource: Resource, rules: PolicyRule[],
): { allowed: boolean; reason: string } {
  if (subject.tenant !== resource.tenant) return { allowed: false, reason: "tenant_mismatch" }; // 任何策略求值前先校验租户边界，避免角色规则掩盖跨租户访问
  const matched = rules.filter((rule) =>
    subject.roles.includes(rule.role) && rule.action === action &&
    (!rule.ownerOnly || resource.ownerId === subject.id) && // ownerOnly 规则只在资源归属本人时命中
    (!rule.statuses || rule.statuses.includes(resource.status)));
  if (matched.some((rule) => rule.effect === "deny")) return { allowed: false, reason: "explicit_deny" }; // 显式拒绝优先于允许，敏感操作可用 deny 精准封口
  return matched.length > 0 // 没有命中允许规则时默认拒绝，新增角色不会意外获得权限
    ? { allowed: true, reason: "role_allowed" }
    : { allowed: false, reason: "default_deny" };
}
```

OIDC 登录使用 Authorization Code + PKCE `S256`，回调只接受预先登记的 `redirect_uri`；JWT 用 IdP 的 `kid` 从 JWKS 选公钥并缓存，支持密钥轮换，禁止信任请求头里自带的 `role` 或 `tenant`。

**Lv3｜准上线加固**

- `.env.example` 只放 issuer、audience、回调地址与 JWKS 超时，私钥、登录密钥和第三方 Secret 走密钥管理并加入 `.gitignore`；审计日志脱敏 Token、Cookie、邮箱和证件号。
- 每个请求生成 `request_id`，审计记录 subject、tenant、action、resource、decision 和策略版本；JSON 日志不打印完整 JWT，`/healthz` 检查进程，readiness 检查 JWKS 缓存可用性。
- 授权码 60 秒过期且一次性消费，`state` 与 PKCE 校验不可省略；上游身份服务设 3 秒超时，JWKS 拉取失败按失败关闭处理，重放请求按 `jti` 幂等拒绝。
- 所有资源查询强制带 `tenant_id`，数据库启用行级隔离，SQL 参数化；管理角色不默认拥有跨租户读权限，导出接口要求二次校验并限额，拒绝原因不泄露资源是否存在。
- CI 覆盖篡改 `alg`、过期、错误 audience、跨租户、显式 deny 和角色提权用例；固定依赖与 JWKS 缓存版本，密钥轮换先双公钥重叠，故障时可回滚到上一版本。
- **验收 1**：合法 JWT 访问本租户本人资源通过，修改签名、过期、换 audience、同租户查他人资源分别得到 401/401/401/403。**验收 2**：租户 A 用户携带租户 B 的资源 ID 在策略层与数据库层均被拒，审计事件含策略版本且不含原文 Token。
- **简历**：示例目标：覆盖 3 类角色与 2 个租户的 OIDC/JWT 链路，跨租户越权拦截率 100%，审计字段脱敏覆盖 100%。

## 附录 A：常见认证协议与漏洞速查表

| 攻击 | 原理 | 核心防御措施 |
| :--- | :--- | :--- |
| **CSRF** | 诱导已登录浏览器跨站自动带 Cookie 发请求 | `SameSite=Lax/Strict` + CSRF Token + `Origin` 校验 |
| **XSS** | 注入恶意 JS 读取 `localStorage` 或劫持操作 | 输出转义 + CSP + `HttpOnly` Cookie |
| **IDOR / BOLA** | 篡改请求参数 ID 越权读写他人资源 | SQL 必带 `user_id / tenant_id` + RLS + 越权回归测 |
| **SSRF** | 诱导后端请求内网或 `169.254.169.254` 元数据 | DNS 解析校验 `ip.is_global` + 禁自动重定向 |
| **Replay** | 截获并重放合法旧请求 | HTTPS + 短 TTL + `timestamp(±5min)` + `nonce` 去重 |
| **Alg Confusion** | 将非对称 RS256 改为对称 HS256 或 `none` 伪造 | 验签库算法白名单强约束，严禁依赖 Header 自述 |

### 附录：速查表与自查清单（合并）

#### 附录 B：配套实战推荐

- [《企业级安全工程》](../enterprise-secops-course/企业级安全工程与合法防守_SecOps云安全合规教程.html)：深化 OWASP Top 10 与威胁建模。
- [《商业合同与合规》](../business-law-ip-compliance/商业合同_知识产权与数据劳动合规通识教程.html)：核对个人信息最小必要与隐私合规要求。

#### 附录 C：可直接参考的安全密码哈希与防越权代码（Python）

#### R3 定向补强 · auth-security-iam-course

##### 反适用边界：什么时候不要用
- 内部十人工具不必自建用户名密码、短信验证码、RBAC 后台和令牌轮换，直接接入组织已有 SSO，改用官方 OIDC 客户端库即可。
- OAuth 2.0 是授权委托，不是登录协议本身；身份建立应使用 OpenID Connect，并校验 issuer、audience、nonce、签名算法与时间窗口，不能只解析 JWT 获得 `sub` 就相信。
- RBAC 不必抽象到每条记录：少数简单角色静态判断即可；需要“同部门且本人”这类关系规则时用策略或 ABAC，别把所有条件写成字符串。 多租户权限必须在查询数据时带上租户边界，隐藏菜单不构成授权。

##### 官方工具清单
- **OpenID Foundation 官方规范与认证清单**：核对 OIDC/OAuth 流程、PKCE 和重定向 URI 规则。
- **OWASP ASVS 与 Cheat Sheet Series（官方）**：把会话、密码、MFA、授权测试落到可检查条目。
- **Keycloak 官方文档与 Admin Console**：观察 Realm、Client、用户联邦和令牌声明；仅用于本地学习时关闭默认演示账号。
- **框架官方安全中间件**：使用成熟 Cookie、CSRF、密码哈希与限流实现，不自行发明加密格式。
- **浏览器开发者工具**：只在自有测试账号下看 Cookie 属性、重定向与访问日志，不复制生产令牌。

##### 最小实践闭环：授权矩阵可证伪
- 建立“访客、成员、主管、其他租户管理员”四类身份与六条资源动作，先用拒绝优先方式列允许矩阵。 实现一个受保护文档，逐个请求验证页面、接口、列表查询和下载四个入口；再把一个资源移到其他租户，确认原令牌无法读取。
- 完成证据包括矩阵、401/403 的区别、令牌过期后一次成功刷新与重放失败、审计事件，以及确认普通成员不能通过改 ID 越权的记录。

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

#### 附录 D：可运行阶梯实验与验收指南（含失败路径）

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

- 预期输出：`verifier 长度: 43 (要求 43–128 字符)`；`code_challenge: E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM`；`核验: True`；`错 verifier 核验: False`。
- 失败路径：明文令 `verifier == challenge` 或使用 `plain` 替代 `S256` 均会削弱防截获能力。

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

### 专项1·拓展附录
### 专项1·附录 A Google / 微信 / QQ 登录核心端点与差异速查表

| 对比维度 | **Google 登录（OIDC）** | **微信登录（开放/公众平台）** | **QQ 登录（QQ 互联）** |
| :--- | :--- | :--- | :--- |
| 核心协议 | OAuth 2.0 + **OIDC（`ID Token`）** | OAuth 2.0 授权码 / `code2Session` | OAuth 2.0 授权码 |
| 全局唯一用户主键 | **`sub`**（永不变；非邮箱） | 跨端 **`unionid`** / 单端 `openid` | 跨端 **`unionid`**（需申请）/ 单端 `openid` |
| PC 网站方案 | **GIS 按钮 / One Tap** | `qrconnect` 跳转或 `wxLogin.js` 内嵌扫码 | `graph.qq.com/oauth2.0/authorize`（**禁 iframe**） |
| 移动端方案 | Android **Credential Manager** / iOS SDK | OpenSDK（App）/ `wx.login`（小程序） | 官方 Android / iOS / 鸿蒙 SDK |
| 后端核心验真动作 | 官方库验证 JWKS 签名、`iss`、`aud`、`exp` | 后端用 `code` + `AppSecret` 调官方换身份 | 后端用 `code` + `AppKey` 换 token 再调 `/me?unionid=1&fmt=json` |
| 高频大坑 | `Testing` 仅限 100 人、Release SHA-1 漏配、大陆网络可达性 | 晚绑开放平台、`session_key` 外泄、iOS Universal Links | 漏加 `fmt=json` 返回 JSONP、Android 11+ 漏 `<queries>`、域名未备案 |

### 专项1·附录 B 高频自测 4 问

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
