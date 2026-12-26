## 阶段四：不用框架，亲手搭出原生 Agent（第 26–31 课）

> **本阶段导语**：前面你学会了跟大模型聊天，现在我们要正式动手“造人”了。这一阶段不碰任何封装框架，只用最朴素的 Python 代码和 OpenAI 兼容 SDK，一步步亲手拼出能查天气、会记账、懂记忆、能纠错、还能算清业务成本的原生 Agent。

### 第 26 课：Tool / Function Calling（给大脑装手脚、并行调用与友好报错） `【首份工作必学】`

> **一句话记住它**：大模型本身不会联网、不会算大数、也不会改数据库，它只会“递纸条”请你的 Python 代码代劳，再根据纸条回执继续说话。
> **生活打个比方**：就像一位坐在玻璃房里的顶级咨询师（大模型），虽然脑子极灵，但手脚出不去。桌上放了一本“办事菜单”（工具说明书），需要查资料或下单时，咨询师写一张标准化申请单递给窗外的助理（你的 Python 程序），助理办完事把结果塞回窗口，咨询师再整理好汇报给客户。

#### 这节课你要搞懂什么

- 理解 Tool Calling 到底是“谁执行函数”（剧透：永远是你的本地代码，不是模型）。
- 会用 JSON Schema 给模型写一份清晰、不歧义的“工具说明书”。
- 学会处理**并行工具调用**（模型一次递出多张申请单），并给报错穿上“人话外衣”，让模型自己能补救。

#### 手把手讲解

##### 1. 先破除最大误解：模型并没有真的“运行”函数

当你把一个函数说明传给模型，模型决定调用它时，返回的不是函数运行结果，而是一段结构化数据：函数名 + JSON 参数字符串。真正的执行权一直在你的程序手里，这也是你能控制权限、做日志审计和防止误操作的原因。

##### 2. 写好一份“工具说明书”（JSON Schema）

写给模型看的工具描述，比写给人看的文档更讲究：参数含义、单位、取值范围和必填项要写清楚，否则模型容易猜错格式。

```python
import json
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ.get("OPENAI_BASE_URL") or None,
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询指定城市今天的天气和气温，只接受中文城市名（如北京、上海）。",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "中文城市名，不带市字"}
                },
                "required": ["city"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calc_budget",
            "description": "根据天数和每日预算计算行程总花销（人民币元）。",
            "parameters": {
                "type": "object",
                "properties": {
                    "days": {"type": "integer", "description": "正整数天数"},
                    "daily_yuan": {"type": "number", "description": "每日预算，单位元"},
                },
                "required": ["days", "daily_yuan"],
                "additionalProperties": False,
            },
        },
    },
]
```

##### 3. 处理并行调用与“友好报错”

如果用户问“北京和上海今天什么天气，顺便算一下 3 天每天 500 元要花多少”，现代模型会在同一轮返回里塞进 3 个 `tool_calls`。你**必须**遍历每一个 `tool_call`，逐个回传带有对应 `tool_call_id` 的 `role: "tool"` 消息，少回一个接口就会直接报错。

另外，工具执行失败时，千万别让整个程序崩掉，也别把 30 行 Python 栈轨迹直接丢给模型。要把错误翻译成“发生了什么 + 下一步建议”的友好文本回传，让模型有机会修正参数或礼貌告知用户。

```python
def run_tool_safely(name: str, raw_args: str) -> str:
    try:
        args = json.loads(raw_args)
    except json.JSONDecodeError:
        return "错误：参数不是合法 JSON，请重新生成完整的 JSON 参数。"
    try:
        if name == "get_weather":
            city = str(args.get("city", "")).strip()
            fake_db = {"北京": "晴 18°C", "上海": "小雨 21°C"}
            if city not in fake_db:
                return f"未找到城市「{city}」，请确认是否为常见中文城市名后重试。"
            return json.dumps({"city": city, "weather": fake_db[city]}, ensure_ascii=False)
        if name == "calc_budget":
            days, daily = int(args["days"]), float(args["daily_yuan"])
            if days <= 0 or daily < 0:
                return "错误：days 必须大于 0，daily_yuan 不能为负数。"
            return json.dumps({"total_yuan": round(days * daily, 2)}, ensure_ascii=False)
        return f"错误：未知工具「{name}」，请只使用工具列表中已有的名称。"
    except (KeyError, TypeError, ValueError) as exc:
        return f"错误：参数格式不合法（{exc}），请核对必填字段和类型。"

messages = [{"role": "user", "content": "查北京和上海天气，再算 3 天每天 500 元多少钱。"}]
resp = client.chat.completions.create(
    model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
    messages=messages,
    tools=TOOLS,
)
assistant_msg = resp.choices[0].message
messages.append(assistant_msg.model_dump(exclude_none=True))

for call in assistant_msg.tool_calls or []:
    result = run_tool_safely(call.function.name, call.function.arguments)
    messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
```

#### 本课新词白话卡

- **Tool / Function Calling（工具调用）**：模型按约定格式提出“我想调哪个函数、传什么参数”的机制。
- **JSON Schema**：一份用 JSON 写成的“填表说明”，规定有哪些字段、什么类型、哪些必填。
- **并行调用（Parallel Tool Calls）**：模型在一次回复里同时提出多个相互独立的工具请求，省去一轮轮来回等待。
- **tool_call_id**：每张申请单的唯一编号；回传结果时必须贴回原编号，模型才能对上号。

#### 新手最容易踩的坑

- **忘了把 `assistant_msg` 先追加进 `messages`**：直接只塞 `role: "tool"` 会导致接口报错，因为找不到对应的前置申请单。
- **漏回传某一个 `tool_call_id`**：并行调用有 3 个，只处理了第 1 个，下一轮 API 立刻拒绝请求。
- **工具描述写得含糊**：比如参数名叫 `d`，模型根本猜不出它是日期还是天数，正确做法是起自解释名字并写清单位。
- **遇到异常直接 `raise`**：一次网络抖动或城市名多打了个“市”字，整个对话就崩溃了。

#### 动笔小练习 & 参考思路

**练习**：给上面的示例新增一个 `convert_currency` 工具，把人民币换算成美元或日元（汇率写死在字典里就行），并在 `run_tool_safely` 里拦截不支持的币种。

**参考思路**：在 `TOOLS` 里加一项，把币种用 `"enum": ["USD", "JPY"]` 限制死；函数内先校验币种是否在汇率表里，不在就返回 `"不支持的币种，目前仅支持 USD 和 JPY"`，最后再测试一次同时查天气和换汇的并行调用。

---

### 第 27 课：手写 ReAct 循环（Agent 的心脏、步数上限与防死循环） `【首份工作必学】`

> **一句话记住它**：Agent 的本质没有那么神秘，就是一个带刹车片的 `while` 循环：模型想一步 → 调工具观察结果 → 再想下一步，直到它觉得信息够了才开口作答。
> **生活打个比方**：就像侦探破案。拿到委托后（用户问题），侦探先动脑推理“得先查监控”（Reasoning），然后真的去调监控（Acting），看完画面发现线索断了（Observation），于是再推理“那去问门卫”，循环几轮直到真相大白；但如果查了 8 圈还是没头绪，警局规定必须先收队汇报进展（步数上限），不能无限耗在案发现场。

#### 这节课你要搞懂什么

- 吃透 ReAct（Reasoning + Acting，推理与行动交替）的完整运行周期。
- 亲手写出一个包含工具分发、友好报错、步数上限和重复调用熔断的原生 `while` 循环。
- 明白为什么生产环境永远不能写不带刹车的 `while True`。

#### 手把手讲解

##### 1. 从“单次调用”升级到“多步循环”

上一课我们只调了一次工具，结果塞回后还没再问模型。只要把“问模型 → 有工具调用就执行并回填 → 没工具调用就结束”放进循环里，它就拥有了多步自主办事的能力。

##### 2. 两条保命防线：步数上限 + 防死循环

模型有时会犯倔：某个城市接口一直查不到，它却用一模一样的参数连查 20 遍，不仅把用户等哭，还把你的 Token 钱包烧穿。因此循环里至少要加两道刹车：

- **步数上限（`max_steps`）**：最多允许思考执行 N 轮，超限就强制退出并输出兜底说明。
- **重复调用检测（签名去重）**：记录 `(函数名, 标准化参数)`，如果同一动作连续失败或重复出现，就不再真调工具，而是直接提醒模型“你刚试过同样的参数，请换一种办法或向用户解释”。

##### 3. 完整可运行的原生 ReAct 循环

```python
import json
import os
from typing import Any, Callable
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ.get("OPENAI_BASE_URL") or None,
)

def tool_get_weather(city: str) -> str:
    data = {"北京": "晴 18°C", "杭州": "多云 22°C"}
    clean = city.strip().removesuffix("市")
    if clean not in data:
        return f"未查到「{city}」天气，可选城市：{'、'.join(data.keys())}。"
    return f"{clean}今天：{data[clean]}"

def tool_calc(expression: str) -> str:
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "错误：仅支持基础四则运算数字和符号。"
    try:
        return str(round(eval(expression, {"__builtins__": {}}, {}), 2))
    except Exception as exc:
        return f"计算失败：{exc}，请检查括号和除数。"

TOOL_MAP: dict[str, Callable[..., str]] = {
    "get_weather": tool_get_weather,
    "calc": tool_calc,
}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询城市天气",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calc",
            "description": "执行基础四则运算",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
                "additionalProperties": False,
            },
        },
    },
]

def dispatch_tool(name: str, raw_args: str) -> str:
    func = TOOL_MAP.get(name)
    if func is None:
        return f"错误：工具「{name}」不存在。"
    try:
        kwargs: dict[str, Any] = json.loads(raw_args)
    except json.JSONDecodeError:
        return "错误：参数不是合法 JSON。"
    try:
        return str(func(**kwargs))
    except TypeError as exc:
        return f"错误：参数名或类型不匹配（{exc}）。"
    except Exception as exc:
        return f"错误：工具执行异常（{exc}），请尝试换种方式或告知用户。"

def run_react_agent(user_query: str, max_steps: int = 6) -> str:
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": "你是乐于助人的助理。需要外部信息时请调用工具，信息足够后简洁作答。"},
        {"role": "user", "content": user_query},
    ]
    seen_calls: dict[str, int] = {}
    step = 0

    while step < max_steps:
        step += 1
        resp = client.chat.completions.create(
            model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
            messages=messages,
            tools=TOOL_SCHEMAS,
        )
        msg = resp.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))

        if not msg.tool_calls:
            return msg.content or "（模型未返回正文内容）"

        for call in msg.tool_calls:
            name, raw_args = call.function.name, call.function.arguments
            sig = f"{name}:{raw_args}"
            seen_calls[sig] = seen_calls.get(sig, 0) + 1
            if seen_calls[sig] >= 3:
                obs = "提示：相同工具与参数已重复调用 3 次，禁止继续重试，请直接向用户说明情况。"
            else:
                obs = dispatch_tool(name, raw_args)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": obs})

    return f"已达到最大思考步数（{max_steps} 步），任务尚未完全收尾，请把问题拆小后再试。"

if __name__ == "__main__":
    print(run_react_agent("帮我查杭州天气，再算一下 (180+65)*3 等于多少。"))
```

#### 本课新词白话卡

- **ReAct 循环**：一边想（Reasoning）一边做（Acting）再看结果（Observation）的循环工作流。
- **步数上限（max_steps）**：给 Agent 设定的最大循环次数，防止卡死和费用失控。
- **重复调用熔断**：发现模型连续用同样的参数撞南墙时，程序主动拦下并提醒换路子。
- **工具分发器（Dispatcher）**：一张“函数名 → 真实函数”的映射表，安全地把模型请求路由到对应代码。

#### 新手最容易踩的坑

- **只靠提示词劝模型别死循环**：模型偶尔会忽略提示词，防死循环必须在 Python 代码里用 `step < max_steps` 和计数器硬拦截。
- **把 `eval` 直接放进生产**：示例里用字符白名单做了简单防护，真实项目算数学表达式应优先用 `ast` 安全求值器或专门库。
- **循环退出时直接返回空字符串**：到达 `max_steps` 后要给用户明确提示，而不是安静地什么都不输出。

#### 动笔小练习 & 参考思路

**练习**：给 `run_react_agent` 加一行过程日志，每一步打印当前 `step`、工具名、参数和结果前 40 个字，观察模型先做了什么、再做了什么。

**参考思路**：在 `while` 内用 `logging.info` 或 `print(f"[step {step}] {name}({raw_args}) -> {obs[:40]}")`，故意问一个库里没有的城市，验证 `seen_calls` 达到 3 次时是否触发了熔断提示。

---

### 第 28 课：记忆系统设计（短期/长期/情景记忆、何时存忘与并发冲突） `【首份工作必学】`

> **一句话记住它**：大模型每次调用接口都是“失忆”的，所谓的记忆，全靠你在调用前把该想起来的话重新递给它看。
> **生活打个比方**：就像一位健忘但极聪明的咖啡店老板。**短期记忆**是他眼前这张刚听完的点单便签；**长期记忆**是他贴在墙上的常客档案（“老王不加糖”）；**情景记忆**则是他翻出的日记本（“上个月老王生日来店里订过草莓蛋糕”）。老板不能什么废话都往墙上贴，也不能在两位店员同时改档案时互相覆盖。

#### 这节课你要搞懂什么

- 分清短期、长期、情景三种记忆各自存什么、放哪里。
- 掌握“何时存、何时取、何时忘”的判断准则，避免把废话塞满上下文。
- 了解并发场景下两个人同时改记忆文件会撞车，并学会最稳妥的加锁/版本控制思路。

#### 手把手讲解

##### 1. 三种记忆的分工

| 记忆类型 | 装什么内容 | 存在哪里 | 寿命 |
| --- | --- | --- | --- |
| 短期记忆（Short-term） | 当前几轮对话 `messages` | 内存列表 / 会话表 | 一次会话内，超长就裁剪或总结 |
| 长期记忆（Long-term） | 用户稳定偏好、规则（如“报销只看含税价”） | JSON / SQLite / 键值库 | 长期保留，可被用户修改或删除 |
| 情景记忆（Episodic） | 过往发生过的具体事件和复盘（如“上次订票失败因姓名多空格”） | 日志表 / 向量检索库 | 按时间衰减或按相似度召回 |

##### 2. 何时存、何时忘？

- **值得存**：跨会话仍然成立的事实、偏好、纠错经验（“我不吃香菜”“默认输出人民币”）。
- **不该存**：临时一次性信息（“帮我查今天天气”）、高度敏感的密码或密钥、模型自己瞎猜的结论。
- **何时忘**：用户主动撤回、超过有效期、或新旧事实冲突（比如用户从上海搬到了成都，应**更新覆盖**旧城市，而不是两条同时留着让模型糊涂）。

##### 3. 并发冲突怎么办？

假如你把记忆存成一个 `memory.json`，同一用户的网页端和手机端同时发消息：A 读到 `{"city": "上海"}`，B 也读到 `{"city": "上海"}`；A 写入偏好“不吃辣”，B 写入“默认高铁”，后写的 B 会把 A 刚存的偏好无声抹掉，这就是**丢失更新（Lost Update）**。

解决办法其实很朴素：单机场景优先用 **SQLite + 事务**（或者至少给文件读写加线程锁）；多实例服务则加一条 `version` 字段做**乐观锁**——更新时写 `WHERE user_id = ? AND version = ?`，发现影响行数为 0 就重新读最新数据再合并重试。

```python
import sqlite3
import threading

class MemoryStore:
    def __init__(self, db_path: str = "agent_memory.db") -> None:
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.lock = threading.Lock()
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS user_prefs (
                user_id TEXT, key TEXT, value TEXT, version INTEGER DEFAULT 1,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, key)
            )"""
        )
        self.conn.commit()

    def set_pref(self, user_id: str, key: str, value: str, expected_version: int | None = None) -> bool:
        with self.lock:
            if expected_version is None:
                self.conn.execute(
                    """INSERT INTO user_prefs (user_id, key, value, version)
                       VALUES (?, ?, ?, 1)
                       ON CONFLICT(user_id, key)
                       DO UPDATE SET value=excluded.value, version=version+1, updated_at=CURRENT_TIMESTAMP""",
                    (user_id, key, value),
                )
                self.conn.commit()
                return True
            cur = self.conn.execute(
                "UPDATE user_prefs SET value=?, version=version+1, updated_at=CURRENT_TIMESTAMP "
                "WHERE user_id=? AND key=? AND version=?",
                (value, user_id, key, expected_version),
            )
            self.conn.commit()
            return cur.rowcount == 1

    def recall_prefs(self, user_id: str, limit: int = 10) -> dict[str, str]:
        rows = self.conn.execute(
            "SELECT key, value FROM user_prefs WHERE user_id=? ORDER BY updated_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return {k: v for k, v in rows}
```

#### 本课新词白话卡

- **短期 / 长期 / 情景记忆**：分别为当前对话便签、稳定偏好档案、过往具体事件记录。
- **上下文裁剪（Sliding Window）**：对话太长时只保留最近几轮，或者把老对话浓缩成一段摘要，防止超长超贵。
- **丢失更新（Lost Update）**：两个请求同时读了旧数据又先后写回，导致先写入的修改被悄悄覆盖。
- **乐观锁（Optimistic Lock）**：更新时顺便核对版本号，发现别人抢先改过了就放弃覆盖、先重读再改。

#### 新手最容易踩的坑

- **把所有历史对话永远堆进 `messages`**：聊到第 50 轮不仅费用暴涨，模型还会被无关旧信息带偏。
- **新旧记忆同时塞给模型**：一条写“用户住北京”，另一条写“用户住成都”，模型就会像猜谜一样乱答。
- **把密码或银行卡号写进记忆文件**：长期记忆要设敏感词脱敏和删除入口，给用户留“忘掉我”的权利。

#### 动笔小练习 & 参考思路

**练习**：基于上面的 `MemoryStore`，增加一个 `forget_pref(user_id, key)` 方法，以及当短期对话超过 10 条时自动只保留 `system` 消息 + 最近 6 条消息的裁剪函数。

**参考思路**：`forget_pref` 执行 `DELETE FROM user_prefs WHERE user_id=? AND key=?`；裁剪函数 `trim_messages(msgs, keep_last=6)` 判断 `len(msgs) > keep_last + 1` 时返回 `[msgs[0]] + msgs[-keep_last:]`，特别注意不要把 `tool` 消息和它前面的 `assistant(tool_calls)` 拆散。

---

### 第 29 课：规划与自我修正（Plan-and-Execute、Reflection 与回退策略） `【首份工作必学】`

> **一句话记住它**：遇到复杂任务时，别让模型“蒙头走一步算一步”，先列清单（Plan），干完回头自查（Reflect），真卡住了还有靠谱的退路（Fallback）。
> **生活打个比方**：就像装修房子。小事（换个灯泡）顺手就做了；但整屋装修如果一边敲墙一边想下一步，准得出事故。聪明做法是先让设计师画好施工清单（Plan-and-Execute），每道工序完工请监理拿尺子验收返工（Reflection），万一选的瓷砖断货，就按预案换成同色系备选款，或者干脆先停工问业主（回退策略）。

#### 这节课你要搞懂什么

- 分清什么时候用 ReAct（边走边看），什么时候用 Plan-and-Execute（先画图再施工）。
- 学会给 Agent 加一层轻量的“自我反思（Reflection）”验收步骤，减少低级漏项。
- 设计三层回退策略，保证接口挂掉或规划失败时，用户依然能拿到可交代的结果。

#### 手把手讲解

##### 1. Plan-and-Execute：先拆任务，再逐项干活

当任务步骤多、彼此有依赖（例如“对比三家酒店 → 计算差旅总价 → 写一份审批摘要”），先把目标拆成 JSON 清单再挨个执行，比一头扎进 ReAct 更容易掌控进度和成本。

##### 2. Reflection（自我修正）：让模型换顶帽子审稿

生成初稿后，再调一次模型（或先用代码规则检查），问它：“对照用户要求，这份结果有没有缺项、算错数、违背格式？”注意一定要限制最大返工次数（比如最多 1~2 次），否则模型会陷入反复润色的死循环。

##### 3. 回退策略（Fallback）：别让用户看到冷冰冰的报错

| 失败场景 | 第一反应 | 兜底回退（Fallback） |
| --- | --- | --- |
| 外部 API 超时 | 指数退避重试 1~2 次 | 降级到缓存/模拟数据并明确标注“非实时” |
| 规划输出不是合法 JSON | 提示格式错误重写 1 次 | 退回单步 ReAct 或直接用模板分步提问 |
| 反思仍未通过或超步数 | 输出已完成部分 | 坦诚列出已完成项与卡点，交由人工接手 |

##### 4. 极简可运行的“规划 → 执行 → 反思”骨架

```python
import json
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ.get("OPENAI_BASE_URL") or None,
)
MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")

def ask_llm(system_prompt: str, user_prompt: str) -> str:
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return resp.choices[0].message.content or ""

def plan_tasks(goal: str) -> list[str]:
    raw = ask_llm(
        "你是任务规划师。把目标拆成 2 到 4 个可执行步骤，只返回 JSON 字符串数组。",
        goal,
    )
    try:
        steps = json.loads(raw)
        if isinstance(steps, list) and steps:
            return [str(s) for s in steps[:4]]
    except json.JSONDecodeError:
        pass
    return [goal]  # 回退策略：规划解析失败时，退回直接完成原目标

def reflect_and_fix(goal: str, draft: str, max_rounds: int = 1) -> str:
    current = draft
    for _ in range(max_rounds):
        critique = ask_llm(
            "你是严谨验收员。检查初稿是否完整回答目标。完全合格只回复 PASS；否则指出具体缺失。",
            f"目标：{goal}\n\n初稿：{current}",
        )
        if critique.strip().upper().startswith("PASS"):
            return current
        current = ask_llm(
            "请根据验收意见补齐并修正初稿，保持简洁。",
            f"目标：{goal}\n初稿：{current}\n意见：{critique}",
        )
    return current

def run_plan_execute(goal: str) -> str:
    steps = plan_tasks(goal)
    notes = [f"步骤{i}（{s}）：{ask_llm('简洁执行该步骤。', f'总目标：{goal}\n当前步骤：{s}')}"
             for i, s in enumerate(steps, 1)]
    draft = ask_llm("汇总以下步骤产出最终答复。", "\n".join(notes))
    return reflect_and_fix(goal, draft, max_rounds=1)
```

#### 本课新词白话卡

- **Plan-and-Execute（先规划后执行）**：先把大目标拆成步骤列表，再逐条落实的架构模式。
- **Reflection（自我反思）**：让模型扮演审核员检查初稿并按意见修改，提高完整度和准确度。
- **Fallback（回退策略）**：首选路径失败后，自动切换到更稳妥的备用方案，避免直接崩盘。
- **重规划（Re-planning）**：执行某一步发现情况变了（比如机票售罄），回头修改后续计划。

#### 新手最容易踩的坑

- **小问题硬上规划+反思**：查个天气都要调 5 次大模型，既慢又贵；简单任务用单次工具调用就够。
- **反思没有客观标准**：只问“写得够好吗”，模型往往会吹毛求疵瞎改；先用代码查字数、JSON 合法性、必填项，再让模型查语义。
- **回退变成“悄悄撒谎”**：降级到旧缓存或默认数据时，必须告诉用户“当前数据可能非最新”。

#### 动笔小练习 & 参考思路

**练习**：给 `reflect_and_fix` 加上一段硬规则检查：如果 `goal` 里包含“表格”两个字，但 `current` 里没有 `|`，直接判定不通过并把意见交给模型补上。

**参考思路**：在调用验收 LLM 前先写 `if "表格" in goal and "|" not in current: critique = "缺少 Markdown 表格，请补全。"`，能省下一次不必要的审稿 Token。

---

### 第 30 课：业务拆解、PRD 与算账（什么时候不该用 Agent 与需求澄清 5 问） `【首份工作必学】`

> **一句话记住它**：会写代码只是入场券；知道“这活根本不该用 Agent”、算得清一单赚亏、写得明白需求文档，才是第一份工作最值钱的基本功。
> **生活打个比方**：就像开餐厅的店长。客人想要一道番茄炒蛋，你不需要花重金雇一位能随机应变做满汉全席的创意大厨（Agent），找个按标准菜谱稳稳出餐的炒锅师傅（普通脚本/工作流）又快又省还不翻车。接新活之前先问清忌口、预算和上菜时间，才能不返工、不亏本。

#### 这节课你要搞懂什么

- 学会判断“纯代码 / 固定工作流 / Agent”三选一的黄金准则。
- 掌握接需求时必问的**需求澄清 5 问**，把模糊需求变成可执行 PRD 要点。
- 会算一笔最简单的单次任务成本账，提前发现“上线即亏钱”的项目。

#### 手把手讲解

##### 1. 什么时候**不该**用 Agent？

凡是满足下面三条的，优先写普通 Python 代码或固定流程，别硬上 Agent：

- **步骤完全固定**：比如每天导出 CSV、按规则算提成、发邮件，写死规则 100% 稳定且几乎零成本。
- **零容错且无法人工复核**：比如直接自动给客户打款、删生产库，绝不能交给概率模型自由发挥。
- **延迟和成本卡得极死**：要求 50 毫秒内返回、单次预算不到 0.001 元，多轮 LLM 循环根本扛不住。

##### 2. 接活必问：需求澄清 5 问

1. **给谁用、解决什么具体痛点？**（别写“提效”，要写“把客服查退货规则从 3 分钟压到 20 秒”。）
2. **输入从哪来、输出要什么格式？**（聊天文字、表格还是网页？输出要直接发客户还是给员工看草稿？）
3. **成功和失败的边界怎么定？**（做到什么算合格？答不出来时是转人工还是提示重试？）
4. **哪些动作必须人工点确认？**（只读查询可自动跑；发消息、改账单、删数据等写操作应留确认按钮。）
5. **能接受多慢、多贵、多大流量？**（日均 100 次还是 10 万次？能等 2 秒还是 15 秒？）

##### 3. 一页纸算账示例（单次成本与延迟）

假设做一个“差旅记账助理”，单次对话平均走 3 轮 ReAct：

- 每轮输入约 1,500 Tokens，输出约 300 Tokens → 总计输入 4,500 Tokens、输出 900 Tokens。
- 按某轻量模型单价举例（输入 1 元/百万 Tokens，输出 4 元/百万 Tokens）：单次费用 ≈ `4500/1e6 * 1 + 900/1e6 * 4 = 0.0081` 元。
- 如果日均 10,000 次调用，月账单 ≈ `0.0081 * 10000 * 30 ≈ 2430` 元；如果换成价格贵 15 倍的旗舰模型，月账单就飙到 3.6 万元！
- 再看延迟：3 轮 × 平均 1.8 秒 + 工具耗时 0.5 秒 ≈ **5.9 秒**，必须在 PRD 里写明是否加“正在查询中…”流式提示。

##### 4. 极简 PRD 检查模板（写给实习生/校招生也能直接套用）

- **背景与指标**：一句话痛点 + 1 个可量化指标（如“首问解决率 ≥ 75%”）。
- **范围清单**：本期做什么（Must）与**明确不做什么**（Won't，防止需求无限膨胀）。
- **核心流程与工具权限**：列出每个工具是只读还是可写、失败如何回退。
- **验收评测集**：至少先准备 20 条真实高频问题 + 5 条故意捣乱的边界问题。

#### 本课新词白话卡

- **PRD（产品需求文档）**：说清楚“做什么、不做什么、怎么验收”的协作说明书。
- **ROI（投入产出比）**：花的 API 钱、开发时间和机器成本，值不值它省下的人力或带来的收益。
- **固定工作流（Workflow）**：步骤顺序由代码写死、只在个别节点调模型的流程，比自由 Agent 更可控。
- **高风险写操作**：会改动真实世界或外部数据的动作（扣款、发邮件、删文件），通常需要人工二次确认。

#### 新手最容易踩的坑

- **拿着锤子找钉子**：刚学会 ReAct，恨不得把一个 `if-else` 能搞定的需求也包成 Agent。
- **只按 1 次调用算账**：上线后才发现平均要跑 4 轮工具循环，账单直接超预算好几倍。
- **PRD 里不写“不做什么”**：业务方不断加码，最后既做不完也验不了收。

#### 动笔小练习 & 参考思路

**练习**：某电商老板找你说“我要做一个 AI 自动给买家全额退款并写道歉信的 Agent”。请用“需求澄清 5 问”写出至少 3 个关键风险，并给出更稳妥的方案。

**参考思路**：重点指出：① 高风险写操作不能自动打款，必须限额或人工审批；② 退款资格规则（是否拆封、是否超 7 天）应由固定代码查订单库判断，而不是让模型猜；③ 稳妥方案是“固定规则算资格 → 模型起草道歉信 → 客服一键确认退款并发送”。

---

### 第 31 课：实战项目 1：原生命令行「个人天气与行程记账小助理」 `【首份工作必学】`

> **一句话记住它**：把前面 5 课学到的 Tool Calling、ReAct 循环、友好报错、本地记忆（SQLite 记账）、日志与单元测试，全拧成一个能直接跑起来的小作品。
> **生活打个比方**：就像搬出宿舍后自己布置的第一套出租屋。东西不多，但水电网样样通畅：出门前问它天气（支持离线模拟/真实联网开关），花完钱顺口说“打车花了 38 元”，它自动记进小账本（SQLite），还能随时查汇总、翻日志、跑测试确保没算错账。

#### 这节课你要搞懂什么

- 学会把一个原生 Agent 拆成“存储层 + 工具层 + ReAct 主循环 + 命令行入口 + pytest 测试”。
- 掌握用环境变量切换模拟天气和真实接口（`USE_REAL_WEATHER=1`），做到没网也能跑通演示和测试。
- 养成写 `logging` 过程日志和基础 `pytest` 单元测试的工程好习惯。

#### 手把手讲解

##### 1. 项目目录（只需 2 个文件）

```text
trip_assistant/
├── assistant.py       # 主程序：SQLite 记账 + 天气开关 + ReAct 循环 + CLI
└── test_assistant.py  # 单元测试：用 pytest 验证记账、汇总、天气兜底与工具分发
```

运行前准备：`pip install openai pytest`，设置环境变量 `OPENAI_API_KEY`（可选 `OPENAI_BASE_URL`、`LLM_MODEL`、`USE_REAL_WEATHER=1` 及 `WEATHER_API_BASE`）。不配 Key 也能先跑通 `pytest test_assistant.py` 验证全部工具逻辑。

##### 2. 核心代码：`assistant.py`

```python
import json
import logging
import os
import sqlite3
import urllib.parse
import urllib.request
from typing import Any, Callable
from openai import OpenAI

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("trip_assistant")

DB_PATH = os.environ.get("EXPENSE_DB_PATH", "expenses.db")

def init_db(db_path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            note TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    conn.commit()
    return conn

def add_expense(category: str, amount: float, note: str = "", db_path: str = DB_PATH) -> str:
    if amount <= 0:
        return "错误：金额必须大于 0。"
    conn = init_db(db_path)
    try:
        conn.execute(
            "INSERT INTO expenses (category, amount, note) VALUES (?, ?, ?)",
            (category.strip() or "其他", round(float(amount), 2), note.strip()),
        )
        conn.commit()
    finally:
        conn.close()
    return f"已记账：{category} {float(amount):.2f} 元（{note or '无备注'}）。"

def get_expense_summary(db_path: str = DB_PATH) -> str:
    conn = init_db(db_path)
    try:
        rows = conn.execute(
            "SELECT category, ROUND(SUM(amount), 2) FROM expenses GROUP BY category ORDER BY SUM(amount) DESC"
        ).fetchall()
    finally:
        conn.close()
    if not rows:
        return "账本还是空的，还没有任何消费记录。"
    total = round(sum(r[1] for r in rows), 2)
    detail = "；".join(f"{cat} {amt:.2f} 元" for cat, amt in rows)
    return f"总计 {total:.2f} 元（{detail}）。"

def get_weather(city: str) -> str:
    clean = city.strip().removesuffix("市")
    api_base = os.environ.get("WEATHER_API_BASE", "").strip()
    if os.environ.get("USE_REAL_WEATHER") == "1" and api_base:
        try:
            url = f"{api_base.rstrip('/')}?city={urllib.parse.quote(clean)}"
            with urllib.request.urlopen(url, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return f"{clean}实时天气：气温 {data['temp_c']}°C，体感 {data.get('feels_like_c', data['temp_c'])}°C。"
        except Exception as exc:
            logger.warning("真实天气查询失败，已降级为模拟数据：%s", exc)
    mock = {"北京": "晴 18°C", "上海": "小雨 21°C", "杭州": "多云 22°C", "成都": "阴 19°C"}
    if clean in mock:
        return f"{clean}天气（模拟）：{mock[clean]}"
    return f"暂未收录「{clean}」模拟天气，可设 USE_REAL_WEATHER=1 开启联网查询。"

TOOLS: list[dict[str, Any]] = [
    {"type": "function", "function": {
        "name": "get_weather", "description": "查询中文城市天气",
        "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]},
    }},
    {"type": "function", "function": {
        "name": "add_expense", "description": "记录一笔行程消费（单位人民币元）",
        "parameters": {"type": "object", "properties": {
            "category": {"type": "string", "description": "类别如餐饮、交通、住宿"},
            "amount": {"type": "number", "description": "正数金额（元）"},
            "note": {"type": "string", "description": "简要备注"},
        }, "required": ["category", "amount"]},
    }},
    {"type": "function", "function": {
        "name": "get_expense_summary", "description": "查看所有已记账消费的分类汇总与总金额",
        "parameters": {"type": "object", "properties": {}},
    }},
]

TOOL_MAP: dict[str, Callable[..., str]] = {
    "get_weather": get_weather,
    "add_expense": add_expense,
    "get_expense_summary": get_expense_summary,
}

def dispatch(name: str, raw_args: str) -> str:
    fn = TOOL_MAP.get(name)
    if fn is None:
        return f"错误：未知工具「{name}」。"
    try:
        args = json.loads(raw_args or "{}")
        return fn(**args)
    except Exception as exc:
        logger.warning("工具 %s 执行失败：%s", name, exc)
        return f"错误：调用 {name} 失败（{exc}），请检查参数。"

def chat_once(messages: list[dict[str, Any]], client: OpenAI, max_steps: int = 6) -> str:
    model = os.environ.get("LLM_MODEL", "gpt-4o-mini")
    seen: dict[str, int] = {}
    for step in range(1, max_steps + 1):
        resp = client.chat.completions.create(model=model, messages=messages, tools=TOOLS)
        msg = resp.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))
        if not msg.tool_calls:
            return msg.content or "（无回复）"
        for call in msg.tool_calls:
            sig = f"{call.function.name}:{call.function.arguments}"
            seen[sig] = seen.get(sig, 0) + 1
            obs = "已重复调用相同参数，请直接告知用户。" if seen[sig] >= 3 else dispatch(call.function.name, call.function.arguments)
            logger.info("step=%d tool=%s args=%s -> %s", step, call.function.name, call.function.arguments, obs)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": obs})
    return f"已达到最大步数（{max_steps}），请拆小问题重试。"

def main() -> None:
    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        base_url=os.environ.get("OPENAI_BASE_URL") or None,
    )
    history: list[dict[str, Any]] = [
        {"role": "system", "content": "你是个人天气与行程记账小助理，请用中文简洁回复。"}
    ]
    print("天气与记账小助理已启动，输入 exit 退出。")
    while True:
        user_input = input("\n你：").strip()
        if user_input.lower() in {"exit", "quit"}:
            break
        if not user_input:
            continue
        history.append({"role": "user", "content": user_input})
        print(f"助理：{chat_once(history, client)}")

if __name__ == "__main__":
    main()
```

##### 3. 配套测试：`test_assistant.py`

```python
import assistant

def test_expense_add_and_summary(tmp_path):
    db = str(tmp_path / "test.db")
    assert "错误" in assistant.add_expense("餐饮", -10, "无效", db_path=db)
    assert "已记账" in assistant.add_expense("交通", 38.5, "机场打车", db_path=db)
    assert "已记账" in assistant.add_expense("餐饮", 61.5, "晚饭", db_path=db)
    summary = assistant.get_expense_summary(db_path=db)
    assert "100.00" in summary and "交通 38.50" in summary and "餐饮 61.50" in summary

def test_weather_mock_and_dispatch(monkeypatch):
    monkeypatch.delenv("USE_REAL_WEATHER", raising=False)
    assert "22°C" in assistant.dispatch("get_weather", '{"city": "杭州市"}')
    assert "未知工具" in assistant.dispatch("not_exist", "{}")
    assert "失败" in assistant.dispatch("add_expense", "not-json")
```

运行命令：`pytest test_assistant.py -v` 看到全部 `PASSED`，再运行 `python assistant.py` 输入“查一下杭州天气，顺便记一笔早餐 18 元和地铁 5 元，然后给我总花费”，亲眼看看并行工具调用 + 记账汇总一次跑通的成就感！

#### 本课新词白话卡

- **Mock / 真实模式开关**：用环境变量决定走本地模拟数据还是真联网，方便离线开发和稳定测试。
- **降级（Graceful Degradation）**：真实天气接口超时时，记录警告日志并平滑切回模拟数据，不让程序闪退。
- **tmp_path**：`pytest` 自带的临时目录工具，测试结束自动清理，不会弄脏你真正的账本 `expenses.db`。

#### 新手最容易踩的坑

- **把 `db_path` 暴露进 Tool Schema**：模型不需要也没资格决定数据库文件路径，只让模型传业务字段（`category`、`amount`、`note`）。
- **测试直接写生产数据库**：跑一次测试多出几条假账，所以一定要像示例一样传 `tmp_path`。
- **忘记 `conn.close()`**：高频调用后可能出现文件锁占用，用 `try ... finally` 稳妥关闭。

#### 动笔小练习 & 参考思路

**练习**：给小助理加一个 `delete_last_expense` 工具（删掉最近一笔误记的消费），并补 1 条 `pytest` 测试验证撤销后总金额正确下降。

**参考思路**：先查 `SELECT id, category, amount FROM expenses ORDER BY id DESC LIMIT 1`，没记录就返回友好提示；有记录则按 `id` 删除并返回“已撤销：……”。别忘了在 `TOOLS` 和 `TOOL_MAP` 两处同时注册。

---

#### 本阶段过关自检清单

- [ ] 我能用自己的话讲清“大模型只递申请单，真正执行工具的是本地 Python 代码”，并能正确回传并行调用的每一个 `tool_call_id`。
- [ ] 我能不靠框架，手写出带友好报错、`max_steps` 步数上限和重复调用熔断的 ReAct `while` 循环。
- [ ] 我能区分短期记忆、长期记忆和情景记忆，知道何时存、何时忘，以及用 SQLite 事务/乐观锁防止丢失更新。
- [ ] 我知道 Plan-and-Execute 和 Reflection 的适用边界，并会给关键路径设计至少一层 Fallback 回退策略。
- [ ] 接到一个新 AI 需求时，我会先问“需求澄清 5 问”，能判断什么时候不该用 Agent，也能粗算出单次成本和延迟。
- [ ] 我在本地跑通了 `assistant.py` 和 `pytest test_assistant.py -v`，并亲手尝试新增了一个工具。
