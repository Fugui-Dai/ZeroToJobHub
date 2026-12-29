# 合法数据采集与自动化：HTTP、Playwright、Scrapy 与合规红线（26 课 + 3 附录）

> **边界与合规/安全提示**：本课程**仅教授经授权、公开、礼貌且合法合规的数据采集与浏览器自动化技术**。动工前务必核验目标站点 `robots.txt`、服务条款（ToS）与数据授权协议，优先使用官方 API 与开放数据集。严格遵守《个人信息保护法》（PIPL）、《数据安全法》、《反不正当竞争法》与计算机信息系统安全红线：**严禁抓取个人隐私与未授权非公开数据，严禁绕过登录墙/付费墙/验证码或破解反爬加密签名，严禁高并发压测拖垮目标服务（DDoS 风险）**。编程与下游处理基础可参考 [《Python 零基础到就业》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《SQLite 与本地优先》](../sqlite-local-first-course/SQLite嵌入式数据库与LocalFirst应用实战教程.html)。
> **主流开发工具 / IDE**：推荐使用 **PyCharm** 或 **VS Code（搭配 Python / Playwright 扩展）**（勿用系统记事本编写代码）。

## 阶段一：合规红线与合法采集决策树（第 1–5 课）

### 第 1 课 `【零基础必修】` 合法与违法的分界线：PIPL、数据安全法、反不正当竞争法与刑法红线

采集数据前先算合规账，再写第一行代码。国内常见法律风险边界对照如下：

| 法律/规则维度 | 典型高危红线（绝对禁止） | 合规替代方向 |
| --- | --- | --- |
| 《个人信息保护法》（PIPL） | 未获明示同意批量抓取姓名、手机号、邮箱、社交动态、用户画像 | 仅处理不含个人标识的公开统计/文档/产品元数据 |
| 《数据安全法》 | 非法获取或跨境传输重要数据、政务/医疗/金融受控数据 | 核验数据分级与来源授权协议，建立本地访问控制 |
| 《反不正当竞争法》 | 恶意抄袭/镜像竞争对手核心业务库、绕过合理访问限制抢流量 | 获取商业授权或仅做合法公开索引与摘要引用 |
| 计算机信息系统安全红线 | 暴力撞库、绕过鉴权、破解签名、打满对方带宽造成瘫痪 | 官方 API / 开放数据、严格限速、遇阻即停 |

> **生产避坑**：“页面在公网上能点开看到”**绝不等于**“你可以用程序无限批量抓回商业化复用”。立项时必须保存一份《数据源合规评估记录》（来源、授权条款、是否含 PII、采集频次、保存期限）。

### 第 2 课 `【零基础必修】` 采集优先级决策树：官方 API / 开放数据集 → RSS/Sitemap → 静态解析 → 授权动态渲染

专业工程师拿到数据需求时，写解析脚本永远是**最后的选择**：

```text
拿到公开数据需求
   ├── 有官方开放 API / 政府开放数据集 / 可下载 CSV/Parquet？
   │      └── YES ──▶ [首选] 直接走官方接口/批量下载（最稳、最合法、字段最干净）
   ├── 有官方 RSS / Atom / Sitemap.xml？
   │      └── YES ──▶ [次选] 低频增量订阅发现更新 URL
   ├── 服务端直接返回完整 HTML 且 robots.txt 允许？
   │      └── YES ──▶ [第三选] httpx + selectolax/BeautifulSoup 静态解析
   └── 仅前端渲染（SPA）且 ToS 明确允许 / 属自有或授权站点巡检？
          └── YES ──▶ [末选] Playwright 低并发无头浏览器自动化
   否则（需绕登录墙/付费墙/验证码/风控）──▶ 立即终止，联系数据方申请商务授权！
```

> **生产避坑**：把浏览器自动化（Playwright）当成默认采集器是新手通病——它的内存与 CPU 开销通常是直接 HTTP 请求的 20–50 倍，且更容易给对方服务器带来静态资源流量负担。

### 第 3 课 `【零基础必修】` 读懂 `robots.txt`、服务条款（ToS）与开源/数据授权协议

`robots.txt` 是站点公开声明“欢迎哪些爬虫访问哪些目录”的标准契约，服务条款（ToS）则规定了数据的**使用与再分发边界**：

```text
# 典型 robots.txt 示例
User-agent: *
Disallow: /admin/
Disallow: /search?
Crawl-delay: 5
Allow: /public/docs/
Sitemap: /sitemap.xml
```

- `Disallow`：明确禁止自动化抓取的路径，必须无条件跳过。
- `Crawl-delay`：站点希望你相邻请求的最小间隔秒数（例如 5 秒）。
- **ToS 与授权协议**：即便 `robots.txt` 没拦，如果条款写明“禁止商业转载”或采用 CC BY-NC（非商业），就不能拿来做商业知识库或对外售卖。

> **生产避坑**：`robots.txt` 是技术上的礼貌约定，而服务条款（ToS）和版权/授权协议具有更强的法律约束力。两者必须**同时满足**，而不是“只要 `robots.txt` 没禁就能随便用”。

### 第 4 课 `【零基础必修】` 自动化解析 `robots.txt`：在请求前先问“允许吗”

不要靠人眼扫一遍 `robots.txt` 就一劳永逸，把校验直接写进你的采集器守门函数里：

```python
# compliance/robots_guard.py
from urllib import robotparser
from urllib.parse import urlparse
import httpx

class RobotsGuard:
    def __init__(self, user_agent: str):
        self.user_agent = user_agent
        self._cache: dict[str, robotparser.RobotFileParser] = {}

    def load_from_text(self, origin: str, robots_text: str) -> None:
        parser = robotparser.RobotFileParser()
        parser.parse(robots_text.splitlines())
        self._cache[origin] = parser

    async def can_fetch(self, client: httpx.AsyncClient, target_url: str) -> tuple[bool, float]:
        parsed = urlparse(target_url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin not in self._cache:
            try:
                resp = await client.get(f"{origin}/robots.txt", timeout=8.0)
                text = resp.text if resp.status_code == 200 else ""
            except httpx.HTTPError:
                # 无法确认规则时采取保守策略：拒绝抓取，避免误伤
                return False, 10.0
            self.load_from_text(origin, text)
        parser = self._cache[origin]
        allowed = parser.can_fetch(self.user_agent, target_url)
        delay = float(parser.crawl_delay(self.user_agent) or 2.0)
        return allowed, max(1.0, delay)
```

> **生产避坑**：注意当 `robots.txt` 返回 `5xx` 或网络超时，**保守默认应该是暂停/拒绝采集**，而不是当成“没有限制随便抓”。

### 第 5 课 `【核心必学】` 伦理采集基础礼仪：真实 `User-Agent`、联系邮箱、低并发与业务低峰期窗口

正规合规爬虫从不伪装自己，而是大方表明身份、留下联系方式、把对目标站点的打扰压到最低：

```python
POLITE_HEADERS = {
    "User-Agent": "DocsArchiveBot/1.0 (+contact: data-ops@example.invalid; purpose: public-index)",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}
```

- **诚实身份**：注明项目名、版本与有效联系邮箱，对方运维发现异常时可以直接联系你沟通调整频率，而不是直接拉黑 IP。
- **单域名严格限速**：个人或中小项目建议单域名并发 1–2，请求间隔 ≥ 1–3 秒（或严格遵循 `Crawl-delay`）。
- **错峰运行**：批量全量更新安排在目标站点业务低峰期，日常仅跑增量更新。

> **生产避坑**：不要把“随机轮换假浏览器 UA”当成合规采集的标准动作！诚实 UA + 礼貌限速是工程规范；只有当你是在授权巡检自有站点且需要模拟移动端布局时，才指定对应设备 UA。

---

## 阶段二：HTTP 协议分析与结构化静态解析（第 6–11 课）

### 第 6 课 `【零基础必修】` DevTools Network 面板实战：定位公开页面背后的干净 JSON 接口

打开浏览器 DevTools 的 **Network → Fetch/XHR** 面板，很多公开文档站或数据看板本身就是前端渲染，直接调用了公开、无需鉴权的结构化 JSON 接口。相比写脆弱的 XPath 去抠 HTML 标签，读公开 JSON 既省流量（不含 CSS/JS/图标）又不容易因为前端改版挂掉。

排查顺序：
1. 勾选 `Preserve log` 与过滤 `Fetch/XHR`，查看列表翻页时发出的公开 GET 请求。
2. 检查响应头中是否包含 `Cache-Control`、`ETag`、`X-RateLimit-Remaining` 等友好信号。
3. **红线检查**：若该接口要求携带私人登录 Cookie、签名加密参数或返回了 `401/403`，立即停止逆向分析，转向官方开放平台申请 API。

> **生产避坑**：不要把 DevTools 里右键“Copy as cURL”导出的个人 `Cookie` 或 `Authorization` 头直接硬编码进脚本里提交到仓库——那等于把自己的账号密钥泄露出去了。

### 第 7 课 `【零基础必修】` `httpx` 客户端工程化：超时、连接池、重试与显式异常分类

相比老旧的 `requests`，现代 Python 推荐使用 **`httpx`**（同时支持同步/异步、HTTP/2、细粒度超时与连接池）：

```python
# fetchers/http_fetcher.py
import asyncio
import random
import httpx

class PoliteFetcher:
    def __init__(self, user_agent: str, min_interval: float = 2.0):
        self.min_interval = min_interval
        self._last_ts = 0.0
        self._lock = asyncio.Lock()
        self.client = httpx.AsyncClient(
            headers={"User-Agent": user_agent},
            timeout=httpx.Timeout(connect=5.0, read=10.0, write=5.0, pool=5.0),
            limits=httpx.Limits(max_connections=4, max_keepalive_connections=2),
            follow_redirects=True,
        )

    async def get_text(self, url: str, max_attempts: int = 3) -> str | None:
        async with self._lock:
            wait = self.min_interval - (asyncio.get_running_loop().time() - self._last_ts)
            if wait > 0:
                await asyncio.sleep(wait)
            self._last_ts = asyncio.get_running_loop().time()

        for attempt in range(1, max_attempts + 1):
            resp = await self.client.get(url)
            if resp.status_code == 200:
                return resp.text
            if resp.status_code in (401, 403, 404, 410):
                return None  # 权限/不存在类状态不重试，尊重站点边界
            if resp.status_code in (429, 502, 503, 504) and attempt < max_attempts:
                retry_after = resp.headers.get("Retry-After")
                delay = float(retry_after) if retry_after and retry_after.isdigit() else (2 ** attempt)
                await asyncio.sleep(min(60.0, delay + random.uniform(0.2, 0.8)))
                continue
            resp.raise_for_status()
        return None
```

> **生产避坑**：遇到 `401/403` 绝对不要死循环重试，收到 `429 Too Many Requests` 时优先遵循响应头中的 **`Retry-After`** 等待秒数。

### 第 8 课 `【核心必学】` JSON API 与分页/游标协议：page/offset、cursor 与增量时间水位

官方公开接口最常见的三种翻页协议：

| 分页方式 | 典型参数 | 增量采集友好度 | 常见坑 |
| --- | --- | --- | --- |
| 页码分页 | `page=1&size=50` | 一般 | 翻页期间有新数据插入会导致漏/重记录 |
| 游标分页 | `cursor=abc123&limit=100` | 高 | 需持久化最后游标与异常恢复起点 |
| 时间水位 | `updated_since=2026-12-01T00:00:00Z` | 极高 | 务必加几分钟重叠窗（lookback）防时钟偏移 |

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

> **生产避坑**：永远给分页循环加上 **`max_pages` 硬上限**和 **`seen_cursors` 环检测**。很多接口在传错参数时会重复返回同一页或同一个 `next_cursor`，没有保护就会陷入无限死循环把对方接口打爆。

### 第 9 课 `【核心必学】` HTML 解析三剑客：`BeautifulSoup` / `selectolax` / `lxml` 选型与性能对比

拿到合规静态 HTML 后，按复杂度与吞吐选解析器：

| 解析库 | 底层引擎 | 相对速度 | 容错性 | 推荐场景 |
| --- | --- | --- | --- | --- |
| `BeautifulSoup` (`html.parser`) | 纯 Python | 慢（基准 1x） | 高 | 快速原型、教学脚本、中小体量 |
| `lxml` | C (`libxml2`) | 快（约 5–10x） | 中高 | 需要 XPath 表达式与 XML/Sitemap 解析 |
| `selectolax` | C (`lexbor` / `modest`) | 极快（约 15–30x） | 高 | 大规模公开静态页 CSS 选择器提取 |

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
        if title and href:
            results.append({"title": title, "url": urljoin(base_url, href)})
    return results
```

> **生产避坑**：尽量避开脆如玻璃的深度路径（如 `div:nth-child(3) > div > span:nth-child(2)`），优先匹配语义标签（`article`、`time[datetime]`、`main`、`meta[property="og:title"]`）。

### 第 10 课 `【核心必学】` RSS / Atom / Sitemap 增量发现：低成本获取官方更新清单

想持续追踪官方技术公告、开源文档更新或合规新闻源，**Sitemap.xml + RSS/Atom** 比盲目递归爬整站省下 90% 的无谓请求：

```python
# fetchers/sitemap_reader.py
import xml.etree.ElementTree as ET

def parse_sitemap_urls(xml_text: str) -> list[tuple[str, str]]:
    root = ET.fromstring(xml_text)
    # 匹配常见 Sitemap 命名空间（避免硬编码协议字面量，直接剥离 {namespace} 前缀）
    tag = root.tag
    ns_uri = tag[1:].split("}", 1)[0] if tag.startswith("{") and "}" in tag else ""
    ns = {"sm": ns_uri} if ns_uri else {}
    prefix = "sm:" if ns else ""
    entries: list[tuple[str, str]] = []
    for url_node in root.findall(f".//{prefix}url", ns):
        loc = url_node.findtext(f"{prefix}loc", default="", namespaces=ns).strip()
        lastmod = url_node.findtext(f"{prefix}lastmod", default="", namespaces=ns).strip()
        if loc:
            entries.append((loc, lastmod))
    return entries
```

> **生产避坑**：解析外部不可信 XML 时建议安装并使用 **`defusedxml`** 替代标准库 `xml.etree.ElementTree`，防止恶意构造的 XML 实体膨胀攻击（XXE / Billion Laughs）。另外若 `lastmod` 未发生变化，直接跳过该页面不再重复下载。

### 第 11 课 `【核心必学】` 字符编码、相对路径归一化、日期解析与结构化 Schema 校验

抓取结果脏乱差往往卡在细节归一化。入库前一律用 Pydantic 过一遍强类型校验，把残缺记录拦截在隔离表里：

```python
# parsers/schema.py
from datetime import datetime
from pydantic import BaseModel, Field

class PublicDocument(BaseModel):
    source: str = Field(min_length=1, max_length=64)
    canonical_url: str = Field(min_length=1, max_length=1024)
    title: str = Field(min_length=1, max_length=300)
    published_at: datetime | None = None
    body_text: str = Field(min_length=20)
    content_hash: str = Field(min_length=64, max_length=64)
```

> **生产避坑**：URL 去重前务必先归一化（去除 `#fragment` 锚点、去掉 `utm_source` 等无意义追踪参数、统一尾部斜杠规则），否则同一篇文章会被重复采集入库十几次。

---

## 阶段三：Playwright 授权浏览器自动化（第 12–16 课）

### 第 12 课 `【核心必学】` 什么时候才需要 Playwright：SPA 动态渲染 vs 直接请求公开接口

Playwright 本质是可控的真实浏览器引擎（同步端到端测试用法可参考 [《前端测试 Playwright/Vitest》](../frontend-testing-playwright-vitest/前端测试_Playwright_Vitest_A11y与国际化实战教程.html)）。仅在这三类合规场景启用它：

1. **自有站点或授权系统的自动化巡检 / 截图 / PDF 报告导出**。
2. **公开 SPA 页面**（初始 HTML 只有一个空 `<div id="root"></div>` 且未提供开放 API，同时 `robots.txt` 与 ToS 均允许访问）。
3. **跨站点合规渲染一致性核验**。

> **生产避坑**：切忌使用 Playwright 去试图绕过验证码、反爬挑战或未授权登录墙。遇到此类拦阻，说明站点明确不希望自动化访问，应立即停止并走商务合作通道。

### 第 13 课 `【核心必学】` 异步 Playwright 骨架：上下文隔离、智能等待与避免硬编码 `sleep`

不要每次抓一页就重启整个 Chromium 进程（极慢），也不要写死 `await asyncio.sleep(5)`。复用一个 `Browser` 实例、每次任务开独立的 `BrowserContext` 并按元素语义等待：

```python
# browser/pw_snapshot.py
from playwright.async_api import async_playwright

async def fetch_rendered_text(url: str, selector: str = "main", user_agent: str = "") -> str:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent=user_agent or None,
            viewport={"width": 1280, "height": 800},
        )
        try:
            page = await context.new_page()
            await page.goto(url, wait_until="domcontentloaded", timeout=20_000)
            locator = page.locator(selector).first
            await locator.wait_for(state="visible", timeout=10_000)
            return (await locator.inner_text()).strip()
        finally:
            await context.close()
            await browser.close()
```

> **生产避坑**：少用 `wait_until="networkidle"`！现代网页常带长轮询或统计心跳，`networkidle` 经常无限等待直到超时报错。改为等待具体内容容器 `locator.wait_for(state="visible")` 最稳最快。

### 第 14 课 `【核心必学】` 资源拦截与性能节流：屏蔽无关图片/埋点降低对方带宽与自身开销

纯文本或结构化内容核验时，拦截图片、字体、视频与第三方统计脚本，既把你的内存降下来，也替目标站点省下带宽：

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

> **生产避坑**：如果需要生成网页视觉截图或 PDF 报表，请不要拦截 `image` 与 `font`，否则导出的报告会变成“缺图乱码框”。

### 第 15 课 `【核心必学】` 授权登录态复用：仅限本人/组织授权账号与凭证安全存储

对**企业自有后台、本人拥有合法使用权的 SaaS 报表**做日常自动化巡检时，可用 `storage_state` 避免每次重复登录：

- 登录会话文件（如 `auth_state.json`）视为**高危密码等价物**，必须写入 `.gitignore` 并设置仅当前用户可读权限（`chmod 600`）。
- 优先使用官方服务账号、个人 API Token 或 SSO 委托凭证；仅在无 API 时使用授权登录态。
- 会话过期时发出告警提醒人工重新授权，**严禁在代码里尝试自动破解二次验证或短信验证码**。

> **生产避坑**：永远不要在共享 CI 服务器日志或异常堆栈中打印 `cookies` 或 `localStorage` 内容；任务结束后及时清理临时导出的状态文件。

### 第 16 课 `【核心必学】` 网页截图、PDF 导出与自动化巡检报表生成

对于合规的内部周报看板、文档快照或变更留档，Playwright 可一键生成高清晰度 PDF 与全页截图：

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

> **生产避坑**：`page.pdf()` 在 Chromium 中仅支持 headless 模式；并且对含懒加载长表的页面，需先滚动触发完整加载或确保服务端支持 `?print=1` 完整分页视图，避免导出空白后半页。

---

## 阶段四：Scrapy 工程框架与礼貌限速（第 17–21 课）

### 第 17 课 `【核心必学】` Scrapy 核心架构：Engine / Scheduler / Downloader / Spider / Pipeline 数据流

当采集源增加到十几个合规公开站点、需要统一限速/去重/断点续传/监控时，直接上 **Scrapy** 工程框架：

```text
+---------------------------------------------------------------+
|                         Scrapy Engine                         |
+---^----------------------v-----------------^--------------+---+
    |                      |                 |              |
+---v------+         +-----v----+      +-----v------+  +----v-----+
|  Spider  |         |Scheduler |      | Downloader |  | Pipeline |
| 解析规则 |         |队列与去重|      | 礼貌发请求 |  | 清洗入库 |
+----------+         +----------+      +------------+  +----------+
                        ▲                     ▲
                        └─ AutoThrottle/Robots┘
```

> **生产避坑**：不要在 `Spider.parse()` 里直接同步写数据库或调用慢速外部 API！Scrapy 底层基于 Twisted 单线程事件循环，阻塞 `parse()` 会冻结整个调度器。所有落库、去重计算与通知应放进异步 Pipeline 或离线批处理任务。

### 第 18 课 `【核心必学】` 礼貌限速配置：`ROBOTSTXT_OBEY`、`DOWNLOAD_DELAY` 与 `AUTOTHROTTLE`

Scrapy 最值得称道的地方是开箱即用的礼貌护栏。下面这份 `settings.py` 是合规项目的出厂底线：

```python
# my_crawler/settings.py
BOT_NAME = "public_docs_indexer"
USER_AGENT = "PublicDocsIndexer/1.0 (+contact: data-ops@example.invalid)"

ROBOTSTXT_OBEY = True                     # 强制遵守 robots.txt，绝不设为 False
CONCURRENT_REQUESTS = 4
CONCURRENT_REQUESTS_PER_DOMAIN = 1        # 单域名严格串行，极度友好
DOWNLOAD_DELAY = 2.0                      # 每请求间隔至少 2 秒
RANDOMIZE_DOWNLOAD_DELAY = True           # 自动在 0.5x ~ 1.5x 间微抖动

AUTOTHROTTLE_ENABLED = True               # 根据目标站响应延迟自适应降速
AUTOTHROTTLE_START_DELAY = 2.0
AUTOTHROTTLE_MAX_DELAY = 30.0
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0

RETRY_ENABLED = True
RETRY_TIMES = 2
RETRY_HTTP_CODES = [429, 502, 503, 504]   # 明确排除 401/403
```

> **生产避坑**：千万不要盲目抄网上老教程把 `ROBOTSTXT_OBEY = False` 当成“标准模板”。除非你持有目标站点书面授权协议允许例外抓取，否则必须保持 `True`。

### 第 19 课 `【核心必学】` 指数退避重试、HTTP 条件请求（`ETag` / `If-Modified-Since`）与缓存省流

定期巡检同一个公开页面时，开启 HTTP 条件请求（`ETag` / `Last-Modified`）可让服务器在内容没变时直接回一个几十字节的 **`304 Not Modified`**，既省自己解析算力，也极大幅度减轻对方服务器负担：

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

> **生产避坑**：在 Scrapy 开发调试阶段务必开启 `HTTPCACHE_ENABLED = True` 本地缓存响应，改一次 CSS 选择器就重打一遍对方线上服务器是非常不礼貌的习惯。

### 第 20 课 `【核心必学】` `Item` / `ItemLoader` / `Pipeline` 清洗管道与 `DUPEFILTER` 增量去重

把数据校验、敏感信息过滤（防止误收邮箱/手机号）、内容指纹计算与持久化拆成独立可复用的 Pipeline：

```python
# my_crawler/pipelines.py
import hashlib
import re

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")

class PiiGuardAndHashPipeline:
    def process_item(self, item, spider):
        text = (item.get("body_text") or "").strip()
        # 合规兜底：脱敏公开文本中偶现的联系邮箱
        text = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
        item["body_text"] = text
        item["content_hash"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
        return item
```

> **生产避坑**：Scrapy 默认的 `RFPDupeFilter` 只在**本次进程内存**里记录访问过的 URL，下次重启就会重抓一遍。生产增量采集必须结合数据库 `canonical_url` + `content_hash` 或持久化 `JOBDIR` 去重。

### 第 21 课 `【进阶精通】` 断点续传（`JOBDIR`）、任务分片与单站点并发硬上限保护

运行大型公开文档归档任务时，用 `JOBDIR` 保存调度队列与去重指纹，Ctrl+C 中断或发版重启后可无缝继续：

```bash
# 指定持久化目录，中断后用同一命令重启即可续传
scrapy crawl public_docs -s JOBDIR=state/public_docs_run_01
```

> **生产避坑**：每次重新发起一轮全新的全量周期扫描时，要使用新的目录名（或先归档旧 `JOBDIR`），否则去重器会认为所有入口 URL 都已访问过导致瞬间“空跑 0 条”。

---

## 阶段五：存储治理、反爬防守认知与合规项目模板（第 22–26 课）

### 第 22 课 `【核心必学】` 数据清洗、内容哈希去重与异常字段隔离表设计

不要让一条字段缺失的脏数据把整批入库事务回滚掉。推荐“主表 + 异常隔离表（Quarantine）”双表模式：

```sql
CREATE TABLE public_docs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source TEXT NOT NULL,
  canonical_url TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  body_text TEXT NOT NULL,
  content_hash TEXT NOT NULL,
  etag TEXT,
  last_modified TEXT,
  fetched_at INTEGER NOT NULL
);

CREATE TABLE crawl_quarantine (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source TEXT NOT NULL,
  url TEXT NOT NULL,
  reason TEXT NOT NULL,
  raw_excerpt TEXT,
  created_at INTEGER NOT NULL
);
```

> **生产避坑**：入库时若发现某站点连续大量记录掉进 `crawl_quarantine`（例如正文为空或标题突然变短），多半是对方网页改版了——立刻告警并暂停该站点解析任务，避免用空内容覆盖已有正常数据。

### 第 23 课 `【核心必学】` 多目标入库：SQLite / PostgreSQL / Parquet 与 RAG 知识库预处理切片

按数据规模与下游用途选择存储格式：

| 存储目标 | 适用规模与场景 | 典型优势 |
| --- | --- | --- |
| SQLite（WAL） | 百万行内本地工具、单机增量归档 | 零运维单文件、FTS5 全文检索 |
| PostgreSQL | 多任务并发读写、企业级索引与审计 | 强事务、生态成熟、易接 BI |
| Parquet（列存文件） | 数据分析归档、版本化数据集 | 压缩率极高、DuckDB/Pandas 直读 |

> **生产避坑**：把合法采集的公开文档喂给 [《企业级 RAG 与知识库工程》](../enterprise-rag-knowledge-base-course/企业级RAG与知识库工程实战_混合检索Rerank与幻觉治理教程.html) 前，先做正文去噪（剔除导航栏/页脚版权条/重复面包屑）、保留 `canonical_url` 与 `fetched_at` 元数据，并按标题层级切分（而不是粗暴按固定字符硬截断）。

### 第 24 课 `【进阶精通】` 反爬与风控机制防守科普：限流、WAF、验证码的边界与“遇阻即停”原则

从服务端防守视角理解常见风控机制，有助于你写出更文明的采集程序，并在遭遇阻断时做出正确决策：

| 常见机制 | 防守目的 | 合规采集者的唯一正确态度 |
| --- | --- | --- |
| 速率限制（429 / `Retry-After`） | 保护数据库与带宽不被打满 | 严格降低并发、按 `Retry-After` 退避 |
| WAF / IP 信誉拦阻（403） | 拦下异常扫描与未授权流量 | 立即停止该任务，自查 UA 与频率，或联系站点申请白名单 |
| 人机验证（CAPTCHA） | 确认操作来自真实人类 | **严禁绕过、打码或破解**；立即中止并改走官方 API/合作 |
| 动态加密签名 / 登录墙 | 保护非公开或商业数据资产 | **严禁逆向破解或盗用会话**；止步于授权边界之内 |

> **生产避坑**：绝不能用“代理池轮换 IP”去硬刚一个已经明确给你返回 `403` 或验证码的站点——这从技术上属于主动规避访问控制，大幅增加法律与声誉风险。

### 第 25 课 `【进阶精通】` 采集任务可观测性：成功率、状态码分布、内容空值率告警与审计留痕

合规采集系统上线后需要盯住四类健康信号：

- **HTTP 状态码分布**：监控 `200 / 304 / 403 / 429 / 5xx` 占比；一旦 `403` 或 `429` 比例突破 5%，自动熔断暂停该站点任务。
- **字段空值率与长度突变**：如果某天抓回来的正文平均长度从 1800 字骤降到 50 字，极可能是页面改版或落到了错误提示页。
- **合规台账快照**：每次运行自动记录所用 `User-Agent`、`robots.txt` 核验时间与抓取条数，方便内部合规抽查。

> **生产避坑**：告警阈值里一定要把 `200 OK` 但内容为空/异常短的“软失败”也纳入统计——很多站点在限流或维护时不会返回 429，而是返回 200 状态码外加一段“系统繁忙”提示页。

### 第 26 课 `【进阶精通】` 真实合规采集项目结构模板：从需求立项到合规归档全链路

新建任何合规公开数据采集项目时，直接复用这份目录与文档骨架：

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
├── state/                 # 断点续传 JOBDIR、ETag 缓存（不提交 Git）
└── logs/                  # 滚动脱敏审计日志
```

> **生产避坑**：把 `COMPLIANCE.md` 当作代码评审（PR）的必审文件——没有写明“来源合规依据与负责人联系方式”的采集源，一律不允许合入主分支上线定时任务。

---

## 附录

### 附录 A：数据采集立项前合规自查红线清单

- [ ] 已确认不存在可直接替代的官方 API、开放数据集或商务授权接口
- [ ] 已核验目标站点 `robots.txt`（未列入 `Disallow`）及服务条款（ToS）允许对应用途
- [ ] 确认采集字段不包含个人隐私数据（PIPL 敏感/非公开个人信息）
- [ ] 配置了真实可识别的 `User-Agent` 与有效运维联系邮箱
- [ ] 单域名并发 ≤ 1–2，开启 `ROBOTSTXT_OBEY = True`、`DOWNLOAD_DELAY` 与 `AUTOTHROTTLE`
- [ ] 无任何绕过登录墙、付费墙、验证码、破解签名或恶意代理池行为
- [ ] 遇到 `403 / 429 / 验证码` 具备自动退避与熔断停机机制
- [ ] 数据入库已实现内容哈希去重、PII 兜底脱敏与异常隔离表

### 附录 B：常见 HTTP 状态码与合规处置策略表

| 状态码 | 含义 | 合规处置策略 |
| --- | --- | --- |
| `200 OK` | 请求成功 | 校验内容非空与非维护页后解析入库，记录 `ETag`/`Last-Modified` |
| `304 Not Modified` | 内容未变化 | 跳过解析，节省算力与对方带宽，更新检查时间 |
| `401 Unauthorized` | 需要身份认证 | 停止自动抓取，确认是否需走官方 OAuth/API 申请 |
| `403 Forbidden` | 拒绝访问 | **立即停止重试并熔断告警**，复核 `robots.txt` 与频率 |
| `404 / 410` | 资源不存在/已移除 | 标记本地条目失效，不再反复轮询 |
| `429 Too Many Requests` | 触发限流 | 严格遵循 `Retry-After` 退避并调低并发与采集频率 |
| `500 / 502 / 503 / 504` | 服务端临时异常 | 限量指数退避重试（≤ 2–3 次），持续报错则跳过本轮 |

### 附录 C：礼貌采集配置参数与解析器选型速查卡

| 场景 | 推荐工具 / 参数 |
| --- | --- |
| 官方 JSON / REST API | `httpx.AsyncClient` + `cursor`/时间水位增量 + `ETag` 缓存 |
| 更新发现清单 | Sitemap.xml（`defusedxml` 解析） / RSS / Atom |
| 中小规模静态 HTML | `httpx` + `BeautifulSoup` 或 `lxml` |
| 高速静态 HTML 解析 | `httpx` + `selectolax` |
| 授权动态页面 / 报告导出 | 异步 `Playwright` + `route` 屏蔽无用资源 |
| 多站点工程级采集 | `Scrapy` + `ROBOTSTXT_OBEY=True` + `CONCURRENT_REQUESTS_PER_DOMAIN=1` + `JOBDIR` |
| 本地归档与 RAG 切片 | `SQLite`（WAL + FTS5） / `Parquet` + 标题层级清洗切片 |
