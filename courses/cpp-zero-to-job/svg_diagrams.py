"""Theme-aware inline SVG textbook diagrams for cpp_full_course.html."""
from __future__ import annotations

SVG_DEFS = """<defs>
  <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--svg-accent)"/>
  </marker>
  <marker id="arr-ok" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--svg-ok)"/>
  </marker>
  <marker id="arr-warn" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--svg-warn)"/>
  </marker>
</defs>"""

DIAGRAMS: dict[str, str] = {
    "roadmap": f"""<svg class="svg-fig" viewBox="0 0 760 210" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="108课全路径学习地图">
{SVG_DEFS}
<rect x="0" y="0" width="760" height="210" rx="12" fill="var(--svg-bg)" stroke="var(--border)"/>
<g font-family="sans-serif" font-size="11.5" text-anchor="middle" fill="var(--svg-text)">
  <rect x="18" y="24" width="110" height="50" rx="8" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.5"/>
  <text x="73" y="45" font-weight="700">阶段1 破冰</text><text x="73" y="62" fill="var(--svg-muted)" font-size="10.5">第 1–6 课</text>
  <line x1="128" y1="49" x2="146" y2="49" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>
  <rect x="148" y="24" width="110" height="50" rx="8" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.5"/>
  <text x="203" y="45" font-weight="700">阶段2 语法</text><text x="203" y="62" fill="var(--svg-muted)" font-size="10.5">第 7–16 课</text>
  <line x1="258" y1="49" x2="276" y2="49" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>
  <rect x="278" y="24" width="110" height="50" rx="8" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.5"/>
  <text x="333" y="45" font-weight="700">阶段3 工具/AI</text><text x="333" y="62" fill="var(--svg-muted)" font-size="10.5">第 17–22 课</text>
  <line x1="388" y1="49" x2="406" y2="49" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>
  <rect x="408" y="24" width="110" height="50" rx="8" fill="var(--svg-box)" stroke="var(--svg-warn)" stroke-width="1.8"/>
  <text x="463" y="45" font-weight="700">阶段4 内存/对象</text><text x="463" y="62" fill="var(--svg-muted)" font-size="10.5">第 23–32 课</text>
  <line x1="518" y1="49" x2="536" y2="49" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>
  <rect x="538" y="24" width="110" height="50" rx="8" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.5"/>
  <text x="593" y="45" font-weight="700">阶段5 工程/STL</text><text x="593" y="62" fill="var(--svg-muted)" font-size="10.5">第 33–42 课</text>
  <line x1="648" y1="49" x2="664" y2="49" stroke="var(--svg-accent)" stroke-width="1.6"/>
  <line x1="664" y1="49" x2="664" y2="108" stroke="var(--svg-accent)" stroke-width="1.6"/>
  <line x1="664" y1="108" x2="650" y2="108" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>

  <rect x="538" y="86" width="110" height="50" rx="8" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.5"/>
  <text x="593" y="107" font-weight="700">阶段6 算法/ACM</text><text x="593" y="124" fill="var(--svg-muted)" font-size="10.5">第 43–53 课</text>
  <line x1="538" y1="111" x2="520" y2="111" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>
  <rect x="408" y="86" width="110" height="50" rx="8" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.5"/>
  <text x="463" y="107" font-weight="700">阶段7 四大件</text><text x="463" y="124" fill="var(--svg-muted)" font-size="10.5">第 54–66 课</text>
  <line x1="408" y1="111" x2="390" y2="111" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>
  <rect x="278" y="86" width="110" height="50" rx="8" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.5"/>
  <text x="333" y="107" font-weight="700">阶段8 现代/并发</text><text x="333" y="124" fill="var(--svg-muted)" font-size="10.5">第 67–78 课</text>
  <line x1="278" y1="111" x2="260" y2="111" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>
  <rect x="148" y="86" width="110" height="50" rx="8" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.5"/>
  <text x="203" y="107" font-weight="700">阶段9 调优/质量</text><text x="203" y="124" fill="var(--svg-muted)" font-size="10.5">第 79–88 课</text>
  <line x1="148" y1="111" x2="128" y2="111" stroke="var(--svg-accent)" stroke-width="1.6"/>
  <line x1="128" y1="111" x2="128" y2="168" stroke="var(--svg-ok)" stroke-width="1.8"/>
  <line x1="128" y1="168" x2="146" y2="168" stroke="var(--svg-ok)" stroke-width="1.8" marker-end="url(#arr-ok)"/>

  <rect x="148" y="148" width="230" height="44" rx="8" fill="var(--svg-box2)" stroke="var(--svg-ok)" stroke-width="1.8"/>
  <text x="263" y="167" font-weight="700">阶段10 五大就业方向（五选一深挖！）</text><text x="263" y="182" fill="var(--svg-muted)" font-size="10.5">第 89–103 课 · 后端/嵌入式/客户端/游戏/基建</text>
  <line x1="378" y1="170" x2="406" y2="170" stroke="var(--svg-ok)" stroke-width="1.8" marker-end="url(#arr-ok)"/>
  <rect x="408" y="148" width="240" height="44" rx="8" fill="var(--ok-soft)" stroke="var(--svg-ok)" stroke-width="1.8"/>
  <text x="528" y="167" font-weight="700">阶段11 作品 / 简历 / 面试 / 入职</text><text x="528" y="182" fill="var(--svg-muted)" font-size="10.5">第 104–108 课 · 可投递初级岗位</text>
  <text x="705" y="108" fill="var(--svg-muted)" font-size="10">Win/Mac</text><text x="705" y="122" fill="var(--svg-muted)" font-size="10">Linux 全覆盖</text>
</g></svg>""",

    "memory_layout": f"""<svg class="svg-fig" viewBox="0 0 680 250" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="进程内存布局：栈区与堆区">
{SVG_DEFS}
<rect x="0" y="0" width="680" height="250" rx="12" fill="var(--svg-bg)" stroke="var(--border)"/>
<g font-family="sans-serif" font-size="12" fill="var(--svg-text)">
  <text x="150" y="24" text-anchor="middle" font-weight="700">虚拟地址空间（从低到高）</text>
  <rect x="60" y="36" width="180" height="36" rx="6" fill="var(--svg-box)" stroke="var(--border)"/>
  <text x="150" y="59" text-anchor="middle">代码段 Text（机器指令）</text>
  <rect x="60" y="76" width="180" height="34" rx="6" fill="var(--svg-box)" stroke="var(--border)"/>
  <text x="150" y="98" text-anchor="middle">全局 / static 数据区</text>
  <rect x="60" y="114" width="180" height="44" rx="6" fill="var(--svg-box2)" stroke="var(--svg-ok)" stroke-width="1.6"/>
  <text x="150" y="135" text-anchor="middle" font-weight="700">堆区 Heap ↑ 往上长</text>
  <text x="150" y="150" text-anchor="middle" font-size="10.5" fill="var(--svg-muted)">vector 本体 / unique_ptr</text>
  <rect x="60" y="162" width="180" height="24" rx="4" fill="none" stroke="var(--svg-muted)" stroke-dasharray="4 3"/>
  <text x="150" y="178" text-anchor="middle" font-size="10" fill="var(--svg-muted)">空闲空间</text>
  <rect x="60" y="190" width="180" height="44" rx="6" fill="var(--gist-bg)" stroke="var(--svg-accent)" stroke-width="1.6"/>
  <text x="150" y="211" text-anchor="middle" font-weight="700">栈区 Stack ↓ 往下长</text>
  <text x="150" y="226" text-anchor="middle" font-size="10.5" fill="var(--svg-muted)">局部变量 / 函数调用帧</text>
  <text x="48" y="55" text-anchor="end" font-size="10" fill="var(--svg-muted)">低地址</text>
  <text x="48" y="215" text-anchor="end" font-size="10" fill="var(--svg-muted)">高地址</text>

  <rect x="290" y="40" width="356" height="86" rx="10" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.3"/>
  <text x="308" y="64" font-weight="700" fill="var(--svg-accent)">栈区（Stack）—— 自动小桌</text>
  <text x="308" y="86" font-size="11.5">• 进函数自动开，出 {{ }} 自动销毁（极快）</text>
  <text x="308" y="106" font-size="11.5">• 容量有限（常几 MB），大数组会 Stack Overflow</text>

  <rect x="290" y="140" width="356" height="92" rx="10" fill="var(--svg-box)" stroke="var(--svg-ok)" stroke-width="1.3"/>
  <text x="308" y="164" font-weight="700" fill="var(--svg-ok)">堆区（Heap）—— 超大仓库</text>
  <text x="308" y="186" font-size="11.5">• 容量大，生命周期可跨函数存在</text>
  <text x="308" y="206" font-size="11.5">• 忘记归还会泄漏 → 优先用 vector / 智能指针自动管！</text>
</g></svg>""",

    "ref_vs_ptr": f"""<svg class="svg-fig" viewBox="0 0 700 200" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="引用 vs 指针 vs 空指针">
{SVG_DEFS}
<rect x="0" y="0" width="700" height="200" rx="12" fill="var(--svg-bg)" stroke="var(--border)"/>
<g font-family="sans-serif" font-size="12" fill="var(--svg-text)">
  <rect x="44" y="58" width="146" height="80" rx="10" fill="var(--gist-bg)" stroke="var(--svg-accent)" stroke-width="1.8"/>
  <text x="117" y="82" text-anchor="middle" font-weight="700">int hp = 100;</text>
  <text x="117" y="105" text-anchor="middle" font-family="monospace" font-size="16" font-weight="700">100</text>
  <text x="117" y="126" text-anchor="middle" font-size="10.5" fill="var(--svg-muted)">门牌号 0x1004</text>

  <rect x="240" y="24" width="210" height="58" rx="9" fill="var(--ok-soft)" stroke="var(--svg-ok)" stroke-width="1.5"/>
  <text x="345" y="48" text-anchor="middle" font-weight="700">int&amp; r = hp; （引用）</text>
  <text x="345" y="68" text-anchor="middle" font-size="11" fill="var(--svg-muted)">同一个盒子的外号 · 不可为空/换绑</text>
  <path d="M 240 53 L 194 78" stroke="var(--svg-ok)" stroke-width="1.8" stroke-dasharray="4 2" marker-end="url(#arr-ok)"/>

  <rect x="240" y="106" width="210" height="72" rx="9" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.5"/>
  <text x="345" y="129" text-anchor="middle" font-weight="700">int* p = &amp;hp; （指针）</text>
  <text x="345" y="150" text-anchor="middle" font-family="monospace" font-size="13" fill="var(--svg-accent)">0x1004</text>
  <text x="345" y="168" text-anchor="middle" font-size="10.5" fill="var(--svg-muted)">独立纸条（门牌 0x1008）· 可换指别人</text>
  <path d="M 240 142 L 194 114" stroke="var(--svg-accent)" stroke-width="1.8" marker-end="url(#arr)"/>

  <rect x="492" y="106" width="176" height="72" rx="9" fill="var(--warn-bg)" stroke="var(--svg-warn)" stroke-width="1.5"/>
  <text x="580" y="129" text-anchor="middle" font-weight="700">int* np = nullptr;</text>
  <text x="580" y="150" text-anchor="middle" font-family="monospace" font-size="13" fill="var(--svg-warn)">0x0 (空纸条)</text>
  <text x="580" y="168" text-anchor="middle" font-size="10.5" fill="var(--svg-muted)">*np 直接崩溃，先判空！</text>
</g></svg>""",

    "build_pipeline": f"""<svg class="svg-fig" viewBox="0 0 740 170" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="编译链接四步流水线">
{SVG_DEFS}
<rect x="0" y="0" width="740" height="170" rx="12" fill="var(--svg-bg)" stroke="var(--border)"/>
<g font-family="sans-serif" font-size="11.5" text-anchor="middle" fill="var(--svg-text)">
  <rect x="18" y="42" width="106" height="60" rx="8" fill="var(--svg-box)" stroke="var(--border)" stroke-width="1.4"/>
  <text x="71" y="67" font-weight="700">.cpp + .h</text><text x="71" y="86" font-size="10" fill="var(--svg-muted)">源代码</text>
  <line x1="124" y1="72" x2="148" y2="72" stroke="var(--svg-accent)" stroke-width="1.8" marker-end="url(#arr)"/>

  <rect x="150" y="42" width="108" height="60" rx="8" fill="var(--gist-bg)" stroke="var(--svg-accent)" stroke-width="1.4"/>
  <text x="204" y="67" font-weight="700">① 预处理</text><text x="204" y="86" font-size="10" fill="var(--svg-muted)">展开 #include/宏</text>
  <line x1="258" y1="72" x2="282" y2="72" stroke="var(--svg-accent)" stroke-width="1.8" marker-end="url(#arr)"/>

  <rect x="284" y="42" width="108" height="60" rx="8" fill="var(--gist-bg)" stroke="var(--svg-accent)" stroke-width="1.4"/>
  <text x="338" y="67" font-weight="700">② 编译</text><text x="338" y="86" font-size="10" fill="var(--svg-muted)">语法检查 → 汇编</text>
  <line x1="392" y1="72" x2="416" y2="72" stroke="var(--svg-accent)" stroke-width="1.8" marker-end="url(#arr)"/>

  <rect x="418" y="42" width="108" height="60" rx="8" fill="var(--gist-bg)" stroke="var(--svg-accent)" stroke-width="1.4"/>
  <text x="472" y="67" font-weight="700">③ 汇编</text><text x="472" y="86" font-size="10" fill="var(--svg-muted)">生成 .o / .obj</text>
  <line x1="526" y1="72" x2="550" y2="72" stroke="var(--svg-ok)" stroke-width="1.8" marker-end="url(#arr-ok)"/>

  <rect x="552" y="42" width="168" height="60" rx="8" fill="var(--ok-soft)" stroke="var(--svg-ok)" stroke-width="1.6"/>
  <text x="636" y="67" font-weight="700">④ 链接 → 可执行程序</text><text x="636" y="86" font-size="10" fill="var(--svg-muted)">.exe / Mac·Linux 二进制</text>

  <text x="636" y="130" font-size="10.5" fill="var(--svg-muted)">静态库 .a / .lib（拷入） · 动态库 .so / .dylib / .dll（运行时加载）</text>
  <line x1="636" y1="116" x2="636" y2="104" stroke="var(--svg-ok)" stroke-width="1.4" marker-end="url(#arr-ok)"/>
  <text x="338" y="130" font-size="10.5" fill="var(--svg-warn)">常见报错：not declared = 编译期 | undefined reference / LNK2019 = 链接期</text>
</g></svg>""",

    "vtable": f"""<svg class="svg-fig" viewBox="0 0 700 205" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="虚指针 vptr 与虚表 vtable">
{SVG_DEFS}
<rect x="0" y="0" width="700" height="205" rx="12" fill="var(--svg-bg)" stroke="var(--border)"/>
<g font-family="sans-serif" font-size="11.5" fill="var(--svg-text)">
  <rect x="28" y="34" width="166" height="66" rx="8" fill="var(--svg-box)" stroke="var(--svg-accent)" stroke-width="1.5"/>
  <text x="111" y="54" text-anchor="middle" font-weight="700">Circle 对象</text>
  <rect x="38" y="62" width="146" height="28" rx="4" fill="var(--gist-bg)" stroke="var(--svg-accent)"/>
  <text x="111" y="80" text-anchor="middle" font-family="monospace">vptr (8 bytes)</text>

  <rect x="28" y="118" width="166" height="66" rx="8" fill="var(--svg-box)" stroke="var(--svg-ok)" stroke-width="1.5"/>
  <text x="111" y="138" text-anchor="middle" font-weight="700">Rect 对象</text>
  <rect x="38" y="146" width="146" height="28" rx="4" fill="var(--ok-soft)" stroke="var(--svg-ok)"/>
  <text x="111" y="164" text-anchor="middle" font-family="monospace">vptr (8 bytes)</text>

  <rect x="260" y="30" width="190" height="72" rx="8" fill="var(--svg-box2)" stroke="var(--svg-accent)" stroke-width="1.4"/>
  <text x="355" y="50" text-anchor="middle" font-weight="700">Circle vtable</text>
  <text x="355" y="70" text-anchor="middle" font-family="monospace" font-size="11">[0] ~Circle()</text>
  <text x="355" y="88" text-anchor="middle" font-family="monospace" font-size="11">[1] Circle::area()</text>

  <rect x="260" y="116" width="190" height="72" rx="8" fill="var(--svg-box2)" stroke="var(--svg-ok)" stroke-width="1.4"/>
  <text x="355" y="136" text-anchor="middle" font-weight="700">Rect vtable</text>
  <text x="355" y="156" text-anchor="middle" font-family="monospace" font-size="11">[0] ~Rect()</text>
  <text x="355" y="174" text-anchor="middle" font-family="monospace" font-size="11">[1] Rect::area()</text>

  <line x1="184" y1="76" x2="256" y2="66" stroke="var(--svg-accent)" stroke-width="1.8" marker-end="url(#arr)"/>
  <line x1="184" y1="160" x2="256" y2="152" stroke="var(--svg-ok)" stroke-width="1.8" marker-end="url(#arr-ok)"/>

  <rect x="510" y="52" width="160" height="44" rx="8" fill="var(--svg-box)" stroke="var(--svg-accent)"/>
  <text x="590" y="78" text-anchor="middle" font-family="monospace">3.14 * r * r</text>
  <rect x="510" y="128" width="160" height="44" rx="8" fill="var(--svg-box)" stroke="var(--svg-ok)"/>
  <text x="590" y="154" text-anchor="middle" font-family="monospace">w * h</text>
  <line x1="450" y1="84" x2="506" y2="74" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>
  <line x1="450" y1="168" x2="506" y2="150" stroke="var(--svg-ok)" stroke-width="1.6" marker-end="url(#arr-ok)"/>
</g></svg>""",

    "git_flow": f"""<svg class="svg-fig" viewBox="0 0 700 165" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Git 分支与合并流程图">
{SVG_DEFS}
<rect x="0" y="0" width="700" height="165" rx="12" fill="var(--svg-bg)" stroke="var(--border)"/>
<g font-family="sans-serif" font-size="11.5" fill="var(--svg-text)">
  <line x1="110" y1="54" x2="585" y2="54" stroke="var(--svg-accent)" stroke-width="3"/>
  <path d="M 220 54 C 245 54, 245 112, 285 112 L 465 112 C 505 112, 505 54, 535 54" fill="none" stroke="var(--svg-ok)" stroke-width="3"/>
  <circle cx="130" cy="54" r="13" fill="var(--svg-accent)"/><text x="130" y="58" text-anchor="middle" fill="#fff" font-size="10" font-weight="700">C1</text>
  <circle cx="220" cy="54" r="13" fill="var(--svg-accent)"/><text x="220" y="58" text-anchor="middle" fill="#fff" font-size="10" font-weight="700">C2</text>
  <circle cx="380" cy="54" r="13" fill="var(--svg-accent)"/><text x="380" y="58" text-anchor="middle" fill="#fff" font-size="10" font-weight="700">C4</text>
  <circle cx="535" cy="54" r="15" fill="var(--svg-warn)"/><text x="535" y="58" text-anchor="middle" fill="#fff" font-size="10" font-weight="700">M</text>

  <circle cx="310" cy="112" r="13" fill="var(--svg-ok)"/><text x="310" y="116" text-anchor="middle" fill="#fff" font-size="10" font-weight="700">F1</text>
  <circle cx="430" cy="112" r="13" fill="var(--svg-ok)"/><text x="430" y="116" text-anchor="middle" fill="#fff" font-size="10" font-weight="700">F2</text>

  <text x="52" y="58" font-weight="700" fill="var(--svg-accent)">main</text>
  <text x="175" y="116" font-weight="700" fill="var(--svg-ok)">feat/todo</text>
  <text x="535" y="28" text-anchor="middle" font-size="10.5" fill="var(--svg-warn)">git merge 合并</text>
  <text x="310" y="146" text-anchor="middle" font-size="10.5" fill="var(--svg-muted)">git switch -c feat/todo（独立开发不搞坏主线）</text>
</g></svg>""",

    "tcp_handshake": f"""<svg class="svg-fig" viewBox="0 0 700 245" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="TCP 三次握手与四次挥手">
{SVG_DEFS}
<rect x="0" y="0" width="700" height="245" rx="12" fill="var(--svg-bg)" stroke="var(--border)"/>
<g font-family="sans-serif" font-size="11.5" fill="var(--svg-text)">
  <text x="175" y="22" text-anchor="middle" font-weight="700" fill="var(--svg-accent)">建立连接：三次握手</text>
  <text x="90" y="44" text-anchor="middle" font-weight="600">客户端</text><text x="260" y="44" text-anchor="middle" font-weight="600">服务端</text>
  <line x1="90" y1="52" x2="90" y2="215" stroke="var(--svg-muted)" stroke-width="2"/>
  <line x1="260" y1="52" x2="260" y2="215" stroke="var(--svg-muted)" stroke-width="2"/>
  <line x1="92" y1="74" x2="256" y2="96" stroke="var(--svg-accent)" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="175" y="76" text-anchor="middle" font-size="10.5">① SYN（在吗？）</text>
  <line x1="258" y1="118" x2="94" y2="140" stroke="var(--svg-accent)" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="175" y="121" text-anchor="middle" font-size="10.5">② SYN + ACK（在！听见没？）</text>
  <line x1="92" y1="164" x2="256" y2="186" stroke="var(--svg-ok)" stroke-width="1.8" marker-end="url(#arr-ok)"/>
  <text x="175" y="167" text-anchor="middle" font-size="10.5">③ ACK（听见啦，开聊！）</text>

  <line x1="350" y1="20" x2="350" y2="225" stroke="var(--border)" stroke-dasharray="4 4"/>

  <text x="525" y="22" text-anchor="middle" font-weight="700" fill="var(--svg-warn)">断开连接：四次挥手</text>
  <text x="440" y="44" text-anchor="middle" font-weight="600">主动方</text><text x="610" y="44" text-anchor="middle" font-weight="600">被动方</text>
  <line x1="440" y1="52" x2="440" y2="220" stroke="var(--svg-muted)" stroke-width="2"/>
  <line x1="610" y1="52" x2="610" y2="220" stroke="var(--svg-muted)" stroke-width="2"/>
  <line x1="442" y1="68" x2="606" y2="86" stroke="var(--svg-warn)" stroke-width="1.8" marker-end="url(#arr-warn)"/>
  <text x="525" y="70" text-anchor="middle" font-size="10.5">① FIN（我说完了）</text>
  <line x1="608" y1="104" x2="444" y2="122" stroke="var(--svg-accent)" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="525" y="106" text-anchor="middle" font-size="10.5">② ACK（收到）</text>
  <line x1="608" y1="142" x2="444" y2="160" stroke="var(--svg-warn)" stroke-width="1.8" marker-end="url(#arr-warn)"/>
  <text x="525" y="144" text-anchor="middle" font-size="10.5">③ FIN（我也说完了）</text>
  <line x1="442" y1="178" x2="606" y2="196" stroke="var(--svg-ok)" stroke-width="1.8" marker-end="url(#arr-ok)"/>
  <text x="525" y="180" text-anchor="middle" font-size="10.5">④ ACK（拜拜！）</text>
  <rect x="382" y="196" width="114" height="22" rx="5" fill="var(--warn-bg)" stroke="var(--svg-warn)"/>
  <text x="439" y="211" text-anchor="middle" font-size="9.5">等 TIME_WAIT (2MSL)</text>
</g></svg>""",

    "epoll_vs_select": f"""<svg class="svg-fig" viewBox="0 0 700 205" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="select vs epoll / kqueue / IOCP">
{SVG_DEFS}
<rect x="0" y="0" width="700" height="205" rx="12" fill="var(--svg-bg)" stroke="var(--border)"/>
<g font-family="sans-serif" font-size="11.5" fill="var(--svg-text)">
  <rect x="24" y="24" width="308" height="158" rx="10" fill="var(--svg-box)" stroke="var(--svg-warn)" stroke-width="1.5"/>
  <text x="178" y="48" text-anchor="middle" font-weight="700" fill="var(--svg-warn)">select / poll — O(n) 挨个点名</text>
  <text x="178" y="72" text-anchor="middle" font-size="10.5" fill="var(--svg-muted)">每次调用都把全部 10,000 个 fd 拷进内核逐个扫</text>
  <g font-family="monospace" font-size="10" text-anchor="middle">
    <rect x="44" y="92" width="38" height="26" rx="4" fill="var(--svg-box2)" stroke="var(--border)"/><text x="63" y="109">idle</text>
    <rect x="88" y="92" width="38" height="26" rx="4" fill="var(--ok-soft)" stroke="var(--svg-ok)"/><text x="107" y="109">ACT</text>
    <rect x="132" y="92" width="38" height="26" rx="4" fill="var(--svg-box2)" stroke="var(--border)"/><text x="151" y="109">idle</text>
    <rect x="176" y="92" width="38" height="26" rx="4" fill="var(--svg-box2)" stroke="var(--border)"/><text x="195" y="109">idle</text>
    <rect x="220" y="92" width="38" height="26" rx="4" fill="var(--ok-soft)" stroke="var(--svg-ok)"/><text x="239" y="109">ACT</text>
    <rect x="264" y="92" width="46" height="26" rx="4" fill="var(--svg-box2)" stroke="var(--border)"/><text x="287" y="109">...1w</text>
  </g>
  <text x="178" y="152" text-anchor="middle" font-size="11">连接多且空闲时，大量 CPU 浪费在空扫！</text>

  <rect x="368" y="24" width="308" height="158" rx="10" fill="var(--svg-box)" stroke="var(--svg-ok)" stroke-width="1.6"/>
  <text x="522" y="48" text-anchor="middle" font-weight="700" fill="var(--svg-ok)">epoll（Linux）/ kqueue（Mac）— O(1)</text>
  <text x="522" y="72" text-anchor="middle" font-size="10.5" fill="var(--svg-muted)">内核维护事件表，只通过回调返回活跃的那几个！</text>
  <rect x="394" y="92" width="110" height="44" rx="6" fill="var(--gist-bg)" stroke="var(--svg-accent)"/>
  <text x="449" y="110" text-anchor="middle" font-size="10.5" font-weight="700">内核监听表</text>
  <text x="449" y="126" text-anchor="middle" font-size="9.5" fill="var(--svg-muted)">10,000 连接</text>
  <line x1="504" y1="114" x2="538" y2="114" stroke="var(--svg-ok)" stroke-width="1.8" marker-end="url(#arr-ok)"/>
  <rect x="542" y="92" width="112" height="44" rx="6" fill="var(--ok-soft)" stroke="var(--svg-ok)"/>
  <text x="598" y="110" text-anchor="middle" font-size="10.5" font-weight="700">就绪链表</text>
  <text x="598" y="126" text-anchor="middle" font-size="10">仅 2 个活跃!</text>
  <text x="522" y="160" text-anchor="middle" font-size="10.5" fill="var(--svg-muted)">Windows 对应异步完成端口 IOCP · 跨平台选 Boost.Asio</text>
</g></svg>""",

    "bplus_tree": f"""<svg class="svg-fig" viewBox="0 0 700 205" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="MySQL B+树索引结构">
{SVG_DEFS}
<rect x="0" y="0" width="700" height="205" rx="12" fill="var(--svg-bg)" stroke="var(--border)"/>
<g font-family="sans-serif" font-size="11.5" text-anchor="middle" fill="var(--svg-text)">
  <rect x="265" y="18" width="170" height="36" rx="7" fill="var(--gist-bg)" stroke="var(--svg-accent)" stroke-width="1.6"/>
  <text x="350" y="40" font-weight="700">根页 [ 20 | 50 ]（仅存路标）</text>
  <line x1="305" y1="54" x2="145" y2="82" stroke="var(--svg-accent)" stroke-width="1.5" marker-end="url(#arr)"/>
  <line x1="350" y1="54" x2="350" y2="82" stroke="var(--svg-accent)" stroke-width="1.5" marker-end="url(#arr)"/>
  <line x1="395" y1="54" x2="555" y2="82" stroke="var(--svg-accent)" stroke-width="1.5" marker-end="url(#arr)"/>

  <rect x="70" y="84" width="150" height="32" rx="6" fill="var(--svg-box)" stroke="var(--svg-accent)"/>
  <text x="145" y="104">[ 5 | 12 ]</text>
  <rect x="275" y="84" width="150" height="32" rx="6" fill="var(--svg-box)" stroke="var(--svg-accent)"/>
  <text x="350" y="104">[ 25 | 38 ]</text>
  <rect x="480" y="84" width="150" height="32" rx="6" fill="var(--svg-box)" stroke="var(--svg-accent)"/>
  <text x="555" y="104">[ 60 | 88 ]</text>

  <line x1="145" y1="116" x2="145" y2="142" stroke="var(--svg-ok)" stroke-width="1.5" marker-end="url(#arr-ok)"/>
  <line x1="350" y1="116" x2="350" y2="142" stroke="var(--svg-ok)" stroke-width="1.5" marker-end="url(#arr-ok)"/>
  <line x1="555" y1="116" x2="555" y2="142" stroke="var(--svg-ok)" stroke-width="1.5" marker-end="url(#arr-ok)"/>

  <rect x="42" y="144" width="186" height="36" rx="6" fill="var(--ok-soft)" stroke="var(--svg-ok)" stroke-width="1.5"/>
  <text x="135" y="166">叶子: 1, 5, 8, 12, 19</text>
  <rect x="257" y="144" width="186" height="36" rx="6" fill="var(--ok-soft)" stroke="var(--svg-ok)" stroke-width="1.5"/>
  <text x="350" y="166">叶子: 20, 25, 31, 38, 44</text>
  <rect x="472" y="144" width="186" height="36" rx="6" fill="var(--ok-soft)" stroke="var(--svg-ok)" stroke-width="1.5"/>
  <text x="565" y="166">叶子: 50, 60, 77, 88, 99</text>
  <line x1="228" y1="162" x2="255" y2="162" stroke="var(--svg-ok)" stroke-width="1.8" marker-end="url(#arr-ok)"/>
  <line x1="443" y1="162" x2="470" y2="162" stroke="var(--svg-ok)" stroke-width="1.8" marker-end="url(#arr-ok)"/>
  <text x="350" y="196" font-size="10.5" fill="var(--svg-muted)">百万级数据常仅 3–4 层（少读磁盘），叶子链表天然加速 BETWEEN 范围查询</text>
</g></svg>""",

    "double_buffer": f"""<svg class="svg-fig" viewBox="0 0 720 185" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="双缓冲异步日志">
{SVG_DEFS}
<rect x="0" y="0" width="720" height="185" rx="12" fill="var(--svg-bg)" stroke="var(--border)"/>
<g font-family="sans-serif" font-size="11.5" text-anchor="middle" fill="var(--svg-text)">
  <rect x="20" y="28" width="124" height="34" rx="7" fill="var(--svg-box)" stroke="var(--svg-accent)"/>
  <text x="82" y="49">业务线程 1</text>
  <rect x="20" y="74" width="124" height="34" rx="7" fill="var(--svg-box)" stroke="var(--svg-accent)"/>
  <text x="82" y="95">业务线程 2</text>
  <rect x="20" y="120" width="124" height="34" rx="7" fill="var(--svg-box)" stroke="var(--svg-accent)"/>
  <text x="82" y="141">业务线程 N</text>

  <line x1="144" y1="45" x2="188" y2="85" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>
  <line x1="144" y1="91" x2="188" y2="91" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>
  <line x1="144" y1="137" x2="188" y2="98" stroke="var(--svg-accent)" stroke-width="1.6" marker-end="url(#arr)"/>

  <rect x="192" y="54" width="132" height="76" rx="9" fill="var(--gist-bg)" stroke="var(--svg-accent)" stroke-width="1.7"/>
  <text x="258" y="80" font-weight="700">前端缓冲 bufA</text>
  <text x="258" y="100" font-size="10.5" fill="var(--svg-muted)">内存追加 · 微秒返回</text>
  <text x="258" y="117" font-size="9.5" fill="var(--svg-accent)">短锁保护</text>

  <line x1="324" y1="84" x2="386" y2="84" stroke="var(--svg-warn)" stroke-width="2" marker-end="url(#arr-warn)"/>
  <line x1="386" y1="100" x2="324" y2="100" stroke="var(--svg-warn)" stroke-width="2" marker-end="url(#arr-warn)"/>
  <text x="355" y="72" font-size="10" font-weight="700" fill="var(--svg-warn)">O(1) swap</text>
  <text x="355" y="119" font-size="9.5" fill="var(--svg-muted)">交换指针</text>

  <rect x="390" y="54" width="132" height="76" rx="9" fill="var(--ok-soft)" stroke="var(--svg-ok)" stroke-width="1.7"/>
  <text x="456" y="80" font-weight="700">后端缓冲 bufB</text>
  <text x="456" y="100" font-size="10.5" fill="var(--svg-muted)">满批/定时/析构触发</text>
  <text x="456" y="117" font-size="9.5" fill="var(--svg-ok)">无锁批量写入</text>

  <line x1="522" y1="92" x2="564" y2="92" stroke="var(--svg-ok)" stroke-width="1.8" marker-end="url(#arr-ok)"/>
  <rect x="568" y="54" width="130" height="76" rx="9" fill="var(--svg-box)" stroke="var(--svg-ok)" stroke-width="1.5"/>
  <text x="633" y="84" font-weight="700">后台写线程</text>
  <text x="633" y="104" font-size="10.5" fill="var(--svg-muted)">→ app.log 硬盘</text>
</g></svg>""",
}
