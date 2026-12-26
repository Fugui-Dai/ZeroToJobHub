# labs 配套练习包（默认零 API 花费，离线即跑）

跟着《AI Agent 开发：零基础到就业精通全套教程》学习时，你可以在这里直接跑代码、改参数、做实验。

## 零门槛快速开跑（Windows / macOS / Linux）

### Windows（PowerShell）

```powershell
cd "C:\Users\11154\.gemini\antigravity\scratch\ai-agent-course\labs"
python 01_hello_python.py
python 02_json_and_csv.py
python 03_rag_cosine_chunk.py
python 04_mini_assistant/test_assistant.py
```

### macOS（Terminal / zsh）与 Linux（Ubuntu / Debian bash）

*(先将 `ai-agent-course` 文件夹放到你的家目录 `~` 或任意英文路径下，再执行：)*

```bash
cd ~/ai-agent-course/labs
python3 01_hello_python.py
python3 02_json_and_csv.py
python3 03_rag_cosine_chunk.py
python3 04_mini_assistant/test_assistant.py
```

## 目录说明

- `data/sample_expenses.csv`：示例账单 CSV（供 `02` 与 `04` 练习）
- `data/sample_kb.txt`：示例公司制度文本（供 `03` RAG 切块与检索实验）
- `data/eval_golden.jsonl`：10 条 Eval 黄金测试集样例（供第 53 课练习）
- `01_hello_python.py`：第 3–5 课（变量、循环、字典、函数、`try/except`）
- `02_json_and_csv.py`：第 6、10 课（读 CSV、按类别统计、导出 JSON）
- `03_rag_cosine_chunk.py`：第 32–33 课（纯 Python 带重叠切块 + 字符向量余弦相似度检索）
- `04_mini_assistant/`：第 31 课「个人天气与行程记账小助理」（内置模拟模式，不花钱也能跑通和写测试；填入 `.env` 后可扩展对接真实大模型 API）

## 以后接真实大模型 API 时再做这一步

### Windows（PowerShell）

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

### macOS（zsh）与 Linux（bash）

*(Ubuntu / Debian 若未装 venv，请先执行一次 `sudo apt update && sudo apt install -y python3-venv python3-pip`。)*

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

打开 `.env` 填上你自己的 `LLM_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL`，**并在模型平台后台开启每月消费上限报警**。`.gitignore` 已自动排除 `.env`，但每次 `git push` 前仍请用 `git status` 再确认一次。
