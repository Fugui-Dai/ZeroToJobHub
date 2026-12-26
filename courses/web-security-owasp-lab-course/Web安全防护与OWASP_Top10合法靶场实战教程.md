# Web 安全防护与 OWASP Top 10 合法靶场实战

> **法律与道德红线（第一条）**：本课程**仅用于防护加固、代码审计与你本人拥有或获得书面授权的本地隔离靶场（如 `127.0.0.1` Docker 内的 OWASP Juice Shop / DVWA）**。严禁未经授权扫描、测试或攻击任何第三方网站与服务器！

## 阶段一：合法边界、安全思维与威胁建模（第 1–4 课）

### 第 1 课 白帽防守 vs 非法入侵：法律红线与授权边界 `【核心必学】`
- 只测两种目标：① 你自己写且跑在本地 `127.0.0.1` 的项目；② 有明确书面授权范围与时间窗的系统。
- 记住：《网络安全法》《刑法》对未授权侵入与破坏有明确刑事责任，绝不拿好奇心试探法律。

### 第 2 课 OWASP Top 10 全景图（2021/2025 核验基线，以官网为准） `【核心必学】`
- 核心风险主线：失效访问控制（越权）、加密失效、注入、不安全设计、安全配置错误、易受攻击组件、认证失效、软件与数据完整性、日志监控不足、SSRF。
- 参考官网：`https://owasp.org/www-project-top-ten/`

### 第 3 课 搭一个断网隔离的本地合法靶场（仅绑 `127.0.0.1`） `【核心必学】`
```bash
# 仅绑定本机回环地址，绝不对局域网/公网开放靶场端口！
docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop
```

### 第 4 课 HTTP 安全基线与浏览器同源策略（SOP / CORS） `【核心必学】`
- `CORS` 的 `Access-Control-Allow-Origin: *` 绝不能和 `Allow-Credentials: true` 随意混配；CORS 是浏览器保护机制，**不是后端鉴权替代品**。

## 阶段二：最常被打穿的五大漏洞——原理与代码级修复（第 5–12 课）

### 第 5 课 失效访问控制（IDOR 水平/垂直越权） `【核心必学】`
```python
# ❌ 错：只验了用户登录，没验这张订单是不是他的！
# SELECT * FROM orders WHERE id = ?

# ✅ 对：强制带上 owner_id 归属约束（或统一策略引擎校验）
row = conn.execute(
    "SELECT id, amount_cents, status FROM orders WHERE id = ? AND user_id = ?",
    (order_id, current_user_id),
).fetchone()
if not row:
    return 404, {"error": "not_found"}  # 不暴露“别人有这条记录”
```

### 第 6 课 SQL 注入：为什么字符串拼接是死罪？ `【核心必学】`
```python
# ❌ 错：f"SELECT * FROM users WHERE name = '{name}'"
# ✅ 对：参数化预编译，数据和指令彻底分离
conn.execute("SELECT id, role FROM users WHERE name = ?", (name,))
```
- MyBatis 中 `#{}` 是预编译参数绑定，`${}` 是直接拼接（仅允许白名单枚举排序列名）。

### 第 7 课 XSS（跨站脚本）：转义、净化与 CSP 三道防线 `【核心必学】`
- 输出到 HTML 文本一律用框架默认转义；必须渲染富文本时使用成熟净化库（如 DOMPurify 白名单）并配 `Content-Security-Policy` 响应头。

### 第 8 课 CSRF（跨站请求伪造）与现代 Cookie 属性 `【核心必学】`
- Cookie 默认加 `HttpOnly; Secure; SameSite=Lax`；敏感状态修改接口配合 CSRF Token 或核验 `Origin/Referer`。

### 第 9 课 SSRF（服务端请求伪造）：防云元数据与内网探测 `【核心必学】`
- 凡允许用户输入 URL 由服务器抓取的功能（头像、Webhook、PDF 转换），必须：① 只放行 `http/https`；② 解析真实 IP 后拦截 `127.0.0.0/8`、`10.0.0.0/8`、`172.16.0.0/12`、`192.168.0.0/16`、`169.254.169.254` 等内网与云元数据段；③ 禁自动跟随重定向跳进内网。

### 第 10 课 文件上传漏洞：为什么只看 `.jpg` 后缀没用？ `【核心必学】`
- 防御五步：大小上限 → 扩展名白名单 → 校验真实文件头魔数/二次重编码图片 → 服务端生成随机 UUID 新文件名 → 放私有对象存储/无执行权限目录并带 `Content-Disposition: attachment`。

### 第 11 课 路径遍历（Path Traversal）与命令注入防护 `【核心必学】`
- 下载文件绝不拼用户路径，使用 `Path.resolve()` 后校验目标仍在允许根目录之内；调用系统命令严禁 `shell=True` 拼用户输入，改传参数数组。

### 第 12 课 密码学误用与认证加固 `【核心必学】`
- 密码只用 `Argon2id` / `bcrypt` / `scrypt` 慢哈希 + 随机盐；比较密钥或 HMAC 用 `hmac.compare_digest` 恒定时间比对防时序攻击。

## 阶段三：现代 API、供应链与配置加固（第 13–18 课）

### 第 13 课 JWT 与 Session 安全坑（`alg: none`、短过期与吊销） `【核心必学】`
- 验签严格写死期望算法（如 `ES256`/`HS256`），严禁信任 Token 头部自带的 `alg`；不把敏感信息放进 Base64 可直接解码的 JWT Payload。

### 第 14 课 安全响应头实战（Nginx / 后端一键加固） `【核心必学】`
```nginx
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Content-Security-Policy "default-src 'self'" always;
# 全站 HTTPS 确认稳定后开启 HSTS：
# add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
```

### 第 15 课 依赖供应链与密钥扫描（SBOM / `gitleaks` / `pip-audit` / `npm audit`） `【核心必学】`
- 每次 PR 自动跑依赖 CVE 检查与密钥泄露扫描；发现真实密钥误入 Git 第一时间去控制台吊销轮换。

### 第 16 课 接口速率限制、防暴力破解与防枚举 `【进阶精通】`
- 登录、短信验证码、找回密码必须做“IP + 账号”双维度限流与失败退避；登录失败统一返回“账号或密码错误”，不泄露用户是否存在。

### 第 17 课 报错信息脱敏与安全审计日志 `【核心必学】`
- 生产绝不向前端吐堆栈追踪（Stack Trace）和 SQL 原文；关键安全事件（登录失败、越权尝试、改权限）记录谁/何时/IP/结果且脱敏密码 Token。

### 第 18 课 AI 时代新风险：Prompt 注入与不安全模型权重 `【核心必学】`
- AI 输出不可直接当可执行 SQL/Shell；模型权重只用 `.safetensors` 拒陌生 `.ckpt/.pkl`；外部 MCP/插件遵循最小权限审查。

## 阶段四：上线前自检与应急响应闭环（第 19–22 课）

### 第 19 课 交互自检：OWASP 上线前 8 条核心防线 `【核心必学】`
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `owasp_risk_checklist`。

### 第 20 课 给自己项目写安全回归测试 `【进阶精通】`
- 针对每修过的 1 个漏洞（如 IDOR、XSS、注入），必须固化 1 条自动化断言测试进 CI，防后续重构回退。

### 第 21 课 入侵/泄露应急处置 4 步 `【进阶精通】`
- **隔离止血 → 留存证据（日志/进程/快照） → 吊销轮换全部相关凭据 → 溯源修根因与通知受影响方**（涉及重大安全事件按法规向监管报备）。

### 第 22 课 毕业演练：给 `projects/backend-auth-outbox-starter/` 做一次白盒安全审查 `【求职考证】`
- 逐行检查它的密码哈希、HttpOnly Session、IDOR 校验、CSRF/参数校验与 SQL 参数化，写出至少 2 条加固建议。

## 附录与自测

### 附录 A：官方权威学习与标准入口
- OWASP Top 10：`https://owasp.org/www-project-top-ten/`
- OWASP Cheat Sheet Series（开发最实用防护速查！）：`https://cheatsheetseries.owasp.org/`
- OWASP Juice Shop（本地合法靶场）：`https://owasp.org/www-project-juice-shop/`
- CWE 常见缺陷枚举：`https://cwe.mitre.org/`

### 附录 B：高频自测问答
<details><summary>自测 1：用了 ORM（如 MyBatis / SQLAlchemy），就 100% 不会有 SQL 注入了吗？</summary>
不是！只要在动态 `ORDER BY`、`LIKE`、MyBatis `${}` 或原生 `execute(f"...")` 中把用户输入拼进 SQL，一样会被注入。
</details>

<details><summary>自测 2：为什么修复越权（IDOR）返回 `404` 往往比 `403` 更安全？</summary>
返回 `403` 会变相告诉攻击者“这条 ID 真实存在，只是你不配看”；在按资源 ID 查找的场景下直接 `WHERE id=? AND owner_id=?` 未命中返 `404`，顺带防住了资源 ID 枚举。
</details>

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. **永远别相信客户端传来的任何字段**——包括 `price`、`role`、`user_id`、`is_admin` 和文件扩展名，一切权限与价格算账全在服务端重查重算。
2. 审查项目先花 5 分钟搜这 6 个高危词：`innerHTML`、`eval(`、`shell=True`、`${`、`SELECT .* \+`、`0.0.0.0`，80% 严重漏洞会自己跳出来。
3. **只测自己授权的本地系统**；写完安全修复必须配套一条“以前能打通、现在稳拦住”的自动化回归测试，否则半年后新人重构照样改回来。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：以为“前端藏起删除按钮/禁用输入框”就安全了，结果别人拿 `curl` 直接改 ID 把别人数据删光；或者在公网开测试靶场没绑 `127.0.0.1` 被扫描器当跳板利用。救火顺序：① 立刻下线暴露入口/收紧防火墙到 `127.0.0.1`；② 检查数据库与访问日志评估影响范围；③ 吊销轮换涉及凭据并把权限校验补回服务端底层查询。

### 三、随身工具箱与老手组合口诀
- OWASP Cheat Sheet Series（写代码前查标准防法的权威百科）
- `gitleaks` / `pip-audit` / `npm audit`（CI 自动拦截密钥泄露与已知 CVE）
- 浏览器 DevTools Network + 本地 Docker `127.0.0.1` 靶场（合法复现与验证修复）

> **组合用法口诀**：先划清授权边界 → 代码评审搜高危函数与越权点 → 自动化扫密钥与依赖 → 用 `127.0.0.1` 回归测试把防线钉死在 CI。

### 四、「一招验真」带徒弟自检
- **通关动作**：对你自己写的任意两个测试账号 A 和 B 的本地接口，亲手用 A 的 Cookie/Token 发请求读改 B 的记录，并往输入框塞 `<img src=x onerror=alert(1)>`，验证全部被安全拦截（未弹窗、未泄数据、未拼进 SQL）。
