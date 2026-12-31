# 飞书 / 钉钉 / 企业微信二次开发与办公自动化：机器人、多维表格与审批流对接（13 课 + 3 附录）


> **边界与合规/安全提示**：企业协同平台承载着组织架构、员工隐私、审批流与内部沟通数据。二次开发必须严格遵守“最小权限申请、明确业务授权、可审计留痕”三大铁律，**严禁未经授权导出员工隐私信息、通讯录敏感字段或历史聊天记录**，严禁把 `app_secret` / `webhook` 密钥硬编码进前端或提交到代码仓库。前置编程与自动化基础可结合 [《Python 零基础到就业》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《n8n / Dify / Coze 工作流》](../n8n-dify-coze-workflow-course/n8n_Dify_Coze_AI自动化工作流实战教程.html)。
> **主流开发工具 / IDE**：推荐使用 **VS Code（搭配 Python / TypeScript 插件）** 或 **PyCharm / WebStorm**（勿用系统记事本编写代码）。

## 阶段一：三大平台全景对比与开发路径（第 1–3 课）

### 第 1 课 飞书 / 钉钉 / 企业微信开放能力全景对比表等 2 个连续主题

#### 1. 飞书 / 钉钉 / 企业微信开放能力全景对比表

企业接入哪套平台往往由公司现有协同软件决定，但架构师在设计统一消息/审批适配层时，必须先摸清三者的核心概念映射：

| 维度 | 飞书开放平台 | 钉钉开放平台 | 企业微信 API |
| --- | --- | --- | --- |
| 核心应用凭证 | `app_id` + `app_secret` | `appKey` / `clientId` + `secret` | `corpid` + `corpsecret`（按应用） |
| 租户调用令牌 | `tenant_access_token` | `access_token` | `access_token` |
| 人员标识体系 | `open_id` / `user_id` / `union_id` | `userid` / `unionid` | `userid`（同企业唯一） |
| 事件接收方式 | HTTP 回调 / WebSocket 长连接 | HTTP 回调 / Stream 长连接 | HTTP 回调（强制 AES 加解密） |
| 在线多维表/表格 | 多维表格 Bitable | 钉钉多维表 / 宜搭 | 智能表格 / 文档 API |
| 卡片交互能力 | 交互式消息卡片（JSON 2.0） | 互动卡片 / ActionCard | 模板卡片 / 任务卡片 |
| 强项与典型生态 | 文档/多维表格/机器人体验强 | 宜搭低代码与组织/考勤深度集成 | 外部客户互通（企微↔个人微信） |

> **生产避坑**：三家平台对“同一员工在不同应用下的 ID”规则不同（例如飞书 `open_id` 按应用隔离、`union_id` 按租户/开发者主体聚合）。在内部数据库建表时务必存 `(platform, corp_id, external_user_id)` 三元组，不要拿 `open_id` 当跨应用全局主键。

#### 2. 零代码 → 低代码 → 自建应用：企业落地三阶路径

不要一上来就起后端微服务。按投入产出比选择最合适的接入层级：

```text
第 1 阶：零代码（当日上线）
  └── 群机器人 Webhook + 平台自带审批模板/自动化规则
        适用：Git 提交/告警播报、表单通知、轻量审批提醒

第 2 阶：低代码 / 工作流（数天上线）
  └── 多维表格 / 宜搭 + n8n / Dify / Coze 可视化编排
        适用：日报汇总、跨表单同步、带 AI 总结的客服/工单分流

第 3 阶：企业自建应用（规范工程化）
  └── 统一后端网关 + Token 缓存 + 事件队列 + 权限/审计/状态机
        适用：ERP/CRM 双向联动、SSO 免登、组织架构同步、RAG 问答助手
```

> **生产避坑**：很多团队在第 1 阶用 10 个独立 Webhook 脚本各干各的，结果半年后没人知道哪个脚本还在往哪几个群发告警。哪怕从第 1 阶起步，也要建一份《机器人台账》（所属应用、目标群、负责人、限流阈值、密钥轮换日期）。

### 第 2 课 应用类型、可见范围与权限申请最小化原则等 2 个连续主题

#### 1. 应用类型、可见范围与权限申请最小化原则

三大平台都把“权限范围”和“可用范围（可见部门/成员）”分开管控。上线前必须守住两道门：

1. **权限最小化**：只需要发群消息就不要顺手勾“读取全部通讯录”或“导出员工手机号”；审批回调只需读取特定审批模板编号，不要申请全公司财务审批读取权。
2. **可用范围白名单**：研发测试期把可用范围锁在“研发测试组”，切勿直接对“全员可见”发布未验收的新机器人。

> **生产避坑**：在飞书与钉钉中，修改应用权限后必须**重新创建版本并发布审核**才会生效，仅在控制台勾选开关并不会立刻让线上 `tenant_access_token` 获得新权限。

#### 2. 凭证生命周期管理：`tenant_access_token` / `access_token` 缓存与提前刷新

三大平台的调用令牌都有有效期（通常约 2 小时）且存在**获取接口日调用频次限制**。每发一条消息就重新申请一次 Token，高并发下立刻把应用打封。正确做法是**共享缓存（Redis / SQLite）+ 提前刷新窗口 + 并发单飞锁（Singleflight）**：

```python
# adapters/token_manager.py
import asyncio
import time
from typing import Awaitable, Callable

class TokenManager:
    def __init__(self, fetcher: Callable[[], Awaitable[tuple[str, int]]], skew_seconds: int = 300):
        self._fetcher = fetcher
        self._skew = skew_seconds
        self._token: str | None = None
        self._expire_at: float = 0.0
        self._lock = asyncio.Lock()

    async def get_token(self) -> str:
        now = time.monotonic()
        if self._token and now < self._expire_at:
            return self._token
        async with self._lock:
            now = time.monotonic()
            if self._token and now < self._expire_at:
                return self._token
            token, expires_in = await self._fetcher()
            self._token = token
            self._expire_at = time.monotonic() + max(60, expires_in - self._skew)
            return token
```

> **生产避坑**：如果部署了多个后端实例，请用 Redis（带 `SET NX EX` 刷新锁）替代进程内存变量，防止重启或并发刷新时旧 Token 被平台提前顶掉，造成短暂大面积报错。

### 第 3 课 `【核心必学】` 统一 HTTP 客户端封装：限流退避（429/频控）、超时与结构化错误码

三大平台返回的 HTTP 状态码常常是 `200 OK`，真正的成败藏在响应体 JSON 的 `code` / `errcode` 字段里！封装客户端时必须统一处理超时、频控退避与错误归类：

```python
# adapters/http_client.py
import asyncio
import random
import httpx

class PlatformApiError(RuntimeError):
    def __init__(self, platform: str, code: int | str, message: str, retryable: bool = False):
        super().__init__(f"[{platform}] code={code} msg={message}")
        self.platform = platform
        self.code = code
        self.retryable = retryable

async def request_with_retry(
    client: httpx.AsyncClient,
    method: str,
    url: str,
    *,
    max_attempts: int = 4,
    **kwargs,
) -> dict:
    for attempt in range(1, max_attempts + 1):
        try:
            resp = await client.request(method, url, timeout=8.0, **kwargs)
            if resp.status_code in (429, 502, 503, 504):
                raise PlatformApiError("http", resp.status_code, "transient", retryable=True)
            resp.raise_for_status()
            data = resp.json()
            code = data.get("code", data.get("errcode", 0))
            if code in (0, "0", None):
                return data
            retryable = str(code) in {"99991400", "45009", "88"}  # 典型频控码示例
            raise PlatformApiError("oa", code, data.get("msg", data.get("errmsg", "")), retryable)
        except (httpx.TimeoutException, PlatformApiError) as exc:
            is_retryable = isinstance(exc, httpx.TimeoutException) or exc.retryable
            if not is_retryable or attempt == max_attempts:
                raise
            delay = min(16.0, (2 ** (attempt - 1)) * 0.5) + random.uniform(0.0, 0.3)
            await asyncio.sleep(delay)
```

> **生产避坑**：非幂等写入接口（例如“发起新审批实例”或“创建付款单”）遇到读超时后不要盲目自动重试，必须先携带业务幂等键（`uuid` / 外部单号）查重，避免一次网络抖动发出两张重复审批单。

---

## 阶段二：群机器人、消息卡片与事件订阅安全（第 4–6 课）

### 第 4 课 `【零基础必修】` 群机器人 Webhook 接入：HMAC-SHA256 加签防伪造与限流护栏

群机器人 Webhook 链接一旦泄露，任何人都能往公司核心群灌广告甚至发钓鱼卡片。因此**必须开启加签密钥（Secret）校验**，并把 Webhook 地址与 Secret 全部放入环境变量：

```python
# adapters/webhook_sign.py
import base64
import hashlib
import hmac
import time

def build_feishu_sign(secret: str, timestamp: int | None = None) -> tuple[str, str]:
    ts = str(timestamp if timestamp is not None else int(time.time()))
    string_to_sign = f"{ts}\n{secret}".encode("utf-8")
    digest = hmac.new(string_to_sign, digestmod=hashlib.sha256).digest()
    return ts, base64.b64encode(digest).decode("utf-8")

def build_dingtalk_sign(secret: str, timestamp_ms: int | None = None) -> tuple[str, str]:
    ts = str(timestamp_ms if timestamp_ms is not None else int(time.time() * 1000))
    string_to_sign = f"{ts}\n{secret}".encode("utf-8")
    digest = hmac.new(secret.encode("utf-8"), string_to_sign, digestmod=hashlib.sha256).digest()
    return ts, base64.b64encode(digest).decode("utf-8")
```

> **生产避坑**：注意飞书与钉钉的 HMAC 密钥位和时间戳单位完全不同——飞书使用 **秒级** 时间戳并把 `ts + "\n" + secret` 当作 HMAC key（空消息体）；钉钉使用 **毫秒级** 时间戳、把 `secret` 当 key、`ts + "\n" + secret` 当消息体！写错一个字节就会一直报签名不匹配。另外各平台群机器人通常限制每分钟 20 条左右，告警服务务必加聚合冷却窗（如同类告警 5 分钟合并一条）。

### 第 5 课 交互式消息卡片 JSON 设计：飞书卡片 / 钉钉 ActionCard / 企微模板卡片等 2 个连续主题

#### 1. 交互式消息卡片 JSON 设计：飞书卡片 / 钉钉 ActionCard / 企微模板卡片

纯文本消息容易被淹没，结构化卡片能直接带出“等级色带、关键字段、操作按钮”。推荐在业务层抽象统一的 `AlertCard` 对象，再分别渲染到各平台 JSON：

```json
{
  "msg_type": "interactive",
  "card": {
    "header": {
      "template": "red",
      "title": { "tag": "plain_text", "content": "[P1] 订单服务错误率飙升" }
    },
    "elements": [
      {
        "tag": "div",
        "fields": [
          { "is_short": true, "text": { "tag": "lark_md", "content": "**环境**\nprod-cn" } },
          { "is_short": true, "text": { "tag": "lark_md", "content": "**5xx 占比**\n4.8%" } }
        ]
      },
      {
        "tag": "action",
        "actions": [
          {
            "tag": "button",
            "type": "primary",
            "text": { "tag": "plain_text", "content": "认领告警" },
            "value": { "action": "ack_alert", "alert_id": "alt_20261229_01" }
          }
        ]
      }
    ]
  }
}
```

> **生产避坑**：卡片按钮的 `value` 载荷是回调给后端的业务上下文，**只放单据 ID / 动作名，绝不要在按钮 `value` 里塞金额、权限等级或审批结果等可被篡改的敏感状态**；后端收到点击事件后，必须根据操作人 ID 重新鉴权并从数据库读取真实单据状态。

#### 2. 事件订阅架构对比：HTTP 回调 vs 长连接模式（免公网穿透）

过去做机器人必须在公网架设域名 + HTTPS 证书 + 防火墙白名单，现在飞书和钉钉都已官方提供**出站长连接（WebSocket / Stream）模式**，极大降低本地调试和内网部署门槛：

| 对比维度 | HTTP Webhook 回调 | 长连接模式（WebSocket / Stream） |
| --- | --- | --- |
| 是否需要公网 IP / 域名 | 需要（并配 TLS 证书） | 不需要（内网主动连出即可） |
| 验签与解密负担 | 必须自行实现验签/解密/challenge | 官方 SDK 自动托管TLS通道 |
| 多实例水平扩展 | 天然走负载均衡 | 平台按连接均匀投递消息，需注意幂等 |
| 适用平台 | 飞书 / 钉钉 / 企业微信 | 飞书 / 钉钉（企微仍以 HTTP 回调为主） |

> **生产避坑**：无论选 HTTP 回调还是长连接，平台都会在未收到 ACK 时自动重投事件。所有事件消费函数都必须天然支持**幂等重入**（同一 `event_id` 执行 1 次和执行 3 次结果完全一致）。

### 第 6 课 回调验签与报文解密：防重放时间戳校验与 AES-CBC 解密流程等 3 个连续主题

#### 1. 回调验签与报文解密：防重放时间戳校验与 AES-CBC 解密流程

使用 HTTP 回调时，入口必须按顺序完成 **“校验时间戳防重放 → 校验签名防伪造 → AES 解密业务报文 → 处理首次 URL 验证 challenge”** 四步：

```python
# adapters/callback_security.py
import hashlib
import hmac
import time

def verify_callback_signature(
    timestamp: str,
    nonce: str,
    encrypt_key: str,
    raw_body: str,
    signature: str,
    max_skew_seconds: int = 300,
) -> bool:
    try:
        ts_val = int(timestamp)
    except ValueError:
        return False
    if abs(int(time.time()) - ts_val) > max_skew_seconds:
        return False  # 拒绝过期重放请求
    payload = f"{timestamp}{nonce}{encrypt_key}{raw_body}".encode("utf-8")
    expected = hashlib.sha256(payload).hexdigest()
    return hmac.compare_digest(expected, signature)
```

> **生产避坑**：签名比对必须使用 **`hmac.compare_digest`** 做常量时间比较，避免时序侧信道攻击；同时签名计算使用的是**原始请求体字节/字符串（raw body）**，绝不能先 `json.loads` 再 `json.dumps` 重排字段。

#### 2. 3 秒快速响应铁律：幂等去重、事件落库与异步任务队列

飞书、钉钉、企业微信对事件回调普遍执行 **3 秒超时重发机制**。如果在回调接口里同步查 ERP、跑大模型或写多张表格，平台 3 秒后以为你挂了，立刻重试 3 次，群里瞬间刷出 4 条重复回复！标准架构如下：

```text
平台回调请求
   │
   ▼  (目标耗时 < 150ms)
[1] 验签 + 解密 + 校验 timestamp
[2] 用 event_id / MsgId 执行 Redis SET NX 或 SQLite/PG UNIQUE 去重插入
[3] 投递任务到异步队列 (Celery / RQ / Redis Stream / 内部事件表)
[4] 立刻返回 HTTP 200 {"code": 0}
   │
   ▼  (后台 Worker 异步消费，支持重试与死信队列)
[5] 调业务 API / 大模型 / 更新卡片状态
```

> **生产避坑**：切忌在 FastAPI/Express 里只做完验签就用内存级 `asyncio.create_task()` 接重任务而不落盘——容器发版重启时内存任务会直接蒸发且平台不会再重投。把事件先写入持久化表或 Redis Stream 再回 200，才算生产级可靠。

#### 3. 富媒体上传与撤回/更新消息：避免群内刷屏骚扰

发送日报图、导出 PDF 或监控趋势图时，先调用平台媒体上传接口换取 `image_key` / `file_key` / `media_id`，再引用该 ID 发消息，并缓存复用相同内容的素材 ID。对于“任务执行中 → 执行成功 → 执行失败”这类状态流转，**优先使用 `update` 原地更新同一张卡片**，而不是连发 3 条新消息轰炸全群。

> **生产避坑**：企业微信临时素材 `media_id` 仅保留约 3 天，飞书/钉钉上传后的素材也有大小与格式上限（如图片通常限制 10 MB 以内）。上传前先在本地压缩尺寸与校验 MIME 类型，避免报无效媒体错误。

---

## 阶段三：组织架构同步与 SSO 单点登录（第 7–8 课）

### 第 7 课 通讯录与部门树全量/增量同步：多平台统一用户模型映射等 2 个连续主题

#### 1. 通讯录与部门树全量/增量同步：多平台统一用户模型映射

对接内部系统时，先建立“平台无关”的标准组织与人员表结构（本地原型可参考 [《SQLite 与本地优先》](../sqlite-local-first-course/SQLite嵌入式数据库与LocalFirst应用实战教程.html)）：

```sql
CREATE TABLE org_departments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  platform TEXT NOT NULL,          -- 'feishu' | 'dingtalk' | 'wecom'
  corp_id TEXT NOT NULL,
  external_dept_id TEXT NOT NULL,
  parent_external_id TEXT,
  name TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'active',
  updated_at INTEGER NOT NULL,
  UNIQUE(platform, corp_id, external_dept_id)
);

CREATE TABLE org_users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  platform TEXT NOT NULL,
  corp_id TEXT NOT NULL,
  external_user_id TEXT NOT NULL,
  union_id TEXT,
  display_name TEXT NOT NULL,
  status TEXT NOT NULL,            -- 'active' | 'resigned' | 'frozen'
  synced_at INTEGER NOT NULL,
  UNIQUE(platform, corp_id, external_user_id)
);
```

> **生产避坑**：采用“每日凌晨低峰全量对账 + 白天事件订阅增量更新”的双轨策略。只依赖增量事件容易因为某次回调丢失导致数据永久漂移；只靠全量轮询又会触发通讯录接口限流。

#### 2. 最小权限与敏感字段脱敏：手机号、邮箱与离职状态处理

默认情况下，内部 BI 看板、工单系统或问答机器人根本不需要知道员工身份证号、住址或私人手机号。在同步入口做字段裁剪与脱敏：

- **非必要不拉取**：不申请手机号/邮箱/生日权限就直接在 API 侧隔离风险。
- **日志脱敏**：打印同步日志时只输出 `external_user_id` 后 4 位或哈希摘要，禁止把整段 JSON 通讯录打到 stdout。
- **保留历史归属**：员工离职时执行软状态标记 `status = 'resigned'`，不要直接 `DELETE` 用户记录，否则历史审批单与报销记录会变成孤儿数据。

> **生产避坑**：全量同步发现某个员工没出现在接口返回值里时，先核对是不是应用“可见范围”被管理员误缩小了！加一道保护阈值（如单次准备标记离职人数 > 10% 时自动熔断告警并人工确认），防止一次误配置把全公司账号一键封禁。

### 第 8 课 OAuth2 / 企业免登 SSO 流程：防 CSRF `state` 与会话签发等 3 个连续主题

#### 1. OAuth2 / 企业免登 SSO 流程：防 CSRF `state` 与会话签发

员工在飞书/钉钉/企微工作台点击内部 Web 系统时，通过标准授权码（Authorization Code）流程实现无密码免登：

```text
员工打开工作台 H5/Web
   │
   ▼ (1) 生成随机 state 存入 HttpOnly Cookie/Redis，跳转平台授权页
平台确认身份并重定向回回调地址 (?code=xxx&state=yyy)
   │
   ▼ (2) 后端严格校验 state 一致且未过期（防 CSRF 登录绑定攻击）
   ▼ (3) 后端携带 app_secret + code 换取用户唯一标识
   ▼ (4) 查询本地 org_users 确认 status == 'active'
   ▼ (5) 签发短周期 HttpOnly + SameSite=Lax + Secure 会话 Cookie
```

> **生产避坑**：严禁把 `code` 直接传给前端自己换用户信息，也严禁在 URL Query 中回传内部会话 Token。`state` 参数必须一次性消费（校验后立即删除）并绑定过期时间（如 5 分钟）。

#### 2. 权限与角色对齐：把 IM 部门/标签映射到内部 RBAC 权限

不要把权限硬编码写成 `if user_id == "zhangsan"`。推荐基于**部门路径 + 平台用户组/标签**映射到内部 RBAC 角色（如 `finance_approver`、`ops_oncall`、`rag_viewer`），并允许管理员在内部后台对特殊跨部门兼岗人员做显式覆盖记录（带审批理由与到期时间）。

> **生产避坑**：部门改名或合并在企业里是家常便饭，映射规则一律绑定不可变的 **`external_dept_id` / `tag_id`**，绝不能绑定中文部门名称字符串。

#### 3. 组织变更与离职自动回收：吊销会话、移交审批与资产盘点

监听到平台推送的“员工离职/冻结”事件时，必须在分钟级内触发自动化回收流水线：

1. 将本地 `org_users.status` 置为 `resigned`，立即吊销其全部活跃 SSO 会话与个人 API Token。
2. 扫描该员工名下未完结的待审批单据、值班告警绑定与多维表格待办，自动提醒直属主管完成交接。
3. 触发内部代码托管、云控制台或工单系统的权限回收清单，并写入不可篡改的审计日志。

> **生产避坑**：即便平台停用了员工账号，如果内部系统签发的是 7 天无状态 JWT（自带签名的电子通行证令牌） 且没有黑名单/版本号校验，该员工在未来 7 天依然能拿着旧 JWT 访问内部 API！SSO 会话必须支持按 `user_id` 强制失效（如维护 `token_version` 字段）。

---

## 阶段四：多维表格、审批流与业务系统对接（第 9–11 课）

### 第 9 课 `【核心必学】` 飞书多维表格（Bitable）API：分页检索、批量写入与字段映射

飞书多维表格非常适合充当“业务人员看得懂、程序能批量读写的轻量中台”。对接核心在于**游标分页、字段类型对齐与批量写入上限控制**：

```python
# adapters/bitable_sync.py
import httpx

async def fetch_all_bitable_records(
    client: httpx.AsyncClient,
    api_base: str,
    token: str,
    app_token: str,
    table_id: str,
    page_size: int = 200,
) -> list[dict]:
    headers = {"Authorization": f"Bearer {token}"}
    records: list[dict] = []
    page_token: str | None = None
    while True:
        params: dict[str, str | int] = {"page_size": page_size}
        if page_token:
            params["page_token"] = page_token
        url = f"{api_base}/open-apis/bitable/v1/apps/{app_token}/tables/{table_id}/records"
        resp = await client.get(url, headers=headers, params=params, timeout=10.0)
        resp.raise_for_status()
        body = resp.json()
        if body.get("code") != 0:
            raise RuntimeError(f"Bitable error: {body.get('code')} {body.get('msg')}")
        data = body.get("data", {})
        records.extend(data.get("items") or [])
        if not data.get("has_more"):
            break
        page_token = data.get("page_token")
    return records
```

> **生产避坑**：业务同学在表头重命名列时不会通知研发。代码里映射字段尽量同时保存 `field_id` 并做启动自检；缺列或改型时立刻发运维告警并暂停同步，避免把整列数据写串或写空。另外多维表格单次批量新增/更新接口有条数上限（通常 500 条以内），超出请分片提交。

### 第 10 课 钉钉宜搭 / 多维表与企业微信智能表格 API 对接模式等 3 个连续主题

#### 1. 钉钉宜搭 / 多维表与企业微信智能表格 API 对接模式

三平台表格类产品概念相通，但操作习惯略有区别：

| 平台产品 | 核心标识 | 批量写入注意 | 典型适用场景 |
| --- | --- | --- | --- |
| 飞书多维表格 Bitable | `app_token` + `table_id` | 分页用 `page_token`，注意富文本/人员数组格式 | 研发需求池、客户跟进、轻 CRM |
| 钉钉宜搭 / 多维表 | `appType` + `formUuid` | 字段使用 `textField_xxx` 等组件 ID，勿靠标题猜 | 行政申请台账、审批联动的表单应用 |
| 企微智能表格 | `docid` + `sheet_id` | 需给自建应用显式授予对应表格编辑权限 | 外部协作收集、售后跟单看板 |

> **生产避坑**：不要把多维表格当成高并发交易型数据库！如果某个业务每天有数万条流水写入、需要复杂事务一致性与毫秒级联表查询，应以 PostgreSQL / SQLite 为权威源库，多维表格只做单向汇总展示或人工审阅面板。

#### 2. 审批流对接全景：发起实例、读取详情与自定义节点回调

对接办公审批通常有两条路：**（A）平台原生发起，后端监听状态回调回写 ERP/财务**；**（B）内部业务系统发起审批，通过 API 生成平台实例，让领导在手机上点同意/驳回**。关键是维护一张本地映射表 `approval_instances`，绑定 `(business_order_id, platform, instance_code)`，确保任何一次回调都能精准找回业务单据。

> **生产避坑**：审批流表单的控件 ID（Widget ID）一旦被管理员删掉重建就会变化，上线前请锁死对应审批模板的编辑权限，并要求变更模板必须走研发联调评审。

#### 3. 审批状态机与幂等回写：防重复发货、防状态倒退与死信补偿

审批回调可能乱序到达（例如先收到“已通过”，网络重试又送来一条旧的“审批中”）。回写业务单据时必须用**严格状态机 + 乐观锁**：

```text
  DRAFT ──(发起)──▶ PENDING ──(同意)──▶ APPROVED ──(履约完成)──▶ FULFILLED
                       │
                       ├──(驳回)──▶ REJECTED  (终态，禁止回退为 PENDING)
                       └──(撤回)──▶ CANCELED  (终态，禁止触发后续动作)
```

```sql
-- 条件更新：仅允许合法前驱状态跃迁，并发重复回调受影响行数 = 0
UPDATE approval_orders
SET status = 'APPROVED', decided_at = :now, version = version + 1
WHERE instance_code = :instance_code
  AND status = 'PENDING';
```

> **生产避坑**：只有上面 `UPDATE` 返回 `rowcount == 1` 时，才允许继续触发“发优惠券 / 开通权限 / 推仓库发货”等不可逆副作用！把这条 SQL 当作审批自动化的黄金护栏。

### 第 11 课 对接 ERP / CRM / GitLab / 监控告警：统一事件路由器实战等 2 个连续主题

#### 1. 对接 ERP / CRM / GitLab / 监控告警：统一事件路由器实战

随着接入系统增多，不要让每个业务系统各自写一套飞书/钉钉/企微代码，而是在中间架设一层**轻量消息与事件路由器（Notification Hub）**：

```text
[GitLab MR/流水线] ──┐
[Prometheus 告警]  ──┼──▶ 统一标准事件 Envelope ──▶ 路由规则引擎 ──▶ 飞书 / 钉钉 / 企微适配器
[CRM 商机变更]     ──┤      (level/channel/dedup_key)  (冷却/升级/免打扰)
[ERP 库存预警]     ──┘
```

> **生产避坑**：路由规则一定要内置**夜间免打扰分级**（如 P3/INFO 仅进群汇总或次日早晨播报，P0/P1 才允许加急提醒/电话升级），防止半夜垃圾告警把值班工程师拖垮引发“告警麻木”。

#### 2. 接入 n8n / Dify 与企业级 RAG 问答助手：权限过滤与幻觉兜底

把内部制度手册、IT 排障 FAQ、研发 Wiki 接进群机器人做问答助手时，务必同时做到两点（完整检索与重排架构见 [《企业级 RAG 与知识库工程》](../enterprise-rag-knowledge-base-course/企业级RAG与知识库工程实战_混合检索Rerank与幻觉治理教程.html)）：

1. **检索期权限过滤（ACL Pre-filtering）**：根据提问员工的 `user_id` / 部门标签，在向量与关键词检索阶段就过滤掉无权访问的文档切片，**绝不能先搜出薪酬/法务机密再指望提示词让大模型“别说出来”**。
2. **引用来源与拒答兜底**：回答末尾附带命中文档标题与更新时间；当最高相似度低于阈值时直接回复“暂未在授权知识库中查到可靠依据，请转人工值班同学”，严禁模型编造报销标准或审批流程。

> **生产避坑**：在公开大群里被 `@机器人` 提问时，必须按**群内成员最小共同权限**或仅检索“全员公开库”回答，防止某位高管在群里一问把机密经营数据直接公屏播报给全群。

---

## 阶段五：安全合规红线、可观测性与排障（第 12–13 课）

### 第 12 课 密钥与凭证托管：零硬编码、环境变量分级与定期轮换等 3 个连续主题

#### 1. 密钥与凭证托管：零硬编码、环境变量分级与定期轮换

所有平台凭证（`app_secret`、`encrypt_key`、`verification_token`、Webhook 加签密钥）一律遵循分级托管：

- **开发期**：使用 `.env.local`（已加入 `.gitignore`），仓库只提交脱敏的 `.env.example`。
- **生产期**：使用云密钥管理（KMS / Vault）或容器编排 Secret 注入环境变量。
- **轮换演练**：每季度或人员离职时轮换 Webhook 密钥与 `app_secret`，代码支持**双密钥过渡窗**（验签同时认可新旧 key 10 分钟后再摘除旧 key），避免平滑切换中断业务。

> **生产避坑**：一旦误把 `app_secret` 或 Webhook URL 提交进了 Git（哪怕是私有库），立刻在平台控制台重置轮换，不能仅仅删掉当前 commit 了事（Git 历史仍可找回）。

#### 2. 审计日志与操作留痕：谁在何时通过哪条应用改动了什么数据

企业合规与事故复盘高度依赖完整的结构化审计日志，每条写操作至少记录以下字段：

```json
{
  "ts": "2026-12-29T10:15:32Z",
  "trace_id": "req_9f3a2c81",
  "platform": "feishu",
  "app_id": "cli_a1b2c3d4",
  "actor_id": "usr_hash_7f8e",
  "action": "approval.callback.approved",
  "target": "order:PO-20261229-019",
  "result": "ok",
  "latency_ms": 42
}
```

> **生产避坑**：审计日志必须**只追加、不可被业务代码修改或删除**，且与普通调试日志分开归档（建议保留至少 180 天以上满足一般内部审计要求）。注意对正文、手机号与凭证做脱敏掩码。

#### 3. 数据安全与等保合规红线：严禁未经授权导出隐私与聊天记录

企业办公自动化项目必须把下面四条法律与内部合规红线写进立项文档：

1. **严禁越权读取/导出聊天记录与私人文档**：除非经过公司正式合规审批与明确员工知情告知，不得调用历史消息导出接口建立全员行为监控库。
2. **严禁向公网外部大模型直传敏感数据**：接入 AI 总结或 RAG 前，必须确认模型服务的隐私协议、数据不用于训练承诺，并先在网关层对身份证号、银行卡号、手机号、客户合同号做正则脱敏或本地化部署。
3. **遵循《个人信息保护法》最小必要原则**：只采集完成业务自动化必需的字段，规定明确的数据保留周期与销毁机制。
4. **严禁绕过平台审计与风控**：禁止使用非官方网页自动化模拟员工个人账号群发或爬取通讯录。

> **生产避坑**：技术上“能调通的接口”不等于合规上“允许调的接口”。凡是涉及全员通讯录批量导出、考勤打卡轨迹、聊天内容留存的功能，上线前务必取得法务与信息安全团队书面签核。

### 第 13 课 灰度发布、沙箱企业测试与回滚演练流程等 3 个连续主题

#### 1. 灰度发布、沙箱企业测试与回滚演练流程

直接拿公司 2000 人的主租户做调试，一次循环 Bug 就能给全员发 500 条测试消息。规范流程为：

- 单独申请**测试企业 / 沙箱租户**验证回调验签、通讯录同步与审批流。
- 生产环境新建“灰度测试应用”，仅对试点部门可见，观察 48 小时无误后再放量。
- 保留**一键静音开关（Kill Switch）**环境变量（如 `OUTBOUND_NOTIFY_ENABLED=false`），发现异常刷屏时 10 秒内止血。

> **生产避坑**：多平台消息适配器在开发/预发环境启动时强制开启“群白名单重定向”，所有本应发往业务大群的消息自动改道发往“研发测试群”，彻底杜绝测试数据误发老板群的社死事故。

#### 2. 生产监控告警：Token 失效率、回调延迟、积压队列与 SLA 看板

核心监控指标只需要抓准 5 个，就能提前发现 90% 的协同对接故障：

| 指标 | 建议告警阈值 | 常见根因 |
| --- | --- | --- |
| Token 刷新失败率 | 连续 2 次失败立即 P1 | `app_secret` 被轮换、出口网络异常 |
| 回调接口 P95 响应耗时 | > 500 ms（逼近 3 秒红线） | 入口混入了同步重逻辑或数据库锁等待 |
| 异步事件队列积压量 | 持续增长超过 5 分钟 | Worker 挂掉或下游 ERP/LLM 超时阻塞 |
| 平台频控/429 命中率 | > 1% | 批量脚本未加限速或群机器人刷屏 |
| 死信队列（DLQ）新增数 | > 0 | 审批表单字段变更、权限被管理员收回 |

> **生产避坑**：监控告警通道本身不能只依赖同一个飞书/钉钉应用！当该应用自身凭证过期或被封时，它发不出“我挂了”的告警。关键 P1 故障需保留独立备份通道（如邮件或另一平台的备用机器人）。

#### 3. 综合实战蓝图：告警分派 + 审批联动 + 知识库机器人一体化骨架

把前 27 课收束为一套可直接落地的最小生产目录结构：

```text
oa-automation-hub/
├── src/
│   ├── adapters/          # feishu.py / dingtalk.py / wecom.py（统一接口）
│   ├── security/          # token_manager.py / webhook_sign.py / callback_verify.py
│   ├── sync/              # org_sync.py / bitable_sync.py / resign_revoke.py
│   ├── workflows/         # alert_router.py / approval_fsm.py / rag_assistant.py
│   ├── db/                # 幂等事件表、审批映射表、只追加审计日志
│   └── api/               # FastAPI 回调入口（<150ms 快响应 + 入队）
├── workers/               # 异步消费队列、指数退避重试、DLQ 补偿脚本
├── config/                # 路由规则 YAML（不含任何真实密钥）
└── .env.example           # 环境变量清单与说明
```

> **生产避坑**：从第一天起就把 `adapters/` 与 `workflows/` 解耦。未来公司即便从飞书切到钉钉、或合并两家子公司的企微租户，核心状态机、告警规则与权限逻辑几乎一行不用改，只需新增或切换一个 Adapter。

##### Lv1｜零基础最小版

做什么：验证办公平台机器人回调的签名、时间窗与事件幂等，防止伪造请求和重复审批。

最低版本：Python 3.11+。建文件：`python -c "from pathlib import Path; Path('callback_gate.py').write_text('', encoding='utf-8')"`。

```python
import hmac
import hashlib
import json
import time

SECRET = b"REPLACE_WITH_ENV_SECRET"
body = b'{"event_id":"evt-7","type":"approval_updated","status":"approved"}'
timestamp = str(int(time.time()))

def sign(secret: bytes, ts: str, raw: bytes) -> str:
    # 把时间戳和原始请求体一起签名，改任何一个字节都会导致验签失败
    return hmac.new(secret, ts.encode() + b"." + raw, hashlib.sha256).hexdigest()

signature = sign(SECRET, timestamp, body)
received = {"timestamp": timestamp, "signature": signature, "body": body}

# 先验时间窗再验签，过期重放即使签名正确也不能进入审批状态机
assert abs(int(time.time()) - int(received["timestamp"])) <= 300, "timestamp_expired"
expected = sign(SECRET, received["timestamp"], received["body"])
assert hmac.compare_digest(expected, received["signature"]), "bad_signature"
event = json.loads(received["body"])
# 只接受白名单事件类型，未知回调不能悄悄改变租户配置
assert event["type"] in {"approval_updated", "message_received"}, "unsupported_event"
assert event["status"] in {"approved", "rejected"}, "invalid_status"
print({"gate": "PASS", "event_id": event["event_id"], "status": event["status"]})
```

运行：`python callback_gate.py`。预期输出：`{'gate': 'PASS', 'event_id': 'evt-7', 'status': 'approved'}`。

真实报错：修改 `body` 中 `approved` 后仍使用旧签名会报 `AssertionError: bad_signature`；原因：签名覆盖原始字节；修法：从原始请求体重新计算签名，不能解析 JSON 后重序列化再验签。

##### Lv2｜进阶升级（正规大厂分层）

```text
office-bot/
├── adapters/{feishu,dingtalk,wecom}/
├── app/{webhook,approval,alerts,knowledge}/
├── core/{state_machine,policies,idempotency}/
├── stores/{sqlite,outbox,audit}/
├── evals/{signature,replay,cross_tenant}/
└── ops/{metrics,healthz,runbook}/
```

增量层把回调事件和待发送消息放进同一事务的 outbox，保证“已审批”不会因通知失败而丢失。

```python
import sqlite3

def approve_with_outbox(db: sqlite3.Connection, event_id: str) -> None:
    # 状态变化和待发送通知同事务提交，崩溃后不会只完成一半
    with db:
        changed = db.execute(
            "UPDATE approval SET status='approved' "
            "WHERE event_id=? AND status='pending'", (event_id,)).rowcount
        if changed != 1:
            raise RuntimeError("duplicate_or_unknown_transition")
        db.execute("INSERT INTO outbox(event_id, payload) VALUES (?, ?)",
                   (event_id, '{"type":"approval_notice"}'))

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE approval(event_id TEXT PRIMARY KEY, status TEXT)")
db.execute("CREATE TABLE outbox(event_id TEXT PRIMARY KEY, payload TEXT)")
db.execute("INSERT INTO approval VALUES ('evt-7', 'pending')")
approve_with_outbox(db, "evt-7")
# 事务提交后 outbox 恰好 1 条，重复事件不会重复写通知
evidence = db.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
assert evidence == 1
print(evidence)
```

##### Lv3｜准上线加固清单

- 配置隔离：应用密钥、租户 ID 与回调地址写环境变量；日志中只保留脱敏 open_id，不打印签名原文和访问令牌。
- 可观测：记录平台、租户、事件号、状态迁移和投递耗时；对验签失败、重复回调、投递重试设置结构化告警。
- 稳定性：状态迁移使用条件更新，消息发送走 outbox 与退避重试，接口设置连接/读取超时，进程收到 `SIGTERM` 后先停止接新事件。
- 安全：原始请求体验签并校验时间窗；不同租户数据物理或逻辑隔离；知识库内容不能直接触发审批或向任意群发消息。
- CI 门禁：覆盖伪造签名、过期重放、重复事件、跨租户 ID、通知失败恢复五类用例，并检查凭据模式。
- 回滚：适配器与核心状态机解耦，平台升级以新 Adapter 灰度切换，失败可按租户关闭新入口并保留旧流程。

验收：① 同一审批事件重放不会重复通知；② 修改租户 ID 或请求体一字节后必须拒绝且不改变审批状态。  
简历示例：打通三端办公机器人回调与 outbox 投递，覆盖 5 类安全用例，重复审批和消息丢失均为 0。

---

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：三平台高频错误码与排障对照表

| 平台 | 典型错误码 / 提示 | 根因 | 处理动作 |
| --- | --- | --- | --- |
| 飞书 | `99991663` / `99991664` | `tenant_access_token` 失效或格式错 | 检查缓存过期逻辑与 `Bearer ` 前缀 |
| 飞书 | `99991672` | 应用缺少该 API 所需权限 | 补勾权限并重新发布应用版本 |
| 飞书 | `99991400` | 接口触发频控限流 | 开启指数退避并检查并发批次 |
| 钉钉 | `88` / `40014` | `access_token` 不合法或过期 | 刷新 Token 缓存，排查多实例覆盖 |
| 钉钉 | `310000` | 群机器人签名或关键词校验失败 | 核对毫秒级时间戳、`secret` 及关键词 |
| 企微 | `45009` | 接口调用超过日/分钟频率限制 | 加缓存与批量合并，联系管理员核对配额 |
| 企微 | `60020` | 请求出口 IP 不在可信 IP 白名单 | 在应用管理后台添加服务器固定出口 IP |

#### 附录 B：飞书 / 钉钉 / 企微开放接口安全上线 Checklist

- [ ] 仅申请业务必需的最小 API 权限与部门可见范围，无多余敏感字段权限
- [ ] 所有 `app_secret`、`encrypt_key`、Webhook Secret 均来自 KMS/环境变量，零硬编码
- [ ] Token 缓存已实现提前刷新与分布式/进程级加锁防并发击穿
- [ ] 群机器人开启 HMAC 加签，告警具备冷却聚合窗口防刷屏
- [ ] HTTP 回调入口已落实防重放时间戳、常量时间验签、`event_id` 幂等去重与 3 秒内快响应
- [ ] 审批流回写采用严格状态机条件更新（`WHERE status = 'PENDING'`），防止重复履约
- [ ] 通讯录离职事件能吊销活跃 SSO 会话并触发保护阈值熔断
- [ ] RAG 问答已按提问者或群最小共同权限在检索期过滤文档
- [ ] 审计日志已脱敏且只追加保存，敏感数据不直传未授权公网模型

#### 附录 C：Webhook / 回调加签与多平台适配接口速查

| 抽象方法 | 飞书 | 钉钉 | 企业微信 |
| --- | --- | --- | --- |
| `get_token()` | `tenant_access_token` | `access_token` | `access_token` |
| `verify_callback()` | Timestamp + Nonce + EncryptKey SHA256 | Stream 托管或回调验签 | `msg_signature` + AES-CBC 解密 |
| `send_card()` | `interactive` 卡片 JSON | ActionCard / 互动卡片 | `template_card` 模板卡片 |
| `upsert_table_row()` | Bitable Records API | 宜搭/多维表 API | 智能表格 Records API |
| `start_approval()` | Approval Instance API | Workflow Process API | 审批申请事件/API |
| `revoke_user_session()` | 监听离职事件 + 升 `token_version` | 监听通讯录变更 + 升版本 | 监听成员删除事件 + 升版本 |


#### R3 定向补强 · feishu-dingtalk-wecom-dev-course

##### 反适用边界：什么时候不要用
只给内部群发一条固定提醒，不一定需要自建机器人与审批平台，改用官方 Webhook 和最小中间层更易维护。不要把群聊当数据库，更不能未经成员知情读取所有聊天记录；审批、通讯录、会议和文件权限应逐项申请，按租户和部门隔离。外部群机器人、客户端回调与 webhook 的签名/时间/重放处理要在服务端，调试密钥不能写进前端或代码库。群机器人消息可能撤回或用户退出，不能作为法定送达或支付确认的唯一凭证；关键通知要有回执与补救。

##### 官方工具清单
- **飞书开放平台、钉钉开放平台、企业微信开发者文档/API Explorer**：先核对当前事件订阅、卡片、通讯录与审批接口，版本以各官方最新文档为准。
- **官方沙箱企业与应用调试控制台**：用测试成员、测试群和单独密钥，最小权限逐次授权；生产数据不复制进去。
- **官方请求签名与时间戳校验文档**：保存事件 ID 做幂等，不在日志打印 Token/手机号。
- **接口调试工具与结构化日志**：记录租户、应用、请求 ID、结果与重试次数，敏感内容哈希或脱敏。

##### 学习方法与最小实践闭环
先画“事件进入→鉴权验签→业务用例→发送卡片→失败补偿”，假学习是只在测试群点一次机器人成功。应让同一事件重发两次、令牌过期、用户无权限与 API 限流，再验证每条路径。完成一个会议提醒：只读指定日历事件，向授权成员发带确认按钮的卡片，确认写幂等状态且后续撤回可见。完成证据包括最小权限表、签名校验、事件去重、跨租户拒绝、卡片失败重试、审计脱敏与删除已装应用后的失效；没有企业管理员授权时只做官方沙箱或本地签名样例，不抓取真实通讯录。

### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`HTTP`** | HyperText Transfer Protocol | 网页明文传输协议，浏览器和服务器沟通的基础规则 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`SSO`** | Single Sign-On | 单点登录：公司内登一次，全部内部系统免重复输密码 |
| **`RAG`** | Retrieval-Augmented Generation | 检索增强生成：先搜私域资料再让 AI 照着答，少瞎编 |
| **`HMAC`** | Hash-based Message Authentication Code | 带共享密钥的消息防篡改签名 |
| **`ERP`** | Enterprise Resource Planning | 企业资源计划系统：打通财务/采购/库存/生产 |
| **`AES`** | Advanced Encryption Standard | 主流对称加密标准：同一密钥加解密，速度快 |
| **`WebSocket`** | WebSocket | 一次握手后双方随时互相发消息的双向长连接 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`RBAC`** | Role-Based Access Control | 基于角色的权限控制：权限挂角色，人进角色 |
| **`KMS`** | Key Management Service | 密钥管理服务：集中保管、轮换和审计加密主密钥 |
| **`JWT`** | JSON Web Token | 带签名防篡改的电子通行证，常保存登录态 |


### 精通级毕业验收项目与交付标准（飞书 / 钉钉 / 企业微信二次开发与办公自动化：机器人、多维表格与审批流对接（28 课 + 3 附录））

- **综合实战任务**：搭建一个带固定评测集、失败案例集与成本上限记录的 AI 应用/工作流原型。核心检验术语：`API`、`HTTP`、`JSON`、`SSO`。
- **安全与边界红线**：API Key 绝不入库，外发敏感资料前先脱敏并标注 AI 生成。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 每次改提示词或知识库都能对比准确率、延迟与单次 Token 成本 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只测 2 个满意提问就宣布上线，无防幻觉兜底与输入输出校验 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
