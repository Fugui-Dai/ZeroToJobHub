## 阶段 10：数据结构、算法与精选刷题（第 56～58 课）

> **阶段导读**：很多零基础同学一听“算法”就吓腿软。其实**非大厂算法岗，后端初/中级面试考的题非常集中！** 这 3 课帮你建立足够用的直觉、手撕通关 **Redis 灵魂题 LRU 缓存**，并给你一份**不浪费时间的 55 题精选清单**。

---

### 第 56 课：面试够用的数据结构与复杂度直觉

> **🎯 本课目标**：30 分钟看懂面试里天天说的 `O(1)`、`O(log n)`、`O(n)`，以及 7 种基础数据结构的长相与快慢。
> **⏱ 预计耗时**：40 分钟 ｜ **📍 阶段**：阶段 10 ｜ **🔑 核心词**：时间/空间复杂度、大 O、数组、链表、栈、队列、哈希表、树、堆

#### 1. 大白话理解“大 O 复杂度”（数据放大 100 倍，耗时涨多少？）

| 复杂度 | 生活比喻 | `n = 100万` 时大概算几次 | 常见代表 |
| :--- | :--- | :--- | :--- |
| **`O(1)`** | 伸手拿固定编号柜子 | **1 次** | 数组按索引读、哈希表查 Key、Redis `GET` |
| **`O(log n)`** | 翻字典每次砍掉一半 | **~20 次** | 二分查找、B+树、跳表 `ZRANGE` |
| **`O(n)`** | 从第 1 页翻到最后 | **100 万次** | 遍历数组、Redis `KEYS *`（危！） |
| **`O(n log n)`** | 高效洗牌排序 | ~2000 万次 | 快速排序、归并排序 |
| **`O(n²)`** | 两个人互相两两握手 | **1 万亿次（直接超时！）** | 双重 `for` 循环暴力对比 |

#### 2. 7 大基础结构速查卡

| 结构 | 长相/规矩 | 强项 | 弱项 | 在哪见过 |
| :--- | :--- | :--- | :--- | :--- |
| **数组** | 连续排好的储物格 | 按下标秒查 `O(1)` | 中间插删要整体搬家 `O(n)` | 列表基础 |
| **链表** | 手拉手连成串，不用连续内存 | 已知节点时插删 `O(1)` | 按第 k 个查要从头走 `O(n)` | 双向链表（LRU 核心！） |
| **栈 Stack** | 叠盘子：**后进先出 LIFO** | 撤销操作、括号匹配、递归 | 只能动顶部 | 浏览器后退、函数调用栈 |
| **队列 Queue** | 买奶茶：**先进先出 FIFO** | 排队、广度优先搜索 BFS | 只能两头动 | Redis `List`、MQ |
| **哈希表** | 按名字哈希直达格子 | 增删查几乎全是 `O(1)` | 无序、不支持范围查询 | Redis `Dict`、LRU |
| **二叉树** | 每个节点最多分左右 2 叉 | 分治、层次清晰 | 退化成一条线就变慢了 | 二叉搜索树、红黑树 |
| **堆 Heap** | 父母永远比孩子大/小 | `O(1)` 秒拿最大/最小值 | 查中间某个数慢 | **Top K 热词榜、定时器队列** |

#### 3. 验收练习与自测题

- **🎯 验收标准**：判断“在 100 万长度的已排序数组里用二分查找找一个数”大约需要比较多少次？

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：`log₂(1,000,000) ≈ 20 次`！这就是 `O(log n)` 的恐怖威力。

</details>

---

### 第 57 课：高频解题套路 + 亲手写通 LRU 缓存（力扣 146 题！）

> **🎯 本课目标**：掌握 5 大万金油刷题套路，并**亲手实现大厂后端面试出镜率最高的题——`LRU 缓存`**（把 **哈希表 + 双向链表** 完美合体，直接呼应第 40 课 Redis 淘汰原理！）。
> **⏱ 预计耗时**：55 分钟 ｜ **📍 阶段**：阶段 10 ｜ **🔑 核心词**：双指针、滑动窗口、哈希表、LRU、双向链表、虚拟头尾节点

#### 1. 万金油 5 大套路（遇到题先往这 5 个抽屉里套！）

1. **哈希表换时间**：想快速判断“之前见没见过 X？”（如两数之和）→ 空间换时间，把 `O(n²)` 降到 `O(n)`！
2. **双指针**：快慢指针（找链表中点/判环）、左右对撞指针（有序数组求和/翻转）。
3. **滑动窗口**：连续子数组/子串的最短/最长问题（右指针扩窗口，左指针缩窗口）。
4. **二分查找**：只要答案有**单调有序性**，直接砍半（记住防溢出写 `mid = left + (right - left) / 2`！）。
5. **DFS/BFS + 动态规划入门**：树和图遍历、爬楼梯/打家劫舍/背包基础思想。

#### 2. 灵魂手撕题：实现 `LRU Cache`（`get` 与 `put` 必须都是 `O(1)`！）

**思路秒懂**：
- 光用 **哈希表**：查找 `O(1)`，但**分不清谁最久没用**！
- 光用 **双向链表**：按最近使用顺序排好（头=最新，尾=最老，搬到头部 `O(1)`），但**按 Key 找节点要扫 `O(n)`**！
- **合体 = `哈希表 (key -> 链表节点) + 双向链表`**：
  - `get(key)`：表里没有回 `-1`；有就**摘下节点插到头部**并返回值；
  - `put(key, val)`：已存在就改值并挪到头部；不存在就新建插到头部——**如果超容量了，把尾部节点（最老的）摘掉并从哈希表删掉！**
  - *(神技：加两个假节点 **`head` 和 `tail`（哨兵节点）**，彻底省掉一堆讨厌的 `if null` 边界判断！)*

```java
// 【Java - 经典手写双向链表 + HashMap（面试官最想看的纯手写版！）】
import java.util.HashMap;
import java.util.Map;

class LRUCache {
    static class Node {
        int key, val;
        Node prev, next;
        Node(int k, int v) { key = k; val = v; }
    }
    private final int cap;
    private final Map<Integer, Node> map = new HashMap<>();
    private final Node head = new Node(0, 0);
    private final Node tail = new Node(0, 0);

    public LRUCache(int capacity) {
        this.cap = capacity;
        head.next = tail;
        tail.prev = head;
    }
    public int get(int key) {
        Node n = map.get(key);
        if (n == null) return -1;
        remove(n);
        addFirst(n);
        return n.val;
    }
    public void put(int key, int value) {
        if (map.containsKey(key)) {
            Node n = map.get(key);
            n.val = value;
            remove(n);
            addFirst(n);
            return;
        }
        if (map.size() == cap) {
            Node oldest = tail.prev;
            remove(oldest);
            map.remove(oldest.key);
        }
        Node fresh = new Node(key, value);
        map.put(key, fresh);
        addFirst(fresh);
    }
    private void remove(Node n) {
        n.prev.next = n.next;
        n.next.prev = n.prev;
    }
    private void addFirst(Node n) {
        n.next = head.next;
        n.prev = head;
        head.next.prev = n;
        head.next = n;
    }
}
```

```go
// 【Go - 纯手写双向链表 + map（也可以直接用标准库 container/list，面试建议会手写！）】
type node struct {
    key, val   int
    prev, next *node
}

type LRUCache struct {
    cap        int
    m          map[int]*node
    head, tail *node
}

func Constructor(capacity int) LRUCache {
    h, t := &node{}, &node{}
    h.next, t.prev = t, h
    return LRUCache{cap: capacity, m: make(map[int]*node), head: h, tail: t}
}

func (c *LRUCache) Get(key int) int {
    n, ok := c.m[key]
    if !ok {
        return -1
    }
    c.remove(n)
    c.addFirst(n)
    return n.val
}

func (c *LRUCache) Put(key, value int) {
    if n, ok := c.m[key]; ok {
        n.val = value
        c.remove(n)
        c.addFirst(n)
        return
    }
    if len(c.m) == c.cap {
        old := c.tail.prev
        c.remove(old)
        delete(c.m, old.key)
    }
    fresh := &node{key: key, val: value}
    c.m[key] = fresh
    c.addFirst(fresh)
}

func (c *LRUCache) remove(n *node) {
    n.prev.next = n.next
    n.next.prev = n.prev
}

func (c *LRUCache) addFirst(n *node) {
    n.next = c.head.next
    n.prev = c.head
    c.head.next.prev = n
    c.head.next = n
}
```

```python
# 【Python - 面试建议手写节点；顺手也知道标准库 OrderedDict 有 move_to_end/popitem】
class Node:
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None

class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.map = {}
        self.head, self.tail = Node(), Node()
        self.head.next, self.tail.prev = self.tail, self.head

    def _remove(self, n: Node):
        n.prev.next, n.next.prev = n.next, n.prev

    def _add_first(self, n: Node):
        n.next, n.prev = self.head.next, self.head
        self.head.next.prev = self.head.next = n

    def get(self, key: int) -> int:
        if key not in self.map:
            return -1
        n = self.map[key]
        self._remove(n)
        self._add_first(n)
        return n.val

    def put(self, key: int, value: int) -> None:
        if key in self.map:
            n = self.map[key]
            n.val = value
            self._remove(n)
            self._add_first(n)
            return
        if len(self.map) == self.cap:
            old = self.tail.prev
            self._remove(old)
            del self.map[old.key]
        fresh = Node(key, value)
        self.map[key] = fresh
        self._add_first(fresh)
```

#### 3. 验收练习与自测题

- **🧪 动手任务**：合上教程去力扣提交 **146. LRU 缓存**，直到全用例绿色通过！
- **🎯 验收标准**：回答“为什么双向链表节点里除了 `val` 还必须存 `key`？”。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：当缓存满时，我们从尾部摘下最老的节点 `old`；为了同时把它从**哈希表 `map`** 中删掉，必须拿到 `old.key`（调用 `map.remove(old.key)`），否则哈希表里会残留内存泄漏！

</details>

---

### 第 58 课：Hot 100 精选 55 题 4 周刷题路线图

> **🎯 本课目标**：不搞题海战术！用 **4 周、55 道最高频题** 稳稳覆盖中小公司到大厂初面 90% 的手撕题面！
> **⏱ 预计耗时**：按 4 周打卡（每天 2 题） ｜ **📍 阶段**：阶段 10 ｜ **🔑 核心词**：LeetCode Hot 100、间隔复习、复杂度分析

#### 1. 4 周精选 55 题清单（题号为力扣官方编号）

| 周次 | 核心题型 | 必刷精选题目（按推荐顺序） |
| :--- | :--- | :--- |
| **第 1 周**（14 题） | 哈希、双指针、滑动窗口、子串 | `1` 两数之和、`49` 字母异位词分组、`128` 最长连续序列、`283` 移动零、`11` 盛最多水的容器、`15` 三数之和、`3` 无重复字符的最长子串、`438` 字母异位词、`560` 和为 K 的子数组、`53` 最大子数组和、`56` 合并区间、`189` 轮转数组、`238` 除自身外乘积、`73` 矩阵置零 |
| **第 2 周**（14 题） | 链表、栈、队列、堆（**含 LRU!**） | `206` 反转链表、`21` 合并两有序链表、`141` 环形链表、`142` 环形链表 II、`160` 相交链表、`234` 回文链表、`19` 删除倒数第 N 个节点、`2` 两数相加、`25` K 个一组翻转链表、**`146` LRU 缓存**、`20` 有效的括号、`155` 最小栈、`215` 第 K 大元素、`347` 前 K 个高频元素 |
| **第 3 周**（14 题） | 二叉树、二分查找 | `94` 中序遍历、`104` 最大深度、`226` 翻转二叉树、`101` 对称二叉树、`102` 层序遍历、`98` 验证二叉搜索树、`230` BST 第 K 小、`236` 最近公共祖先、`543` 二叉树直径、`199` 右视图、`35` 搜索插入位置、`33` 搜索旋转排序数组、`34` 查找首尾位置、`153` 旋转数组最小值 |
| **第 4 周**（13 题） | 回溯、贪心、动态规划基础 | `46` 全排列、`78` 子集、`39` 组合总和、`22` 括号生成、`200` 岛屿数量、`121` 买卖股票最佳时机、`55` 跳跃游戏、`45` 跳跃游戏 II、`70` 爬楼梯、`198` 打家劫舍、`322` 零钱兑换、`300` 最长递增子序列、`1143` 最长公共子序列 |

#### 2. 零基础高效刷题法（别死磕！）

1. **看题 15 分钟没思路立刻看题解**（初学者别浪费 2 小时硬发呆，先“背套路”积累武器库）；
2. **看懂后关掉题解自己默写一遍**，跑通提交；
3. **第 3 天、第 7 天只重刷标记为“不会/半懂”的题**——刷透 55 题胜过盲抄 500 题！
4. 面试写代码时养成：**先口述思路 → 分析时间/空间复杂度 → 写代码 → 手工用边界用例（空数组、单元素、重复元素）走一遍！**
