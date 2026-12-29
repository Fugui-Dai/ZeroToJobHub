# ZeroToJobHub 架构瘦身与 WorkBuddy 部署演进方案

> 生成日期：`2026-12-30`
> 适用现状：**404 门课程 / 42 个一级分类 / 60 条路线图 / 12,574 节正课**
> 实测体积：工作区 **`164.38 MB`**（不含 `.git`）· `.git` 历史仓库 **`217.03 MB`**

---

## 一、档位 1 实测：`by-course/*.jpg → WebP` 零风险瘦身评估

对 `assets/covers/by-course/` 下 **195 张 JPEG（`27.53 MB`，宽 `1200–1344 px`）** 做了只读抽样（20 张代表样本）内存转码实测：

| 方案 | 预估总体积 | 预计节省 | 节省比例 | 视觉质量 |
| --- | --- | --- | --- | --- |
| 现有 JPEG 原图 | `27.53 MB` | — | — | 基线 |
| **WebP `quality=80`** | **`15.11 MB`** | **`12.42 MB`** | **`45.1%`** | 几乎无肉眼差异 |
| **WebP `quality=75`** | **`12.53 MB`** | **`15.00 MB`** | **`54.5%`** | 卡片/抽屉场景清晰 |

*(未改动或删除任何原图，等待你确认后再批量执行。)*

### 若执行 `by-course` 转 WebP，仅需同步 4 处代码引用
1. `scripts/build_catalog.py`（L182–186）：优先检测 `cover-<slug>.webp`（保留 `.jpg` 回退）
2. `scripts/build_cover_thumbs.py`（L51）：同时支持 `cover-*.webp` 与 `cover-*.jpg`
3. `scripts/build_covers.py`（L5, L42）：新封面默认输出 `cover-<slug>.webp`
4. `assets/app.js`（L29）：`hasCustomCover` 保持按 `assets/covers/by-course/` 前缀判断即可，无需改业务逻辑；最后重跑 `python scripts/build_catalog.py`

### 后续 **664 张豆包插画** 体积控制规则（防 `.git` 暴涨）
- 统一导出为 **WebP**（`max-width ≤ 1200px`，`quality=75–80`），单张目标 **`< 60 KB`**；
- 按 `664 × 55 KB ≈ 36 MB` 控制上限；如果未来要扩充到 1,000+ 张高清图，优先迁移到 **对象存储（COS / OSS / R2）+ CDN**，不在 Git 主仓堆原图。

---

## 二、档位 2 推荐草案：`main`（源稿）与 `dist/`（WorkBuddy 发布包）分离

WorkBuddy 静态托管直接读成品 HTML/资源文件，因此**发布物必须保留完整静态 HTML**；但 Git 主分支 `main` 不必每次改课都同时 diff `.md` 和 `.html` 两份大文件。

```text
ZeroToJobHub/
├── courses/<slug>/chapters/book.md   # 源稿（Git 主分支维护）
├── courses/<slug>/course.json
├── assets/                           # 共享 runtime、WebP 封面与插画
├── scripts/                          # hobby_book_builder.py / build_catalog.py 等
├── data/courses.manifest.json        # 单一权威清单
├── index.html
└── dist/                             # 发布产物（上传 WorkBuddy，或推至 release/gh-pages 分支）
```

### 最小改造路径（零风险渐进）
1. **阶段 A（现在）**：维持当前结构直接推送 GitHub + 部署 WorkBuddy，先完成 `v1.0.6` 基线提交。
2. **阶段 B（可选瘦身）**：将 `assets/covers/by-course/*.jpg` 批量转为 `WebP q=78`（省 `~13–15 MB`），保持 `assets/covers/thumbs/*.webp`（`4.91 MB`）不动。
3. **阶段 C（自动化发布）**：新增 `.github/workflows/release-dist.yml`——在 push 到 `main` 时自动执行构建脚本生成 `dist/`（包含全部静态 HTML、`assets/`、`data/*.js`、`index.html`），推送到独立 **`gh-pages` / `workbuddy-dist`** 分支或导出打包 ZIP，WorkBuddy 只拉取该成品分支。

```yaml
# .github/workflows/release-dist.yml 参考草案（按需启用）
name: Build Static Dist for WorkBuddy
on:
  push:
    branches: [main]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Build catalog & check integrity
        run: python scripts/build_catalog.py
      - name: Assemble dist/
        run: |
          mkdir -p dist
          cp -r index.html site.webmanifest assets data courses projects dist/
      - name: Upload artifact
        uses: actions/upload-artifact@v4
        with:
          name: zerotojobhub-dist
          path: dist/
```

---

## 三、档位 3（远期可选 · 公开大流量站点）
- **Astro Starlight / VitePress**：原封不动接管 `chapters/book.md`，路由统一短英文 `/courses/<slug>/`
- **Pagefind 分片搜索**：替代单文件 `search-index.js`（当前 `1.72 MB`，超过 `3 MB` 建议切换）
- **对象存储 + CDN**：把 `illustrations/` 与 `covers/` 剥离出 Git 仓，主仓体积压到 `50 MB` 以内
