# -*- coding: utf-8 -*-
import html
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARTS_DIR = os.path.join(BASE_DIR, "parts")
OUT_MD = os.path.join(BASE_DIR, "MySQL零基础到精通完整教程.md")
OUT_HTML = os.path.join(BASE_DIR, "MySQL零基础到精通完整教程.html")

# ---------------------------------------------------------------------------
# Inline SVG diagrams (100% offline, theme-aware via CSS variables)
# + Clean text fallbacks for the standalone Markdown document
# ---------------------------------------------------------------------------

MD_DIAGRAMS = {
    "exec-order": (
        "```text\n"
        "【编写顺序】 SELECT → FROM → WHERE → GROUP BY → HAVING → ORDER BY → LIMIT\n"
        "【执行顺序】 FROM → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT\n"
        "```"
    ),
    "join-venn": (
        "```text\n"
        "INNER JOIN :   (左表 ∩ 右表)        —— 只留两边都匹配的\n"
        "LEFT  JOIN :   [左表全部] + 匹配右表 —— 没匹配到的右表补 NULL\n"
        "RIGHT JOIN :   匹配左表 + [右表全部] —— 没匹配到的左表补 NULL\n"
        "LEFT ... WHERE 右.id IS NULL : [仅左表独有] —— 找“从未下过单的人”\n"
        "```"
    ),
    "bplus-tree": (
        "```text\n"
        "第 1 层 (根节点/页)        [  10  |  50  |  90  ]\n"
        "                          /      |      |      \\\n"
        "第 2 层 (目录页)      [1..9]  [10..49] [50..89] [90..]\n"
        "                       |        |        |        |\n"
        "第 3 层 (叶子页/双向链表) <-> [数据行1..9] <-> [数据行10..49] <-> [数据行50..89] <-> ...\n"
        "```"
    ),
    "replication": (
        "```text\n"
        "写入 → [主库 Source] → 写入 Binlog\n"
        "                           ↓ (网络拉取)\n"
        "                       [从库 Replica I/O 线程] → 写入 Relay Log（中继日志）\n"
        "                                                      ↓ (顺序重放)\n"
        "                                                  [从库 Replica SQL 线程] → 数据同步完成（供只读查询）\n"
        "```"
    ),
}

SVG_DIAGRAMS = {
    "exec-order": r"""
<figure class="diagram-card">
  <figcaption>图解：SQL 编写顺序 vs MySQL 真正执行顺序</figcaption>
  <svg viewBox="0 0 820 205" role="img" aria-label="SQL 编写顺序与执行顺序对比图">
    <defs>
      <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)"/>
      </marker>
      <marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--success)"/>
      </marker>
    </defs>
    <!-- Row 1: Writing order -->
    <text x="16" y="34" font-size="13" font-weight="700" fill="var(--accent-text)">编写顺序（你写给电脑看）</text>
    <g transform="translate(16,46)">
      <rect x="0" y="0" width="90" height="36" rx="8" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
      <text x="45" y="23" text-anchor="middle" font-size="12" font-weight="700" fill="var(--text)">SELECT</text>
      <line x1="92" y1="18" x2="112" y2="18" stroke="var(--accent)" stroke-width="1.8" marker-end="url(#arr-blue)"/>
      <rect x="115" y="0" width="84" height="36" rx="8" fill="var(--surface-2)" stroke="var(--border)" stroke-width="1.5"/>
      <text x="157" y="23" text-anchor="middle" font-size="12" font-weight="600" fill="var(--text)">FROM</text>
      <line x1="201" y1="18" x2="221" y2="18" stroke="var(--accent)" stroke-width="1.8" marker-end="url(#arr-blue)"/>
      <rect x="224" y="0" width="84" height="36" rx="8" fill="var(--surface-2)" stroke="var(--border)" stroke-width="1.5"/>
      <text x="266" y="23" text-anchor="middle" font-size="12" font-weight="600" fill="var(--text)">WHERE</text>
      <line x1="310" y1="18" x2="330" y2="18" stroke="var(--accent)" stroke-width="1.8" marker-end="url(#arr-blue)"/>
      <rect x="333" y="0" width="102" height="36" rx="8" fill="var(--surface-2)" stroke="var(--border)" stroke-width="1.5"/>
      <text x="384" y="23" text-anchor="middle" font-size="12" font-weight="600" fill="var(--text)">GROUP BY</text>
      <line x1="437" y1="18" x2="457" y2="18" stroke="var(--accent)" stroke-width="1.8" marker-end="url(#arr-blue)"/>
      <rect x="460" y="0" width="88" height="36" rx="8" fill="var(--surface-2)" stroke="var(--border)" stroke-width="1.5"/>
      <text x="504" y="23" text-anchor="middle" font-size="12" font-weight="600" fill="var(--text)">HAVING</text>
      <line x1="550" y1="18" x2="570" y2="18" stroke="var(--accent)" stroke-width="1.8" marker-end="url(#arr-blue)"/>
      <rect x="573" y="0" width="102" height="36" rx="8" fill="var(--surface-2)" stroke="var(--border)" stroke-width="1.5"/>
      <text x="624" y="23" text-anchor="middle" font-size="12" font-weight="600" fill="var(--text)">ORDER BY</text>
      <line x1="677" y1="18" x2="697" y2="18" stroke="var(--accent)" stroke-width="1.8" marker-end="url(#arr-blue)"/>
      <rect x="700" y="0" width="84" height="36" rx="8" fill="var(--surface-2)" stroke="var(--border)" stroke-width="1.5"/>
      <text x="742" y="23" text-anchor="middle" font-size="12" font-weight="600" fill="var(--text)">LIMIT</text>
    </g>
    <!-- Row 2: Execution order -->
    <text x="16" y="122" font-size="13" font-weight="700" fill="var(--success)">执行顺序（MySQL 真正干活）</text>
    <g transform="translate(16,134)">
      <rect x="0" y="0" width="76" height="40" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.5"/>
      <text x="38" y="18" text-anchor="middle" font-size="10.5" fill="var(--success)" font-weight="700">1</text>
      <text x="38" y="33" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">FROM</text>
      <line x1="78" y1="20" x2="96" y2="20" stroke="var(--success)" stroke-width="1.8" marker-end="url(#arr-green)"/>
      <rect x="99" y="0" width="78" height="40" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.5"/>
      <text x="138" y="18" text-anchor="middle" font-size="10.5" fill="var(--success)" font-weight="700">2</text>
      <text x="138" y="33" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">WHERE</text>
      <line x1="179" y1="20" x2="197" y2="20" stroke="var(--success)" stroke-width="1.8" marker-end="url(#arr-green)"/>
      <rect x="200" y="0" width="88" height="40" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.5"/>
      <text x="244" y="18" text-anchor="middle" font-size="10.5" fill="var(--success)" font-weight="700">3</text>
      <text x="244" y="33" text-anchor="middle" font-size="11" font-weight="700" fill="var(--text)">GROUP BY</text>
      <line x1="290" y1="20" x2="308" y2="20" stroke="var(--success)" stroke-width="1.8" marker-end="url(#arr-green)"/>
      <rect x="311" y="0" width="78" height="40" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.5"/>
      <text x="350" y="18" text-anchor="middle" font-size="10.5" fill="var(--success)" font-weight="700">4</text>
      <text x="350" y="33" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">HAVING</text>
      <line x1="391" y1="20" x2="409" y2="20" stroke="var(--success)" stroke-width="1.8" marker-end="url(#arr-green)"/>
      <rect x="412" y="0" width="78" height="40" rx="8" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.8"/>
      <text x="451" y="18" text-anchor="middle" font-size="10.5" fill="var(--accent-text)" font-weight="700">5 (起别名)</text>
      <text x="451" y="33" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">SELECT</text>
      <line x1="492" y1="20" x2="510" y2="20" stroke="var(--success)" stroke-width="1.8" marker-end="url(#arr-green)"/>
      <rect x="513" y="0" width="84" height="40" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.5"/>
      <text x="555" y="18" text-anchor="middle" font-size="10.5" fill="var(--success)" font-weight="700">6</text>
      <text x="555" y="33" text-anchor="middle" font-size="11" font-weight="700" fill="var(--text)">DISTINCT</text>
      <line x1="599" y1="20" x2="617" y2="20" stroke="var(--success)" stroke-width="1.8" marker-end="url(#arr-green)"/>
      <rect x="620" y="0" width="86" height="40" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.5"/>
      <text x="663" y="18" text-anchor="middle" font-size="10.5" fill="var(--success)" font-weight="700">7</text>
      <text x="663" y="33" text-anchor="middle" font-size="11" font-weight="700" fill="var(--text)">ORDER BY</text>
      <line x1="708" y1="20" x2="722" y2="20" stroke="var(--success)" stroke-width="1.8" marker-end="url(#arr-green)"/>
      <rect x="724" y="0" width="60" height="40" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.5"/>
      <text x="754" y="18" text-anchor="middle" font-size="10.5" fill="var(--success)" font-weight="700">8</text>
      <text x="754" y="33" text-anchor="middle" font-size="11" font-weight="700" fill="var(--text)">LIMIT</text>
    </g>
    <text x="410" y="196" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">第 5 步 SELECT 才生成别名，所以第 2 步 WHERE 里用不了别名，第 7 步 ORDER BY 里可以！</text>
  </svg>
</figure>
""",
    "join-venn": r"""
<figure class="diagram-card">
  <figcaption>图解：4 种最常见 JOIN 韦恩图（涂色部分 = 最终返回的行）</figcaption>
  <svg viewBox="0 0 800 175" role="img" aria-label="JOIN 集合韦恩图">
    <defs>
      <clipPath id="clip-left-1"><circle cx="68" cy="76" r="44"/></clipPath>
      <clipPath id="clip-left-4"><circle cx="668" cy="76" r="44"/></clipPath>
    </defs>
    <!-- 1. INNER JOIN -->
    <g>
      <circle cx="68" cy="76" r="44" fill="var(--surface-2)" stroke="var(--text-muted)" stroke-width="1.5"/>
      <circle cx="116" cy="76" r="44" fill="var(--surface-2)" stroke="var(--text-muted)" stroke-width="1.5"/>
      <circle cx="116" cy="76" r="44" fill="var(--accent)" fill-opacity="0.72" clip-path="url(#clip-left-1)"/>
      <circle cx="68" cy="76" r="44" fill="none" stroke="var(--text-muted)" stroke-width="1.5"/>
      <circle cx="116" cy="76" r="44" fill="none" stroke="var(--text-muted)" stroke-width="1.5"/>
      <text x="53" y="80" text-anchor="middle" font-size="12" fill="var(--text)">左</text>
      <text x="131" y="80" text-anchor="middle" font-size="12" fill="var(--text)">右</text>
      <text x="92" y="142" text-anchor="middle" font-size="13" font-weight="700" fill="var(--text)">INNER JOIN</text>
      <text x="92" y="160" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">只留两边都对得上的</text>
    </g>
    <!-- 2. LEFT JOIN -->
    <g>
      <circle cx="268" cy="76" r="44" fill="var(--accent)" fill-opacity="0.72" stroke="var(--accent)" stroke-width="1.5"/>
      <circle cx="316" cy="76" r="44" fill="var(--surface-2)" fill-opacity="0.45" stroke="var(--text-muted)" stroke-width="1.5"/>
      <circle cx="268" cy="76" r="44" fill="var(--accent)" fill-opacity="0.72" stroke="var(--text-muted)" stroke-width="1.5"/>
      <circle cx="316" cy="76" r="44" fill="none" stroke="var(--text-muted)" stroke-width="1.5"/>
      <text x="253" y="80" text-anchor="middle" font-size="12" font-weight="700" fill="#fff">左</text>
      <text x="331" y="80" text-anchor="middle" font-size="12" fill="var(--text)">右</text>
      <text x="292" y="142" text-anchor="middle" font-size="13" font-weight="700" fill="var(--text)">LEFT JOIN</text>
      <text x="292" y="160" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">左表全留，缺的补 NULL</text>
    </g>
    <!-- 3. RIGHT JOIN -->
    <g>
      <circle cx="468" cy="76" r="44" fill="var(--surface-2)" stroke="var(--text-muted)" stroke-width="1.5"/>
      <circle cx="516" cy="76" r="44" fill="var(--accent)" fill-opacity="0.72" stroke="var(--text-muted)" stroke-width="1.5"/>
      <circle cx="468" cy="76" r="44" fill="none" stroke="var(--text-muted)" stroke-width="1.5"/>
      <text x="453" y="80" text-anchor="middle" font-size="12" fill="var(--text)">左</text>
      <text x="531" y="80" text-anchor="middle" font-size="12" font-weight="700" fill="#fff">右</text>
      <text x="492" y="142" text-anchor="middle" font-size="13" font-weight="700" fill="var(--text)">RIGHT JOIN</text>
      <text x="492" y="160" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">右表全留，缺的补 NULL</text>
    </g>
    <!-- 4. LEFT Anti-Join -->
    <g>
      <circle cx="668" cy="76" r="44" fill="var(--warn)" fill-opacity="0.75" stroke="var(--text-muted)" stroke-width="1.5"/>
      <circle cx="716" cy="76" r="44" fill="var(--surface)" stroke="var(--text-muted)" stroke-width="1.5"/>
      <circle cx="668" cy="76" r="44" fill="none" stroke="var(--text-muted)" stroke-width="1.5"/>
      <text x="652" y="80" text-anchor="middle" font-size="12" font-weight="700" fill="#fff">仅左</text>
      <text x="731" y="80" text-anchor="middle" font-size="12" fill="var(--text-muted)">右</text>
      <text x="692" y="142" text-anchor="middle" font-size="13" font-weight="700" fill="var(--text)">LEFT ... IS NULL</text>
      <text x="692" y="160" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">找“从未下过单的人”</text>
    </g>
  </svg>
</figure>
""",
    "bplus-tree": r"""
<figure class="diagram-card">
  <figcaption>图解：InnoDB B+ 树 3 层索引结构（约 3 次磁盘 I/O 即可定位千万行）</figcaption>
  <svg viewBox="0 0 800 260" role="img" aria-label="InnoDB B+ 树三层结构示意图">
    <defs>
      <marker id="arr-b" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--text-muted)"/>
      </marker>
      <marker id="arr-leaf" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--success)"/>
      </marker>
    </defs>
    <!-- Labels -->
    <text x="16" y="42" font-size="12" font-weight="700" fill="var(--accent-text)">第 1 层</text>
    <text x="16" y="58" font-size="11" fill="var(--text-muted)">根节点(1页)</text>
    <text x="16" y="122" font-size="12" font-weight="700" fill="var(--accent-text)">第 2 层</text>
    <text x="16" y="138" font-size="11" fill="var(--text-muted)">目录页(仅存键)</text>
    <text x="16" y="205" font-size="12" font-weight="700" fill="var(--success)">第 3 层</text>
    <text x="16" y="221" font-size="11" fill="var(--text-muted)">叶子页(存数据)</text>

    <!-- Root node -->
    <rect x="275" y="22" width="290" height="44" rx="9" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="2"/>
    <line x1="372" y1="22" x2="372" y2="66" stroke="var(--accent)" stroke-width="1.2"/>
    <line x1="468" y1="22" x2="468" y2="66" stroke="var(--accent)" stroke-width="1.2"/>
    <text x="323" y="49" text-anchor="middle" font-size="13" font-weight="700" fill="var(--text)">ID ≥ 1</text>
    <text x="420" y="49" text-anchor="middle" font-size="13" font-weight="700" fill="var(--text)">ID ≥ 1000</text>
    <text x="516" y="49" text-anchor="middle" font-size="13" font-weight="700" fill="var(--text)">ID ≥ 2000</text>

    <!-- Edges Root -> L2 -->
    <line x1="323" y1="66" x2="210" y2="102" stroke="var(--text-muted)" stroke-width="1.5" marker-end="url(#arr-b)"/>
    <line x1="420" y1="66" x2="420" y2="102" stroke="var(--text-muted)" stroke-width="1.5" marker-end="url(#arr-b)"/>
    <line x1="516" y1="66" x2="630" y2="102" stroke="var(--text-muted)" stroke-width="1.5" marker-end="url(#arr-b)"/>

    <!-- L2 nodes -->
    <rect x="130" y="104" width="160" height="40" rx="8" fill="var(--surface-2)" stroke="var(--accent)" stroke-width="1.5"/>
    <text x="210" y="129" text-anchor="middle" font-size="12" font-weight="600" fill="var(--text)">1 | 200 | 500</text>
    <rect x="340" y="104" width="160" height="40" rx="8" fill="var(--surface-2)" stroke="var(--accent)" stroke-width="1.5"/>
    <text x="420" y="129" text-anchor="middle" font-size="12" font-weight="600" fill="var(--text)">1000 | 1400 | 1700</text>
    <rect x="550" y="104" width="160" height="40" rx="8" fill="var(--surface-2)" stroke="var(--accent)" stroke-width="1.5"/>
    <text x="630" y="129" text-anchor="middle" font-size="12" font-weight="600" fill="var(--text)">2000 | 2500 | 3000</text>

    <!-- Edges L2 -> L3 -->
    <line x1="175" y1="144" x2="155" y2="180" stroke="var(--text-muted)" stroke-width="1.5" marker-end="url(#arr-b)"/>
    <line x1="245" y1="144" x2="310" y2="180" stroke="var(--text-muted)" stroke-width="1.5" marker-end="url(#arr-b)"/>
    <line x1="420" y1="144" x2="465" y2="180" stroke="var(--text-muted)" stroke-width="1.5" marker-end="url(#arr-b)"/>
    <line x1="630" y1="144" x2="625" y2="180" stroke="var(--text-muted)" stroke-width="1.5" marker-end="url(#arr-b)"/>

    <!-- L3 Leaf pages -->
    <rect x="105" y="184" width="128" height="46" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.8"/>
    <text x="169" y="204" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">数据行 1..199</text>
    <text x="169" y="220" text-anchor="middle" font-size="10" fill="var(--text-muted)">(16KB 一页)</text>

    <rect x="260" y="184" width="128" height="46" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.8"/>
    <text x="324" y="204" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">数据行 200..499</text>
    <text x="324" y="220" text-anchor="middle" font-size="10" fill="var(--text-muted)">(有序存放)</text>

    <rect x="415" y="184" width="128" height="46" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.8"/>
    <text x="479" y="204" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">数据行 1000..1399</text>
    <text x="479" y="220" text-anchor="middle" font-size="10" fill="var(--text-muted)">(二级索引仅存ID)</text>

    <rect x="570" y="184" width="128" height="46" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.8"/>
    <text x="634" y="204" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">数据行 2000..2499</text>
    <text x="634" y="220" text-anchor="middle" font-size="10" fill="var(--text-muted)">(按主键递增追加)</text>

    <!-- Doubly linked list arrows -->
    <line x1="235" y1="207" x2="258" y2="207" stroke="var(--success)" stroke-width="2" marker-start="url(#arr-leaf)" marker-end="url(#arr-leaf)"/>
    <line x1="390" y1="207" x2="413" y2="207" stroke="var(--success)" stroke-width="2" marker-start="url(#arr-leaf)" marker-end="url(#arr-leaf)"/>
    <line x1="545" y1="207" x2="568" y2="207" stroke="var(--success)" stroke-width="2" marker-start="url(#arr-leaf)" marker-end="url(#arr-leaf)"/>
    <text x="405" y="248" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">所有叶子页用双向链表串联 → BETWEEN / &gt; / ORDER BY 范围查询直接顺着往右扫！</text>
  </svg>
</figure>
""",
    "replication": r"""
<figure class="diagram-card">
  <figcaption>图解：MySQL 主从复制（读写分离）同步三步流程</figcaption>
  <svg viewBox="0 0 800 185" role="img" aria-label="MySQL 主从复制流程图">
    <defs>
      <marker id="arr-r" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)"/>
      </marker>
    </defs>
    <!-- Master Box -->
    <rect x="20" y="22" width="230" height="125" rx="12" fill="var(--surface-2)" stroke="var(--accent)" stroke-width="2"/>
    <text x="135" y="46" text-anchor="middle" font-size="14" font-weight="700" fill="var(--accent-text)">主库 Source（旧称 Master）</text>
    <rect x="44" y="62" width="182" height="34" rx="7" fill="var(--surface)" stroke="var(--border)" stroke-width="1.5"/>
    <text x="135" y="84" text-anchor="middle" font-size="12" font-weight="600" fill="var(--text)">① 执行增删改写事务</text>
    <rect x="44" y="104" width="182" height="32" rx="7" fill="var(--warn-soft)" stroke="var(--warn)" stroke-width="1.5"/>
    <text x="135" y="124" text-anchor="middle" font-size="12" font-weight="700" fill="var(--warn)">Binlog（变更日志）</text>

    <!-- Network arrow -->
    <line x1="250" y1="120" x2="322" y2="95" stroke="var(--accent)" stroke-width="2.2" marker-end="url(#arr-r)"/>
    <text x="284" y="92" text-anchor="middle" font-size="11" font-weight="700" fill="var(--accent-text)">② 拉取日志</text>

    <!-- Slave Box -->
    <rect x="326" y="22" width="454" height="125" rx="12" fill="var(--surface-2)" stroke="var(--success)" stroke-width="2"/>
    <text x="553" y="46" text-anchor="middle" font-size="14" font-weight="700" fill="var(--success)">从库 Replica（旧称 Slave・负责读）</text>

    <rect x="348" y="68" width="118" height="58" rx="8" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
    <text x="407" y="93" text-anchor="middle" font-size="12" font-weight="700" fill="var(--text)">I/O 线程</text>
    <text x="407" y="112" text-anchor="middle" font-size="10.5" fill="var(--text-muted)">接收网络日志</text>

    <line x1="468" y1="97" x2="494" y2="97" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-r)"/>

    <rect x="498" y="68" width="118" height="58" rx="8" fill="var(--warn-soft)" stroke="var(--warn)" stroke-width="1.5"/>
    <text x="557" y="93" text-anchor="middle" font-size="12" font-weight="700" fill="var(--warn)">Relay Log</text>
    <text x="557" y="112" text-anchor="middle" font-size="10.5" fill="var(--text-muted)">中继日志队列</text>

    <line x1="618" y1="97" x2="644" y2="97" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr-r)"/>

    <rect x="648" y="68" width="112" height="58" rx="8" fill="var(--success-soft)" stroke="var(--success)" stroke-width="1.5"/>
    <text x="704" y="93" text-anchor="middle" font-size="12" font-weight="700" fill="var(--text)">③ SQL 线程</text>
    <text x="704" y="112" text-anchor="middle" font-size="10.5" fill="var(--text-muted)">重放到从库数据</text>

    <text x="400" y="170" text-anchor="middle" font-size="11.5" fill="var(--text-muted)">主库只管写、从库可挂多台扛读流量；从库重放慢几毫秒就是常说的“主从延迟”。</text>
  </svg>
</figure>
""",
}


def inline_md(text: str) -> str:
    # Preserve inline code spans first
    code_tokens = []

    def repl_code(m):
        idx = len(code_tokens)
        code_tokens.append(f'<code class="inline-code">{html.escape(m.group(1))}</code>')
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", repl_code, text)
    text = html.escape(text, quote=False)

    # Bold + italic
    text = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", text)
    # Bold
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    # Italic
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", text)

    # Restore inline code
    for idx, tok in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{idx}\x00", tok)
    return text


def md_to_html_and_toc(md_text: str):
    lines = md_text.replace("\r\n", "\n").split("\n")
    toc_groups = []
    current_group = None
    lesson_count = 0

    def parse_blocks(start_lines):
        return render_lines(start_lines, allow_toc=False)

    def render_lines(ls, allow_toc=True):
        nonlocal current_group, lesson_count
        buf = []
        idx = 0
        total = len(ls)

        while idx < total:
            line = ls[idx]
            stripped = line.strip()

            if stripped == "":
                idx += 1
                continue

            # Inline SVG diagram placeholder
            m_svg = re.match(r"^<!--\s*SVG:([a-z0-9\-]+)\s*-->$", stripped)
            if m_svg:
                name = m_svg.group(1)
                if name in SVG_DIAGRAMS:
                    buf.append(SVG_DIAGRAMS[name])
                idx += 1
                continue

            # Fenced code block
            if stripped.startswith("```"):
                lang = stripped[3:].strip().lower() or "text"
                idx += 1
                code_lines = []
                while idx < total and not ls[idx].strip().startswith("```"):
                    code_lines.append(ls[idx])
                    idx += 1
                if idx < total:
                    idx += 1
                code_raw = html.escape("\n".join(code_lines))
                label = lang.upper() if lang else "CODE"
                buf.append(
                    f'<div class="code-wrap">'
                    f'<div class="code-bar">'
                    f'<span class="code-lang">{html.escape(label)}</span>'
                    f'<button class="copy-btn" type="button" onclick="copyCode(this)">复制代码</button>'
                    f'</div>'
                    f'<pre><code class="lang-{html.escape(lang)}">{code_raw}</code></pre>'
                    f'</div>'
                )
                continue

            # Details block
            if stripped.startswith("<details>"):
                idx += 1
                summary_text = "点击展开"
                inner = []
                while idx < total and not ls[idx].strip().startswith("</details>"):
                    s_line = ls[idx].strip()
                    m_sum = re.match(r"<summary>(.*?)</summary>", s_line)
                    if m_sum:
                        summary_text = m_sum.group(1)
                    else:
                        inner.append(ls[idx])
                    idx += 1
                if idx < total:
                    idx += 1
                inner_html = "\n".join(parse_blocks(inner))
                buf.append(
                    f'<details class="quiz-answer">'
                    f'<summary>{inline_md(summary_text)}</summary>'
                    f'<div class="quiz-body">{inner_html}</div>'
                    f'</details>'
                )
                continue

            # Horizontal rule
            if re.match(r"^-{3,}$", stripped):
                buf.append('<hr class="divider">')
                idx += 1
                continue

            # Headings
            m_h = re.match(r"^(#{1,4})\s+(.+)$", line)
            if m_h:
                level = len(m_h.group(1))
                title_raw = m_h.group(2).strip()
                if allow_toc:
                    if level == 1:
                        buf.append(f'<h1 id="top" class="doc-title">{inline_md(title_raw)}</h1>')
                    elif level == 2:
                        gid = f"stage-{len(toc_groups) + 1}"
                        clean_g = title_raw.replace("🆕", "").strip()
                        current_group = {"id": gid, "title": clean_g.replace("`", ""), "items": []}
                        toc_groups.append(current_group)
                        cls = "stage-title" if title_raw.startswith("阶段") else "appendix-title"
                        badge = '<span class="badge-new">新增</span>' if "🆕" in title_raw else ""
                        buf.append(f'<h2 id="{gid}" class="{cls}">{inline_md(clean_g)}{badge}</h2>')
                    elif level == 3:
                        m_les = re.match(r"^第\s*(\d+)\s*课[：:]\s*(.+)$", title_raw)
                        if m_les:
                            num = int(m_les.group(1))
                            lesson_count = max(lesson_count, num)
                            lid = f"lesson-{num}"
                            if current_group is None:
                                current_group = {"id": "stage-0", "title": "课程", "items": []}
                                toc_groups.append(current_group)
                            clean_nav = f"第 {num} 课 · {m_les.group(2).replace('🆕', '').replace('`', '').strip()}"
                            has_new = "🆕" in title_raw
                            current_group["items"].append({
                                "id": lid,
                                "num": num,
                                "label": clean_nav,
                                "isNew": has_new,
                            })
                            badge = '<span class="badge-new">新增</span>' if has_new else ""
                            display_title = title_raw.replace("🆕", "").strip()
                            buf.append(
                                f'<section class="lesson-header" id="{lid}" data-lesson="{num}">'
                                f'<label class="lesson-check" title="标记本课已完成">'
                                f'<input type="checkbox" data-lesson-cb="{num}" onchange="toggleLesson({num}, this.checked)">'
                                f'<span class="check-box"></span>'
                                f'</label>'
                                f'<h3 class="lesson-title">{inline_md(display_title)}{badge}</h3>'
                                f'</section>'
                            )
                        else:
                            hid = f"h3-{idx}"
                            buf.append(f'<h3 id="{hid}">{inline_md(title_raw)}</h3>')
                    else:
                        display_h4 = title_raw.replace("🆕", "").strip()
                        badge = ' <span class="badge-new">新增</span>' if "🆕" in title_raw else ""
                        buf.append(f'<h4>{inline_md(display_h4)}{badge}</h4>')
                else:
                    buf.append(f'<h{level}>{inline_md(title_raw)}</h{level}>')
                idx += 1
                continue

            # Blockquote
            if stripped.startswith(">"):
                q_lines = []
                while idx < total and ls[idx].strip().startswith(">"):
                    q_lines.append(re.sub(r"^\s*>\s?", "", ls[idx]))
                    idx += 1
                inner_html = "\n".join(parse_blocks(q_lines))
                cls = "callout"
                joined = "\n".join(q_lines)
                if "🚨" in joined or "警告" in joined or "红线" in joined:
                    cls += " callout-warn"
                elif "小练习" in joined:
                    cls += " callout-quiz"
                buf.append(f'<blockquote class="{cls}">{inner_html}</blockquote>')
                continue

            # Table (handles escaped \| inside cells cleanly)
            if (
                "|" in line
                and idx + 1 < total
                and re.match(r"^\s*\|?[\s:\-\|]+\|?\s*$", ls[idx + 1])
                and "-" in ls[idx + 1]
                and "|" in ls[idx + 1]
            ):
                def split_row(row_str):
                    s = row_str.strip()
                    if s.startswith("|"):
                        s = s[1:]
                    if s.endswith("|") and not s.endswith(r"\|"):
                        s = s[:-1]
                    return [c.replace(r"\|", "|").strip() for c in re.split(r"(?<!\\)\|", s)]

                header_cells = split_row(line)
                align_cells = split_row(ls[idx + 1])
                aligns = []
                for a in align_cells:
                    if a.startswith(":") and a.endswith(":"):
                        aligns.append("center")
                    elif a.endswith(":"):
                        aligns.append("right")
                    else:
                        aligns.append("left")
                idx += 2
                rows = []
                while idx < total and "|" in ls[idx] and ls[idx].strip() != "":
                    rows.append(split_row(ls[idx]))
                    idx += 1
                t_html = ['<div class="table-wrap"><table><thead><tr>']
                for ci, hc in enumerate(header_cells):
                    al = aligns[ci] if ci < len(aligns) else "left"
                    t_html.append(f'<th style="text-align:{al}">{inline_md(hc)}</th>')
                t_html.append('</tr></thead><tbody>')
                for r in rows:
                    t_html.append('<tr>')
                    for ci, rc in enumerate(r):
                        al = aligns[ci] if ci < len(aligns) else "left"
                        t_html.append(f'<td style="text-align:{al}">{inline_md(rc)}</td>')
                    t_html.append('</tr>')
                t_html.append('</tbody></table></div>')
                buf.append("".join(t_html))
                continue

            # Lists (supports nested indent & preserves fenced code blocks inside list items)
            m_ul = re.match(r"^(\s*)[*-]\s+(.+)$", line)
            m_ol = re.match(r"^(\s*)\d+[.)]\s+(.+)$", line)
            if m_ul or m_ol:
                list_type = "ul" if m_ul else "ol"
                base_indent = len((m_ul or m_ol).group(1))
                items_html = []
                while idx < total:
                    cur = ls[idx]
                    if cur.strip() == "":
                        break
                    cur_ul = re.match(r"^(\s*)[*-]\s+(.+)$", cur)
                    cur_ol = re.match(r"^(\s*)\d+[.)]\s+(.+)$", cur)
                    cur_m = cur_ul or cur_ol
                    if cur_m and len(cur_m.group(1)) == base_indent and (
                        (list_type == "ul" and cur_ul) or (list_type == "ol" and cur_ol)
                    ):
                        item_text = inline_md(cur_m.group(2))
                        idx += 1
                        sub_lines = []
                        in_fence = False
                        while idx < total:
                            nxt = ls[idx]
                            if nxt.strip() == "":
                                if in_fence:
                                    sub_lines.append("")
                                    idx += 1
                                    continue
                                break
                            nxt_indent = len(nxt) - len(nxt.lstrip(" "))
                            if nxt_indent > base_indent:
                                stripped_sub = nxt[base_indent + 2:] if nxt_indent >= base_indent + 2 else nxt.lstrip(" ")
                                if stripped_sub.strip().startswith("```"):
                                    in_fence = not in_fence
                                sub_lines.append(stripped_sub)
                                idx += 1
                            elif in_fence:
                                sub_lines.append(nxt)
                                idx += 1
                            else:
                                break
                        if sub_lines:
                            sub_html = "\n".join(parse_blocks(sub_lines))
                            items_html.append(f"<li>{item_text}{sub_html}</li>")
                        else:
                            items_html.append(f"<li>{item_text}</li>")
                    else:
                        break
                buf.append(f"<{list_type}>" + "".join(items_html) + f"</{list_type}>")
                continue

            # Paragraph
            p_lines = [line]
            idx += 1
            while idx < total:
                nxt = ls[idx]
                ns = nxt.strip()
                if (
                    ns == ""
                    or ns.startswith(("#", ">", "```", "<details>", "---", "<!--"))
                    or re.match(r"^(\s*)[*-]\s+", nxt)
                    or re.match(r"^(\s*)\d+[.)]\s+", nxt)
                ):
                    break
                if (
                    "|" in nxt
                    and idx + 1 < total
                    and re.match(r"^\s*\|?[\s:\-\|]+\|?\s*$", ls[idx + 1])
                    and "-" in ls[idx + 1]
                ):
                    break
                p_lines.append(nxt)
                idx += 1
            buf.append("<p>" + "<br>".join(inline_md(pl) for pl in p_lines) + "</p>")

        return buf

    html_body = "\n".join(render_lines(lines, allow_toc=True))
    return html_body, toc_groups, lesson_count


def build_sidebar_html(toc_groups):
    parts = []
    for g in toc_groups:
        gid = g["id"]
        gtitle = html.escape(g["title"])
        parts.append(f'<div class="nav-group" data-group="{gid}">')
        parts.append(f'<a class="nav-stage" href="#{gid}">{gtitle}</a>')
        for item in g["items"]:
            lid = item["id"]
            num = item["num"]
            lbl = html.escape(item["label"])
            badge = '<span class="nav-new">新</span>' if item["isNew"] else ""
            parts.append(
                f'<a class="nav-item" href="#{lid}" data-nav-lesson="{num}" '
                f'data-search="{html.escape(item["label"].lower())}">'
                f'<span class="nav-dot" data-dot="{num}"></span>'
                f'<span class="nav-text">{lbl}</span>{badge}'
                f'</a>'
            )
        parts.append("</div>")
    return "\n".join(parts)


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MySQL 零基础到精通・完整求职教程（2026最新 8.4/9.7 LTS 版）</title>
<style>
  :root {
    --bg: #f8fafc;
    --surface: #ffffff;
    --surface-2: #f1f5f9;
    --text: #0f172a;
    --text-muted: #475569;
    --border: #e2e8f0;
    --accent: #0284c7;
    --accent-soft: #e0f2fe;
    --accent-text: #0369a1;
    --success: #059669;
    --success-soft: #d1fae5;
    --warn: #d97706;
    --warn-soft: #fef3c7;
    --warn-bg: #fffbeb;
    --quiz-bg: #f0f9ff;
    --code-bg: #0f172a;
    --code-bar: #1e293b;
    --code-text: #e2e8f0;
    --sidebar-w: 300px;
    --topbar-h: 58px;
    --shadow: 0 4px 20px rgba(15, 23, 42, 0.06);
  }
  [data-theme="dark"] {
    --bg: #0b1120;
    --surface: #111827;
    --surface-2: #1e293b;
    --text: #e5e7eb;
    --text-muted: #94a3b8;
    --border: #1f2937;
    --accent: #38bdf8;
    --accent-soft: rgba(56, 189, 248, 0.14);
    --accent-text: #7dd3fc;
    --success: #34d399;
    --success-soft: rgba(52, 211, 153, 0.15);
    --warn: #fbbf24;
    --warn-soft: rgba(251, 191, 36, 0.15);
    --warn-bg: rgba(217, 119, 6, 0.1);
    --quiz-bg: rgba(2, 132, 199, 0.1);
    --code-bg: #020617;
    --code-bar: #0f172a;
    --code-text: #e2e8f0;
    --shadow: 0 4px 24px rgba(0, 0, 0, 0.35);
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; scroll-padding-top: calc(var(--topbar-h) + 18px); }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", "Segoe UI", sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.78;
    font-size: 16px;
  }

  /* Topbar */
  .topbar {
    position: fixed; top: 0; left: 0; right: 0; height: var(--topbar-h);
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 18px; z-index: 100; gap: 12px;
  }
  .topbar-left { display: flex; align-items: center; gap: 10px; min-width: 0; }
  .menu-btn {
    display: none; background: var(--surface-2); color: var(--text);
    border: 1px solid var(--border); border-radius: 8px;
    padding: 6px 10px; cursor: pointer; font-size: 15px;
  }
  .brand { font-weight: 700; font-size: 15px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .brand span { color: var(--accent); }
  .topbar-right { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
  .progress-pill {
    display: flex; align-items: center; gap: 8px;
    background: var(--surface-2); padding: 5px 12px; border-radius: 999px;
    font-size: 13px; color: var(--text-muted); border: 1px solid var(--border);
  }
  .progress-bar-mini {
    width: 72px; height: 7px; background: var(--border);
    border-radius: 999px; overflow: hidden;
  }
  .progress-bar-mini > div {
    height: 100%; width: 0%; background: var(--success);
    transition: width 0.25s ease;
  }
  .icon-btn {
    background: var(--surface-2); color: var(--text);
    border: 1px solid var(--border); border-radius: 8px;
    padding: 6px 11px; cursor: pointer; font-size: 13px; font-weight: 500;
    transition: background 0.15s;
  }
  .icon-btn:hover { background: var(--accent-soft); color: var(--accent-text); border-color: var(--accent); }

  /* Sidebar */
  .sidebar {
    position: fixed; top: var(--topbar-h); left: 0; bottom: 0;
    width: var(--sidebar-w);
    background: var(--surface);
    border-right: 1px solid var(--border);
    display: flex; flex-direction: column;
    z-index: 90;
    transition: transform 0.22s ease;
  }
  .search-box {
    padding: 12px 14px; border-bottom: 1px solid var(--border);
  }
  .search-box input {
    width: 100%; padding: 8px 12px; border-radius: 8px;
    border: 1px solid var(--border); background: var(--surface-2);
    color: var(--text); font-size: 13.5px; outline: none;
  }
  .search-box input:focus { border-color: var(--accent); background: var(--surface); }
  .search-stats {
    margin-top: 6px; font-size: 12px; color: var(--text-muted);
    display: flex; justify-content: space-between; align-items: center;
  }
  .reset-link { color: var(--accent); cursor: pointer; font-size: 12px; background: none; border: none; padding: 0; }
  .nav-scroll { overflow-y: auto; padding: 10px 10px 30px; flex: 1; }
  .nav-group { margin-bottom: 14px; }
  .nav-stage {
    display: block; font-size: 12.5px; font-weight: 700;
    color: var(--accent-text); padding: 6px 8px; border-radius: 6px;
    text-decoration: none; margin-bottom: 3px;
  }
  .nav-stage:hover { background: var(--accent-soft); }
  .nav-item {
    display: flex; align-items: center; gap: 7px;
    padding: 5px 8px; border-radius: 6px;
    font-size: 13px; color: var(--text-muted); text-decoration: none;
    line-height: 1.4;
  }
  .nav-item:hover { background: var(--surface-2); color: var(--text); }
  .nav-item.active { background: var(--accent-soft); color: var(--accent-text); font-weight: 600; }
  .nav-dot {
    width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0;
    border: 1.5px solid var(--text-muted); opacity: 0.6;
  }
  .nav-item.done .nav-dot { background: var(--success); border-color: var(--success); opacity: 1; }
  .nav-item.done .nav-text { color: var(--text-muted); }
  .nav-text { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .nav-new {
    font-size: 10px; padding: 1px 5px; border-radius: 4px;
    background: var(--warn-soft); color: var(--warn); font-weight: 700; flex-shrink: 0;
  }

  /* Main content */
  .main {
    margin-left: var(--sidebar-w);
    padding: calc(var(--topbar-h) + 28px) 32px 90px;
  }
  .article {
    max-width: 880px; margin: 0 auto;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 40px 46px;
    box-shadow: var(--shadow);
  }
  .doc-title {
    font-size: 30px; line-height: 1.3; margin: 0 0 18px;
    letter-spacing: -0.02em;
  }
  .stage-title {
    margin: 44px 0 20px; padding: 12px 18px;
    background: linear-gradient(135deg, var(--accent-soft), transparent);
    border-left: 5px solid var(--accent);
    border-radius: 0 10px 10px 0;
    font-size: 22px; color: var(--text);
    display: flex; flex-wrap: wrap; align-items: center; gap: 10px;
  }
  .appendix-title {
    margin: 44px 0 18px; padding-bottom: 8px;
    border-bottom: 2px solid var(--accent);
    font-size: 21px;
    display: flex; flex-wrap: wrap; align-items: center; gap: 10px;
  }
  .lesson-header {
    display: flex; align-items: flex-start; gap: 12px;
    margin: 34px 0 12px; padding: 12px 14px;
    background: var(--surface-2);
    border-radius: 10px;
    border: 1px solid var(--border);
  }
  .lesson-header.completed {
    border-color: rgba(5, 150, 105, 0.35);
    background: var(--success-soft);
  }
  .lesson-check {
    display: inline-flex; align-items: center; cursor: pointer;
    margin-top: 4px; flex-shrink: 0;
  }
  .lesson-check input { display: none; }
  .check-box {
    width: 22px; height: 22px; border-radius: 6px;
    border: 2px solid var(--text-muted); background: var(--surface);
    display: flex; align-items: center; justify-content: center;
    transition: all 0.15s;
  }
  .lesson-check input:checked + .check-box {
    background: var(--success); border-color: var(--success);
  }
  .lesson-check input:checked + .check-box::after {
    content: "✓"; color: #fff; font-size: 14px; font-weight: 800; line-height: 1;
  }
  .lesson-title {
    margin: 0; font-size: 20px; line-height: 1.4; flex: 1;
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
  }
  .badge-new {
    font-size: 11px; font-weight: 700; padding: 2px 7px;
    border-radius: 999px; background: var(--warn-soft); color: var(--warn);
    border: 1px solid rgba(217, 119, 6, 0.3); vertical-align: middle;
  }
  h4 { font-size: 16.5px; margin: 22px 0 8px; color: var(--accent-text); }
  p { margin: 10px 0; }
  ul, ol { margin: 10px 0 14px; padding-left: 24px; }
  li { margin: 5px 0; }
  hr.divider { border: 0; border-top: 1px dashed var(--border); margin: 28px 0; }

  /* Diagram cards */
  .diagram-card {
    margin: 18px 0 22px; padding: 14px 16px 10px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    overflow-x: auto;
  }
  .diagram-card figcaption {
    font-size: 13px; font-weight: 700; color: var(--text-muted);
    margin-bottom: 10px; text-align: center;
  }
  .diagram-card svg {
    display: block; width: 100%; min-width: 580px; height: auto; margin: 0 auto;
    font-family: inherit;
  }

  /* Inline code */
  code.inline-code {
    font-family: "JetBrains Mono", "Cascadia Code", "Fira Code", Consolas, Menlo, monospace;
    font-size: 0.88em;
    background: var(--surface-2);
    color: #be123c;
    padding: 2px 6px; border-radius: 5px;
    border: 1px solid var(--border);
  }
  [data-theme="dark"] code.inline-code { color: #fda4af; }

  /* Callouts */
  blockquote.callout {
    margin: 14px 0; padding: 12px 16px;
    border-left: 4px solid var(--accent);
    background: var(--surface-2);
    border-radius: 0 10px 10px 0;
  }
  blockquote.callout p:first-child { margin-top: 0; }
  blockquote.callout p:last-child { margin-bottom: 0; }
  blockquote.callout-warn { border-left-color: var(--warn); background: var(--warn-bg); }
  blockquote.callout-quiz { border-left-color: var(--accent); background: var(--quiz-bg); }

  /* Quiz details */
  details.quiz-answer {
    margin: 10px 0 18px; border: 1px solid var(--border);
    border-radius: 10px; background: var(--surface); overflow: hidden;
  }
  details.quiz-answer summary {
    padding: 9px 14px; cursor: pointer;
    font-size: 14px; font-weight: 600; color: var(--accent-text);
    background: var(--surface-2); user-select: none;
  }
  details.quiz-answer summary:hover { background: var(--accent-soft); }
  .quiz-body { padding: 12px 16px; border-top: 1px solid var(--border); }
  .quiz-body p:first-child { margin-top: 0; }
  .quiz-body p:last-child { margin-bottom: 0; }

  /* Code blocks */
  .code-wrap {
    margin: 14px 0; border-radius: 10px; overflow: hidden;
    background: var(--code-bg); border: 1px solid #1e293b;
  }
  .code-bar {
    display: flex; justify-content: space-between; align-items: center;
    padding: 6px 12px; background: var(--code-bar);
    font-size: 12px; color: #94a3b8;
  }
  .code-lang { font-weight: 700; letter-spacing: 0.05em; }
  .copy-btn {
    background: rgba(255,255,255,0.08); color: #e2e8f0;
    border: 1px solid rgba(255,255,255,0.14); border-radius: 5px;
    padding: 2px 9px; cursor: pointer; font-size: 12px;
  }
  .copy-btn:hover { background: var(--accent); color: #fff; border-color: var(--accent); }
  pre {
    margin: 0; padding: 14px 16px; overflow-x: auto;
    font-family: "JetBrains Mono", "Cascadia Code", "Fira Code", Consolas, Menlo, monospace;
    font-size: 13.5px; line-height: 1.65; color: var(--code-text);
  }
  .tok-kw { color: #7dd3fc; font-weight: 600; }
  .tok-str { color: #86efac; }
  .tok-num { color: #fca5a5; }
  .tok-cm { color: #64748b; font-style: italic; }

  /* Tables */
  .table-wrap { overflow-x: auto; margin: 14px 0; border-radius: 10px; border: 1px solid var(--border); }
  table { width: 100%; border-collapse: collapse; font-size: 14.5px; }
  th, td { padding: 10px 12px; border-bottom: 1px solid var(--border); vertical-align: top; }
  th { background: var(--surface-2); font-weight: 700; color: var(--text); white-space: nowrap; }
  tr:last-child td { border-bottom: none; }
  tbody tr:hover { background: rgba(2, 132, 199, 0.04); }

  /* Back to top */
  .fab {
    position: fixed; right: 22px; bottom: 22px;
    width: 42px; height: 42px; border-radius: 50%;
    background: var(--accent); color: #fff; border: none;
    box-shadow: 0 6px 18px rgba(2,132,199,0.35);
    cursor: pointer; font-size: 18px; font-weight: 700;
    opacity: 0; pointer-events: none; transition: opacity 0.2s;
    z-index: 80;
  }
  .fab.show { opacity: 1; pointer-events: auto; }

  /* Mobile */
  .overlay {
    display: none; position: fixed; inset: 0;
    background: rgba(0,0,0,0.4); z-index: 85;
  }
  .overlay.show { display: block; }
  @media (max-width: 960px) {
    .menu-btn { display: inline-flex; }
    .sidebar { transform: translateX(-100%); box-shadow: 8px 0 30px rgba(0,0,0,0.2); }
    .sidebar.open { transform: translateX(0); }
    .main { margin-left: 0; padding: calc(var(--topbar-h) + 16px) 12px 70px; }
    .article { padding: 22px 18px; border-radius: 12px; }
    .doc-title { font-size: 24px; }
    .stage-title { font-size: 19px; }
    .lesson-title { font-size: 17.5px; }
    .progress-bar-mini { display: none; }
  }

  /* Print / PDF */
  @media print {
    .topbar, .sidebar, .fab, .copy-btn, .overlay { display: none !important; }
    .main { margin: 0 !important; padding: 0 !important; }
    .article { border: none; box-shadow: none; padding: 0; max-width: none; }
    .diagram-card { break-inside: avoid; }
    .diagram-card svg { min-width: 0; }
    details.quiz-answer { border-color: #cbd5e1; }
    pre, .code-wrap { white-space: pre-wrap; word-break: break-word; background: #f8fafc !important; color: #0f172a !important; }
    .code-bar { background: #e2e8f0 !important; color: #0f172a !important; }
    .tok-kw { color: #0369a1 !important; }
    .tok-str { color: #047857 !important; }
    .tok-num { color: #b91c1c !important; }
  }
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-left">
    <button class="menu-btn" type="button" onclick="toggleSidebar()" aria-label="打开目录">☰</button>
    <div class="brand"><span>MySQL</span> 零基础到精通（2026 8.4/9.7 LTS）</div>
  </div>
  <div class="topbar-right">
    <div class="progress-pill" title="进度自动保存在当前浏览器">
      <div class="progress-bar-mini"><div id="progressBar"></div></div>
      <span id="progressText">0 / __TOTAL__</span>
    </div>
    <button class="icon-btn" type="button" onclick="window.print()" title="打印或另存为 PDF">打印/PDF</button>
    <button class="icon-btn" type="button" id="themeBtn" onclick="toggleTheme()">🌙 深色</button>
  </div>
</header>

<div class="overlay" id="overlay" onclick="toggleSidebar()"></div>

<aside class="sidebar" id="sidebar">
  <div class="search-box">
    <input type="search" id="searchInput" placeholder="搜索课次或关键词（如 JOIN / 索引）..." oninput="filterNav(this.value)">
    <div class="search-stats">
      <span id="navHint">点击左侧勾选可记录进度</span>
      <button class="reset-link" type="button" onclick="resetProgress()">重置进度</button>
    </div>
  </div>
  <nav class="nav-scroll" id="navScroll">
__SIDEBAR__
  </nav>
</aside>

<main class="main">
  <article class="article" id="article">
__CONTENT__
  </article>
</main>

<button class="fab" id="fabTop" type="button" onclick="window.scrollTo({top:0,behavior:'smooth'})" title="回到顶部">↑</button>

<script>
const TOTAL_LESSONS = __TOTAL__;
const STORAGE_KEY = 'mysql_zero_to_job_done_v1';
const THEME_KEY = 'mysql_zero_to_job_theme_v1';

let doneSet = new Set();
try {
  const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
  if (Array.isArray(saved)) doneSet = new Set(saved);
} catch (e) {}

function applyProgressUI() {
  document.querySelectorAll('input[data-lesson-cb]').forEach(cb => {
    const n = Number(cb.dataset.lessonCb);
    const checked = doneSet.has(n);
    cb.checked = checked;
    const header = cb.closest('.lesson-header');
    if (header) header.classList.toggle('completed', checked);
  });
  document.querySelectorAll('.nav-item[data-nav-lesson]').forEach(a => {
    const n = Number(a.dataset.navLesson);
    a.classList.toggle('done', doneSet.has(n));
  });
  const count = doneSet.size;
  const pct = TOTAL_LESSONS ? Math.round((count / TOTAL_LESSONS) * 100) : 0;
  document.getElementById('progressText').textContent = `${count} / ${TOTAL_LESSONS} (${pct}%)`;
  document.getElementById('progressBar').style.width = `${pct}%`;
}

function toggleLesson(num, checked) {
  if (checked) doneSet.add(num);
  else doneSet.delete(num);
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify([...doneSet].sort((a,b)=>a-b))); } catch (e) {}
  applyProgressUI();
}

function resetProgress() {
  if (!confirm('确定要清空所有已勾选的课程进度吗？')) return;
  doneSet.clear();
  try { localStorage.removeItem(STORAGE_KEY); } catch (e) {}
  applyProgressUI();
}

function applyTheme(t) {
  document.documentElement.dataset.theme = t;
  document.getElementById('themeBtn').textContent = t === 'dark' ? '☀️ 浅色' : '🌙 深色';
}
function toggleTheme() {
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  try { localStorage.setItem(THEME_KEY, next); } catch (e) {}
  applyTheme(next);
}

function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('overlay').classList.toggle('show');
}

document.querySelectorAll('.sidebar a').forEach(a => {
  a.addEventListener('click', () => {
    if (window.innerWidth <= 960) {
      document.getElementById('sidebar').classList.remove('open');
      document.getElementById('overlay').classList.remove('show');
    }
  });
});

function filterNav(q) {
  const kw = q.trim().toLowerCase();
  let shown = 0;
  document.querySelectorAll('.nav-group').forEach(group => {
    const items = group.querySelectorAll('.nav-item');
    let groupHit = false;
    items.forEach(item => {
      const ok = !kw || item.dataset.search.includes(kw);
      item.style.display = ok ? 'flex' : 'none';
      if (ok) { groupHit = true; shown++; }
    });
    const stageLink = group.querySelector('.nav-stage');
    const stageHit = !kw || (stageLink && stageLink.textContent.toLowerCase().includes(kw));
    group.style.display = (groupHit || stageHit) ? 'block' : 'none';
  });
  document.getElementById('navHint').textContent = kw ? `匹配 ${shown} 课` : '点击左侧勾选可记录进度';
}

function copyCode(btn) {
  const code = btn.closest('.code-wrap').querySelector('pre code').textContent;
  const done = () => {
    const old = btn.textContent;
    btn.textContent = '已复制 ✓';
    setTimeout(() => { btn.textContent = old; }, 1400);
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(code).then(done).catch(() => fallbackCopy(code, done));
  } else {
    fallbackCopy(code, done);
  }
}
function fallbackCopy(text, cb) {
  const ta = document.createElement('textarea');
  ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
  document.body.appendChild(ta); ta.select();
  try { document.execCommand('copy'); cb(); } catch (e) {}
  document.body.removeChild(ta);
}

// Lightweight safe SQL/Bash syntax highlighter
function highlightCodeBlocks() {
  const sqlKw = /^(SELECT|FROM|WHERE|INSERT|INTO|VALUES|UPDATE|SET|DELETE|TRUNCATE|DROP|CREATE|ALTER|DATABASE|TABLE|VIEW|TEMPORARY|INDEX|UNIQUE|KEY|PRIMARY|AUTO_INCREMENT|NOT|NULL|DEFAULT|COMMENT|ENGINE|CHARSET|CHARACTER|COLLATE|IF|EXISTS|USE|SHOW|DATABASES|TABLES|DESC|DESCRIBE|AS|DISTINCT|AND|OR|IN|BETWEEN|LIKE|REGEXP|IS|ORDER|BY|ASC|DESC|LIMIT|OFFSET|GROUP|HAVING|JOIN|INNER|LEFT|RIGHT|CROSS|ON|UNION|ALL|WITH|RECURSIVE|DUPLICATE|ADD|MODIFY|CHANGE|COLUMN|CASE|WHEN|THEN|ELSE|END|OVER|PARTITION|ROWS|UNBOUNDED|PRECEDING|FOLLOWING|EXPLAIN|ANALYZE|START|TRANSACTION|COMMIT|ROLLBACK|GRANT|REVOKE|USER|IDENTIFIED|TO|LOCAL|INFILE|FIELDS|TERMINATED|ENCLOSED|LINES|IGNORE|JSON|DECIMAL|BIGINT|INT|TINYINT|VARCHAR|CHAR|TEXT|DATE|DATETIME|TIMESTAMP|CURRENT_TIMESTAMP|FOR|INTERVAL|DAY|MINUTE|LOAD|DATA|VARIABLES|GLOBAL|SEPARATOR|FULL|PROCESSLIST|KILL|BINARY|LOG|REPLICA|SOURCE|STATUS)$/i;
  document.querySelectorAll('pre code.lang-sql').forEach(el => {
    const src = el.textContent;
    const tokenRe = /(--[^\n]*)|('(?:''|[^'])*')|\b(\d+(?:\.\d+)?)\b|(\b[A-Za-z_]+\b)/g;
    const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    let out = '', last = 0, m;
    while ((m = tokenRe.exec(src)) !== null) {
      out += esc(src.slice(last, m.index));
      if (m[1]) out += `<span class="tok-cm">${esc(m[1])}</span>`;
      else if (m[2]) out += `<span class="tok-str">${esc(m[2])}</span>`;
      else if (m[3]) out += `<span class="tok-num">${esc(m[3])}</span>`;
      else if (m[4] && sqlKw.test(m[4])) out += `<span class="tok-kw">${esc(m[4])}</span>`;
      else out += esc(m[0]);
      last = tokenRe.lastIndex;
    }
    out += esc(src.slice(last));
    el.innerHTML = out;
  });
  document.querySelectorAll('pre code.lang-bash').forEach(el => {
    const src = el.textContent;
    const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    el.innerHTML = src.split('\n').map(line => {
      const m = line.match(/^(\s*)(#.*)$/);
      if (m) return `${esc(m[1])}<span class="tok-cm">${esc(m[2])}</span>`;
      const idx = line.indexOf(' # ');
      if (idx >= 0) return `${esc(line.slice(0, idx))}<span class="tok-cm">${esc(line.slice(idx))}</span>`;
      return esc(line);
    }).join('\n');
  });
}

// Scroll spy + back-to-top button
const fab = document.getElementById('fabTop');
const sections = Array.from(document.querySelectorAll('section.lesson-header[id]'));
function onScroll() {
  fab.classList.toggle('show', window.scrollY > 400);
  let activeId = '';
  const y = window.scrollY + 120;
  for (const s of sections) {
    if (s.offsetTop <= y) activeId = s.id;
    else break;
  }
  document.querySelectorAll('.nav-item.active').forEach(el => el.classList.remove('active'));
  if (activeId) {
    const cur = document.querySelector(`.nav-item[href="#${activeId}"]`);
    if (cur) cur.classList.add('active');
  }
}
window.addEventListener('scroll', onScroll, { passive: true });

// Expand all <details> automatically when printing
window.addEventListener('beforeprint', () => {
  document.querySelectorAll('details.quiz-answer').forEach(d => d.open = true);
});

// Init
applyTheme(localStorage.getItem(THEME_KEY) || 'light');
applyProgressUI();
highlightCodeBlocks();
onScroll();
</script>
</body>
</html>
"""


def main():
    part_files = [f"part{i}.md" for i in range(1, 6)]
    chunks = []
    for pf in part_files:
        path = os.path.join(PARTS_DIR, pf)
        with open(path, "r", encoding="utf-8") as f:
            chunks.append(f.read().strip("\n"))
    raw_md = "\n\n".join(chunks) + "\n"

    # For standalone Markdown: replace <!-- SVG:name --> markers with crisp text diagrams
    md_for_file = raw_md
    for name, txt in MD_DIAGRAMS.items():
        md_for_file = md_for_file.replace(f"<!-- SVG:{name} -->", txt)
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(md_for_file)

    # For HTML: keep <!-- SVG:name --> markers so render_lines injects inline SVGs
    html_body, toc_groups, lesson_count = md_to_html_and_toc(raw_md)
    sidebar_html = build_sidebar_html(toc_groups)
    full_html = (
        HTML_TEMPLATE
        .replace("__TOTAL__", str(lesson_count))
        .replace("__SIDEBAR__", sidebar_html)
        .replace("__CONTENT__", html_body)
    )

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(full_html)

    md_kb = os.path.getsize(OUT_MD) / 1024
    html_kb = os.path.getsize(OUT_HTML) / 1024
    nums = sorted(item["num"] for g in toc_groups for item in g["items"])
    missing = [x for x in range(1, 43) if x not in nums]
    dups = [x for x in set(nums) if nums.count(x) > 1]
    print(f"OK! Lessons={lesson_count}, groups={len(toc_groups)}, missing={missing}, dups={dups}")
    print(f"MD  : {OUT_MD} ({md_kb:.1f} KB)")
    print(f"HTML: {OUT_HTML} ({html_kb:.1f} KB)")


if __name__ == "__main__":
    main()
