# 全量 387 门原生课程「名词扫盲 × 知识补厚 × 分类复核 × 去重去水」闭环终检报告（2026-12-30）

- 提示词文件：[goal_full_387_glossary_depth_cleanup_prompt.md](../prompts/goal_full_387_glossary_depth_cleanup_prompt.md)
- 分类拆分台账：[TRACK_TAXONOMY_AUDIT_2026-12-30.md](TRACK_TAXONOMY_AUDIT_2026-12-30.md)
- 覆盖范围：**`404` 门课程 / `49` 个一级扁平分类 / `60` 条全闭环路线图**（`387` 门原生可编辑全覆盖；`17` 门 `scratch` 只读镜像 **`TOUCHED_MIRRORS = 0`**）
- Git 状态：全部改动保留在工作区**未提交、未推送**，等待人工验收。

---

## 一、六轮闭环量化对照表

| 审计维度 | 本轮基线 | 终检结果 | 说明 |
| :--- | :---: | :---: | :--- |
| 一级扁平分类数 | `47 个`（最大 14 门） | **`49 个`**（`5–13` 门，均值 **`8.24`**） | `cat-ops` (13) → `Linux 与网络` (6) + `容器·云原生与可观测` (7)；`cat-ai-app` (14) + `ai-video-generation-course` → `AI 应用与 Agent` (10) + `AI 图像与音视频` (5)，`cat-video-live` 回归纯后期/直播 (8)；`cat-ai-model` (13) 保持连续主线 |
| 课程 `order` 连续性 | `1..404` | **`True`（严格 `1..404`）** | 60 条路线图 **`404/404`** 全覆盖，零断步 |
| 缺少专属名词速查表标题（`NO_GLOSSARY_HEAD`） | **`329 / 387`** | **`0 / 387`** | **`387/387` 原生课程 100% 覆盖**；`322` 门按正文真实词频+严格域白名单自动提取（均值 `9.2` 词/课），`6` 门零英文缩写课与 `14` 门单词条课手工补齐专属大白话名词表，并深度升级 `computer-basics-first-mile` 附录 A（完整补齐 `HDMI` / `DP` / `VGA` / `DVI` / `USB-C` / `Thunderbolt` / `PCIe` / `NVMe` / `BIOS` / `UEFI` / `PSU` / `PATH` / `UTF-8` 等 25 项英文全称+大白话） |
| 0 张 ASCII 流程图课程 | **`8 / 387`** | **`0 / 387`** | 补齐 Web 安全、JNI/NDK、品牌 VI 印刷、AI 视频、孕产盆底、徒手 HIIT、瑜伽正位、球类对抗 8 门流程图 |
| `<10` 行表格低密度课程 | **`34 / 387`** | **`0 / 387`** | 末尾补齐 `java-core-se-course`、`kafka-deep-dive-course`、`api-load-testing-k6-jmeter-pytest`、`davinci-lightroom-color-course` 实用对照表 |
| `<25 KB` 薄弱课程 | **`13 门`**（最低 `22.3 KB`） | **`1 门`**（`24.9 KB`） | 宏观经济、字牌、审计、麻将、Godot 4、编程零基础、科学育儿、逆向思维、旅行安全、扑克、Vulkan/Metal/DX12、游戏数值 12 门全部补入真实高频坑点/规则/指标对照表 |
| 真实重复段落 | `23 处`（11 门课） | **已清 `9` 处真实重复** | 清理 `billing-ledger`、`high-availability-dr`、`computer-architecture`、`llm-ai-security`、`cloud-k8s-security`、`android-init-boot`、`automotive-cockpit`、`product-manager`、`supply-chain-lean-qa`；保留其余 intentional `<details>` 问答折叠头与独立代码片段 |
| 口水话 / AI 套话 | `37 处`（正则含教学比喻） | **真实废话 `0 处`** | 剩余命中全为合法教学类比（如 `HashMap` 储物柜、AE 锚点图钉）、体态/皮肤/搏击实操“自测”及反例警示句 |
| 原始 LaTeX 公式 | **`2 处`** | **`0 处`** | 修复 `gpu-cuda-triton-infra/book.md` 第 134、245 行转为离线可读数学文本 |
| 未闭合代码块 / 空 `####` / 坏表格 / 断链 / 多余空行 | `0 / 0 / 0 / 0 / 0`（中途产生 3 处空行已清） | **`0 / 0 / 0 / 0 / 0`** | 正确识别 4-反引号外围围栏；全部 331 门改过源码的课程 100% 校验归零 |
| 原生源码总体积 / 中位数 | `26.26 MB` / `49.0 KB` | **`26.65 MB` / `49.9 KB`** | 净增高密度术语扫盲表、ASCII 流程图与实战对照表，零模板凑字 |
| 只读镜像篡改 | `0` | **`0`** | `git diff --name-only` 对照 `data/courses.manifest.json` 严格核验 |
| HTML 重建与索引刷新 | — | **`331/331` 重建成功** | `fail=0`；`443` WebP 已接线（`missing_html=[]`）；豆包占位图 `pending=664, fulfilled=6`；`courses=404 (IT=242, hobby=162)`，`lessons=12,574`，`headings=18,773`（较基线 `+349`），`total_size=103.3 MB`，`catalog.js=657.5 KB`，`course-details.js=630.4 KB`，`search-index.js=1,745.4 KB` |

---

## 二、验收提示

- 刷新首页/阅读器前请按 **`Ctrl+F5`** 强刷浏览器缓存；
- 本轮未执行 `verify_hub.py`、未打开浏览器、未执行 `git commit` / `git push`（遵守按需测试与 Git 安全规则）。
