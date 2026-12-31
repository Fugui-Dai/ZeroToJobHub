# 数据结构与算法思维：AI 时代笔试与性能判断力


在 AI 时代，学习数据结构与算法的核心目的有二：
1. **笔试与技术面试仍将其作为基础筛选**（中大厂开发岗与远程岗普遍考察）；
2. **建立审查 AI 生成代码的复杂度直觉**：AI 常给出小样本正常、**大样本直接超时（`O(n²)`）** 的嵌套循环或边界遗漏实现。

> **学法建议**：每课先用纸笔模拟 4–5 个元素，理解“为何比暴力法快几个数量级”，再用主攻语言（Python / Java / Go / C++ / TS）手写或审校 AI 实现，逐条核对 `AI 审查点` 与边界用例。

## 阶段一：复杂度直觉与线性核心套路（第 1–8 课）

### 第 1 课：Big-O 时间与空间复杂度（一眼识破慢代码）`【零基础必修】`

**大白话类比**：在图书馆找一本书——
- **`O(1)`**：已知精确书架号与格位，直接取书（与藏书总量无关）；
- **`O(log n)`**：书按序排列，每次翻中间淘汰一半（100 万本书最多翻 **20 次**）；
- **`O(n)`**：无目录，从头逐本翻找；
- **`O(n²)`**：把每本书与其余所有书两两比对（10 万本书即 **100 亿次**操作，必然超时）。

Big-O 只描述随输入规模 `N` 增长的趋势，忽略常数系数与低次项（如 `2n + 5` → `O(n)`）。**经验阈值**：通常 1 秒内 CPU 约执行 **`10^7 ~ 10^8`** 次基础操作；看到 `N = 10^5` 搭配双层循环，应立即警觉超时风险。**均摊复杂度**指偶尔出现昂贵操作（如数组扩容搬家），但平均分摊到每次操作上仍为常数。

<!-- WIDGET:big_o_lab -->

#### 增长率直觉对照表（约略操作次数）

| 规模 `N` | `O(log n)` | `O(n)` | `O(n log n)` | `O(n²)` | `O(2^n)` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `20` | 4 | 20 | 86 | 400 | 1.0×10^6 |
| `1,000` | 10 | 1,000 | 10,000 | 1.0×10^6 | 超出宇宙寿命 |
| `100,000` | 17 | 100,000 | 1.7×10^6 | 1.0×10^10（超时） | 不可算 |
| `1,000,000` | 20 | 1,000,000 | 2.0×10^7 | 1.0×10^12（超时） | 不可算 |

#### 数据规模 `N` → 允许最高时间复杂度对照表

| 题目数据规模 `N` | 可接受时间复杂度 | 典型算法套路 |
| --- | --- | --- |
| `N <= 20` | `O(2^n)` / `O(n!)` | 回溯、状态压缩 DP |
| `N <= 500` | `O(n^3)` | Floyd 最短路、区间 DP |
| `N <= 5,000` | `O(n^2)` | 双重循环、二维 DP |
| `N <= 10^5` | `O(n log n)` | 排序、双指针、二分、堆、归并 |
| `N <= 10^6 ~ 10^7` | `O(n)` / `O(n log log n)` | 哈希、滑动窗口、单调栈、筛法 |
| `N >= 10^9` | `O(log n)` / `O(1)` | 二分答案、数学公式、快速幂 |

> **AI 审查点**：让 AI 写“从列表 A 过滤掉存在于列表 B 的元素”时，检查是否写了 `if x in list_b`（`O(n·m)`）。应改为 `set_b = set(list_b)` 降至 `O(n + m)`。
> **空间陷阱**：为提速将 10 GB 文件一次性读入哈希表可能导致 OOM，大文件需分块处理或外排/布隆过滤。

<details>
<summary>深度追问：`for i in range(n)` 内嵌套 `list.pop(0)` 的真实复杂度是多少？</summary>
是 <strong>`O(n²)`</strong> 而非 `O(n)`：动态数组弹出首元素需将后续所有元素左移一格（`O(n)`）。频繁头部出队应换 `collections.deque.popleft()`（`O(1)`）。
</details>

#### 算法与数据结构知识全景与工具选型

```text
线性结构 (数组 / 链表 / 栈 / 队列) ──► 哈希与树 (HashMap / 二叉树 / 堆 / 并查集)
                                            │
                                            ▼
图与高级算法 (BFS/DFS / 最短路 / 拓扑) ◄── 核心思维 (双指针 / 二分 / 分治 / 贪心 / 动态规划 DP)
```

> **主流开发工具 / IDE**：按所用语言选用 **IntelliJ IDEA / CLion / GoLand / PyCharm / VS Code**，勿用系统记事本编写代码。

### 第 2 课：数组、动态扩容与内存连续性`【零基础必修】`

**生活类比**：数组像一排连号座位，按索引随机访问 `arr[i]` 为 `O(1)`；在中间插入或删除需整体搬移后续元素（`O(n)`）。Python `list`、Java `ArrayList`、C++ `vector`、Go `slice` 均为**动态数组**：容量满时按约 **1.5×～2×** 倍率申请更大连续空间并拷贝搬家。为何均摊末尾追加仍为 `O(1)`？按 `2×` 扩容追加 `N` 个元素，历史搬移总次数为 `1 + 2 + 4 + ... + N/2 < N`，平均每次追加额外开销不到 1 次拷贝。

**缓存局部性**：数组内存连续，CPU 一次加载 64 字节缓存行（Cache Line）可顺带读入相邻元素。遍历二维矩阵时，**按行遍历**（`for r: for c: mat[r][c]`）连续命中缓存，通常明显快于跳跃访存的**按列遍历**。

```python
from collections import deque

# 错误写法：循环头删动态数组（整体退化 O(n^2)）
# items = list(range(100_000))
# while items: items.pop(0)

# 正确写法：头部高频增删使用双端队列 deque（O(1)）
q = deque([1, 2, 3])
q.appendleft(0)   # O(1)
q.append(4)       # O(1)
first = q.popleft()  # 0, O(1)
```

<details>
<summary>深度追问：已知将存入 100 万条元素时，预分配容量（如 Go `make([]T, 0, 1_000_000)`）的好处？</summary>
避免多次触发底层数组倍增扩容与全量拷贝，显著降低 CPU 消耗与 GC 分配压力。
</details>

### 第 3 课：哈希表（HashMap / Dict / Set）`【核心必学】`

哈希表通过哈希函数将键映射到桶位置，实现均摊 **`O(1)` 增删查**，是用空间换时间最直接的手段。遇题先问能否用 `seen` / `count` 表将 `O(n²)` 查找降为 `O(n)`。

```python
# 经典模板：两数之和（一次遍历 O(n) 时间，O(n) 空间）
def two_sum(nums: list[int], target: int) -> list[int]:
    seen: dict[int, int] = {}  # 数值 -> 下标
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:
            return [seen[need], i]
        seen[x] = i
    return []

# 计数频次与分组
from collections import Counter, defaultdict
freq = Counter("abracadabra")          # O(n)
groups: dict[str, list[str]] = defaultdict(list)

# 易错点：遍历 dict 时原地增删键会抛 RuntimeError，应遍历 list(d.keys()) 快照
```

| 语言 | 哈希表 | 有序性 | 并发安全替代 |
| --- | --- | --- | --- |
| Python 3.7+ | `dict` / `set` | 保持插入顺序 | `threading.Lock` |
| Java | `HashMap` / `HashSet` | 无序（有序用 `LinkedHashMap`） | `ConcurrentHashMap` |
| Go | `map[K]V` | 随机遍历序 | `sync.RWMutex` / `sync.Map` |
| C++ | `unordered_map` | 无序 | 外部加锁 |

**底层冲突处理**：常见**拉链法**（Java `HashMap` 同桶挂链表，长链达阈值且容量达标转红黑树）与**开放寻址法**（Python `dict` 探测空槽）；装载因子过高触发 rehash 扩容。

> **AI 审查点**：禁止把可变对象（如 `list`）作字典键；多线程共享普通 `dict`/`HashMap` 存在数据竞争。

<details>
<summary>深度追问：为何哈希表查找是“均摊 O(1)”，最坏可能退化成什么？</summary>
大量键发生严重哈希碰撞时会退化为 `O(n)`；Java 8+ 在单桶链表过长且表容量达标时树化为红黑树以保底 `O(log n)`。
</details>

### 第 4 课：双指针（相向 / 同向快慢）`【核心必学】`

两根索引协同移动，将枚举所有二元组的 `O(n²)` 降为 `O(n)`：
- **相向双指针**（`l = 0, r = n - 1` 向中间靠拢）：回文校验、有序两数之和、盛最多水容器、三数之和（先排序并跳过重复值）；
- **快慢指针**：原地去重有序数组、移除目标值、**链表找中点与 Floyd 判环/找入环点**。

```python
# 三数之和（排序 + 固定 i + 相向双指针 + 严格去重，O(n^2)）
def three_sum(nums: list[int]) -> list[list[int]]:
    nums.sort()
    res: list[list[int]] = []
    n = len(nums)
    for i in range(n - 2):
        if nums[i] > 0:
            break
        if i > 0 and nums[i] == nums[i - 1]:
            continue
        l, r = i + 1, n - 1
        while l < r:
            s = nums[i] + nums[l] + nums[r]
            if s < 0:
                l += 1
            elif s > 0:
                r -= 1
            else:
                res.append([nums[i], nums[l], nums[r]])
                l += 1; r -= 1
                while l < r and nums[l] == nums[l - 1]: l += 1
                while l < r and nums[r] == nums[r + 1]: r -= 1
    return res

# 原地删除有序数组重复项（同向快慢指针，O(n) 时间 O(1) 空间）
def remove_duplicates(nums: list[int]) -> int:
    if not nums:
        return 0
    slow = 0
    for fast in range(1, len(nums)):
        if nums[fast] != nums[slow]:
            slow += 1
            nums[slow] = nums[fast]
    return slow + 1
```

**常见错误**：在未排序且无单调性的数组上盲目套用相向双指针，会漏掉合法组合；去重时先写 `nums[i] == nums[i+1]` 易漏 `[-1, -1, 2]`，应对比**已用过的前一个元素** `nums[i] == nums[i-1]`。

### 第 5 课：滑动窗口（子串 / 子数组）`【核心必学】`

出现 **“连续子数组 / 子串 + 最长 / 最短 / 满足约束”** 且具有单调性时优先评估滑动窗口：

```text
数组: [ a , b , c , a , b , c ]
            ▲       ▲
            l       r   ──► r 向右扩窗；不合法或已满足求最短时 l 向右缩窗
```

**写窗四问**：① 进窗更新什么状态？② 何时触发缩窗（`while` 条件）？③ 缩窗如何回退状态？④ 在缩窗前还是缩窗后更新答案？（求最长在合法时更新；求最短在满足条件的 `while` 内部更新）

```python
# 模板 1：无重复字符的最长子串（可变窗口，O(n)）
def length_of_longest(s: str) -> int:
    seen: dict[str, int] = {}
    l = ans = 0
    for r, ch in enumerate(s):
        if ch in seen and seen[ch] >= l:  # >= l 防止左指针倒退！
            l = seen[ch] + 1
        seen[ch] = r
        ans = max(ans, r - l + 1)
    return ans

# 模板 2：正数数组中和 >= target 的最短子数组长度（O(n)）
def min_subarray_len(target: int, nums: list[int]) -> int:
    l = cur = 0
    ans = len(nums) + 1
    for r, x in enumerate(nums):
        cur += x
        while cur >= target:
            ans = min(ans, r - l + 1)
            cur -= nums[l]
            l += 1
    return 0 if ans == len(nums) + 1 else ans
```

> **AI 审查点**：模板 1 漏写 `and seen[ch] >= l` 时，输入 `"abba"` 会让 `l` 从 2 倒退回 1，返回错误答案 3（正解为 2）。
> **适用边界**：数组含**负数**时，“右移增大、左移减小”的单调性被破坏，求“和 ≥ K 最短子数组”需改用 **前缀和 + 单调队列**。

### 第 6 课：前缀和与差分（区间查询 / 修改 `O(1)`）`【核心必学】`

- **前缀和 `pre`**：长度开 **`n + 1`**，令 `pre[0] = 0`，`pre[i+1] = pre[i] + nums[i]`。任意区间 `[l, r]` 和即 `pre[r + 1] - pre[l]`，免去 `l == 0` 特判。
- **二维前缀和**：`S[r2+1][c2+1] - S[r1][c2+1] - S[r2+1][c1] + S[r1][c1]`（容斥原理减两次左上角再补回一次）。
- **差分 `diff`**：对 `10^4` 个区间 `[l, r]` 批量加 `v` 时，仅执行 `diff[l] += v; diff[r + 1] -= v`，最后统一求前缀和还原。

```python
# 1) 前缀和 + 哈希表：和为 k 的连续子数组个数（支持负数！O(n)）
def subarray_sum(nums: list[int], k: int) -> int:
    cnt: dict[int, int] = {0: 1}  # 空前缀出现 1 次
    pre = ans = 0
    for x in nums:
        pre += x
        ans += cnt.get(pre - k, 0)
        cnt[pre] = cnt.get(pre, 0) + 1
    return ans

# 2) 一维差分数组：批量区间加法（m 次更新 + 1 次还原，O(n + m)）
def range_add(n: int, updates: list[tuple[int, int, int]]) -> list[int]:
    diff = [0] * (n + 1)
    for l, r, val in updates:  # 闭区间 [l, r]
        diff[l] += val
        if r + 1 < n:
            diff[r + 1] -= val
    ans = [0] * n
    cur = 0
    for i in range(n):
        cur += diff[i]
        ans[i] = cur
    return ans
```

<details>
<summary>深度追问：如果同时存在“高频单点修改”和“高频区间求和”，前缀和还适用吗？</summary>
不适用（每次修改需重算后续 `O(n)`），应升级为 **树状数组（Fenwick Tree）** 或 **线段树**（查询与修改均为 `O(log n)`）。
</details>

### 第 7 课：链表（指针操作与虚拟头节点）`【核心必学】`

可能改动头节点的链表题（删除、反转、合并、交换），统一新建 **`dummy = ListNode(0, head)`** 虚拟头节点，返回 `dummy.next`，消除头节点空指针特判。

```text
反转步骤:
prev=None, cur=1 -> 2 -> 3
① nxt = cur.next   (暂存 2，防断链)
② cur.next = prev  (1 指向 None)
③ prev, cur = cur, nxt

Floyd 找入环点推导：快指针走 2x，慢指针走 x，相遇后从 head 与相遇点同步每次走 1 步，必然在入环点相遇。
```

```python
class ListNode:
    def __init__(self, val: int = 0, next=None):
        self.val = val
        self.next = next

def reverse_list(head: ListNode | None) -> ListNode | None:
    prev, cur = None, head
    while cur:
        nxt = cur.next
        cur.next = prev
        prev, cur = cur, nxt
    return prev

# Floyd 判环 + 返回入环节点（O(n) 时间，O(1) 空间）
def detect_cycle(head: ListNode | None) -> ListNode | None:
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            p = head
            while p is not slow:
                p = p.next
                slow = slow.next
            return p
    return None

# 删除倒数第 n 个节点（dummy 消除删头节点特判）
def remove_nth_from_end(head: ListNode | None, n: int) -> ListNode | None:
    dummy = ListNode(0, head)
    fast = slow = dummy
    for _ in range(n):
        if fast.next is None:
            return head
        fast = fast.next
    while fast.next:
        fast = fast.next
        slow = slow.next
    slow.next = slow.next.next
    return dummy.next
```

<details>
<summary>深度追问：LRU 缓存淘汰算法底层由哪两种结构组合而成？</summary>
<strong>哈希表（`O(1)` 定位节点）+ 双向链表（`O(1)` 移至表头/淘汰表尾）</strong>。
</details>

### 第 8 课：栈、单调栈与单调队列`【核心必学】`

- **栈（LIFO）**：括号匹配、调用栈、表达式求值。括号题不可用计数器替代栈（`([)]` 会绕过计数）。
- **单调栈**：解决“右侧第一个更大/更小元素”、柱状图最大矩形、接雨水。栈内存尚未找到答案的下标，每元素最多入栈与出栈各 1 次，总时间 `O(n)`。
- **单调队列**：解决定长滑动窗口最大值/最小值（如 `deque` 队头维持当前窗口最大值的下标）。

```python
from collections import deque

# 1) 单调栈模板：每个元素右侧第一个严格更大元素（找不到填 -1，O(n)）
def next_greater(nums: list[int]) -> list[int]:
    ans = [-1] * len(nums)
    st: list[int] = []  # 递减单调栈，存放下标
    for i, x in enumerate(nums):
        while st and nums[st[-1]] < x:
            idx = st.pop()
            ans[idx] = x
        st.append(i)
    return ans

# 2) 单调队列模板：滑动窗口最大值（O(n)）
def max_sliding_window(nums: list[int], k: int) -> list[int]:
    dq: deque[int] = deque()  # 存放下标，对应值严格递减
    res: list[int] = []
    for r, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()
        dq.append(r)
        if dq[0] <= r - k:    # 队头下标已滑出窗口左边界
            dq.popleft()
        if r >= k - 1:
            res.append(nums[dq[0]])
    return res
```

## 阶段二：二分、树、堆与图（第 9–17 课）

### 第 9 课：二分查找——统一闭区间模板与二分答案`【核心必学】`

死循环与 ±1 误差几乎都源于开闭区间不自洽。统一采用 **左闭右闭 `[l, r]`** 不变量：`l - 1` 左侧均 `< target`，`r + 1` 右侧均 `>= target`。

```python
def lower_bound(nums: list[int], target: int) -> int:
    l, r = 0, len(nums) - 1
    while l <= r:
        mid = l + (r - l) // 2   # 避免 C++/Java/Go 中 (l + r) 整数溢出
        if nums[mid] >= target:
            r = mid - 1
        else:
            l = mid + 1
    return l  # 第一个 >= target 的下标；若全小于则返回 len(nums)

# 复用 lower_bound 推导其他边界（零额外易错代码）：
# 第一个 > target  == lower_bound(nums, target + 1)（仅整数）
# 最后一个 <= target == lower_bound(nums, target + 1) - 1

# 二分答案模板：在 k 段内切分数组，使各段和的最大值最小
def split_array_min_max(nums: list[int], k: int) -> int:
    def can_split(limit: int) -> bool:
        parts, cur = 1, 0
        for x in nums:
            if cur + x > limit:
                parts += 1
                cur = x
            else:
                cur += x
        return parts <= k

    lo, hi = max(nums), sum(nums)
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if can_split(mid):
            hi = mid - 1
        else:
            lo = mid + 1
    return lo
```

**二分答案适用信号**：出现 **“最大值最小化” / “最小值最大化”** 且可行性判定函数 `check(mid)` 呈单调布尔分布（`FFFF...TTTT` 或 `TTTT...FFFF`）。

### 第 10 课：排序算法工程选型对照`【核心必学】`

| 算法 | 平均时间 | 最坏时间 | 额外空间 | 稳定性 | 工程用途 |
| --- | --- | --- | --- | --- | --- |
| 归并排序 | `O(n log n)` | `O(n log n)` | `O(n)` | 稳定 | 外部排序、逆序对统计 |
| 快速排序 | `O(n log n)` | `O(n²)`（随机枢轴避免） | `O(log n)` 栈 | 不稳定 | 内存原址排序、Quickselect 求第 K 大 |
| 堆排序 | `O(n log n)` | `O(n log n)` | `O(1)` | 不稳定 | 最坏时间兜底（Introsort 组件） |
| 计数/基数排序 | `O(n + U)` | `O(n + U)` | `O(U)` | 稳定 | 值域很小的整数/定长键 |
| Timsort | `O(n log n)` | `O(n log n)` | `O(n)` | 稳定 | Python `sort()`、Java 对象排序内置 |

**稳定性含义**：相等元素排序后保持原有相对次序（例如先按价格升序、再按销量降序时，同销量商品依然维持价格升序）。归并排序分治结构清晰，常用来顺带统计**逆序对**：合并左右有序段时，每当右半元素 `R[j] < L[i]`，即产生 `len(L) - i` 个逆序对。业务中优先直接调标准库排序。

### 第 11 课：递归三要素、记忆化与防爆栈`【核心必学】`

设计递归仅关注三点：① 函数契约（输入与返回含义）；② Base Case 终止条件；③ 本层逻辑与规模缩减。

```python
from functools import lru_cache

# 记忆化搜索把重叠子问题从 O(2^n) 压到 O(n)
@lru_cache(maxsize=None)
def climb_stairs(n: int) -> int:
    if n <= 2:
        return n
    return climb_stairs(n - 1) + climb_stairs(n - 2)

# 深树防爆栈：用显式迭代栈完成中序遍历
def inorder_iter(root) -> list[int]:
    ans, st, cur = [], [], root
    while cur or st:
        while cur:
            st.append(cur)
            cur = cur.left
        cur = st.pop()
        ans.append(cur.val)
        cur = cur.right
    return ans
```

> **栈溢出红线**：Python 默认递归深度限制约 `1000`；退化为长链的树或图（`N = 10^5`）递归会触发 `RecursionError`。生产环境遇到深层图/树遍历应改为**显式迭代栈或 BFS 队列**。
> **尾递归提示**：CPython 与标准 JVM 默认不执行通用尾调用消除。

### 第 12 课：二叉树遍历（DFS 前/中/后序 + BFS 层序）`【核心必学】`

- **前序（根-左-右）**：序列化、自顶向下传递路径状态；
- **中序（左-根-右）**：二叉搜索树（BST）上产生严格升序序列；
- **后序（左-右-根）**：自底向上汇总子树结果（树高、直径、LCA 最近公共祖先）；
- **BFS 层序（队列）**：按层输出、最短路径层数。

```python
from collections import deque

def level_order(root) -> list[list[int]]:
    if not root:
        return []
    q, res = deque([root]), []
    while q:
        level = []
        for _ in range(len(q)):  # 锁定本层节点数
            node = q.popleft()
            level.append(node.val)
            if node.left: q.append(node.left)
            if node.right: q.append(node.right)
        res.append(level)
    return res

# 后序经典：最近公共祖先 LCA（O(n)）
def lowest_common_ancestor(root, p, q):
    if not root or root is p or root is q:
        return root
    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)
    if left and right:
        return root
    return left or right
```

### 第 13 课：堆 / 优先队列（Top-K 与流式数据）`【核心必学】`

从 `10^8` 条记录中求 **Top 100 最大值**，无需全量排序（`O(n log n)`），维护容量为 `K` 的**小顶堆**即可，时间 `O(n log k)`、空间 `O(k)`。

```python
import heapq

def top_k_largest(nums: list[int], k: int) -> list[int]:
    if k <= 0:
        return []
    heap: list[int] = []
    for x in nums:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)  # 踢出当前第 K 大的最小值
    return sorted(heap, reverse=True)

# 对顶双堆：动态数据流中位数（add O(log n), find O(1)）
class MedianFinder:
    def __init__(self):
        self.small: list[int] = []  # 左半大顶堆（存相反数）
        self.large: list[int] = []  # 右半小顶堆

    def add_num(self, num: int) -> None:
        heapq.heappush(self.small, -num)
        heapq.heappush(self.large, -heapq.heappop(self.small))
        if len(self.large) > len(self.small):
            heapq.heappush(self.small, -heapq.heappop(self.large))

    def find_median(self) -> float:
        if len(self.small) > len(self.large):
            return float(-self.small[0])
        return (-self.small[0] + self.large[0]) / 2.0
```

Python `heapq` **仅提供小顶堆**。**易错点**：往堆里塞 `(priority, node_obj)` 时，若优先级相等会尝试比较两个 `node_obj` 触发 `TypeError`；可改为 `(priority, tie_breaker_seq, node_obj)`。

### 第 14 课：回溯算法（带状态撤销的枚举）`【核心必学】`

> **大白话类比**：回溯就是**走迷宫**——选一条岔路走下去并做记号；走到死胡同就退回上一个路口**擦掉记号（撤销状态）**，再换下一条岔路试。

```text
子集/组合去重决策树（先排序 [1, 1, 2]）：
  同层跳过 nums[i] == nums[i - 1]（防止重复分支）
  跨层可选（start = i + 1 允许下一层继续选第二个 1）
```

```python
# 全排列模板（含拷贝快照与撤销回退）
def permute(nums: list[int]) -> list[list[int]]:
    ans: list[list[int]] = []
    used = [False] * len(nums)
    path: list[int] = []

    def dfs():
        if len(path) == len(nums):
            ans.append(path.copy())  # 拷贝快照，否则结果全为空列表！
            return
        for i, x in enumerate(nums):
            if used[i]:
                continue
            used[i] = True
            path.append(x)
            dfs()
            path.pop()
            used[i] = False

    dfs()
    return ans

# 含重复元素的组合总和去重模板
def combination_sum2(candidates: list[int], target: int) -> list[list[int]]:
    candidates.sort()
    ans: list[list[int]] = []
    path: list[int] = []

    def dfs(start: int, rem: int):
        if rem == 0:
            ans.append(path.copy())
            return
        for i in range(start, len(candidates)):
            x = candidates[i]
            if x > rem:
                break  # 已排序，后续更大直接剪枝
            if i > start and x == candidates[i - 1]:
                continue  # 同层去重
            path.append(x)
            dfs(i + 1, rem - x)
            path.pop()

    dfs(0, target)
    return ans
```

### 第 15 课：贪心思想（验证反例再下手）`【核心必学】`

贪心每步选择当前局部最优。**反例验证习惯**：硬币面值 `[1, 3, 4]` 凑 `6`，贪心选 `4 + 1 + 1`（3 枚），而最优解是 `3 + 3`（2 枚），故通用找零问题须用 DP。能通过**交换论证**（交换局部选择不会变差）证明的问题方可放心贪心。

```python
# 1) 最多不重叠区间数（按右端点升序排，留给后续最大空间）
def max_non_overlapping(intervals: list[list[int]]) -> int:
    intervals.sort(key=lambda x: x[1])
    cnt = 0
    end = float("-inf")
    for s, e in intervals:
        if s >= end:
            cnt += 1
            end = e
    return cnt

# 2) 合并重叠区间（按左端点升序排）
def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    intervals.sort(key=lambda x: x[0])
    merged: list[list[int]] = []
    for s, e in intervals:
        if not merged or s > merged[-1][1]:
            merged.append([s, e])
        else:
            merged[-1][1] = max(merged[-1][1], e)
    return merged
```

### 第 16 课：图论基础（BFS / 拓扑排序 / 并查集 / Dijkstra）`【进阶精通】`

| 图表示法 | 空间复杂度 | 适合场景 |
| --- | --- | --- |
| 邻接表（`list[list[...]]`） | `O(V + E)` | 绝大多数工程稀疏图（推荐默认） |
| 邻接矩阵（`V × V`） | `O(V²)` | 稠密图、`V <= 500` 的 Floyd |

```python
from collections import deque
import heapq

# 1) Kahn 拓扑排序（同时检测 DAG 是否有环）
def topo_sort(n: int, edges: list[tuple[int, int]]) -> list[int]:
    adj = [[] for _ in range(n)]
    indeg = [0] * n
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    order: list[int] = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == n else []  # 长度 < n 表示存在循环依赖

# 2) 并查集（路径压缩 + 按大小合并，均摊接近 O(1)）
class UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]  # 路径压缩
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        return True

# 3) Dijkstra 非负权单源最短路（O((V + E) log V)）
def dijkstra(n: int, edges: list[tuple[int, int, int]], src: int) -> list[int]:
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    INF = 10**18
    dist = [INF] * n
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue  # 跳过已被更短路覆盖的过期堆项
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist
```

**最短路选型**：无权图用 **BFS**；非负权图用 **Dijkstra + 小顶堆**；含负权边用 **Bellman-Ford**（可检测负权环）。

### 第 17 课：字典树（Trie）与布隆过滤器`【进阶精通】`

- **Trie（前缀树）**：按字符逐层分叉，适合搜索词联想与敏感词前缀匹配（插入/查询复杂度 `O(L)`，`L` 为词长）。
- **布隆过滤器（Bloom Filter）**：用位数组 + 多个哈希函数低内存挡住缓存穿透。
  - **判定性质**：返回“不存在”则 **100% 不存在**；返回“存在”存在可配置误判率（需回源二次确认）；标准版**不支持删除**（需删除改用计数布隆或布谷鸟过滤器）。
  - **经验容量**：误判率目标 `1%` 时，约需每元素 **`9.6 bit`** 与 `7` 个哈希函数。

```python
class Trie:
    def __init__(self):
        self.root: dict = {}

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["#"] = True  # 完整词结束标记

    def search(self, word: str) -> bool:
        node = self._find(word)
        return bool(node and "#" in node)

    def starts_with(self, prefix: str) -> bool:
        return self._find(prefix) is not None

    def _find(self, s: str) -> dict | None:
        node = self.root
        for ch in s:
            if ch not in node:
                return None
            node = node[ch]
        return node
```

## 阶段三：动态规划 DP 五步法（第 18–21 课）

### 第 18 课：DP 五步拆解法`【核心必学】`

动态规划用于解决具有**重叠子问题**与**最优子结构**的问题。固定按五步推进：
1. 精确定义 `dp[i]`（或 `dp[i][j]`）含义；
2. 推导状态转移方程（聚焦最后一步的决策选项）；
3. 初始化 Base Case（`dp[0]`、`dp[1]`）；
4. 确定遍历顺序（保证计算当前状态时其依赖项已就绪）；
5. 手推 4 格验证边界。

| 写法 | 优势 | 劣势 | 建议 |
| --- | --- | --- | --- |
| 记忆化搜索（自顶向下） | 思路贴合直觉、只算可达状态 | 递归栈有开销 | 复杂状态转移先用它跑通 |
| 递推填表（自底向上） | 无栈溢出、易做空间滚动压缩 | 需严密设计遍历顺序 | 面试定稿与大 `N` 生产实现 |

### 第 19 课：线性 DP 经典（打家劫舍 / 最大子数组和 / 股票状态机）`【核心必学】`

```python
# 1) 打家劫舍（O(n) 时间，O(1) 空间）
def rob(nums: list[int]) -> int:
    prev2 = prev1 = 0
    for x in nums:
        prev2, prev1 = prev1, max(prev1, prev2 + x)
    return prev1

# 2) 最大子数组和（Kadane 算法）
def max_subarray(nums: list[int]) -> int:
    cur = best = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)  # 前序累计若为负则直接抛弃从 x 重启
        best = max(best, cur)
    return best

# 3) 买卖股票（不限次数，含状态机 DP 思想）
def max_profit_multi(prices: list[int]) -> int:
    hold, cash = -prices[0], 0
    for p in prices[1:]:
        hold, cash = max(hold, cash - p), max(cash, hold + p)
    return cash
```

若房屋连成环形，拆解为 `max(rob(nums[:-1]), rob(nums[1:]))`（单元素单独特判）。

### 第 20 课：背包问题核心（0-1 背包 vs 完全背包）`【进阶精通】`

```python
# 0-1 背包（每件最多选 1 次）：容量 j 倒序遍历防重复选取！
def knapsack_01(weights: list[int], values: list[int], cap: int) -> int:
    dp = [0] * (cap + 1)
    for w, v in zip(weights, values):
        for j in range(cap, w - 1, -1):
            dp[j] = max(dp[j], dp[j - w] + v)
    return dp[cap]

# 完全背包（每件无限次选）：容量 j 正序遍历允许叠加！
def coin_change_min(coins: list[int], amount: int) -> int:
    INF = amount + 1
    dp = [INF] * (amount + 1)
    dp[0] = 0
    for c in coins:
        for j in range(c, amount + 1):
            dp[j] = min(dp[j], dp[j - c] + 1)
    return -1 if dp[amount] == INF else dp[amount]
```

#### 一维背包遍历顺序速查表（写错即多选或漏解）

| 背包类型 | 外层循环 | 内层容量循环 | 语义 |
| --- | --- | --- | --- |
| 0-1 背包 | 物品 | **倒序** `cap → w` | 每件最多选 1 次 |
| 完全背包（最值/组合数） | 物品 | **正序** `w → cap` | 每件可无限选，不计顺序 |
| 完全背包（排列数） | **容量正序** | 内层物品 | 计顺序（如 `[1,2]` ≠ `[2,1]`） |

### 第 21 课：双序列 DP 与 LIS（编辑距离 / 最长递增子序列）`【进阶精通】`

> **大白话直觉**：① **LIS（最长递增子序列）**＝在一排高矮不一的积木里挑出尽量多的积木，保持从左到右越来越高（不要求紧挨着）；② **编辑距离**＝把单词 A 改写成单词 B，最少要做几次「增 / 删 / 改」字母，是拼写纠错和代码 diff 的底层原理。

```python
from bisect import bisect_left

# 1) LIS（最长严格递增子序列）：贪心尾数组 + 二分优化至 O(n log n)
def length_of_lis(nums: list[int]) -> int:
    tails: list[int] = []
    for x in nums:
        idx = bisect_left(tails, x)  # 若求非严格递增改用 bisect_right
        if idx == len(tails):
            tails.append(x)
        else:
            tails[idx] = x
    return len(tails)

# 2) 编辑距离（Levenshtein Distance，O(m * n)）
def min_edit_distance(a: str, b: str) -> int:
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1): dp[i][0] = i
    for j in range(n + 1): dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(
                    dp[i - 1][j],      # 删除 a[i-1]
                    dp[i][j - 1],      # 插入 b[j-1]
                    dp[i - 1][j - 1],  # 替换
                )
    return dp[m][n]
```

## 阶段四：AI 时代刷题与工程实战检验（第 22–24 课）

### 第 22 课：审查 AI 算法代码的 5 个检查点`【核心必学】`

| 检查维度 | AI 常见慢/错代码 | 正确修复 |
| --- | --- | --- |
| 成员查询 | `for x in a: if x in b_list:` (`O(n·m)`) | `b_set = set(b_list)` (`O(n+m)`) |
| 字符串循环拼接 | `s = ""; for w in words: s += w` (`O(n²)`) | `"".join(words)` (`O(n)`) |
| 二维数组初始化 | `dp = [[0] * 3] * 3`（改一格三行联动） | `dp = [[0] * 3 for _ in range(3)]` |
| 队列头部弹出 | `q.pop(0)` (`O(n)` 每次) | `deque.popleft()` (`O(1)`) |
| 极端边界/精度 | 漏空 `[]`、单元素、`float` 算钱 | 前置卫语句 + 金额用整数分/`Decimal` |

其余必查：C++/Java/Go 大数乘加防 `int` 溢出（用 `long`/`i64` 或 `l + (r - l) / 2`）；长链树/图递归深度超 `1000` 改为显式迭代栈或 BFS。

### 第 23 课：高效刷题路线（专题化三遍法）`【求职考证】`

按母题专题成组训练（如滑动窗口 6 题、二分 6 题、单调栈 4 题、树与 BFS 8 题、DP 10 题），每题三遍：
1. 第 1 遍：独立思考 15 分钟无果则读题解思路，关掉题解独立复写；
2. 第 2 遍：3 天后无提示手写并口述时空复杂度与核心不变量；
3. 第 3 遍：考前快速复盘母题模板与易错边界（如 `seen[ch] >= l`、背包倒正序）。

### 第 24 课：手撕白板 5 步沟通模板`【求职考证】`

1. **确认输入约束**（规模、重复值、负数、空输入、是否可改原数组、返回值要求）；
2. **陈述暴力保底**（标出时间与空间复杂度）；
3. **推导优化方案**（明确数据结构、不变量及优化后复杂度）；
4. **编码并注意命名与边界卫语句**（避免单字母满天飞）；
5. **Dry Run 自测**：用 1 个正常样例 + 1 个空/极端边界逐行表格化追踪变量值验证。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：题型信号词 → 算法套路速查表

| 题干特征 | 优先联想 |
| --- | --- |
| 连续子数组/子串 + 最长/最短 | 滑动窗口 / 前缀和 + 哈希 |
| 滑动窗口最值 | 单调队列（`deque`） |
| 有序数组 / 最小化最大值 | 二分查找 / 二分答案 |
| 第 K 大 / Top-K / 动态中位数 | 堆（优先队列） |
| 右侧/左侧第一个更大/更小 | 单调栈 |
| 所有组合/排列/路径 | 回溯 DFS（剪枝 + 拷贝快照） |
| 无权图最少步数 | BFS |
| 非负权图最短路 | Dijkstra + 小顶堆 |
| 依赖顺序 / 环检测 | 拓扑排序（Kahn） |
| 动态连通性 / 合并集合 | 并查集（Union-Find） |
| 最值 / 方案数 + 重叠子问题 | 动态规划 DP |

#### 附录 B：常用容器复杂度对照表

| 操作 | 数组 / `list` | 哈希表 / `dict` | 双端队列 `deque` | 堆 `heapq` |
| --- | :---: | :---: | :---: | :---: |
| 下标访问 / 查顶 | `O(1)` | — | — | 堆顶 `O(1)` |
| 查元素是否存在 | `O(n)` | 均摊 `O(1)` | `O(n)` | `O(n)` |
| 尾部增删 | 均摊 `O(1)` | — | `O(1)` | 插入 `O(log n)` |
| 头部增删 | `O(n)` | — | `O(1)` | 弹顶 `O(log n)` |

#### 附录 C：最小随机对拍脚本模板（验证高效实现正确性）

```python
import random

def stress_test(fast_fn, brute_fn, trials: int = 500) -> None:
    for t in range(trials):
        arr = [random.randint(-20, 20) for _ in range(random.randint(0, 15))]
        got = fast_fn(arr.copy())
        exp = brute_fn(arr.copy())
        if got != exp:
            print(f"第 {t} 组反例: arr={arr}, got={got}, expected={exp}")
            return
    print(f"通过 {trials} 组随机对拍（仅辅助排错，仍需手补极端边界）")
```

#### R3 定向补强 · dsa-algorithms-course

##### 反适用边界：什么时候不要用
数据很小且一眼能读完，改用内置排序/搜索与清楚实现，不必写平衡树或复杂分治；库函数常数、缓存和并行常比重写更可靠。大 O 只描述增长，不保证小 n 快，也不能忽略内存、稳定性和最坏情况。哈希表查找平均 O(1) 不等于安全抗碰撞，不能用用户输入构造无界表键；不要为面试背模板却说不清交换不变量和边界。图算法使用错误权重、负边或有向无向假设，结果比线性扫描还错。

##### 最小实践闭环：带不变量与预算的查找
选“流式数据保留最近 K 个高分记录”，先写需求与规模，再比较排序、堆与全量存储的内存/时间；实现一个堆版本，并给空、重复、早停、阈值相等四案例。用随机小规模对拍参考实现，记录每次重要循环结束时的不变量；逐渐放大到内存边界，分辨 CPU、分配与 I/O 瓶颈。完成证据包括 API、复杂度推导、最坏输入、对拍种子、时间/内存曲线、库实现对照、错误与回滚；若内置结构足够，将重写标为学习实验，不替换生产。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. **先暴力与边界，再优化**：纸笔推演 4–5 个元素锁定不变量，补齐空输入、单元素、重复、负数、越界用例。
2. **用数据规模定方案**：`n <= 1,000` 可读性优先；`n >= 100,000` 排查 `O(n²)` 并改用哈希/双指针/二分/堆。
3. **二分与 DP 守住不变量**：二分统一左闭右闭 `[l, r]` 与 `l + (r - l) // 2`；DP 严格按五步法定义状态与顺序。

### 二、常见问题排查顺序
1. 超时（TLE）→ 代入最大 `N` 检查隐式循环（`in list`、`pop(0)`、无记忆化递归）；
2. 死循环 / 越界 → 复核二分闭区间更新（`mid ± 1`）与滑窗 `seen[ch] >= l`；
3. 答案全空或联动修改 → 检查回溯 `path.copy()` 与二维数组浅拷贝初始化。

### 三、随身工具箱
- **VisuAlgo**：逐步动画演示树、堆、Dijkstra、并查集与排序
- **Python Tutor**：逐帧可视化递归调用栈与指针引用
- **随机对拍脚本**：用小规模暴力解法验证 AI 给出的高效算法

> **组合口诀**：问清规模与约束 → 选容器定复杂度 → 写完用小数据暴力对拍 + 极端边界验证。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`DP`** | DisplayPort | 显示接口：台式机显卡常用高清视频口，高刷新率屏首选 |
| **`OOM`** | Out Of Memory | 内存溢出：程序吃光内存被系统强杀 |
| **`LRU`** | Least Recently Used | 最近最少使用缓存淘汰策略 |
| **`JVM`** | Java Virtual Machine | Java 虚拟机：把字节码翻译给不同系统运行 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`GC`** | Garbage Collection | 垃圾回收：自动清理无用内存，太频繁会卡顿 |
| **`CPU`** | Central Processing Unit | 中央处理器（电脑大脑），负责跑程序、做计算和调度任务 |


### 精通级毕业验收项目与交付标准（数据结构与算法思维：AI 时代笔试与性能判断力）

- **综合实战任务**：针对 2–3 类典型问题写出时间/空间复杂度分析、边界测试用例与备选方案权衡。核心检验术语：`DP`、`OOM`、`LRU`、`JVM`。
- **安全与边界红线**：先写暴力正确解对照校验，再做针对性优化。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 不背模板也能画清状态转移/数据流并处理空输入、重复与规模极限 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只会背单一最优解，条件一变（内存受限/需稳定排序）就卡壳 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
