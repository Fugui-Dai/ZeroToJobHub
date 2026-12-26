# 优化后提示词：补齐 Transformer/HF、AI 核心栈、软件内功与刚需通识 14 门课程（91 → 105 门）

> 对应用户原话：*“还有其他的知识吗？例如transform框架.....” → “全部加上”*

## 核心纠偏
明确向学习者区分：**`Transformer`** 是现代大模型底层架构，**`Hugging Face transformers`** 是最常用的开源模型加载/推理/微调 Python 库，二者都不是指 CSS 的 `transform` 或普通数据格式转换工具。

## 交付清单（14 门新课 + 4 个新离线互动工具）
### A. AI 与深度学习核心栈（6 门）
1. `transformer-huggingface-course`（24 课 + 2 附录 + **离线自注意力矩阵计算器**）：手写注意力/RoPE/SwiGLU/RMSNorm/KV Cache/MoE/FlashAttention 概念 + Hugging Face `transformers/datasets/peft/trl` 实战。
2. `classic-ml-xgboost-course`（22 课 + 2 附录）：表格预测、Scikit-learn、XGBoost/LightGBM、防数据泄漏、SHAP 可解释性。
3. `diffusion-image-ai-course`（20 课 + 2 附录）：扩散去噪原理、SD/Flux/ControlNet/LoRA 工作流与肖像版权红线。
4. `rl-llm-alignment-course`（20 课 + 2 附录）：MDP/奖励设计/PPO 与大模型后训练 SFT/DPO/GRPO 直觉。
5. `speech-ai-asr-tts-course`（20 课 + 2 附录）：梅尔频谱、ASR (Whisper)、TTS、实时语音对话延迟与声纹防骗。
6. `gpu-cuda-triton-infra`（20 课 + 2 附录）：GPU 并行架构、显存带宽瓶颈、CUDA/Triton、DDP/FSDP/ZeRO 分布式训练。

### B. 软件工程硬核内功（4 门）
7. `api-grpc-graphql-course`（22 课 + 2 附录 + **API 协议选型器**）：REST 进阶、gRPC/Protobuf、GraphQL、WebSocket/SSE。
8. `design-patterns-ddd-course`（22 课 + 2 附录）：SOLID、高频实用设计模式、重构与 DDD 限界上下文。
9. `regex-compiler-ast-course`（22 课 + 2 附录 + **离线正则实时测试器**）：正则与防 ReDoS、Lexer/Parser/AST、轻 DSL 实战。
10. `graphics-shader-webgl-course`（20 课 + 2 附录 + **实时像素着色器实验室**）：渲染管线、GLSL、UV/SDF 与 WebGL/Vulkan 概念。

### C. 通用硬通货与社会刚需（4 门）
11. `supply-chain-lean-qa`（20 课 + 2 附录）：供应链牛鞭效应、采购库存、精益生产与 5S/PDCA 质量管理。
12. `negotiation-nvc-comm`（20 课 + 2 附录）：非暴力沟通、利益谈判（BATNA）、反操纵与职场谈薪。
13. `first-aid-cpr-sleep-health`（20 课 + 2 附录）：权威指南 CPR/海姆立克/止血常识与睡眠医学科普（严正声明不替代线下实操考证与医疗急救！）。
14. `writing-ip-indie-global`（20 课 + 2 附录）：结构化写作、选题、个人 IP 与独立开发出海合规。

## 验收标准
所有 `https://` 官方权威链接写在课程内；100% 离线零外部 `<script>`；`91 → 105` 门、`prereq_level/note/prerequisites` 全量校验无坏链、HTTP **105/105** UTF-8 全绿、提交 Git。
