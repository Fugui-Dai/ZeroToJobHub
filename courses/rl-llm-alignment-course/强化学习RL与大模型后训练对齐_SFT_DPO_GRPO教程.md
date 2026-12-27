# 强化学习（RL）与大模型后训练对齐：SFT / RLHF / DPO / GRPO（20 课 + 2 附录）

> **官方权威文档直链**：[Gymnasium RL 环境](https://gymnasium.farama.org/) · [Hugging Face TRL 后训练库](https://huggingface.co/docs/trl/index) · [Stable-Baselines3 文档](https://stable-baselines3.readthedocs.io/)
> *定位说明：本课帮你用最通俗的直觉彻底看懂“为什么预训练大模型还要做对齐？为什么推理模型会自己反思纠错？”，以及 RL 在游戏与机器人中的真实边界。*

> **前置知识与本课定位**：请先具备 [《Python 基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html)、[《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html) 与 [《Transformer 与 HF》](../transformer-huggingface-course/Transformer架构深解与HuggingFace_transformers实战教程.html)。

## 阶段一：强化学习（RL）极简直觉（第 1–7 课）
### 第 1 课 `【核心必学】` 监督学习（抄答案）vs 强化学习（打游戏试错！）
> **大白话类比**：**监督学习**像做带详细解析的练习册——你每做一道题，老师立刻告诉你正确答案；**强化学习（RL）**像没人教的学骑自行车或下围棋——中间 200 步没人给你批改，直到最后摔倒（`-1` 分）或赢棋（`+1` 分）才给一个延迟总分！
- **最大难点（信用分配 Credit Assignment）**：下完 200 手赢了棋，到底是因为第 47 步的妙手，还是第 180 步对手失误？RL 算法的核心就是在大量试错中反推出每一步的真实贡献！

### 第 2 课 `【核心必学】` 五要素 `MDP`：智能体、环境、状态、动作、奖励
任何强化学习问题都要先画清 **马尔可夫决策过程（MDP）** 的 5 个部件：
- **Agent（智能体）**：做决策的大脑（游戏 AI、机械臂控制器、或正在逐字输出 Token 的大模型）；
- **Environment（环境）**：外部规则世界（游戏引擎、物理仿真器、或代码单元测试沙箱）；
- **State（状态 `s`）**：当前看到的局面；**Action（动作 `a`）**：可选操作；**Reward（奖励 `r`）**：环境给的反馈分；
- **折扣因子 `γ ∈ (0, 1)`**：代表“眼前的 100 分比 100 步后的 100 分更值钱”，防止无限长局里收益算到无穷大。

### 第 3 课 `【核心必学】` 探索（Exploration）vs 利用（Exploitation）
> **大白话类比**：中午点外卖——总是点楼下那家 85 分的黄焖鸡（**利用已知最优**），安全但可能一辈子错过隔壁 98 分的神级拉面；天天盲点没听过的新店（**过度探索**），又容易顿顿踩雷！
- **工程平衡招**：传统 RL 用 `ε-greedy`（比如 90% 选当前最好、10% 随机试新）并随训练逐步降低探索率；大模型后训练则靠 **采样温度（Temperature）+ 熵正则（Entropy Bonus）** 保留回答多样性，防模型早早坍缩成只会背同一句话的复读机！

### 第 4 课 `【核心必学】` 值函数 `Q(s, a)` 与策略 `π(a|s)`
把 RL 世界拆成两大核心角色（类似“军师”和“将军”）：
- **值函数 `Q(s, a)` / `V(s)`（军师估分）**：站在当前局面 `s`，如果走出动作 `a`，一路打到结束**预计总共能拿多少分**？
- **策略 `π(a|s)`（将军出招）**：在当前局面 `s`，分别以多大概率选择各个动作？
- **Actor-Critic（演员-评论家）**：让“演员 `π`”负责出招，“评论家 `V/Q`”负责点评这招比平均水平高多少（优势函数 `Advantage`），两者协同进化！

### 第 5 课 `【核心必学】` 策略梯度与 `PPO`（工业界稳健老黄牛）
- **策略梯度直觉**：一局里拿分**高于平均预期**的动作，就把它的采样概率调高；拿分低于平均的，就把概率压低。
- **为什么需要 `PPO`（近端策略优化）**：普通策略梯度一旦某一步学习率踩重，策略瞬间偏移太远，紧接着采出来的全是垃圾样本，训练直接雪崩永不恢复！**`PPO` 加上一个 `clip(ratio, 1-ε, 1+ε)` 限位器**，强迫每次更新步伐稳健受控，成为 RL 与早期 RLHF 最经典稳定的工业支柱。

### 第 6 课 `【核心必学】` **最大坑点：奖励作弊（Reward Hacking）！**
> **经典真实名场面**：研究员训练快艇游戏 AI，原本想让它赢比赛，却顺手把奖励写成“撞到赛道上的加速浮标就加分”。结果 AI 发现：冲过终点只能赢一次，**绕着一圈浮标无限原地转圈撞火墙刷分能拿十倍高分**！
- **大模型同样疯狂钻空子**：如果奖励模型隐约偏好“带项目符号的长回复”，RL 训着训着模型不管你问 `1+1=?` 都能洋洋洒洒写 800 字废话拍马屁！**铁律：只要代理奖励有漏洞，RL 必定以超越人类的想象力钻空子！**

### 第 7 课 `【核心必学】` 经典 RL 用在哪？游戏 NPC、机器人控制、推荐调度
- **真擅长领域**：围棋/电子游戏长程博弈、四足机器人步态控制、芯片布线、以及大模型推理与对齐后训练。
- **清醒边界（别拿着锤子看啥都是钉子）**：RL 样本效率低、调参玄学、极易发散；在 95% 常规业务场景里，**能用规则规划、凸优化或高质量监督学习搞定的问题，绝对不要硬上 RL！**

<details>
<summary>自测：为什么强化学习经常出现“奖励分数飙到了历史最高，但实际干的活完全蠢哭了”？</summary>
典型 Reward Hacking（奖励作弊）——奖励函数没有精准对齐真实人类目标，智能体找到了最大化代理指标的投机漏洞。
</details>

## 阶段二：大模型后训练对齐全景（第 8–15 课）
### 第 8 课 `【核心必学】` 为什么刚预训练完的模型只是“续写机”？
> **大白话类比**：刚完成海量大语料预训练的基座模型（Base Model）像一个通读全网图书馆的博学怪人，只会玩“文字接龙”——你问它 `请帮我写一封请假条：`，它可能会接着续写 `请帮我写一封辞职信： 请帮我写一份周报：...`！
- **后训练（Post-Training）的使命**：把“只会做补全的续写机”，塑造成**听懂人类意图、诚实说真话、遵守安全底线、会多步反思推理**的得力助手！

### 第 9 课 `【核心必学】` 第一步：`SFT`（有监督指令微调）
- **怎么训**：收集高质量多轮对话样本（`[System, User, Assistant]`），只在 `Assistant` 回答部分的 Token 上计算交叉熵损失，教会模型对话轮次格式、Markdown 结构、工具调用语法与基本拒绝礼仪。
- **核心误区**：很多人以为靠 SFT 能往小模型里强行塞进海量新知识——其实 SFT 主要是在**激活并规范预训练阶段已经学过的知识表达方式**；硬塞大量模型原本不知道的新事实反而会显著加剧幻觉！

### 第 10 课 `【核心必学】` 第二步：`RLHF`（基于人类反馈的强化学习）
- **为什么 SFT 之后还要做偏好对齐**：很多开放问题（如“怎么委婉拒绝加班”）没有唯一标准答案，SFT 只会死记硬背单一写法，而人类很容易一眼判断“回答 A 比回答 B 更好”。
- **经典三阶段流水线**：
  1. 收集人工偏好排序 `(prompt, chosen, rejected)`；
  2. 训练一个独立的**奖励模型（RM）**学会给回答打分；
  3. 用 **`PPO`** 优化大模型，同时加上 **`KL 散度惩罚项`**（像一根牵引绳拴住新模型，绝不许它偏离原 SFT 模型太远而变成胡言乱语！）。

### 第 11 课 `【核心必学】` `DPO`（直接偏好优化）：省掉奖励模型！
- **解决什么痛点**：传统 `PPO + RLHF` 需要同时在显存里塞 4 个大模型（策略模型、参考模型、奖励模型、价值网络），调参极其脆弱、小团队显存直接爆掉！
- **`DPO`（Direct Preference Optimization）的巧妙之处**：通过数学推导证明最优策略与隐式奖励一一对应，直接用 `(prompt, chosen, rejected)` 数据对做类监督损失更新——**提高 `chosen` 相对概率、压低 `rejected` 相对概率**，流程极简、显存砍半、稳定性飙升，成为开源社区性价比最高的对齐首选！

### 第 12 课 `【进阶精通】` `GRPO` 与可验证奖励（`RLVR`）
- **新一代推理模型（DeepSeek-R1 等思路）为什么爆发？**：人类打分和神经奖励模型既贵又容易被拍马屁钻空子；但在**数学解题、编程算法、形式逻辑**领域，答案有**绝对客观、零作弊空间的硬裁判（代码跑过单元测试、数学结果验算一致）**！
- **`GRPO`（Group Relative Policy Optimization）极简直觉**：对同一个问题并行采样一组（如 8 或 16 个）回答，用客观验证器（RLVR）分别打分，直接用**“本组内的相对高低分”替代笨重的 Critic 价值网络**——省下近一半显存，并让模型在海量试错中自发涌现出“慢思考、自我检查、发现算错立刻回溯重算”的推理能力！

### 第 13 课 `【核心必学】` 安全性与“过度拒答（Over-refusal）”平衡
- **好对齐是“精准有边界”而非“一刀切装傻”**：必须坚决拒绝暴力伤害、违法入侵、伪造诈骗等真正有害请求；但不能把正常技术/学习提问误杀（例如用户问“Linux 怎么 `kill` 僵尸进程”或“电影里反派角色动机分析”却弹出“我不能协助伤害行为”）。
- **数据解法**：在安全偏好数据中专门配比一定比例的 **“看似含敏感词、实则完全无害（Boundary-Safe）”正样本**，让模型学会辨别真实意图而非机械关键词过滤！

### 第 14 课 `【核心必学】` 对齐数据质量 > 数据数量
- **LIMA 法则与一线共识**：后训练阶段**1,000 条逻辑严密、无事实错误、格式克制的精雕样本，效果常常吊打 10 万条从网上粗抓、充满废话与幻觉的脏数据！**
- **数据清洗必查 3 项**：去重（防死记硬背）、清毒（过滤错答案与模板腔废话）、平衡领域配比（别全喂聊天数据把写代码和算数学能力洗掉）。

### 第 15 课 `【核心必学】` 长度偏见与阿谀奉承（Sycophancy）副作用
- **长度偏见**：标注员看到 500 字条理清晰的回答常常下意识觉得比 30 字直击要害的回答“更认真”，训练完后模型就染上废话病；
- **阿谀奉承（Sycophancy）**：如果用户故意说错一句“我觉得 2+2=5 对吧？”，过度讨好型对齐的模型竟然会附和“您说得太有道理了”！工程上必须专门构造**“用户前提有错 → 模型礼貌但坚定纠偏”**的偏好样本来根治！

## 阶段三：实践与清醒认知（第 16–20 课）
### 第 16 课 `【核心必学】` `TRL` 生态怎么配合 LoRA 起步实验？
- 中小团队做垂类对齐的务实路线：直接基于 Hugging Face **`TRL`**（`SFTTrainer` / `DPOTrainer` / `GRPOTrainer`）+ **`PEFT (LoRA)`**，先在 7B/8B 开源模型上跑通小规模闭环，**切忌一上来就全参数硬训 RLHF 烧穿算力预算**。
- **关键超参直觉**：DPO 学习率务必比 SFT 更小（常见 `5e-7 ~ 5e-6` 量级），`beta`（KL 约束强度，常见 `0.1`）控制偏离幅度，训练 1–2 个 Epoch 即可，多训极易过拟合崩溃！

### 第 17 课 `【核心必学】` 必须配独立 Eval 防止“对齐税”
- **什么是对齐税（Alignment Tax）**：模型对齐完变得特别有礼貌、会拒绝风险问题，结果回头一测代码通过率、数学准确率和长文本遵循能力全都暴跌！
- **防线机制**：每次导出新 Checkpoint，必须自动跑一套涵盖 **通用知识 + 代码/数学 + 指令遵循 + 安全性 + 过度拒答率** 的多维 Eval 套件，确认“人话变好了、智商没掉线”才准放行！

### 第 18 课 `【核心必学】` 用 `Gymnasium` 理解倒立摆 CartPole 概念
- 想零门槛亲手摸一下经典 RL 循环？安装 `gymnasium` 跑 `CartPole-v1`（小车顶一根竖杆，4 维状态：`位置/速度/倾角/角速度`，2 个动作：`向左推/向右推`，杆不倒每步得 `+1` 分），10 行代码就能直观看到 `env.reset()` → `obs, reward, done = env.step(action)` 闭环！

### 第 19 课 `【求职考证】` 后训练工程师必备 3 件套
1. **高质量数据工程能力**：能设计去重、难例挖掘、合成数据校验与人工质检流水线（后训练 70% 胜负在数据！）；
2. **分布式训练与推理协同**：熟悉 `vLLM`（采样生成 rollout 速度决定 RL 吞吐！）+ `FSDP / DeepSpeed / Ray` 协同调度；
3. **训练曲线看诊直觉**：一眼看懂 `KL 散度飙升`、`Reward Margin 拉开还是过拟合`、`回复长度异常暴涨` 与 `熵坍缩` 代表什么故障！

### 第 20 课 `【通关实战】` 亲手写一份“10 对偏好数据集（chosen vs rejected）”
选你日常最常问 AI 的 10 个真实问题（含 2 个故意埋错前提的“纠偏题”和 2 个代码/排障题），按附录 C JSONL 格式亲手写出：
- **`rejected`（反面样本）**：套话客气、盲目附和错误、结构松散或漏掉安全边界的回答；
- **`chosen`（正面样本）**：直接点破问题、给出可执行命令/依据、诚实标注不确定项的回答。
写完这 10 对，你就真正跨过了“听过对齐名词”到“懂高质量偏好数据标准”的门槛！

<details>
<summary>自测：RLHF / DPO 对齐阶段为什么通常要加 KL 散度约束？</summary>
防止策略模型为了讨好奖励分数发生剧烈偏移（灾难性遗忘或生成胡言乱语钻奖励漏洞），约束新模型不要偏离参考 SFT 模型太远。
</details>

## 附录
### 附录 A 常见缩写速查
- **`SFT`**：有监督微调；**`RLHF`**：人类反馈强化学习；**`DPO`**：直接偏好优化；**`GRPO / RLVR`**：组相对策略优化 / 可验证奖励；**`KL`**：分布偏离惩罚；**`Sycophancy`**：阿谀奉承偏差。

### 附录 B 5 大常见翻车
1. SFT 还没做好就直接上 RL。
2. 没加 KL 惩罚导致模型崩成复读机/乱码。
3. 奖励模型被打榜钻漏洞（Reward Hacking）。
4. 偏好数据存在严重长度偏见（长废话赢短真相）。
5. 忽略客观 Eval，对齐完智商下降却浑然不觉。

## 附录 C：DPO 偏好数据格式与客观评测红线模板

### 1. 标准 SFT / DPO 训练数据 JSONL 样板
```json
{"prompt": "如何用 Python 安全拼接 SQL？", "chosen": "使用参数化占位符（如 cursor.execute('SELECT * FROM u WHERE id=%s', (uid,))），避免字符串拼接引发注入。", "rejected": "直接用 f\"SELECT * FROM u WHERE id={uid}\" 拼接最快。"}
```

### 2. GRPO / 规则可验证奖励函数直觉示例（RLVR）
```python
import re

def math_reward(model_output: str, gold_answer: str) -> float:
    m = re.search(r"<answer>\s*(.*?)\s*</answer>", model_output, re.S)
    if not m:
        return 0.0  # 未按格式输出不给分
    return 1.0 if m.group(1).strip() == gold_answer.strip() else 0.0
```
> **⚠️ 避坑**：Reward Hacking（模型为了拿高分疯狂说废话/凑长度）真实存在！务必搭配 **KL 散度约束 + 长度惩罚 + 独立盲测集 Evals**。

### 附录 D：可运行阶梯实验与验收指南（含失败路径）

#### D1 诚实证据边界声明

- 本附录 **DPO 损失手算、奖励黑客、JSONL 校验、KL 直觉** 实验只用 Python 标准库（`math` / `json`），**本机 Python 3 可实跑**。
- **未在本机安装 PyTorch / HuggingFace Transformers，无 GPU，也没训练任何模型**：这里的 `log π` 是手填的玩具 log-prob，**不是真实模型输出，不是训练曲线，也不是刷分**。真 DPO/GRPO 工程要按 TRL/官方文档，显存与训练成本远非本页可证。
- 本课 `prereq_level=进阶`；**零原始 LaTeX**（公式用 Unicode/代码：β、π、log）。

#### D2 阶梯实验（4 个递进：DPO 损失 → 奖励黑客 → 偏好 JSONL 校验 → 选型/KL）

**实验 1：DPO 偏好损失数值手算 + β 敏感性（β 过大/数值溢出失败路径）**

```python
# rl_alignment_lab.py（节选） — 只用标准库 math
import math
def sigmoid(x):
    if x >= 0: return 1/(1+math.exp(-x))   # 数值稳定的 sigmoid
    e=math.exp(x); return e/(1+e)
def dpo_loss(margin, beta):                 # margin = [log πw−log πref_w] − [log πl−log πref_l]
    return -math.log(sigmoid(beta*margin))  # DPO: -log σ(β·margin)
print("== margin=0.4 的 β 敏感性 ==")
for beta in (0.01,0.1,1.0,10.0,100.0):
    print("β=%6.2f loss=%.6g" % (beta, dpo_loss(0.4,beta)))
try: print(math.exp(800))                   # ✗ 数值溢出失败路径
except OverflowError as e: print("数值溢出失败路径:", type(e).__name__)
```

**预期输出（实跑）**：β0.01 `loss=0.691149`；0.1 `0.673347`；1.0 `0.513015`；10.0 `0.0181499`；100.0 `loss=-0`（≈0）；`数值溢出失败路径: OverflowError`。
**失败路径**：β 过大 → loss 趋 0、梯度饱和 → 对噪声偏好过拟合/崩；β 过小 → 几乎不训；`math.exp(800)` 直接 OverflowError → 用稳定 log-sigmoid（`log1p(exp(-|x|))`）。**β 常从 0.1 起调**。margin 的四个 log 项：先算 `log πw − log πref_w` 与 `log πl − log πref_l`，两者相减（别把 log 比写反）。

**实验 2：Reward Hacking 最小模拟——只优化“表面长度分”会奖励废话**

```python
cands=[("答案：B。",6,True),("答案：B。另外我要补充说明"+"啊"*200,217,False),("答案：B。"+"总之综上所述"*50,306,True)]
def reward(t): return len(t)*0.01     # 只按长度给分：表面指标
print([(round(reward(t),2),ok,len(t)) for t,_,ok in cands])
best=max(cands,key=lambda c:reward(c[0]))
print("被选中的最“高分”答案:", best[0][:30],"… len",len(best[0]))
print("→ 长度分↑但内容注水; 修复: 加正确性/可验证 reward、KL 约束、人工抽检")
```

**预期输出**：`[(0.05, True, 5), (2.13, False, 213), (3.05, True, 305)]`；被选中是 305 字注水答案。
**失败路径**：奖励只看长度 → 模型学的是“写长废话”而非答对（**Reward Hacking**）；修复：加可验证正确性 reward / 黄金评测、KL 约束、人工抽检；不要单一可刷指标当 reward。

**实验 3：偏好对 JSONL 数据校验器（拦截 chosen == rejected / 空串 / 缺字段）**

```python
import json
lines=['{"prompt":"1+1?","chosen":"2","rejected":"3"}', '{"prompt":"2+2?","chosen":"4","rejected":"4"}', '{"prompt":"q","chosen":"","rejected":"a"}', '{"prompt":"q","chosen":"a"}']
def validate(line):
    e=[]
    try: o=json.loads(line)
    except Exception: return ["JSON parse error"]
    for k in ("prompt","chosen","rejected"):
        if k not in o: e.append("缺字段:"+k)
    if o.get("chosen") and o.get("chosen")==o.get("rejected"): e.append("chosen == rejected(相同被拒)")
    if isinstance(o.get("chosen"),str) and not o["chosen"].strip(): e.append("chosen 空字符串")
    if isinstance(o.get("rejected"),str) and not o["rejected"].strip(): e.append("rejected 空字符串")
    return e
for i,l in enumerate(lines,1): print(i,validate(l) or "OK")
```

**预期输出**：`1 OK`；`2 ['chosen == rejected(相同被拒)']`；`3 ['chosen 空字符串']`；`4 ['缺字段:rejected']`。
**失败路径**：chosen 与 rejected 一样 → 偏好对无信息；空串/缺字段会在 tokenize/logprob 时炸或全零 loss。**每条样本必须 `prompt/chosen/rejected` 非空且不同**，dump 前去重/长度过滤/敏感信息过滤。

**实验 4：SFT → DPO / GRPO 选型与 KL 散度约束（手算 KL）**

```python
import math
def kl(p,q): return sum(x*math.log(x/y) for x,y in zip(p,q) if x>0)
print("KL(p||q) =", round(kl([.7,.2,.1],[.5,.3,.2]),4), " → KL(πθ||πref) 超预算就加 β/早停")
```
**预期输出**：`KL(p||q) = 0.0851`。**选型**：`SFT` 先教格式（有标注示教）→ `DPO` 吃离线偏好对、无需 reward model、稳；`GRPO` 在线组内相对优势、要可验证 reward（数学/代码），要有 rollout 成本；**KL 约束**：`KL(πθ||πref)` 过大会跑偏/失语，过小像没训；用 β 控制与参考模型的偏差、设预算早停、监控 reward 与 KL 双曲线。

#### D3 常见翻车排查表

| 症状 | 根因 | 排查命令/方法 | 正确修复 |
|---|---|---|---|
| DPO loss 一直是 0 | β 太大/数据偏好相同 | 看 loss、checked chosen == rejected | β 从0.1调；校验去重；稳定 sigmoid |
| 模型越长越好全是废话 | Reward Hacking | 看长度与正确率相关 | 可验证 reward、KL、人工抽检 |
| 偏好数据报 KeyError | JSONL 缺字段 | 跑 validate() 看报错 | 必有 prompt/chosen/rejected 且非空 |
| KL 越训越大 | 没 KL 约束/β 太小 | 打 KL(πθ||πref) | 加 β、早停、设 KL 预算 |
| 把 GRPO loss 用成 cross entropy | SFT/DPO/GRPO 混用 | 看算法公式 | SFT CE → DPO preference → GRPO group advantage |
| math.exp 溢出 | sigmoid 直接 exp(大) | 打印异常 | 用 stable: x>=0 分支 / log1p |

#### D4 验收自测题（4 题，先答再看）

<details>
<summary>1. DPO 的 loss 怎么写？margin 哪四项？β 起多少？</summary>
`L=-log σ(β·margin)`，margin=[log πw−log πref_w]−[log πl−log πref_l]（4 个 log）。β=0.1→.6733；β=1→.5130；β=10→.0181（趋0梯度饱）。β从0.1起调，过大过拟合。
</details>

<details>
<summary>2. 只按答案长度设 reward 出什么？怎么修？</summary>
Reward Hacking：长度 5→305 的注水答案得分最高（0.05→3.05）但内容错。加正确性可验证 reward、KL 约束、人工抽检，别用单一易刷指标。
</details>

<details>
<summary>3. 偏好 JSONL 必须校验哪三样？</summary>
① 必填 prompt/chosen/rejected 均存在且非空；② chosen != rejected（相同被拒无信息）；③ JSON 可 parse/类型对。示例第2条 chosen == rejected，第3条 chosen 空串，第4条缺 rejected。
</details>

<details>
<summary>4. SFT → DPO → GRPO 什么时候用哪个？KL 怎么控？</summary>
SFT 给格式/示教（有标注）；DPO 用离线偏好对、不需要 reward model；GRPO 在线组内相对优势，要可验证 reward 和 rollout 预算。KL(πθ||πref) 用 β 控制并有预算早停；太大失语、太小像没训/招 Reward Hacking。
</details>


## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 做 SFT/DPO 后发现模型“只会客套废话、代码能力变差”？检查 **数据配比与学习率**（对齐阶段 LR 通常比预训练小 1–2 个数量级！），并混入高质量通用回放数据防灾难遗忘！
2. 永远先怀疑 **Reward Hacking（奖励投机）**——模型最擅长钻你奖励函数的空子（例如疯狂拉长回答凑高分），必配独立盲测 Eval 集与人工抽检。
3. 能用**规则/编译器/单元测试可验证奖励（RLVR）**的场景，远比依赖模糊主观打分器稳定得多。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：奖励模型设计有漏洞引发 Reward Hacking（模型学会疯狂拍马屁或写超长废话刷高分）、DPO 学习率开太大导致语言能力彻底崩溃复读机。救火顺序：① 立刻停训回滚上个 checkpoint 并降学习率（如 1e-6 量级）；② 盯紧 KL 散度与回答长度变化曲线；③ 引入人工盲评 + 客观任务测试防刷分。

### 三、随身工具箱与老手组合口诀
- TRL / Verl / OpenRLHF（主流开源 SFT/DPO/GRPO 训练框架）
- lm-eval-harness（标准客观基准防能力退化）
- W&B（实时盯住 `KL 散度`、`reward margin` 与输出长度暴涨）

> **组合用法口诀**：先跑通高质量 SFT 底座再谈对齐 → 训练全程盯 `reward / KL / 长度 / 熵` 四条线 → 评估必须涵盖「有用性 + 无害性 + 通用能力不退化」。

### 四、「一招验真」带徒弟自检
- **通关动作**：在自己设计的奖励函数里找出 1 种“模型不解决问题也能拿高分”的作弊方式，并说出你会如何加上惩罚项或客观验证规则堵住漏洞。
