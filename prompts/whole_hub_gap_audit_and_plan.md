# ZeroToJobHub 全站缺口深度盘点计划与优化提示词

> 生成日期：`2026-12-29`
> 审计基线：**370 门课程 / 32 个一级扁平分类 / 58 条路线图 / 11,620 节正课**
> 原则：**只补真实扫描确认的零覆盖刚需缺口，绝不为了凑数重复建水课。**

---

## 一、帮你优化后的提示词（可直接复用）

> **优化版提示词**：
>
> 请你作为 `E:\ZeroToJobHub` 的全能导师与课程架构师，主动对全站 **32 个一级分类 / 370 门课程** 做一次**数据驱动的缺口体检**（不要等我逐个点名）：
> 1. 统计各分类课程数分布，找出薄弱板块；
> 2. 用关键词实扫标题与摘要，揪出 **零覆盖但对求职、商业交付与安全刚需极高** 的真实盲区（如硬件认证/量产、离网蜂窝与低功耗供电、小程序 BLE 配网、零信任远程组网与 IPv6 等）；
> 3. 输出一份清晰的 P0 / P1 / P2 优先级计划文档，说明为什么补、为什么暂缓；
> 4. 立即执行 **P0 全部 4 门高价值新课**，每门包含 24 节零基础友好实战课 + 3 个附录 +「老师傅压箱底」+ **1 个 100% 离线、深浅色自适应的互动实验室工具**；
> 5. 严守合规与安全红线（认证规则提示“以最新国家/地区官方检测机构要求为准”、不教伪造认证或绕过强电安规、不暴露公网端口、不硬编码密钥）；
> 6. 构建全部 HTML 与全站索引并同步统计文档。

---

## 二、全站实扫发现的零覆盖高价值缺口

通过 `audit_hub_gaps.py` 扫描全部 370 门课程标题与摘要后，确认以下关键词为 **0 命中**：

`SRRC, CCC, CE认证, BQB, 4G Cat.1, 太阳能, IPv6, Tailscale, Zero Trust, Tauri, Cypress, ISO 27001, SOC2, SAP, BLE配网`

### P0 立即补齐（4 门，商业交付与安全刚需闭环）

| 编号 | 分类 | 新课程 Slug | 解决的核心盲区 | 离线互动工具 |
| --- | --- | --- | --- | --- |
| P0-1 | `cat-iot` | `iot-cert-mass-production-course` | 硬件原型→量产上市：`SRRC / CCC(3C) / CE / FCC / BQB / RoHS / IP 防护` 与产测工装 | `iot_cert_planner.html` |
| P0-2 | `cat-iot` | `iot-cellular-solar-lowpower-course` | 野外无 Wi-Fi 无市电：`4G Cat.1 / NB-IoT / LoRaWAN`、AT 指令、电池与太阳能离网低功耗 | `solar_battery_budget_calc.html` |
| P0-3 | `cat-iot` | `iot-wechat-miniprogram-ble-provisioning-course` | 国内商业第一入口：微信小程序 **`BLE 配网`**、MTU 分包、GATT 协议与设备绑定 | `ble_packet_frame_builder.html` |
| P0-4 | `cat-ops` | `zero-trust-wireguard-ipv6-networking-course` | 全屋监控/工业网关/企业运维刚需：**`WireGuard / Tailscale / IPv6 / Zero Trust`** 零端口暴露远程访问 | `zerotrust_subnet_acl_lab.html` |

### P1 后续可选拓展（暂不盲目铺量）

- **`cat-tools-qa` / `cat-frontend`**：Cypress / Tauri 轻量跨端桌面开发专题（站内已有 Electron / Playwright / Flutter 基础）。
- **`cat-security`**：企业合规体系 `ISO 27001 / SOC 2 / 等保 2.0 / PIPL` 审计与落地实操课。
- **`cat-civil` / `cat-econ`**（当前各仅 3 门）：如你未来需要深化建筑施工管理或经济学细分方向再专项扩充。
- **`cat-biz`**：企业信息化 `ERP / MES / WMS` 选型与实施入门（区别于 SAP 商业大厂认证）。

---

## 三、质量与合规红线

- 全部 4 门新课均为 **100% 离线单文件 HTML（`ext_scripts=0`）**，零外部 CDN。
- 认证法规、检测费用与周期均标注“**以最新官方监管机构及具备资质检测实验室报价为准**”，绝不捏造法条或费用承诺。
- 所有组网、蓝牙与蜂窝示例均使用占位符凭证与私网 RFC1918 / 文档测试网段。
- 执行完 `hobby_book_builder.py` 与 `build_catalog.py` 后同步更新 `index.html`、`README.md`、`DESIGN.md`（不自动运行 `verify_hub.py` 与 `git commit`/`push`）。
