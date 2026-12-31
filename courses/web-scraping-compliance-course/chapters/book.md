# 合法数据采集与自动化：HTTP、Playwright、Scrapy 与合规红线（26 课 + 3 附录）

> **一分钟学习坐标**
> - **现行基线**：采集优先级为官方 API、RSS/Sitemap、清晰授权的静态页面，再考虑获得许可的浏览器自动化。requests/httpx 显式设置 timeout 与 TLS；Selenium 4.6+ 使用 Selenium Manager 管理驱动，Playwright 用于需要自动等待与网络拦截的新项目。不得降级到过时的 WebDriver 配置方案。
> - **主线范围**：采集授权决策树 → HTTP 会话与重试 → XPath 与 DOM 解析
> - **完成证据**：错误截图仅含测试数据，driver.quit 后无残留浏览器进程。
> - **边界提醒**：严禁绕过验证码、访问控制、付费墙、反爬保护或使用泄露凭证。只采集合法授权数据，遵守版权、个人信息、robots、服务条款、限速与删除要求；发现敏感字段立即停止并脱敏。Playwright/Selenium 仅用于自有或有明确授权的测试与审计环境。

> **边界与合规/安全提示**：本课程仅涵盖**经授权、公开、礼貌且合法合规**的数据采集与浏览器自动化技术。动工前必须核验目标站点 `robots.txt`、服务条款（ToS）与数据授权协议，优先使用官方 API 与开放数据集。严格遵守《个人信息保护法》（PIPL）、《数据安全法》、《反不正当竞争法》与计算机信息系统安全红线：**严禁抓取个人隐私与未授权非公开数据，严禁绕过登录墙/付费墙/验证码或破解反爬加密签名，严禁高并发压测拖垮目标服务（DDoS 风险）**。法规适用与库版本参数以官方最新文档、现行法律法规及持证律师意见为准。
>
> **跨课衔接**：编程与存储基础参考 [《Python 零基础到就业》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《SQLite 与本地优先》](../sqlite-local-first-course/SQLite嵌入式数据库与LocalFirst应用实战教程.html)。
>
> **主流开发工具 / IDE**：推荐使用 **PyCharm** 或 **VS Code（搭配 Python / Playwright 扩展）**，勿用系统记事本编写代码。

---

## 阶段一：合规红线与合法采集决策树（第 1–5 课）

### 第 1 课 `【零基础必修】` 合法与违法的分界线：PIPL、数据安全法、反不正当竞争法与安全红线

如果把公开网页比作开放阅读的图书馆阅览室，合规采集相当于按馆规抄录公共目录卡片；越过 `Disallow`、撞库或搬空受版权保护的核心数据库，则触及法律与安全红线。

| 法律/规则维度 | 典型禁止行为 | 合规替代方向 |
| :--- | :--- | :--- |
| 《个人信息保护法》（PIPL） | 未获明示同意批量抓取姓名、手机号、邮箱、社交动态、用户画像 | 仅处理不含个人标识的公开统计、文档或产品元数据 |
| 《数据安全法》 | 非法获取或跨境传输重要数据、政务/医疗/金融受控数据 | 核验数据分级与来源授权协议，建立本地访问控制 |
| 《反不正当竞争法》 | 恶意镜像竞争对手核心业务库、绕过合理访问限制抢流量 | 获取商业授权或仅做合法公开索引与摘要引用 |
| 计算机信息系统安全红线 | 暴力撞库、绕过鉴权、破解签名、打满对方带宽造成瘫痪 | 官方 API / 开放数据、严格限速、遇阻即停 |

#### 零基础核心术语表

| 术语 | 大白话解释 |
| :--- | :--- |
| `HTTP` / `HTTPS` | 浏览器与服务器之间收发网页/JSON 的通信协议（HTTPS 带 TLS 加密） |
| `DOM` / `HTML` | 浏览器把网页源码解析成的树状节点结构，供 CSS 选择器或 XPath 定位 |
| `JSON` | 轻量键值对文本格式，官方开放接口最常用的数据返回格式 |
| `robots.txt` | 站点根目录公开声明自动化访问规则的文本契约 |
| `User-Agent` | 请求头中标识调用方身份、版本与联系方式的字段 |
| `ETag` / `304` | 服务器返回的资源指纹；资源未变时返回 `304 Not Modified` 免重复传输 |
| `PII` | 个人可识别信息（姓名、手机号、身份证、邮箱、住址等） |
| `SPA` | 单页应用，首屏 HTML 几乎为空，数据靠前端 JS 异步拉取渲染 |
| `WAF` | Web 应用防火墙，用于拦截异常高频扫描或非授权访问请求 |

#### 合规采集全链路架构图

```text
[ 待采集 URL ]
      │
      ▼
[ 1. 合规守门: RobotsGuard + ToS 白名单 + 频率限制 ] ──不通过──▶ [ 跳过并记录审计 ]
      │ 通过
      ▼
[ 2. 礼貌请求: 真实 UA + Timeout + 条件请求 ETag ] ──403/429/CAPTCHA──▶ [ 退避/熔断停机 ]
      │ 200 OK
      ▼
[ 3. 解析与校验: JSON / selectolax + Pydantic Schema + Decimal 金额 ]
      │
      ├── 校验失败 ──▶ [ crawl_quarantine 异常隔离表 + 告警 ]
      ▼ 校验通过
[ 4. 治理与入库: PII 兜底脱敏 + SHA-256 content_hash 去重 + 参数化写 SQLite/PG ]
```

#### 立项留档：《数据源合规评估记录》（`COMPLIANCE.md` 最小模板）

```markdown
# 数据源合规评估记录
- 数据源名称与域名：<填写>
- 授权依据：官方 API 文档 / 开放许可协议 / 书面授权编号（附链接与核验日期）
- robots.txt 核验结果：核验日期 / Allow 路径 / Crawl-delay
- 是否含个人信息（PII）：否（如偶现联系信息须写明脱敏字段与策略）
- 并发上限与采集窗口：单域名并发 1，间隔 ≥ 2s，错峰低峰期增量拉取
- 数据保留期与负责人：<如 180 天 / data-ops@example.invalid>
```

---

### 第 2 课 `【零基础必修】` 采集优先级决策树：官方 API → RSS/Sitemap → 静态解析 → 授权动态渲染

```text
拿到公开数据需求
   ├── 有官方开放 API / 政府开放数据集 / 可下载 CSV/Parquet？
   │      └── YES ──▶ [首选] 直接走官方接口/批量下载（稳定、合法、字段干净）
   ├── 有官方 RSS / Atom / Sitemap.xml？
   │      └── YES ──▶ [次选] 低频增量订阅发现更新 URL
   ├── 服务端直接返回完整 HTML 且 robots.txt 允许？
   │      └── YES ──▶ [第三选] httpx + selectolax/BeautifulSoup 静态解析
   └── 仅前端渲染（SPA）且 ToS 明确允许 / 属自有或授权站点巡检？
          └── YES ──▶ [末选] Playwright 低并发无头浏览器自动化
   否则（需绕登录墙/付费墙/验证码/风控）──▶ 立即终止，联系数据方申请商务授权
```

无头浏览器的内存与 CPU 开销通常是直接 HTTP 请求的 20–50 倍，且会额外下载静态资源加重对方服务器负担，因此仅作为最后备选。

---

### 第 3 课 `【零基础必修】` 读懂 `robots.txt`、服务条款（ToS）与数据授权协议

```text
# 典型 robots.txt 示例
User-agent: *
Disallow: /admin/
Disallow: /search?
Crawl-delay: 5
Allow: /public/docs/
Sitemap: /sitemap.xml
```

| 字段 / 规则 | 含义 | 合规处置 |
| :--- | :--- | :--- |
| `Disallow` | 禁止自动化抓取的路径前缀（支持 `*` 与行尾 `$` 通配） | 无条件跳过 |
| `Allow` | 允许抓取的子路径（覆盖更短 `Disallow`） | 仅在 ToS 同时允许时访问 |
| `Crawl-delay` | 期望相邻请求的最小秒数 | 取 `max(默认间隔, Crawl-delay)` |
| ToS 与许可协议 | 规定商业用途、署名与再分发限制 | 如标注 CC BY-NC（非商业），禁用于商业知识库 |

**常见误读**：① `robots.txt` 返回 `404`（未部署）≠ 自动获得商业批量抓取授权，仍须遵守 ToS 与著作权法；② 仅检查 `robots.txt` 放行但忽视 ToS 禁止条款同样存在违约风险。两者必须**同时满足**。

---

### 第 4 课 `【零基础必修】` 自动化解析 `robots.txt`：请求前守门函数
#### 核心内容

**一句话：自动化解析 robots.txt：请求前守门函数。**

```python
# compliance/robots_guard.py
import time
from urllib import robotparser
from urllib.parse import urlparse
import httpx

class RobotsGuard:
    def __init__(self, user_agent: str, ttl_seconds: int = 3600):
        self.user_agent = user_agent
        self.ttl_seconds = ttl_seconds
        self._cache: dict[str, tuple[float, robotparser.RobotFileParser]] = {}

    def load_from_text(self, origin: str, robots_text: str) -> None:
        parser = robotparser.RobotFileParser()
        parser.parse(robots_text.splitlines())
        self._cache[origin] = (time.monotonic(), parser)

    async def can_fetch(self, client: httpx.AsyncClient, target_url: str) -> tuple[bool, float]:
        parsed = urlparse(target_url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        cached = self._cache.get(origin)
        if cached is None or (time.monotonic() - cached[0]) > self.ttl_seconds:
            try:
                resp = await client.get(f"{origin}/robots.txt", timeout=8.0)
                if resp.status_code == 200:
                    text = resp.text
                elif resp.status_code == 404:
                    text = ""
                else:
                    # 401/403/5xx 等异常状态保守拒抓，避免误伤或越权访问
                    return False, 10.0
            except httpx.HTTPError:
                return False, 10.0
            self.load_from_text(origin, text)
        parser = self._cache[origin][1]
        allowed = parser.can_fetch(self.user_agent, target_url)
        delay = float(parser.crawl_delay(self.user_agent) or 2.0)
        return allowed, max(1.0, delay)
```

加入 `ttl_seconds` 缓存刷新后，若目标站点中途更新 `Disallow` 规则，采集任务可在周期内自动感知并停抓；另外标准库 `robotparser` 对 `*`、`$` 复杂通配与 `Allow` 最长匹配存在差异，遇复杂规则站建议人工复核规则或使用成熟解析器（以官方最新文档为准）。

---

#### 核查与边界

### 第 5 课 `【核心必学】` 伦理采集礼仪：真实 `User-Agent`、低并发与错峰窗口

```python
POLITE_HEADERS = {
    "User-Agent": "DocsArchiveBot/1.0 (+contact: data-ops@example.invalid; purpose: public-index)",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}
```

- **诚实身份**：注明项目名、版本与有效联系邮箱，方便目标站点运维联系沟通调整频率。
- **单域名限速**：中小项目单域名并发控制在 `1–2`，相邻请求间隔 ≥ `1–3` 秒（或遵循 `Crawl-delay`）。
- **错峰窗口**：全量周期核对安排在对方业务低峰期，日常仅跑增量更新。
- 禁止轮换虚假浏览器 UA 规避识别；仅在授权巡检自有站点且需验证移动端布局时指定对应设备 UA。

---

## 阶段二：HTTP 协议分析与结构化静态解析（第 6–11 课）

### 第 6 课 `【零基础必修】` DevTools Network 面板定位公开 JSON 接口

打开浏览器 DevTools 的 **Network → Fetch/XHR** 面板，许多公开文档站本身直接调用无需鉴权的公开 JSON 接口。读结构化 JSON 省带宽且比 XPath 抠 HTML 稳定得多。

| 观察特征 | 公开无鉴权接口 | 受保护私有接口（立即停止） |
| :--- | :--- | :--- |
| 请求头 | 无 `Authorization`，无登录 `Cookie` | 含个人 `Bearer Token`、Session Cookie |
| URL 参数 | 仅 `page`/`limit`/`category` 等明文参数 | 含动态混淆签名 `_sign`/`x-bogus`/加密时间戳 |
| 未登录无痕访问 | 正常返 `200` JSON | 返 `401`/`403` 或跳登录页 |

- 排查顺序：勾选 `Preserve log` 并筛选 `Fetch/XHR` → 检查响应头 `Cache-Control`、`ETag`、`X-RateLimit-Remaining` → 遇私有接口立即停止逆向分析，转向官方开放平台申请 API。
- 勿将 DevTools 中 “Copy as cURL” 导出的个人 `Cookie` 或 `Authorization` 头硬编码入库或提交至 Git。

---
### 第 7 课 `【零基础必修】` `httpx` 客户端工程化：超时、连接池与退避重试
#### 核心内容

**一句话：httpx 客户端工程化：超时、连接池与退避重试。**

**错误写法 vs 正确写法**：
```python
# ✗ 错误：无超时、无身份标识、盲目重试 403/401
import requests
text = requests.get("https://example.invalid/data").text
```

```python
# ✓ 正确：httpx 细粒度超时 + 协议/私网 SSRF 校验 + 最小间隔限速 + 401/403/404 不重试
import asyncio
import ipaddress
import random
from urllib.parse import urlparse
import httpx

def is_safe_public_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return False
    try:
        ip = ipaddress.ip_address(p.hostname)
        return ip.is_global  # 拒接 127.0.0.1 / 10.x / 169.254.169.254 等内网与云元数据地址
    except ValueError:
        return p.hostname.lower() not in ("localhost",)

class PoliteFetcher:
    def __init__(self, user_agent: str, min_interval: float = 2.0):
        self.min_interval = min_interval
        self._last_ts = 0.0
        self._lock = asyncio.Lock()
        self.client = httpx.AsyncClient(
            headers={"User-Agent": user_agent},
            timeout=httpx.Timeout(connect=5.0, read=10.0, write=5.0, pool=5.0),
            limits=httpx.Limits(max_connections=4, max_keepalive_connections=2),
            follow_redirects=False,  # 关闭自动跳转，避免被 302 跳至内网地址或登录墙
        )

    async def get_text(self, url: str, max_attempts: int = 3) -> str | None:
        if not is_safe_public_url(url):
            raise ValueError(f"拒绝非公开或非法 URL: {url}")
        async with self._lock:
            wait = self.min_interval - (asyncio.get_running_loop().time() - self._last_ts)
            if wait > 0:
                await asyncio.sleep(wait)
            self._last_ts = asyncio.get_running_loop().time()

        for attempt in range(1, max_attempts + 1):
            resp = await self.client.get(url)
            if resp.status_code == 200:
                return resp.text
            if resp.status_code in (301, 302, 303, 307, 308, 401, 403, 404, 410):
                return None  # 遇跳转需人工/白名单复核目标域名与 robots.txt，鉴权拒绝不重试
            if resp.status_code in (429, 502, 503, 504) and attempt < max_attempts:
                retry_after = resp.headers.get("Retry-After")
                delay = float(retry_after) if retry_after and retry_after.isdigit() else (2 ** attempt)
                await asyncio.sleep(min(60.0, delay + random.uniform(0.2, 0.8)))
                continue
            resp.raise_for_status()
        return None
```

如果响应头缺失或声明编码与实际字节不符出现中文乱码，使用 `charset-normalizer` 探测 `resp.content` 编码，而非盲目 `errors="ignore"` 丢字符。

---

#### 核查与边界

### 第 8 课 `【核心必学】` JSON API 分页与游标协议

| 分页方式 | 典型参数 | 增量友好度 | 常见隐患 |
| :--- | :--- | :--- | :--- |
| 页码分页 | `page=1&size=50` | 一般 | 翻页期间新增记录易漏/重复 |
| 游标分页 | `cursor=abc123&limit=100` | 高 | 需持久化断点游标 |
| 时间水位 | `updated_since=2026-12-01T00:00:00Z` | 极高 | 加数分钟重叠窗口防时钟偏移 |

```python
# fetchers/pagination.py
async def iter_cursor_pages(fetch_page, *, max_pages: int = 100):
    cursor: str | None = None
    seen_cursors: set[str] = set()
    for _ in range(max_pages):
        payload = await fetch_page(cursor)
        items = payload.get("items") or []
        if not items:
            break
        yield items
        next_cursor = payload.get("next_cursor")
        if not next_cursor or next_cursor in seen_cursors:
            break
        seen_cursors.add(next_cursor)
        cursor = next_cursor
```

- **错误写法 vs 正确写法**：时间水位增量拉取时，直接传上次精确结束时刻 `last_ts` 容易因服务端时钟抖动或并发事务未提交漏单。
- 正确做法是回拨 **5 分钟重叠窗口**（`last_ts - 5min`），再靠数据库 `canonical_url` + `content_hash` 幂等去重；且所有分页循环均须设置 **`max_pages` 硬上限**与 **`seen_cursors` 环检测**。

---
### 第 9 课 `【核心必学】` HTML 解析选型：`BeautifulSoup` / `selectolax` / `lxml`
**一句话：BeautifulSoup / selectolax / lxml。**

| 解析库 | 底层引擎 | 相对速度 | 容错性 | 推荐场景 |
| :--- | :--- | :--- | :--- | :--- |
| `BeautifulSoup` (`html.parser`) | 纯 Python | 1x（基准） | 高 | 快速原型、教学脚本、中小体量 |
| `lxml` | C (`libxml2`) | 约 5–10x | 中高 | XPath 表达式与 XML/Sitemap |
| `selectolax` | C (`lexbor` / `modest`) | 约 15–30x | 高 | 大规模公开静态页 CSS 提取 |

```python
# parsers/article_parser.py
from urllib.parse import urljoin
from selectolax.parser import HTMLParser

def extract_public_links(html: str, base_url: str) -> list[dict]:
    tree = HTMLParser(html)
    results = []
    for node in tree.css("article a[href]"):
        title = node.text(strip=True)
        href = node.attributes.get("href", "").strip()
        if title and href and not href.startswith(("javascript:", "mailto:")):
            results.append({"title": title, "url": urljoin(base_url, href)})
    return results
```

- 优先匹配语义标签（`article`、`main`、`time[datetime]`、`meta[property="og:title"]`），避免依赖脆弱的深层结构路径（如 `div:nth-child(3) > div > span:nth-child(2)`）；提取正文前先剔除 `script`、`style`、`noscript`、`nav` 与 `footer` 节点防止噪声混入。

---
### 第 10 课 `【核心必学】` RSS / Atom / Sitemap 增量发现

使用 `Sitemap.xml` 或 RSS/Atom 订阅更新列表，可显著减少盲目递归抓取。解析外部不可信 XML 时使用 **`defusedxml`** 替代标准库 `xml.etree.ElementTree`，防范实体膨胀攻击（XXE / Billion Laughs）：

```python
# fetchers/sitemap_reader.py — 需 pip install defusedxml
from defusedxml import ElementTree as ET

def parse_sitemap_urls(xml_text: str) -> tuple[list[str], list[tuple[str, str]]]:
    root = ET.fromstring(xml_text)
    tag = root.tag
    ns_uri = tag[1:].split("}", 1)[0] if tag.startswith("{") and "}" in tag else ""
    ns = {"sm": ns_uri} if ns_uri else {}
    prefix = "sm:" if ns else ""
    # 兼容 Sitemap Index（嵌套子 Sitemap 列表）与普通 urlset
    sub_sitemaps = [
        loc.text.strip()
        for loc in root.findall(f".//{prefix}sitemap/{prefix}loc", ns)
        if loc.text and loc.text.strip()
    ]
    entries: list[tuple[str, str]] = []
    for url_node in root.findall(f".//{prefix}url", ns):
        loc = url_node.findtext(f"{prefix}loc", default="", namespaces=ns).strip()
        lastmod = url_node.findtext(f"{prefix}lastmod", default="", namespaces=ns).strip()
        if loc:
            entries.append((loc, lastmod))
    return sub_sitemaps, entries
```

若 `lastmod` 未变化，直接跳过该 URL 不再重复请求；递归展开子 Sitemap 时限制最大层级（如 ≤ 2 层）与总数上限。

---

### 第 11 课 `【核心必学】` URL 归一化、金额精度与 Schema 校验

同一篇文章常因 `#fragment` 锚点、`utm_source` 追踪参数或尾部斜杠差异产生多个 URL，入库前须做归一化并用 Pydantic 强校验：

| 脏数据字段 | 归一化规则 |
| :--- | :--- |
| URL | 统一小写 scheme/host、移除 `utm_*` 与 `#fragment`、查询参数按 key 排序 |
| 发布时间 | 解析为带时区的 `datetime` 并统一转为 UTC ISO-8601 |
| 空白与换行 | 合并连续空格/不可见零宽字符（`\u200b`），折叠多余空行 |
| 金额/标价 | 去除千分位逗号后转 **`Decimal`**（禁用 `float` 计算） |

```python
# parsers/schema.py
from datetime import datetime
from decimal import Decimal
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from pydantic import BaseModel, Field

TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "ref"}

def canonicalize_url(raw_url: str) -> str:
    p = urlparse(raw_url.strip())
    clean_q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=False) if k.lower() not in TRACKING_PARAMS]
    clean_q.sort()
    path = p.path.rstrip("/") or "/"
    return urlunparse((p.scheme.lower(), p.netloc.lower(), path, "", urlencode(clean_q), ""))

class PublicDocument(BaseModel):
    source: str = Field(min_length=1, max_length=64)
    canonical_url: str = Field(min_length=1, max_length=1024)
    title: str = Field(min_length=1, max_length=300)
    published_at: datetime | None = None
    price_cny: Decimal | None = None   # 若涉及公开商品标价，用 Decimal 而非 float
    body_text: str = Field(min_length=20)
    content_hash: str = Field(min_length=64, max_length=64)
```

---

## 阶段三：Playwright 授权浏览器自动化（第 12–16 课）

### 第 12 课 `【核心必学】` Playwright 启用边界

| 维度 | `httpx` 静态请求 | Playwright 无头浏览器 |
| :--- | :--- | :--- |
| 单并发内存占用 | ~`30 MB` | ~`300–600 MB`（Chromium） |
| 单页耗时量级 | `50–300 ms` | `1–5 s` |
| 对目标站带宽压力 | 仅 1 个文档/JSON | 额外拉 JS/CSS 放大数十倍 |

Playwright 本质是可控真实浏览器（端到端测试用法详见 [《前端测试 Playwright/Vitest》](../frontend-testing-playwright-vitest/前端测试_Playwright_Vitest_A11y与国际化实战教程.html)），仅在以下三类合规场景使用：
1. 自有站点或授权系统的巡检、视觉截图与 PDF 报表导出。
2. 无开放 API 且 `robots.txt` 与 ToS 均明确允许访问的公开 SPA（单页应用：切换不整页刷新） 页面。
3. 跨站点授权渲染一致性核验。

遇到验证码、人机挑战或未授权登录墙时立即停止，不得用 Playwright 尝试绕过。

---

### 第 13 课 `【核心必学】` 异步 Playwright 骨架：上下文隔离与语义等待

**错误写法 vs 正确写法**：
- ✗ 每页重启整个 Chromium 进程 + 写死 `await page.wait_for_timeout(5000)` + `wait_until="networkidle"`（带心跳的页面会超时）。
- ✓ 复用单个 `Browser` 实例、通过 `asyncio.Semaphore(2)` 严控并发、每次任务新建隔离 `BrowserContext`，等待具体语义元素可见：

```python
# browser/pw_snapshot.py
import asyncio
from playwright.async_api import async_playwright

async def fetch_rendered_batch(urls: list[str], selector: str = "main", user_agent: str = "", concurrency: int = 1) -> dict[str, str]:
    sem = asyncio.Semaphore(max(1, min(concurrency, 2)))
    results: dict[str, str] = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            async def fetch_one(url: str) -> None:
                async with sem:
                    context = await browser.new_context(
                        user_agent=user_agent or None,
                        viewport={"width": 1280, "height": 800},
                    )
                    try:
                        page = await context.new_page()
                        await page.goto(url, wait_until="domcontentloaded", timeout=20_000)
                        locator = page.locator(selector).first
                        await locator.wait_for(state="visible", timeout=10_000)
                        results[url] = (await locator.inner_text()).strip()
                    finally:
                        await context.close()

            await asyncio.gather(*(fetch_one(u) for u in urls))
        finally:
            await browser.close()
    return results
```

---

### 第 14 课 `【核心必学】` 资源拦截节流：屏蔽图片/字体/媒体

仅提取文本或结构化数据时，拦截无关静态资源以降低双方带宽与内存压力：

```python
# browser/route_filter.py
BLOCKED_RESOURCE_TYPES = {"image", "media", "font"}

async def attach_polite_route_filter(page) -> None:
    async def handle_route(route):
        if route.request.resource_type in BLOCKED_RESOURCE_TYPES:
            await route.abort()
        else:
            await route.continue_()

    await page.route("**/*", handle_route)
```

生成视觉截图或 PDF 报表时勿拦截 `image` 与 `font`，避免缺图或字体回退异常。

---

### 第 15 课 `【核心必学】` 授权登录态复用与凭证安全存储

仅针对企业自有后台或本人授权账号做日常巡检时，可使用 Playwright `storage_state`：

```text
加载 auth_state.json ──▶ 巡检自有系统页面 ──▶ 是否被重定向至 /login 或返回 401/403？
                                                  ├── 否 ──▶ 正常导出巡检结果
                                                  └── 是 ──▶ 立即停止并发送告警，等待人工重新授权登录更新凭证
```

- 将 `auth_state.json` 视同明文密码：写入 `.gitignore`，并限制文件系统权限（Linux/macOS 执行 `chmod 600 auth_state.json`）。
- 优先申请官方服务账号、API Token 或 OAuth（第三方授权登录框架） 委托凭证。
- 会话过期时发出告警提醒人工重登，**严禁自动破解短信验证码或二次验证**。
- 禁止在 CI 日志或异常堆栈中打印 `cookies` 与 `localStorage`。

---

### 第 16 课 `【核心必学】` 网页截图与 PDF 报表导出

```python
# browser/report_export.py
async def export_report_pdf(page, output_path: str) -> None:
    await page.emulate_media(media="print")
    await page.pdf(
        path=output_path,
        format="A4",
        print_background=True,
        margin={"top": "12mm", "bottom": "12mm", "left": "10mm", "right": "10mm"},
    )
```

`page.pdf()` 在 Chromium 中仅支持 headless 模式；长列表页面需确认服务端打印视图或提前完成数据渲染，防止后半页空白。

---

## 阶段四：Scrapy 工程框架与礼貌限速（第 17–21 课）

### 第 17 课 `【核心必学】` Scrapy 核心架构与最小 Spider

```text
+---------------------------------------------------------------+
|                         Scrapy Engine                         |
+---^----------------------v-----------------^--------------+---+
    |                      |                 |              |
+---v------+         +-----v----+      +-----v------+  +----v-----+
|  Spider  |◄───────►|Scheduler |      | Downloader |  | Pipeline |
| 解析规则 | Spider  |队列与去重|      | 礼貌发请求 |  | 清洗入库 |
+----------+Middleware+----------+     +-----^------+  +----------+
                                             │ Downloader Middleware
                                             └─ RobotsTxt / AutoThrottle / Retry
```

```python
# my_crawler/spiders/public_docs.py
import scrapy

class PublicDocsSpider(scrapy.Spider):
    name = "public_docs"
    allowed_domains = ["docs.example.invalid"]
    start_urls = ["https://docs.example.invalid/public/index.html"]

    def parse(self, response):
        for card in response.css("article"):
            yield {
                "source": self.name,
                "url": response.urljoin(card.css("a::attr(href)").get("")),
                "title": card.css("h2::text").get("").strip(),
                "body_text": " ".join(card.css("p::text").getall()).strip(),
            }
```

Scrapy 底层基于 Twisted 单线程事件循环，不在 `Spider.parse()` 中执行同步写数据库或慢速 HTTP 调用；入库与脱敏统一交由 Pipeline 或异步任务处理。

---

### 第 18 课 `【核心必学】` 礼貌限速配置（`settings.py`）

```python
# my_crawler/settings.py
BOT_NAME = "public_docs_indexer"
USER_AGENT = "PublicDocsIndexer/1.0 (+contact: data-ops@example.invalid)"

ROBOTSTXT_OBEY = True                     # 强制遵守 robots.txt
CONCURRENT_REQUESTS = 4
CONCURRENT_REQUESTS_PER_DOMAIN = 1        # 单域名严格串行
DOWNLOAD_DELAY = 2.0                      # 每请求间隔至少 2 秒
RANDOMIZE_DOWNLOAD_DELAY = True           # 在 0.5x ~ 1.5x 间抖动

AUTOTHROTTLE_ENABLED = True               # 依目标响应延迟自适应降速（变慢自动拉长间隔）
AUTOTHROTTLE_START_DELAY = 2.0
AUTOTHROTTLE_MAX_DELAY = 30.0
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0

RETRY_ENABLED = True
RETRY_TIMES = 2
RETRY_HTTP_CODES = [429, 502, 503, 504]   # 明确排除 401/403
```

**错误写法 vs 正确写法**：将老教程模板里的 `ROBOTSTXT_OBEY = False` 直接照抄上线属于高风险操作；除非持有目标站点明确书面授权允许例外抓取，否则必须保持 `True`。多任务若同时指向同一域名，须在上层调度做域名级互斥锁，避免叠加成高并发。

---

### 第 19 课 `【核心必学】` 条件请求（`ETag` / `If-Modified-Since`）与本地缓存

```python
# fetchers/conditional_get.py
import httpx

async def fetch_if_changed(
    client: httpx.AsyncClient,
    url: str,
    etag: str | None = None,
    last_modified: str | None = None,
) -> tuple[int, str | None, str | None, str | None]:
    headers = {}
    if etag:
        headers["If-None-Match"] = etag
    if last_modified:
        headers["If-Modified-Since"] = last_modified
    resp = await client.get(url, headers=headers, timeout=10.0)
    if resp.status_code == 304:
        return 304, None, etag, last_modified
    resp.raise_for_status()
    return 200, resp.text, resp.headers.get("ETag"), resp.headers.get("Last-Modified")
```

开发调试解析规则时在 Scrapy 开启 `HTTPCACHE_ENABLED = True`（并配 `HTTPCACHE_EXPIRATION_SECS`），避免反复修改选择器重打线上站点；上线生产跑增量任务前关闭本地全量缓存，改靠 `ETag` / `Last-Modified` 判断变更。

---

### 第 20 课 `【核心必学】` `Pipeline` 清洗管道、PII 脱敏与内容哈希去重

```python
# my_crawler/pipelines.py
import hashlib
import re

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
IDCARD_RE = re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")

class PiiGuardAndHashPipeline:
    def process_item(self, item, spider):
        text = (item.get("body_text") or "").strip()
        # 合规兜底：脱敏公开文本中偶现的联系邮箱、手机号与证件号格式
        text = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
        text = PHONE_RE.sub("[REDACTED_PHONE]", text)
        text = IDCARD_RE.sub("[REDACTED_ID]", text)
        text = re.sub(r"\s+", " ", text)
        item["body_text"] = text
        # 仅基于清洗后的正文计算哈希，避免页面底部“当前访问时间”抖动触发伪更新
        item["content_hash"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
        return item
```

Scrapy 默认 `RFPDupeFilter` 仅在单次进程内存生效；跨运行增量去重须依靠数据库 `canonical_url` + `content_hash` 或持久化 `JOBDIR`。正则脱敏仅作为**兜底防线**，立项源头仍须确认数据源不包含非公开个人隐私。

---

### 第 21 课 `【进阶精通】` 断点续传（`JOBDIR`）与任务分片

```bash
# 中断后复用同一 JOBDIR 可恢复调度队列与去重集合
scrapy crawl public_docs -s JOBDIR=state/public_docs_run_01
```

发起全新周期扫描时须使用新目录名（或归档旧 `JOBDIR`），防止去重集合将全部入口 URL 视为已访问。

---

- 爬虫断点续传（如 Scrapy 的 `JOBDIR`）解决进程中中断后不想丢进度，但它只适用于“可重复、可恢复、合规”的任务。
- 启动时指定 `scrapy crawl target -s JOBDIR=state/target-001`，框架会保存调度队列、去重指纹和部分请求状态；重启必须使用同一 JOBDIR、同一项目版本和兼容的解析规则。
- 任务分片可以按时间片、ID 区间、地区或租户拆分，每个分片有独立 checkpoint、输出目录、限速和完成标记，汇总时按唯一键去重。

- 断点不是万能的：如果中间改了 schema、去重规则或 cookie/登录态，旧队列可能无法复用；网页结构改变后必须清空状态重新跑。
- 分片要避免重复抓取和漏抓，给分片编号和边界，记录已完成 ID/URL 的持久集合；失败重试有上限，遇到 403/429 要按 robots 和站点条款退避，不绕过验证码、付费墙或访问控制。 遵守授权、隐私和数据最小化，保存原始响应时脱敏并设保留期限。
- 验收产出是一份分片清单和恢复演练记录：中断前完成数、重启后从哪继续、是否重复、最终去重结果；错误做法是无限并发、把登录 Cookie 共享到所有分片、或把断点文件提交到仓库泄露账号。
## 阶段五：存储治理、反爬防守认知与合规项目模板（第 22–26 课）

### 第 22 课 `【核心必学】` 主表 + 异常隔离表（Quarantine）与参数化入库
#### 核心内容

**一句话：主表 + 异常隔离表（Quarantine）与参数化入库。**

```sql
CREATE TABLE IF NOT EXISTS public_docs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source TEXT NOT NULL,
  canonical_url TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  body_text TEXT NOT NULL,
  content_hash TEXT NOT NULL,
  etag TEXT,
  last_modified TEXT,
  fetched_at INTEGER NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS crawl_quarantine (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source TEXT NOT NULL,
  url TEXT NOT NULL,
  reason TEXT NOT NULL,
  raw_excerpt TEXT,
  created_at INTEGER NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS crawl_runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source TEXT NOT NULL,
  started_at INTEGER NOT NULL,
  finished_at INTEGER,
  fetched_count INTEGER NOT NULL DEFAULT 0,
  updated_count INTEGER NOT NULL DEFAULT 0,
  quarantine_count INTEGER NOT NULL DEFAULT 0,
  tripped_breaker INTEGER NOT NULL DEFAULT 0
) STRICT;
```

```python
# storage/sqlite_repo.py — 统一使用 ? 占位符参数化写入，禁止 f-string 拼 SQL
import sqlite3, time

def upsert_doc(conn: sqlite3.Connection, doc: dict) -> None:
    conn.execute(
        """
        INSERT INTO public_docs(source, canonical_url, title, body_text, content_hash, etag, last_modified, fetched_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(canonical_url) DO UPDATE SET
          title = excluded.title,
          body_text = excluded.body_text,
          content_hash = excluded.content_hash,
          etag = excluded.etag,
          last_modified = excluded.last_modified,
          fetched_at = excluded.fetched_at
        WHERE public_docs.content_hash != excluded.content_hash
        """,
        (
            doc["source"], doc["canonical_url"], doc["title"], doc["body_text"],
            doc["content_hash"], doc.get("etag"), doc.get("last_modified"), int(time.time()),
        ),
    )
```

若短时间内大量记录落入 `crawl_quarantine`，通常表示页面改版，应自动告警并暂停该源更新任务，避免覆盖旧的有效数据。

---

#### 核查与边界

### 第 23 课 `【核心必学】` 多目标入库与 RAG（先查本地资料再让大模型作答） 知识库切片

| 存储目标 | 适用规模与场景 | 典型优势 |
| :--- | :--- | :--- |
| SQLite（WAL） | 百万行内本地工具、单机增量归档 | 零运维单文件、内置 FTS5 全文检索 |
| PostgreSQL | 多任务并发读写、企业级索引与审计 | 强事务、生态成熟、易接 BI |
| Parquet（列存文件） | 数据分析归档、版本化数据集 | 压缩率高、DuckDB/Pandas 直读 |

送入 [《企业级 RAG 与知识库工程》](../enterprise-rag-knowledge-base-course/企业级RAG与知识库工程实战_混合检索Rerank与幻觉治理教程.html) 前先剔除导航栏、页脚与重复面包屑，保留 `canonical_url` 与 `fetched_at` 元数据，并按标题层级切分。

---

### 第 24 课 `【进阶精通】` 反爬与风控防守科普：遇阻即停原则

| 常见机制 | 防守目的 | 合规采集处理原则 |
| :--- | :--- | :--- |
| 速率限制（`429` / `Retry-After`） | 保护带宽与数据库稳定 | 降并发、按 `Retry-After` 退避 |
| WAF / IP 拦阻（`403`） | 阻断异常扫描与非授权流量 | 立即中止并熔断告警，复核 UA 与频率，或申请官方白名单 |
| 人机验证（CAPTCHA） | 确认操作源自人类用户 | **严禁绕过、打码或破解**；立即中止改走官方渠道 |
| 动态加密签名 / 登录墙 | 保护非公开与商业资产 | **严禁逆向破解或盗用会话**；止步于授权边界 |

```python
# compliance/circuit_breaker.py — 遇连续拦阻自动停机的合规熔断器
class ComplianceCircuitBreaker:
    def __init__(self, max_consecutive_blocks: int = 3):
        self.max_consecutive_blocks = max_consecutive_blocks
        self.consecutive_blocks = 0
        self.tripped = False

    def record_status(self, status_code: int) -> None:
        if status_code in (401, 403, 429):
            self.consecutive_blocks += 1
            if self.consecutive_blocks >= self.max_consecutive_blocks:
                self.tripped = True
        elif 200 <= status_code < 400:
            self.consecutive_blocks = 0

    def ensure_open(self) -> None:
        if self.tripped:
            raise RuntimeError("合规熔断已触发：连续遭遇鉴权/限流/拒绝响应，已自动停机等待人工复核")
```

禁止使用代理池轮换 IP 规避已明确返回的 `403` 或验证码拦阻。

---

### 第 25 课 `【进阶精通】` 可观测性指标与“软失败”告警

重点监控 4 项指标：
- **状态码分布**：监控 `200 / 304 / 403 / 429 / 5xx` 占比；`403` 或 `429` 超过阈值（如 5%）自动熔断。
- **正文长度均值与空值率**：捕获返回 `200 OK` 但实际为“系统繁忙/维护中”提示页的**软失败**。
- **隔离表写入速率**：反映页面结构改版或 Schema 破坏。
- **合规台账快照**：记录每次运行的 `User-Agent`、`robots.txt` 校验时间戳与采集条数。

```python
# 软失败拦截示例（防止用 200 状态码维护提示页覆盖库中有效旧正文）
MAINTENANCE_MARKERS = ("系统维护中", "访问过于频繁", "请先登录", "access denied", "captcha")

def is_soft_failure(text: str, min_length: int = 120) -> bool:
    stripped = text.strip()
    if len(stripped) < min_length:
        return True
    lowered = stripped.lower()
    return any(m in lowered for m in MAINTENANCE_MARKERS)
```

---

### 第 26 课 `【进阶精通】` 合规采集项目标准目录模板

```text
compliant-data-collector/
├── COMPLIANCE.md          # 必填：数据源、ToS 摘要、是否含 PII、联系人、保留期
├── config/
│   └── sources.yaml       # 各站点 API/RSS/Sitemap 地址、Crawl-delay、并发上限
├── src/
│   ├── compliance/        # robots_guard.py / pii_filter.py / circuit_breaker.py
│   ├── fetchers/          # api_client.py / http_fetcher.py / sitemap_reader.py
│   ├── parsers/           # html_parser.py / schema.py
│   ├── storage/           # sqlite_repo.py / parquet_exporter.py
│   └── jobs/              # 定时增量调度入口
├── state/                 # 断点续传 JOBDIR、ETag 缓存（写入 .gitignore）
└── logs/                  # 滚动脱敏审计日志
```

在代码评审（PR）流程中把 `COMPLIANCE.md` 列为必审项：未写明来源合规依据与负责人的数据源不得合入主分支。

---

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：只对自有 API 做授权自动化、限速与日志验证。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：离线跑通一个只采公开授权页面的合规采集器，自动执行域名白名单、robots、最小字段、联系方式脱敏和审计落盘，并演示 `429/Retry-After` 的有限退避。

**Lv1｜零基础最小版**

**要求**：Python 3.11+，只用标准库。先建目录：

```powershell
mkdir compliant-collector
cd compliant-collector
```

保存为 `collect.py`。示例页面来自本地夹具，不访问真实网站；把域名白名单与 robots 文本显式写出来，便于审查：

```python
import json
import re
from html.parser import HTMLParser
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

ALLOWED_HOSTS = {"public.example"}
ROBOTS_TEXT = """
User-agent: *
Disallow: /private
Allow: /catalog
"""

class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.parts.append(data.strip())

def redact(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]", text)  # 邮件和手机号在落盘前脱敏，最小化处理个人信息
    return re.sub(r"(?<!\d)1[3-9]\d{9}(?!\d)", "[REDACTED_PHONE]", text)

def policy_url(url: str) -> RobotFileParser:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:  # 先卡 HTTPS 与主机白名单，采集器不能成为任意 SSRF 入口
        raise PermissionError("source_not_allowlisted")
    robots = RobotFileParser()
    robots.set_url(f"https://{parsed.hostname}/robots.txt")
    robots.parse(ROBOTS_TEXT.splitlines())
    return robots

def collect(url: str, html: str) -> dict[str, object]:
    robots = policy_url(url)
    if not robots.can_fetch("ComplianceBot/1.0", url):  # robots 不允许的路径直接拒绝，不能用换 UA 绕过
        raise PermissionError("robots_disallowed")
    parser = TextExtractor()
    parser.feed(html)
    clean = " | ".join(parser.parts)
    return {
        "url": url,
        "text": redact(clean),
        "purpose": "public_course_catalog",
        "retention_days": 30,  # 每条记录带保留期限，便于后续自动删除而非永久堆积
    }

fixture = "<h1>公开课程目录</h1><p>联系 a@example.com / 13800138000</p>"
record = collect("https://public.example/catalog", fixture)
print(json.dumps(record, ensure_ascii=False, separators=(",", ":")))
```

**运行**：

```powershell
python collect.py
```

**预期输出**：

```text
{"url":"https://public.example/catalog","text":"公开课程目录 | 联系 [REDACTED_EMAIL] / [REDACTED_PHONE]","purpose":"public_course_catalog","retention_days":30}
```

**真实报错**：把目标改成 `https://public.example/private` 后脚本会抛 `PermissionError: robots_disallowed`。原因不是网络失败，而是 robots 明确禁止该路径；**修法**：去掉该路径、改采官方开放 API 或取得书面授权，绝不能通过伪装 UA、代理池或改路径绕过。

**Lv2｜进阶升级**

**目录**（策略、调度、适配器与脱敏器拆开，新增站点不改采集核心）：

```text
compliant-collector/
├── policy/allowlist.yaml
├── policy/robots_guard.py
├── scheduler/rate_limit.py
├── adapters/public_catalog.py
├── redactor/pii.py
└── audit/run-log.jsonl
```

在 `scheduler/rate_limit.py` 中实现有限重试与 `Retry-After`。只有明确可重试的 `429/503` 才退避，且保留每次决策的审计原因：

```python
from dataclasses import dataclass
import random
import time

@dataclass(frozen=True)
class RetryDecision:
    allowed: bool
    delay_seconds: float
    reason: str

def decide_retry(status: int, attempt: int, retry_after: str | None) -> RetryDecision:
    if attempt >= 3:  # 最多允许三次尝试，防止错误配置造成无限重试
        return RetryDecision(False, 0.0, "max_attempts")
    if status not in {429, 503}:  # 只重试临时限流和不可用状态，4xx 参数错误应尽快暴露
        return RetryDecision(False, 0.0, f"non_retryable_{status}")
    if retry_after and retry_after.isdigit():
        parsed = min(int(retry_after), 30)  # 遵守 Retry-After 但同时封顶，避免恶意超大值卡住任务
        return RetryDecision(True, float(parsed), "honor_retry_after")
    base = min(8.0, 0.8 * (2 ** (attempt - 1)))
    return RetryDecision(True, base + random.uniform(0, 0.3), "bounded_jitter")  # 指数退避加有界抖动，既缓解拥塞又保证等待上限可预测

def wait_if_allowed(status: int, attempt: int, retry_after: str | None) -> bool:
    decision = decide_retry(status, attempt, retry_after)
    if decision.allowed:
        time.sleep(decision.delay_seconds)
    return decision.allowed

print(decide_retry(429, 1, "2"))
```

生产采集只保存 `title`、`canonical_url`、`published_at` 和摘要等必要字段；每项数据在 `allowlist.yaml` 登记法律依据、字段范围和保留期限。robots 拉取失败时按保守策略暂停，不把“无法确认”当成“允许”。

**Lv3｜准上线加固**

- 用 `.env.example` 声明授权 API 凭据变量，真实 Cookie、Token 与代理账号放密钥管理并加入 `.gitignore`；日志不含原始响应体、手机号、邮箱和证件号。
- 每次任务生成 `run_id`，审计 JSONL 记录目标域、用途、robots 判定、状态码与退避决策；监控 403/429 比例，健康检查 `/healthz` 只暴露运行状态与队列长度。
- 请求设连接与总超时，遵守 `Crawl-delay` 和站点限速，单次最多 2 次重试，429 尊重 `Retry-After`；任务按“目标 URL + 日期”幂等，收到 `SIGTERM` 后完成当前小批次再落检查点。
- 目标域名、路径和字段全走白名单，拒绝登录态、验证码、个人主页和非公开接口；入参校验防止 SSRF 与路径穿越，查询参数化，导出前再次做 PII 扫描与最小权限审批。
- CI 覆盖 robots 拒绝、非白名单域、429 退避、PII 脱敏和审计 schema；固定依赖锁与解析器版本，任务包带版本，发现授权撤回时可停掉新任务并回滚索引。
- **验收 1**：正常夹具仅输出公开文本与元数据，邮箱和手机号 100% 脱敏，审计日志能还原 robots 判定。**验收 2**：对 `/private`、非白名单域名和连续 3 次 429 分别得到拒绝、拒绝和停止重试，均不超过约定请求上限。
- **简历**：示例目标：采集 3 个授权来源，违规路径拦截率 100%，PII 脱敏覆盖 100%，单任务重试上限固定为 3 次。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：数据采集立项前合规自查清单

- [ ] 已确认无可用官方 API、开放数据集或商务授权接口替代
- [ ] 已核验 `robots.txt`（未命中 `Disallow`）与服务条款（ToS）允许对应用途
- [ ] 确认字段不含未授权个人隐私信息（PIPL 敏感/非公开 PII）
- [ ] 配置真实可识别的 `User-Agent` 与有效运维联系邮箱
- [ ] 单域名并发 ≤ 1–2，开启 `ROBOTSTXT_OBEY = True`、`DOWNLOAD_DELAY` 与 `AUTOTHROTTLE`
- [ ] 无任何绕过登录墙、付费墙、验证码、破解签名或代理池规避逻辑
- [ ] 遇 `403 / 429 / 验证码` 具备退避与熔断停机能力
- [ ] 入库实现内容哈希去重、PII 兜底脱敏、参数化 SQL 与异常隔离表

#### 附录 B：常见 HTTP 状态码与报错排查表

| 状态码 / 报错 | 常见根因 | 合规排查与处置策略 |
| :--- | :--- | :--- |
| `200 OK`（但正文极短） | 维护提示页或软限流提示 | 校验正文长度与关键语义节点，异常转入 `crawl_quarantine` |
| `304 Not Modified` | 资源指纹未变更 | 跳过解析，更新检查时间戳 |
| `401 Unauthorized` | 需身份认证 | 停止抓取，确认是否需走官方 OAuth/API 申请 |
| `403 Forbidden` | 拒绝访问 | **立即停止重试并熔断告警**，复核 `robots.txt` 与频率 |
| `404 / 410` | 资源不存在/下线 | 标记本地条目失效，停止轮询 |
| `429 Too Many Requests` | 触发限流 | 遵守 `Retry-After` 退避并调低并发与频率 |
| `500 / 502 / 503 / 504` | 服务端临时故障 | 指数退避有限重试（≤ 2–3 次），持续失败则跳过本轮 |
| `SSLCertVerificationError` | 证书过期或中间证书缺失 | 核查目标证书合法性，不关闭全局 `verify=False` |
| `ReadTimeout` | 响应超阈值 | 核查服务端延迟，保持合理超时并降频 |
| `UnicodeDecodeError` | 响应头编码与实际字节不符 | 使用 `charset-normalizer` 探测编码或回退 `resp.content` |
| `XMLSyntaxError` | XML 非法字符或实体攻击 | 使用 `defusedxml` 解析并捕获异常转入隔离表 |
| `TargetClosedError` | Playwright 页面/上下文异常关闭 | 检查容器内存限制与 `finally` 释放逻辑 |

#### 附录 C：礼貌采集工具与参数速查表

| 场景 | 推荐工具 / 参数 |
| :--- | :--- |
| 官方 JSON / REST（按资源路径操作的常见接口风格） API | `httpx.AsyncClient` + `cursor`/时间水位 + `ETag` 条件请求 |
| 更新发现清单 | Sitemap.xml（`defusedxml`） / RSS / Atom |
| 中小规模静态 HTML | `httpx` + `BeautifulSoup` 或 `lxml` |
| 高速静态 HTML 解析 | `httpx` + `selectolax` |
| 授权动态页面 / 报告导出 | 异步 `Playwright` + `route` 过滤无用资源 |
| 多站点工程采集 | `Scrapy` + `ROBOTSTXT_OBEY=True` + `CONCURRENT_REQUESTS_PER_DOMAIN=1` + `JOBDIR` |
| 本地归档与 RAG 切片 | `SQLite`（WAL + STRICT + FTS5） / `Parquet` + 标题层级切片 |


#### R3 定向补强 · web-scraping-compliance-course

##### 反适用边界：什么时候不要用
- `robots.txt` 只表达站点抓取偏好，不是版权、个人信息或合同的授权证明；允许抓取不等于可收集身份证、手机号、健康记录或绕过登录访问。 遇到付费墙、验证码、访问控制或明确拒绝，改用公开 API、数据授权或人工许可，不能靠换代理继续取。 公开接口能提供少量实时数据时改用官方 API 并遵守配额，减少对页面结构的依赖。
- 只做一次自有页面修复时可手工核对 DOM，无需搭建平台。 抓取结果也应最小化保留、设过期时间；删除请求与来源追踪是合规流程的一部分，不是上线后再补。

##### 闭卷自测
<details class="qa-box">
<summary>1. 页面公开可见，是否就能批量保存全部评论？</summary>
<p>不一定。评论可能含个人信息和著作权表达。先明确目的、授权与保留期限，只取必要字段，并落实删除与访问限制。</p>
</details>
<details class="qa-box">
<summary>2. 返回 429 后换 IP 继续是否解决？</summary>
<p>没有。应遵守重试时间、降低速率、联系数据方或改 API，绕过限流会放大风险。</p>
</details>
<details class="qa-box">
<summary>3. 页面加了 CSS 类名后解析失败，最稳的修复是什么？</summary>
<p>检查是否有语义结构、稳定属性和公开 API；增加契约样例与告警。不能把某次 class 名当永久协议。</p>
</details>

### 精通级毕业验收项目与交付标准（合法数据采集与自动化：HTTP、Playwright、Scrapy 与合规红线（26 课 + 3 附录））

- **综合实战任务**：交付一个最小闭环服务端接口（含鉴权、参数校验、持久化存储、错误码与日志）。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：严禁硬编码密码/密钥，数据库不裸露公网。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 异常输入返回明确 4xx/5xx，不泄堆栈；重启服务数据不丢 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只在正常参数下跑通一次，忽略并发重复提交与空值边界 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：合规采集与浏览器自动化的关键判据与可复现验收

### 现行基线

- 采集优先级为官方 API、RSS/Sitemap、清晰授权的静态页面，再考虑获得许可的浏览器自动化。requests/httpx 显式设置 timeout 与 TLS；Selenium 4.6+ 使用 Selenium Manager 管理驱动，Playwright 用于需要自动等待与网络拦截的新项目。不得降级到过时的 WebDriver 配置方案。

### 版本与高风险纠偏

- 先核验 robots.txt、服务条款、版权和个人信息边界，再选择官方 API；robots 是合规起点，不等于自动获得数据使用许可。
- XPath 位置从 1 开始，Python 列表下标从 0 开始；浏览器复制的 XPath 往往脆弱，优先稳定语义属性。
- 拼接基础 URL 使用 urllib.parse.urljoin，避免双斜杠；中文 CSV 供 Excel 打开时使用 utf-8-sig。
- requests/httpx 必须设置 timeout、raise_for_status 和 TLS 校验；verify=False 不得进入生产默认配置。
- Selenium 4 的 driver.close 只关闭当前窗口，结束时调用 driver.quit()；显式等待用 WebDriverWait，不靠固定长 sleep。
- 复制 headless 参数时确认两个连字符为 ASCII --；选项写 options.add_argument("--headless=new") 并在当前浏览器版本验证。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| robots.txt | 数据使用许可 | robots 说明自动化访问范围 | 版权、数据库权、隐私与商业使用仍需单独核验。 |
| requests | httpx | requests 生态成熟 | httpx 原生支持同步/异步与统一客户端，应按并发模型选择并都设置 timeout。 |
| XPath | CSS Selector | XPath 可沿父子和文本轴查询，位置从 1 起 | CSS Selector 简洁但能力有限，二者都依赖结构稳定性。 |
| Selenium | Playwright | Selenium 兼容旧浏览器与多语言生态 | Playwright 自带现代自动等待、网络拦截和多浏览器上下文。 |
| close | quit | close 只关当前窗口，残留驱动进程 | quit 结束 WebDriver 会话与浏览器进程。 |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| robots.txt | Robots Exclusion Protocol | 站点声明爬虫可访问范围与抓取间隔的约定文件 |
| XPath | XML Path Language | 按层级与谓词定位 XML/HTML 节点的查询语言 |
| Session | Persistent HTTP Session | 复用连接、Cookie 与默认请求配置的客户端会话 |
| TLS | Transport Layer Security | 为网络通信提供加密与证书身份验证的协议 |
| DOM | Document Object Model | 浏览器解析页面后形成的节点对象树 |
| E2E | End-to-End Testing | 从真实用户路径验证系统行为的测试方式 |

### 最小验证命令

```bash
python --version
# 预期：输出项目约定的 Python 3.11+ 或更新受支持版本
python -m pip install "selenium>=4.6"
# 预期：安装带 Selenium Manager 的现代版本
python scraper.py --dry-run
# 预期：只输出目标 URL、robots 结论与请求预算，不发数据写入
python -m unittest -q
# 预期：解析器、限速与失败分支测试通过
```

### 操作顺序与通过证据

1. **做合规预检**：记录 robots、条款、API 文档、所需字段与允许频率；先运行不联网的配置校验。 通过证据：dry-run 输出目标、授权依据、最大请求数与停止条件，未越权。
2. **跑官方 API 路径**：优先申请官方 API Key，使用环境变量注入，设置 timeout 与重试条件，分页保存原始页码。 通过证据：状态码 200，限流头被遵守，重复运行不产生重复记录。
3. **实现解析与落盘**：用 urljoin、lxml/XPath 与字段校验构造记录，utf-8-sig 写 CSV。 通过证据：空节点被记录为缺失而非伪造，CSV 行列数一致，中文在 Excel 正常。
4. **回归浏览器自动化**：用 Selenium 4 或 Playwright 登录自有/授权页面，显式等待目标元素，finally 释放驱动。 通过证据：错误截图仅含测试数据，driver.quit 后无残留浏览器进程。

### 工具链选择

| 工具链 | 验证动作 | 通过证据 |
| :--- | :--- | :--- |
| requests / httpx | `python scraper.py --dry-run` 后小样本运行 | timeout、TLS、限速和重试均有日志 |
| lxml | 对本地固定 HTML 夹具运行 XPath 校验 | 字段缺失与异常编码可预测 |
| Selenium 4 | `python -m pip show selenium` 查看版本 | 版本≥4.6，WebDriverWait 与 quit 生效 |
| Playwright | `playwright install` 后运行自有页面用例 | browser/context 正常关闭 |

### 结构、内存与执行链图解

#### 采集授权决策树

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 采集授权决策树                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 确认目标数据与使用目的                                                  │
│                                       ▼                                        │
│ [处理] 查官方 API、RSS、Sitemap 与 robots                                      │
│                                       ▼                                        │
│ [处理] 评估版权、隐私、频率与登录边界                                          │
│                                       ▼                                        │
│ [输出] 取得许可后进入静态或浏览器采集                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### HTTP 会话与重试

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ HTTP 会话与重试                                                                │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 构造 Session 与默认 UA                                                  │
│                                       ▼                                        │
│ [处理] urljoin 生成规范 URL                                                    │
│                                       ▼                                        │
│ [处理] 设置连接/读取 timeout 并校验状态码                                      │
│                                       ▼                                        │
│ [输出] 按 Retry-After 限速，记录失败分类                                       │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### XPath 与 DOM 解析

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ XPath 与 DOM 解析                                                              │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] lxml 解析响应字节与声明编码                                             │
│                                       ▼                                        │
│ [处理] XPath 从 1 定位节点集合                                                 │
│                                       ▼                                        │
│ [处理] 取文本、属性并校验缺失值                                                │
│                                       ▼                                        │
│ [输出] 保存原始 URL、选择器与抓取时间                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### CSV 与断点续跑

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ CSV 与断点续跑                                                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 规范化字段与日期                                                        │
│                                       ▼                                        │
│ [处理] 去重键保存已抓取 ID                                                     │
│                                       ▼                                        │
│ [处理] utf-8-sig 追加写入                                                      │
│                                       ▼                                        │
│ [输出] flush 后核对行列数与失败清单                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Selenium 4 生命周期

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Selenium 4 生命周期                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Selenium Manager 匹配浏览器驱动                                         │
│                                       ▼                                        │
│ [处理] options 配置 headless 与下载目录                                        │
│                                       ▼                                        │
│ [处理] WebDriverWait 等待可交互条件                                            │
│                                       ▼                                        │
│ [输出] finally 中 driver.quit 释放进程                                         │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### Playwright 自动等待

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ Playwright 自动等待                                                            │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 创建 browser/context/page                                               │
│                                       ▼                                        │
│ [处理] page.goto 与 locator 自动等待                                           │
│                                       ▼                                        │
│ [处理] 拦截非必要资源并记录响应                                                │
│                                       ▼                                        │
│ [输出] 结束关闭 context、browser                                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 反滥用与隐私边界

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 反滥用与隐私边界                                                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 只收集完成任务的最少字段                                                │
│                                       ▼                                        │
│ [处理] 不绕过验证码、登录或访问控制                                            │
│                                       ▼                                        │
│ [处理] 令牌和 Cookie 不写日志                                                  │
│                                       ▼                                        │
│ [输出] 提供删除、纠错与停止采集机制                                            │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 可运行案例：官方 API 优先的合规采集闭环

```python
import os
import httpx

BASE = "https://api.themoviedb.org/3/movie/popular"
token = os.environ["TMDB_READ_TOKEN"]
with httpx.Client(timeout=10.0, headers={"Authorization": f"Bearer {token}"}) as client:
    response = client.get(BASE, params={"page": 1, "language": "zh-CN"})
    response.raise_for_status()
    items = response.json()["results"]
print([{"tmdb_id": item["id"], "title": item["title"]} for item in items[:5]])
```

**预期结果**：终端输出前 5 条规范化记录；若令牌缺失立即失败，若 HTTP 状态错误由 raise_for_status 抛出，日志中不出现令牌。实际接口路径与字段以服务方现行文档为准。

### 真实报错与修复

- **requests.exceptions.SSLError**：核对系统时间、根证书与企业合法代理配置；不要关闭 TLS 校验掩盖问题。
- **ElementNotInteractableException**：元素尚未可见/可点击或被遮挡；用 WebDriverWait 等待明确状态并检查 iframe 与焦点。
- **JSONDecodeError**：先检查 Content-Type、空响应与错误页 HTML；只对确认的 JSON 响应解析并保留状态码。
- **双斜杠 URL 导致 404**：用 urllib.parse.urljoin 合并基址与路径，记录最终请求地址。

### 老工程师的边界提醒

- 高频采集把限速、缓存、退避与去重放在同一边界，避免解析失败后快速重试形成流量冲击。
- 浏览器自动化只处理公开允许或自有授权页面，不绕过验证码、付费墙、登录控制或反机器人保护。
- CSV 中保留 source_url、fetched_at、schema_version 与错误字段，方便纠错和重放。
- 页面结构变更时先对固定样本回放，再小流量上线；不要直接把浏览器复制的整条 XPath 当长期契约。

> [!WARNING]
> **安全与合规边界**：严禁绕过验证码、访问控制、付费墙、反爬保护或使用泄露凭证。只采集合法授权数据，遵守版权、个人信息、robots、服务条款、限速与删除要求；发现敏感字段立即停止并脱敏。Playwright/Selenium 仅用于自有或有明确授权的测试与审计环境。
