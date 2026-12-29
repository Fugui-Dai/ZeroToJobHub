# 「AI 应用」分类文字精简与去口水话优化提示词

> 生成日期：`2026-12-29`
> 适用范围：`cat-ai-app`（左侧菜单栏「AI 应用」，共 13 门；跳过 1 门 `scratch` 只读镜像：`ai-agent-course`）
> 覆盖原生课程：`ai-agent-usage-guide`（目录核查）、`prompt-context-engineering-course`、`multimodal-ai-office-audio-music-course`、`vibe-coding-course`、`n8n-dify-coze-workflow-course`、`ai-coding-ide-cursor-claudecode-course`、`enterprise-rag-knowledge-base-course`、`diffusion-image-ai-course`、`comfyui-workflow-mastery`、`ai-video-consistency-course`、`mcp-a2a-agent-evals-course`、`ai-app-architecture-llmops-gateway-course`

---

## 优化版提示词（可直接复用）

> 请你以资深 AI 应用工程 / LLM 系统教材编辑身份，对 `E:\ZeroToJobHub` 的 **`AI 应用`（`cat-ai-app`）** 全部原生课程及 `data/courses.manifest.json` 元数据执行 **「易懂、直白、零废话、去口水话」** 精修：
> 1. **严守只读镜像红线**：跳过 `ai-agent-course` 的 HTML/正文；
> 2. **删改多余宣传语、情绪词、绕弯铺垫与口水话**：去掉「神器」「炸裂」「吊打」「碾压」「降维打击」「血泪」「翻车复盘」「压箱底」「玩转」「吃透」「拿捏」「死磕」「无脑」「千万别」「强烈建议」「手把手」「丝滑」「行云流水」「闭眼入」「保姆级」「小白」「杀手」「噩梦」「暗坑」「黑洞」「痛点」「天花板」「王牌」「护城河」「救火」「排雷」「偷懒」「拍脑袋」「抓狂」「走到第 32 课……」「带你……」「（含模拟器/生成器/计算器/3 标签离线实验室）」等修饰语；
> 3. **保持概念、代码与红线准确**：完整保留所有 Prompt/Schema 示例、CLI 命令、API 参数、安全红线（ZDR 防泄密、防间接注入、ACL 权限隔离、API Key 不入库、版权与模型权重安全），严禁改动围栏代码块；
> 4. **不破坏文件结构与资源接线**：不改动 `main_html` 文件名与链接；完成后重建受影响原生 HTML（`hobby_book_builder.py`），并按顺序重跑 `inject_illustrations.py` → `inject_placeholders.py` → `build_catalog.py`；复查 `git diff` 确认无重复词或双重标点。
