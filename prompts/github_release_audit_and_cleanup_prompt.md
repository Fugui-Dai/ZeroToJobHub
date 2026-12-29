# GitHub 提交前全项目体检与清理优化提示词

> 生成日期：`2026-12-30`
> 适用范围：`E:\ZeroToJobHub`

---

## 优化版提示词（可直接复用）

> 请你以资深软件工程负责人 / 发布审计工程师身份，在准备提交 GitHub 前对 **`E:\ZeroToJobHub`** 执行一次**全量只读体检 → 问题分级 → 安全清理与修复 → 终态复核**（严禁执行 `git commit` / `git push`，严禁运行测试或打开浏览器，严禁改动 17 门只读镜像）：
> 1. **目录与 Git 洁净度**：扫描 `git status`、根目录、`courses/`、`scripts/`、`assets/`、`data/`、`docs/`、`prompts/`，清理临时文件（`__pycache__`、`*.pyc`、`*.bak`、`*.tmp`、`.DS_Store`、`Thumbs.db`）、未登记的孤儿课程目录、无用重复脚本与冗余空目录，核验 `.gitignore`；
> 2. **404 门课程全量扫描**：核对 `courses.manifest.json` 与磁盘一一对应（无孤儿目录、无缺失 HTML、无重复 `slug`/`done_key`/`order`、60 条路线图 `404/404` 闭环）；扫描所有原生 `chapters/book.md` 是否存在断链、未闭合代码块、`<details>` 残留、`约 X 分钟` 残留、重复错词（如 `安全安全`/`核心核心`）与外部 `<script>` 依赖；
> 3. **前端与文档一致性**：检查 `index.html`、`assets/app.js`、`assets/course-runtime/*`、`README.md`、`DESIGN.md` 中是否残留过期课程数/分类数（如 `374`/`378`/`393`/`398`/`38 个`）、调试 `console.log`、死引用或硬编码本机路径/敏感密钥；
> 4. **安全清理与报告**：只清理确认无引用的冗余/临时文件和修复真实缺陷；输出一份清晰的 **提交前体检清单**（已修复项 / 已清理项 / 保留说明 / 建议的 `git commit` 提交说明草稿），保持工作区改动等待用户手动提交。
