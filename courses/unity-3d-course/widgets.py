# -*- coding: utf-8 -*-
"""Zero-dependency offline interactive labs for the Unity 3D HTML course manual."""

WIDGET_HTML = {
    "coords3d": """
<div class="lab-card" id="lab-coords3d">
  <div class="lab-head">
    <span class="lab-title">🧪 交互实验 1：3D 左手坐标系 & Transform 实时预览</span>
    <div class="lab-actions">
      <button type="button" class="lab-btn lab-btn-active" id="c3dModeGlobal" onclick="c3dSetSpace('global')">Global 世界轴</button>
      <button type="button" class="lab-btn" id="c3dModeLocal" onclick="c3dSetSpace('local')">Local 局部轴</button>
      <button type="button" class="lab-btn" onclick="c3dReset()">重置</button>
    </div>
  </div>
  <div class="lab-grid">
    <div class="lab-stage">
      <canvas id="c3dCanvas" width="380" height="270"></canvas>
      <div class="lab-hint">拖动画面可旋转观察视角 · <span style="color:#ef4444">红=X(右)</span> · <span style="color:#22c55e">绿=Y(上)</span> · <span style="color:#3b82f6">蓝=Z(前)</span></div>
    </div>
    <div class="lab-controls">
      <div class="lab-ctrl-group">
        <div class="lab-ctrl-label"><span>Position X (左右)</span><b id="c3dPxV">0.0</b></div>
        <input type="range" min="-2" max="2" step="0.1" value="0" id="c3dPx" oninput="c3dDraw()">
      </div>
      <div class="lab-ctrl-group">
        <div class="lab-ctrl-label"><span>Position Y (上下)</span><b id="c3dPyV">0.5</b></div>
        <input type="range" min="0" max="2" step="0.1" value="0.5" id="c3dPy" oninput="c3dDraw()">
      </div>
      <div class="lab-ctrl-group">
        <div class="lab-ctrl-label"><span>Position Z (前后)</span><b id="c3dPzV">0.0</b></div>
        <input type="range" min="-2" max="2" step="0.1" value="0" id="c3dPz" oninput="c3dDraw()">
      </div>
      <div class="lab-ctrl-group">
        <div class="lab-ctrl-label"><span>Rotation Y (水平转身)</span><b id="c3dRyV">0°</b></div>
        <input type="range" min="-180" max="180" step="5" value="0" id="c3dRy" oninput="c3dDraw()">
      </div>
      <div class="lab-ctrl-group">
        <div class="lab-ctrl-label"><span>Scale (整体缩放)</span><b id="c3dScV">1.0</b></div>
        <input type="range" min="0.5" max="1.6" step="0.1" value="1" id="c3dSc" oninput="c3dDraw()">
      </div>
      <div class="lab-readout" id="c3dInfo">切换 Global / Local 并转动 Rotation Y，观察三色箭头变化！</div>
    </div>
  </div>
</div>
""",
    "lifecycle": """
<div class="lab-card" id="lab-lifecycle">
  <div class="lab-head">
    <span class="lab-title">🧪 交互实验 2：Unity 生命周期与 Time.timeScale = 0 模拟器</span>
    <div class="lab-actions">
      <button type="button" class="lab-btn" onclick="lcStep()">下一步 →</button>
      <button type="button" class="lab-btn" id="lcAutoBtn" onclick="lcToggleAuto()">自动播放</button>
      <button type="button" class="lab-btn" id="lcPauseBtn" onclick="lcToggleScale()">timeScale: 1</button>
      <button type="button" class="lab-btn" onclick="lcReset()">重置</button>
    </div>
  </div>
  <div class="lc-flow" id="lcFlow"></div>
  <div class="lab-readout" id="lcInfo">点击「下一步」或「自动播放」，看看一个脚本从出生到销毁的执行顺序！</div>
</div>
""",
    "dotcross": """
<div class="lab-card" id="lab-dotcross">
  <div class="lab-head">
    <span class="lab-title">🧪 交互实验 3：点乘（前后）与叉乘（左右）视野扇形实验室</span>
    <div class="lab-actions">
      <label class="lab-inline-lbl">视野角度 <b id="dcFovV">90°</b>
        <input type="range" min="30" max="180" step="10" value="90" id="dcFov" oninput="dcDraw()">
      </label>
    </div>
  </div>
  <div class="lab-grid">
    <div class="lab-stage">
      <canvas id="dcCanvas" width="340" height="270"></canvas>
      <div class="lab-hint">直接用鼠标/手指拖动红色「敌人」圆点绕蓝色「玩家」转圈！</div>
    </div>
    <div class="lab-controls">
      <div class="lab-stat-box">
        <div class="lab-stat-row"><span>距离 Distance</span><b id="dcDist">--</b></div>
        <div class="lab-stat-row"><span>点乘 Vector3.Dot</span><b id="dcDot">--</b></div>
        <div class="lab-stat-row"><span>叉乘 Cross.y</span><b id="dcCross">--</b></div>
        <div class="lab-stat-row"><span>方位判定</span><b id="dcDir">--</b></div>
        <div class="lab-stat-row"><span>视野警戒</span><b id="dcAlert">--</b></div>
      </div>
      <div class="lab-readout">
        口诀：<b>Dot &gt; 0</b> 在前方，<b>&lt; 0</b> 在后方；Unity 左手系里 <b>Cross(forward, toEnemy).y &gt; 0</b> 在右侧，<b>&lt; 0</b> 在左侧！
      </div>
    </div>
  </div>
</div>
""",
    "ugui_anchor": """
<div class="lab-card" id="lab-ugui">
  <div class="lab-head">
    <span class="lab-title">🧪 交互实验 4：UGUI 锚点与多分辨率自适应对比</span>
    <div class="lab-actions">
      <button type="button" class="lab-btn lab-btn-active" id="uaScreen169" onclick="uaSetScreen('16:9')">16:9 横屏</button>
      <button type="button" class="lab-btn" id="uaScreen916" onclick="uaSetScreen('9:16')">9:16 竖屏</button>
      <button type="button" class="lab-btn" id="uaScreen219" onclick="uaSetScreen('21:9')">21:9 带鱼屏</button>
    </div>
  </div>
  <div class="lab-grid">
    <div class="lab-stage ua-stage-wrap">
      <div class="ua-screen" id="uaScreen">
        <div class="ua-anchor-pin" id="uaPin" title="锚点位置"></div>
        <div class="ua-box" id="uaBox">分数: 100</div>
      </div>
      <div class="lab-hint">绿色小菱形 = 锚点（Anchor）；点击右侧切换正确/错误锚点再切屏幕比例！</div>
    </div>
    <div class="lab-controls">
      <div class="ua-btn-col">
        <button type="button" class="lab-btn lab-btn-active" id="uaModeCorner" onclick="uaSetMode('corner')">✅ 右上角锚点（正确贴边）</button>
        <button type="button" class="lab-btn" id="uaModeCenter" onclick="uaSetMode('center')">❌ 中心锚点（换竖屏易裁切跑飞）</button>
        <button type="button" class="lab-btn" id="uaModeStretch" onclick="uaSetMode('stretch')">↔ 顶部拉伸锚点（自适应宽度条）</button>
      </div>
      <div class="lab-readout" id="uaInfo">当前：右上角锚点——不管切换成竖屏还是带鱼屏，分数框都稳稳贴住右上角！</div>
    </div>
  </div>
</div>
""",
    "stack_heap": """
<div class="lab-card" id="lab-gc">
  <div class="lab-head">
    <span class="lab-title">🧪 交互实验 5：栈 vs 堆内存与 GC 突然卡顿演示</span>
    <div class="lab-actions">
      <button type="button" class="lab-btn" onclick="gcAllocStack()">栈：int / Vector3</button>
      <button type="button" class="lab-btn lab-btn-warn" onclick="gcAllocBad()">堆：Update 里拼字符串 / new</button>
      <button type="button" class="lab-btn lab-btn-ok" onclick="gcAllocGood()">优化：StringBuilder / 对象池</button>
      <button type="button" class="lab-btn" onclick="gcReset()">清空</button>
    </div>
  </div>
  <div class="gc-grid">
    <div class="gc-panel">
      <div class="gc-panel-title">⚡ 栈（Stack · 快且用完自动回收，0 GC）</div>
      <div class="gc-items" id="gcStack"></div>
    </div>
    <div class="gc-panel">
      <div class="gc-panel-title">📦 堆（Heap · 垃圾满 100% 触发 GC 暂停！） <span id="gcPct">0%</span></div>
      <div class="gc-meter"><div class="gc-meter-fill" id="gcFill"></div></div>
      <div class="gc-items" id="gcHeap"></div>
    </div>
  </div>
  <div class="gc-flash" id="gcFlash">⚠️ 触发 GC 大扫除！游戏主线程被迫暂停 ≈ 32 ms（玩家体感：突然卡一下！）</div>
  <div class="lab-readout" id="gcLog">点上方按钮体验：值类型进栈不产生 GC，循环里乱 new / 拼字符串会迅速塞爆堆内存触发卡顿！</div>
</div>
""",
    "astar": """
<div class="lab-card" id="lab-astar">
  <div class="lab-head">
    <span class="lab-title">🧪 交互实验 6：A* 寻路动态演示（f = g + h）</span>
    <div class="lab-actions">
      <button type="button" class="lab-btn lab-btn-ok" onclick="asRun(false)">▶ 运行 A*</button>
      <button type="button" class="lab-btn" onclick="asRun(true)">单步演示</button>
      <button type="button" class="lab-btn" onclick="asPresetU()">U 型墙预设</button>
      <button type="button" class="lab-btn" onclick="asClearWalls()">清空墙</button>
    </div>
  </div>
  <div class="as-wrap">
    <div class="as-grid" id="asGrid"></div>
    <div class="as-legend">
      <span><i class="as-sw as-sw-s"></i>起点 S</span>
      <span><i class="as-sw as-sw-e"></i>终点 E</span>
      <span><i class="as-sw as-sw-w"></i>障碍墙（点击切换）</span>
      <span><i class="as-sw as-sw-o"></i>待探索 Open</span>
      <span><i class="as-sw as-sw-c"></i>已探索 Closed</span>
      <span><i class="as-sw as-sw-p"></i>最短路径</span>
    </div>
    <div class="lab-readout" id="asLog">点击任意空格放置/取消障碍墙，再点「运行 A*」或「单步演示」查看每格 g/h/f 值！</div>
  </div>
</div>
""",
}

WIDGET_CSS = """
.lab-card {
  margin: 18px 0 22px;
  border: 1px solid var(--border);
  border-radius: 14px;
  background: var(--bg);
  padding: 14px 16px;
}
.lab-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 12px;
  padding-bottom: 10px;
  border-bottom: 1px dashed var(--border);
}
.lab-title { font-weight: 700; font-size: 14.5px; color: var(--text); }
.lab-actions { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.lab-btn {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  border-radius: 7px;
  padding: 5px 10px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.12s;
}
.lab-btn:hover { border-color: var(--accent); color: var(--accent); }
.lab-btn-active { background: var(--accent); color: #fff !important; border-color: var(--accent); }
.lab-btn-ok { background: var(--ok-soft); border-color: var(--ok); color: var(--ok); }
.lab-btn-warn { background: var(--warn-soft); border-color: var(--warn); color: var(--warn); }
.lab-inline-lbl { font-size: 12.5px; display: flex; align-items: center; gap: 6px; color: var(--muted); }
.lab-grid {
  display: grid;
  grid-template-columns: minmax(260px, 1.15fr) 1fr;
  gap: 14px;
  align-items: center;
}
.lab-stage {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px;
  text-align: center;
}
.lab-stage canvas {
  width: 100%;
  max-width: 380px;
  height: auto;
  display: block;
  margin: 0 auto;
  border-radius: 8px;
  touch-action: none;
  cursor: grab;
}
.lab-stage canvas:active { cursor: grabbing; }
.lab-hint { font-size: 11.8px; color: var(--muted); margin-top: 6px; }
.lab-controls { display: flex; flex-direction: column; gap: 9px; }
.lab-ctrl-group { display: flex; flex-direction: column; gap: 2px; }
.lab-ctrl-label { display: flex; justify-content: space-between; font-size: 12.5px; color: var(--muted); }
.lab-ctrl-label b { color: var(--text); font-variant-numeric: tabular-nums; }
.lab-controls input[type="range"] { width: 100%; accent-color: var(--accent); }
.lab-readout {
  margin-top: 6px;
  padding: 9px 11px;
  border-radius: 8px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: 12.8px;
  line-height: 1.55;
  color: var(--text);
}
.lab-stat-box {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.lab-stat-row {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  border-bottom: 1px dashed var(--border);
  padding-bottom: 4px;
}
.lab-stat-row:last-child { border-bottom: none; padding-bottom: 0; }

/* Lifecycle lab */
.lc-flow {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  justify-content: center;
  padding: 10px 4px;
}
.lc-node {
  padding: 7px 11px;
  border-radius: 9px;
  border: 1.5px solid var(--border);
  background: var(--surface);
  font-size: 12.5px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s;
}
.lc-node small { display: block; font-weight: 400; font-size: 11px; color: var(--muted); }
.lc-node.active {
  border-color: var(--accent);
  background: var(--accent-soft);
  color: var(--accent);
  transform: translateY(-2px);
  box-shadow: 0 3px 10px rgba(37, 99, 235, 0.2);
}
.lc-node.frozen { opacity: 0.4; border-style: dashed; }
.lc-arrow { color: var(--muted); font-weight: 700; }

/* UGUI anchor lab */
.ua-stage-wrap { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 220px; }
.ua-screen {
  position: relative;
  width: 288px;
  height: 162px;
  background: linear-gradient(135deg, #1e293b, #334155);
  border: 3px solid #64748b;
  border-radius: 10px;
  overflow: hidden;
  transition: width 0.28s ease, height 0.28s ease;
}
.ua-box {
  position: absolute;
  padding: 6px 10px;
  border-radius: 6px;
  background: #2563eb;
  color: #fff;
  font-size: 12px;
  font-weight: 700;
  white-space: nowrap;
  text-align: center;
  transition: all 0.28s ease;
  box-shadow: 0 2px 8px rgba(0,0,0,0.35);
}
.ua-anchor-pin {
  position: absolute;
  width: 10px;
  height: 10px;
  background: #10b981;
  border: 2px solid #fff;
  transform: translate(-50%, -50%) rotate(45deg);
  z-index: 3;
  transition: all 0.28s ease;
}
.ua-btn-col { display: flex; flex-direction: column; gap: 7px; }
.ua-btn-col .lab-btn { text-align: left; padding: 8px 10px; }

/* GC lab */
.gc-grid { display: grid; grid-template-columns: 1fr 1.35fr; gap: 12px; }
.gc-panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px;
  min-height: 130px;
}
.gc-panel-title { font-size: 12.5px; font-weight: 700; margin-bottom: 8px; display: flex; justify-content: space-between; }
.gc-meter { height: 9px; border-radius: 999px; background: var(--surface-2); overflow: hidden; margin-bottom: 8px; }
.gc-meter-fill { height: 100%; width: 0%; background: var(--ok); transition: width 0.22s, background 0.22s; }
.gc-items { display: flex; flex-wrap: wrap; gap: 5px; }
.gc-chip {
  font-size: 11px;
  padding: 3px 7px;
  border-radius: 5px;
  background: var(--accent-soft);
  color: var(--accent);
  font-family: Consolas, monospace;
}
.gc-chip.garbage { background: rgba(239, 68, 68, 0.14); color: #dc2626; }
.gc-chip.stack { background: var(--ok-soft); color: var(--ok); }
.gc-flash {
  display: none;
  margin-top: 8px;
  padding: 8px 12px;
  border-radius: 8px;
  background: #dc2626;
  color: #fff;
  font-size: 12.8px;
  font-weight: 700;
  text-align: center;
}
.gc-flash.show { display: block; animation: gcPulse 0.45s ease; }
@keyframes gcPulse { 0% { transform: scale(0.98); } 50% { transform: scale(1.015); } 100% { transform: scale(1); } }

/* A* lab */
.as-wrap { display: flex; flex-direction: column; align-items: center; gap: 8px; }
.as-grid {
  display: grid;
  grid-template-columns: repeat(8, 42px);
  grid-template-rows: repeat(6, 42px);
  gap: 4px;
  user-select: none;
}
.as-cell {
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--surface);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 10px;
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
}
.as-cell b { font-size: 12px; }
.as-cell.wall { background: #334155; border-color: #1e293b; color: #94a3b8; }
.as-cell.start { background: #10b981; border-color: #059669; color: #fff; font-weight: 700; }
.as-cell.end { background: #ef4444; border-color: #dc2626; color: #fff; font-weight: 700; }
.as-cell.open { background: rgba(59, 130, 246, 0.22); border-color: #3b82f6; }
.as-cell.closed { background: var(--surface-2); color: var(--muted); }
.as-cell.path { background: #f59e0b; border-color: #d97706; color: #fff; font-weight: 700; }
.as-legend { display: flex; flex-wrap: wrap; gap: 10px; font-size: 11.8px; color: var(--muted); justify-content: center; }
.as-sw { display: inline-block; width: 11px; height: 11px; border-radius: 3px; vertical-align: middle; margin-right: 4px; }
.as-sw-s { background: #10b981; }
.as-sw-e { background: #ef4444; }
.as-sw-w { background: #334155; }
.as-sw-o { background: rgba(59, 130, 246, 0.45); }
.as-sw-c { background: #94a3b8; }
.as-sw-p { background: #f59e0b; }

/* Collapsible reference answer box */
details.ans-box {
  margin: 10px 0 22px;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface-2);
  padding: 2px 14px;
}
details.ans-box > summary {
  cursor: pointer;
  padding: 9px 2px;
  font-size: 13.8px;
  font-weight: 700;
  color: var(--accent);
  list-style: none;
  user-select: none;
}
details.ans-box > summary::-webkit-details-marker { display: none; }
details.ans-box > summary::before { content: "▸ "; display: inline-block; transition: transform 0.15s; }
details.ans-box[open] > summary::before { content: "▾ "; }
details.ans-box[open] { padding-bottom: 12px; }
details.ans-box .ans-body { font-size: 14.2px; border-top: 1px dashed var(--border); padding-top: 8px; }

@media (max-width: 760px) {
  .lab-grid, .gc-grid { grid-template-columns: 1fr; }
  .as-grid { grid-template-columns: repeat(8, 34px); grid-template-rows: repeat(6, 34px); }
}
@media print {
  .lab-card { break-inside: avoid; }
  .lab-actions, .lab-controls input { display: none; }
  details.ans-box { display: block; }
}
"""

WIDGET_JS = r"""
// =========================================================================
// Interactive Lab 1: 3D Left-Hand Coordinate System (Canvas Projection)
// =========================================================================
let c3dSpace = 'global', c3dYaw = -0.62, c3dPitch = 0.42, c3dDrag = false, c3dLX = 0, c3dLY = 0;

function c3dSetSpace(mode) {
  c3dSpace = mode;
  document.getElementById('c3dModeGlobal').classList.toggle('lab-btn-active', mode === 'global');
  document.getElementById('c3dModeLocal').classList.toggle('lab-btn-active', mode === 'local');
  document.getElementById('c3dInfo').textContent = mode === 'global'
    ? 'Global 世界轴：不管方块怎么转，红绿蓝箭头始终朝世界固定方向。'
    : 'Local 局部轴：转动 Rotation Y 后，箭头跟着方块自己的正前方（蓝 Z）一起转！';
  c3dDraw();
}
function c3dReset() {
  document.getElementById('c3dPx').value = 0;
  document.getElementById('c3dPy').value = 0.5;
  document.getElementById('c3dPz').value = 0;
  document.getElementById('c3dRy').value = 0;
  document.getElementById('c3dSc').value = 1;
  c3dYaw = -0.62; c3dPitch = 0.42;
  c3dDraw();
}
function c3dProj(x, y, z, w, h) {
  // Unity left-hand: +X right, +Y up, +Z forward
  const cy = Math.cos(c3dYaw), sy = Math.sin(c3dYaw);
  const cp = Math.cos(c3dPitch), sp = Math.sin(c3dPitch);
  const x1 = x * cy - z * sy;
  const z1 = x * sy + z * cy;
  const y2 = y * cp - z1 * sp;
  const z2 = y * sp + z1 * cp + 7.2;
  const f = 310 / Math.max(1.2, z2);
  return { sx: w / 2 + x1 * f, sy: h / 2 - y2 * f + 18, depth: z2 };
}
function c3dRotY(x, y, z, deg) {
  const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
  // Unity LH positive Y rotation turns +Z toward +X (clockwise viewed from +Y)
  return [x * c + z * s, y, -x * s + z * c];
}
function c3dDraw() {
  const cvs = document.getElementById('c3dCanvas');
  if (!cvs) return;
  const ctx = cvs.getContext('2d'), w = cvs.width, h = cvs.height;
  const dark = document.documentElement.getAttribute('data-theme') === 'dark';
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = dark ? '#0f172a' : '#f8fafc';
  ctx.fillRect(0, 0, w, h);

  const px = parseFloat(document.getElementById('c3dPx').value);
  const py = parseFloat(document.getElementById('c3dPy').value);
  const pz = parseFloat(document.getElementById('c3dPz').value);
  const ry = parseFloat(document.getElementById('c3dRy').value);
  const sc = parseFloat(document.getElementById('c3dSc').value);
  document.getElementById('c3dPxV').textContent = px.toFixed(1);
  document.getElementById('c3dPyV').textContent = py.toFixed(1);
  document.getElementById('c3dPzV').textContent = pz.toFixed(1);
  document.getElementById('c3dRyV').textContent = ry + '°';
  document.getElementById('c3dScV').textContent = sc.toFixed(1);

  // Ground grid
  ctx.strokeStyle = dark ? '#1e293b' : '#cbd5e1';
  ctx.lineWidth = 1;
  for (let g = -3; g <= 3; g++) {
    let a = c3dProj(g, 0, -3, w, h), b = c3dProj(g, 0, 3, w, h);
    ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke();
    a = c3dProj(-3, 0, g, w, h); b = c3dProj(3, 0, g, w, h);
    ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke();
  }

  // Cube vertices
  const hs = 0.5 * sc;
  const raw = [
    [-hs,-hs,-hs],[hs,-hs,-hs],[hs,hs,-hs],[-hs,hs,-hs],
    [-hs,-hs,hs],[hs,-hs,hs],[hs,hs,hs],[-hs,hs,hs]
  ];
  const verts = raw.map(v => {
    const r = c3dRotY(v[0], v[1], v[2], ry);
    return c3dProj(r[0] + px, r[1] + py, r[2] + pz, w, h);
  });
  const faces = [
    { idx:[0,1,2,3], col:'#94a3b8' },
    { idx:[4,5,6,7], col:'#3b82f6' }, // Front +Z face highlighted blue!
    { idx:[0,4,7,3], col:'#cbd5e1' },
    { idx:[1,5,6,2], col:'#cbd5e1' },
    { idx:[3,2,6,7], col:'#e2e8f0' },
    { idx:[0,1,5,4], col:'#64748b' },
  ];
  faces.sort((a, b) => {
    const da = a.idx.reduce((s, i) => s + verts[i].depth, 0);
    const db = b.idx.reduce((s, i) => s + verts[i].depth, 0);
    return db - da;
  });
  faces.forEach(f => {
    ctx.beginPath();
    f.idx.forEach((vi, k) => k ? ctx.lineTo(verts[vi].sx, verts[vi].sy) : ctx.moveTo(verts[vi].sx, verts[vi].sy));
    ctx.closePath();
    ctx.fillStyle = f.col;
    ctx.globalAlpha = 0.78;
    ctx.fill();
    ctx.globalAlpha = 1;
    ctx.strokeStyle = dark ? '#0f172a' : '#334155';
    ctx.lineWidth = 1.2;
    ctx.stroke();
  });

  // Gizmo arrows at cube center
  const origin = c3dProj(px, py, pz, w, h);
  const axes = [
    { v:[1.4,0,0], color:'#ef4444', label:'X' },
    { v:[0,1.4,0], color:'#22c55e', label:'Y' },
    { v:[0,0,1.4], color:'#3b82f6', label:'Z' },
  ];
  axes.forEach(ax => {
    const rv = c3dSpace === 'local' ? c3dRotY(ax.v[0], ax.v[1], ax.v[2], ry) : ax.v;
    const tip = c3dProj(px + rv[0], py + rv[1], pz + rv[2], w, h);
    ctx.beginPath();
    ctx.moveTo(origin.sx, origin.sy);
    ctx.lineTo(tip.sx, tip.sy);
    ctx.strokeStyle = ax.color;
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.fillStyle = ax.color;
    ctx.beginPath(); ctx.arc(tip.sx, tip.sy, 4, 0, Math.PI * 2); ctx.fill();
    ctx.font = 'bold 12px sans-serif';
    ctx.fillText(ax.label, tip.sx + 6, tip.sy + 4);
  });
}

(function bindC3D() {
  const cvs = document.getElementById('c3dCanvas');
  if (!cvs) return;
  cvs.addEventListener('pointerdown', e => { c3dDrag = true; c3dLX = e.clientX; c3dLY = e.clientY; cvs.setPointerCapture(e.pointerId); });
  cvs.addEventListener('pointermove', e => {
    if (!c3dDrag) return;
    c3dYaw += (e.clientX - c3dLX) * 0.012;
    c3dPitch = Math.max(-1.0, Math.min(1.2, c3dPitch + (e.clientY - c3dLY) * 0.012));
    c3dLX = e.clientX; c3dLY = e.clientY;
    c3dDraw();
  });
  cvs.addEventListener('pointerup', () => c3dDrag = false);
})();

// =========================================================================
// Interactive Lab 2: Unity Lifecycle Simulator
// =========================================================================
const LC_STEPS = [
  { name:'Awake', sub:'出生初始化', desc:'最早执行一次（物体激活就跑，哪怕脚本没打勾）。适合准备自身数据，如 rb = GetComponent<Rigidbody>()。', freeze:false },
  { name:'OnEnable', sub:'启用/订阅', desc:'每次物体或脚本从关闭变成开启时执行。最适合在这里订阅事件 (+=)。', freeze:false },
  { name:'Start', sub:'第一帧前', desc:'所有 Awake 完成后、第一帧渲染前跑一次。最适合在这里找别人组件引用或读配置！', freeze:false },
  { name:'FixedUpdate', sub:'固定物理帧', desc:'默认每 0.02 秒执行一次，专管 Rigidbody 施力和物理计算。timeScale = 0 时会被冻结！', freeze:true },
  { name:'Update', sub:'每帧逻辑', desc:'每秒约 60 次，管按键输入和普通移动。注意：timeScale = 0 时依然会跑，但 Time.deltaTime 变成 0！', freeze:false },
  { name:'LateUpdate', sub:'每帧最后', desc:'等所有 Update 算完位置后执行，专管「摄像机跟随主角」，彻底告别画面抖动！', freeze:false },
  { name:'OnDisable', sub:'停用/退订', desc:'每次关闭物体或销毁前执行。必须在这里退订事件 (-=)，防止内存泄漏！', freeze:false },
  { name:'OnDestroy', sub:'彻底销毁', desc:'物体被 Destroy 或切场景时最后执行一次，适合清理临时资源或 DOKill()。', freeze:false },
];
let lcIdx = 0, lcScaleZero = false, lcTimer = null;

function lcRender() {
  const wrap = document.getElementById('lcFlow');
  if (!wrap) return;
  wrap.innerHTML = LC_STEPS.map((s, i) =>
    `<div class="lc-node ${i === lcIdx ? 'active' : ''} ${lcScaleZero && s.freeze ? 'frozen' : ''}" onclick="lcJump(${i})">${s.name}<small>${s.sub}</small></div>` +
    (i < LC_STEPS.length - 1 ? '<span class="lc-arrow">→</span>' : '')
  ).join('');
  const cur = LC_STEPS[lcIdx];
  const extra = lcScaleZero && cur.freeze ? '【当前 timeScale=0，此回调已暂停！】' : (lcScaleZero && cur.name === 'Update' ? '【timeScale=0 时仍执行，但 deltaTime=0，需用 unscaledDeltaTime】' : '');
  document.getElementById('lcInfo').textContent = `[${lcIdx + 1}/${LC_STEPS.length}] ${cur.name}()：${cur.desc} ${extra}`;
}
function lcJump(i) { lcIdx = i; lcRender(); }
function lcStep() { lcIdx = (lcIdx + 1) % LC_STEPS.length; lcRender(); }
function lcToggleScale() {
  lcScaleZero = !lcScaleZero;
  document.getElementById('lcPauseBtn').textContent = 'timeScale: ' + (lcScaleZero ? '0 (暂停)' : '1');
  document.getElementById('lcPauseBtn').classList.toggle('lab-btn-warn', lcScaleZero);
  lcRender();
}
function lcToggleAuto() {
  const btn = document.getElementById('lcAutoBtn');
  if (lcTimer) { clearInterval(lcTimer); lcTimer = null; btn.textContent = '自动播放'; }
  else { lcTimer = setInterval(lcStep, 1200); btn.textContent = '停止播放'; }
}
function lcReset() {
  if (lcTimer) lcToggleAuto();
  lcScaleZero = false; lcIdx = 0;
  document.getElementById('lcPauseBtn').textContent = 'timeScale: 1';
  document.getElementById('lcPauseBtn').classList.remove('lab-btn-warn');
  lcRender();
}

// =========================================================================
// Interactive Lab 3: Dot & Cross Product FOV Lab
// =========================================================================
let dcEx = 225, dcEy = 82, dcDrag = false;
function dcDraw() {
  const cvs = document.getElementById('dcCanvas');
  if (!cvs) return;
  const ctx = cvs.getContext('2d'), w = cvs.width, h = cvs.height;
  const px = w / 2, py = h / 2 + 24;
  const fov = parseFloat(document.getElementById('dcFov').value);
  document.getElementById('dcFovV').textContent = fov + '°';
  const dark = document.documentElement.getAttribute('data-theme') === 'dark';

  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = dark ? '#0f172a' : '#f8fafc';
  ctx.fillRect(0, 0, w, h);

  // Subtle grid rings
  ctx.strokeStyle = dark ? '#1e293b' : '#e2e8f0';
  ctx.beginPath(); ctx.arc(px, py, 105, 0, Math.PI * 2); ctx.stroke();

  // Vector from player to enemy (canvas: +X right, -Y is Unity forward +Z)
  const vx = dcEx - px, vy = dcEy - py;
  const distPx = Math.hypot(vx, vy);
  const distM = (distPx / 16).toFixed(2);
  const ux = distPx > 0.01 ? vx / distPx : 0;
  const uz = distPx > 0.01 ? -vy / distPx : 1; // Unity +Z = screen up
  // Player forward = (0, 1) in (x, z)
  const dot = uz;
  // Unity LH cross((0,0,1), (ux,0,uz)).y = ux
  const crossY = ux;
  const inFov = distPx <= 108 && dot > Math.cos((fov / 2) * Math.PI / 180);

  // Draw FOV cone (pointing up: -PI/2)
  const half = (fov / 2) * Math.PI / 180;
  ctx.beginPath();
  ctx.moveTo(px, py);
  ctx.arc(px, py, 105, -Math.PI / 2 - half, -Math.PI / 2 + half);
  ctx.closePath();
  ctx.fillStyle = inFov ? 'rgba(239, 68, 68, 0.22)' : 'rgba(59, 130, 246, 0.14)';
  ctx.fill();
  ctx.strokeStyle = inFov ? '#ef4444' : '#3b82f6';
  ctx.lineWidth = 1.5;
  ctx.stroke();

  // Forward arrow
  ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px, py - 70);
  ctx.strokeStyle = '#3b82f6'; ctx.lineWidth = 3; ctx.stroke();
  ctx.fillStyle = '#3b82f6'; ctx.font = 'bold 11px sans-serif';
  ctx.fillText('forward (+Z)', px + 6, py - 62);

  // Line to enemy
  ctx.beginPath(); ctx.setLineDash([4, 4]);
  ctx.moveTo(px, py); ctx.lineTo(dcEx, dcEy);
  ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 1.5; ctx.stroke();
  ctx.setLineDash([]);

  // Player dot
  ctx.beginPath(); ctx.arc(px, py, 11, 0, Math.PI * 2);
  ctx.fillStyle = '#2563eb'; ctx.fill();
  ctx.fillStyle = '#fff'; ctx.font = 'bold 10px sans-serif'; ctx.textAlign = 'center';
  ctx.fillText('我', px, py + 3.5);

  // Enemy dot
  ctx.beginPath(); ctx.arc(dcEx, dcEy, 12, 0, Math.PI * 2);
  ctx.fillStyle = inFov ? '#dc2626' : '#f97316'; ctx.fill();
  ctx.fillStyle = '#fff'; ctx.fillText('敌', dcEx, dcEy + 3.5);
  ctx.textAlign = 'left';

  document.getElementById('dcDist').textContent = distM + ' m';
  document.getElementById('dcDot').textContent = dot.toFixed(2);
  document.getElementById('dcCross').textContent = crossY.toFixed(2);
  const fb = dot > 0.05 ? '前方' : (dot < -0.05 ? '背后' : '正侧');
  const lr = crossY > 0.05 ? '右侧' : (crossY < -0.05 ? '左侧' : '正中');
  document.getElementById('dcDir').textContent = fb + ' · ' + lr;
  document.getElementById('dcAlert').innerHTML = inFov
    ? '<span style="color:#dc2626">🚨 进入视野！发现敌人</span>'
    : '<span style="color:#10b981">安全（未发现）</span>';
}
(function bindDC() {
  const cvs = document.getElementById('dcCanvas');
  if (!cvs) return;
  const upd = e => {
    const r = cvs.getBoundingClientRect();
    dcEx = Math.max(16, Math.min(cvs.width - 16, (e.clientX - r.left) * (cvs.width / r.width)));
    dcEy = Math.max(16, Math.min(cvs.height - 16, (e.clientY - r.top) * (cvs.height / r.height)));
    dcDraw();
  };
  cvs.addEventListener('pointerdown', e => { dcDrag = true; cvs.setPointerCapture(e.pointerId); upd(e); });
  cvs.addEventListener('pointermove', e => { if (dcDrag) upd(e); });
  cvs.addEventListener('pointerup', () => dcDrag = false);
})();

// =========================================================================
// Interactive Lab 4: UGUI Anchor Resize Simulator
// =========================================================================
let uaScreen = '16:9', uaMode = 'corner';
function uaSetScreen(s) {
  uaScreen = s;
  ['169','916','219'].forEach(k => document.getElementById('uaScreen' + k).classList.remove('lab-btn-active'));
  document.getElementById('uaScreen' + s.replace(':','')).classList.add('lab-btn-active');
  uaRender();
}
function uaSetMode(m) {
  uaMode = m;
  document.getElementById('uaModeCorner').classList.toggle('lab-btn-active', m === 'corner');
  document.getElementById('uaModeCenter').classList.toggle('lab-btn-active', m === 'center');
  document.getElementById('uaModeStretch').classList.toggle('lab-btn-active', m === 'stretch');
  uaRender();
}
function uaRender() {
  const scr = document.getElementById('uaScreen'), box = document.getElementById('uaBox'), pin = document.getElementById('uaPin');
  if (!scr) return;
  const dims = { '16:9':[288,162], '9:16':[118,210], '21:9':[330,141] }[uaScreen];
  scr.style.width = dims[0] + 'px';
  scr.style.height = dims[1] + 'px';

  // Reset inline styles
  box.style.left = box.style.right = box.style.top = box.style.bottom = box.style.width = box.style.transform = '';
  if (uaMode === 'corner') {
    pin.style.left = '100%'; pin.style.top = '0%';
    box.style.right = '10px'; box.style.top = '10px';
    box.textContent = '分数: 100';
    document.getElementById('uaInfo').textContent = '✅ 右上角锚点：无论横屏/竖屏/带鱼屏，UI 永远稳稳贴住右上角！';
  } else if (uaMode === 'center') {
    pin.style.left = '50%'; pin.style.top = '50%';
    // Offset designed for 16:9 (110px right of center, 62px above center) -> clips off screen on 9:16!
    box.style.left = (dims[0] / 2 + 52) + 'px';
    box.style.top = (dims[1] / 2 - 68) + 'px';
    box.textContent = '分数: 100';
    document.getElementById('uaInfo').textContent = uaScreen === '9:16'
      ? '❌ 坏了！中心锚点按 16:9 偏移，一换 9:16 竖屏按钮直接被切出屏幕外了！'
      : '中心锚点在 16:9 下看似正常，快点击上方「9:16 竖屏」试试灾难效果！';
  } else {
    pin.style.left = '50%'; pin.style.top = '0%';
    box.style.left = '12px'; box.style.right = '12px'; box.style.top = '10px';
    box.textContent = '顶部状态栏（自动拉伸宽度）';
    document.getElementById('uaInfo').textContent = '↔ 顶部拉伸锚点：左右各留 12px 边距，宽度自动跟随屏幕缩放！';
  }
}

// =========================================================================
// Interactive Lab 5: Stack vs Heap & GC Pause Visualizer
// =========================================================================
let gcHeapPct = 0, gcStackSeq = 0;
function gcAllocStack() {
  gcStackSeq++;
  const el = document.getElementById('gcStack');
  const names = ['int hp=100', 'Vector3 pos', 'float dt', 'bool hit'];
  const chip = document.createElement('span');
  chip.className = 'gc-chip stack';
  chip.textContent = names[gcStackSeq % names.length];
  el.appendChild(chip);
  if (el.children.length > 6) el.removeChild(el.firstChild);
  document.getElementById('gcLog').textContent = '值类型压入「栈」——函数一结束自动弹出清空，完全不产生 GC 垃圾！';
}
function gcAllocBad() {
  gcHeapPct = Math.min(100, gcHeapPct + 25);
  const el = document.getElementById('gcHeap');
  const names = ['"HP:" + 99', 'new List<>()', 'new WaitForSec', 'LINQ .ToList()'];
  const chip = document.createElement('span');
  chip.className = 'gc-chip garbage';
  chip.textContent = names[Math.floor(Math.random() * names.length)];
  el.appendChild(chip);
  gcUpdateBar();
  if (gcHeapPct >= 100) {
    const flash = document.getElementById('gcFlash');
    flash.classList.add('show');
    document.getElementById('gcLog').textContent = '堆满触发 GC.Collect()！主线程卡顿约 32ms 后才把废弃对象清掉！';
    setTimeout(() => {
      gcHeapPct = 10;
      el.innerHTML = '<span class="gc-chip">常驻对象</span>';
      gcUpdateBar();
      setTimeout(() => flash.classList.remove('show'), 900);
    }, 650);
  } else {
    document.getElementById('gcLog').textContent = '⚠️ Update() 里产生了临时堆内存垃圾！再点几下就要触发 GC 卡顿啦…';
  }
}
function gcAllocGood() {
  document.getElementById('gcLog').textContent = '✅ 使用 StringBuilder / 对象池 / 缓存 WaitForSeconds：零新增堆分配，帧率稳如一条直线！';
  const el = document.getElementById('gcHeap');
  if (!el.children.length) el.innerHTML = '<span class="gc-chip">复用缓冲池</span>';
}
function gcReset() {
  gcHeapPct = 0; gcStackSeq = 0;
  document.getElementById('gcStack').innerHTML = '';
  document.getElementById('gcHeap').innerHTML = '';
  document.getElementById('gcFlash').classList.remove('show');
  gcUpdateBar();
  document.getElementById('gcLog').textContent = '已清空，重新点击上方按钮体验吧！';
}
function gcUpdateBar() {
  const fill = document.getElementById('gcFill');
  fill.style.width = gcHeapPct + '%';
  fill.style.background = gcHeapPct >= 75 ? '#ef4444' : (gcHeapPct >= 45 ? '#f59e0b' : '#10b981');
  document.getElementById('gcPct').textContent = gcHeapPct + '%';
}

// =========================================================================
// Interactive Lab 6: A* Pathfinding Playground (8x6 Grid)
// =========================================================================
const AS_W = 8, AS_H = 6, AS_S = [1, 2], AS_E = [6, 2];
let asWalls = new Set(), asOpen = [], asClosed = new Set(), asCame = {}, asG = {}, asPath = new Set(), asDone = false, asInit = false;
function asKey(x, y) { return x + ',' + y; }
function asH(x, y) { return Math.abs(x - AS_E[0]) + Math.abs(y - AS_E[1]); }
function asPresetU() {
  asWalls = new Set(['3,1','4,1','4,2','4,3','3,3']);
  asResetSearch();
  document.getElementById('asLog').textContent = '已摆好 U 型墙！点「运行 A*」或「单步演示」看看它如何绕出死胡同！';
}
function asClearWalls() { asWalls.clear(); asResetSearch(); }
function asResetSearch() {
  asOpen = []; asClosed = new Set(); asCame = {}; asG = {}; asPath = new Set(); asDone = false; asInit = false;
  asRender();
}
function asToggleWall(x, y) {
  if ((x === AS_S[0] && y === AS_S[1]) || (x === AS_E[0] && y === AS_E[1])) return;
  const k = asKey(x, y);
  if (asWalls.has(k)) asWalls.delete(k); else asWalls.add(k);
  asResetSearch();
}
function asStepOnce() {
  if (!asInit) {
    asInit = true;
    const sk = asKey(AS_S[0], AS_S[1]);
    asG[sk] = 0;
    asOpen = [{ x: AS_S[0], y: AS_S[1], g: 0, h: asH(AS_S[0], AS_S[1]), f: asH(AS_S[0], AS_S[1]) }];
  }
  if (asDone || !asOpen.length) {
    if (!asDone) document.getElementById('asLog').textContent = '❌ 终点被完全堵死，找不到路径！';
    asDone = true;
    return false;
  }
  asOpen.sort((a, b) => a.f - b.f || a.h - b.h);
  const cur = asOpen.shift();
  const ck = asKey(cur.x, cur.y);
  if (asClosed.has(ck)) return true;
  asClosed.add(ck);
  if (cur.x === AS_E[0] && cur.y === AS_E[1]) {
    let pk = ck;
    while (pk && pk !== asKey(AS_S[0], AS_S[1])) { asPath.add(pk); pk = asCame[pk]; }
    asDone = true;
    document.getElementById('asLog').textContent = `✅ 找到最短路径！总步数 g = ${cur.g}，共探索 ${asClosed.size} 个格子！`;
    asRender();
    return false;
  }
  [[1,0],[-1,0],[0,1],[0,-1]].forEach(([dx, dy]) => {
    const nx = cur.x + dx, ny = cur.y + dy, nk = asKey(nx, ny);
    if (nx < 0 || ny < 0 || nx >= AS_W || ny >= AS_H || asWalls.has(nk) || asClosed.has(nk)) return;
    const tg = cur.g + 1;
    if (asG[nk] === undefined || tg < asG[nk]) {
      asG[nk] = tg;
      asCame[nk] = ck;
      const h = asH(nx, ny);
      asOpen.push({ x: nx, y: ny, g: tg, h, f: tg + h });
    }
  });
  document.getElementById('asLog').textContent = `正在扩展 (${cur.x},${cur.y})：g=${cur.g} + h=${cur.h} → f=${cur.f}，待探索队列剩余 ${asOpen.length} 格`;
  asRender();
  return true;
}
function asRun(single) {
  if (single) { if (asDone) asResetSearch(); asStepOnce(); return; }
  asResetSearch();
  let guard = 0;
  while (asStepOnce() && guard++ < 200) {}
}
function asRender() {
  const grid = document.getElementById('asGrid');
  if (!grid) return;
  const openSet = new Set(asOpen.map(n => asKey(n.x, n.y)));
  let html = '';
  for (let y = 0; y < AS_H; y++) {
    for (let x = 0; x < AS_W; x++) {
      const k = asKey(x, y);
      let cls = 'as-cell', inner = '';
      if (x === AS_S[0] && y === AS_S[1]) { cls += ' start'; inner = '<b>S</b>'; }
      else if (x === AS_E[0] && y === AS_E[1]) { cls += ' end'; inner = '<b>E</b>'; }
      else if (asWalls.has(k)) { cls += ' wall'; inner = '■'; }
      else if (asPath.has(k)) { cls += ' path'; inner = `<b>${asG[k]}</b>`; }
      else if (asClosed.has(k)) { cls += ' closed'; const h = asH(x, y); inner = `<b>${asG[k] + h}</b><span>${asG[k]}+${h}</span>`; }
      else if (openSet.has(k)) { cls += ' open'; const h = asH(x, y); inner = `<b>${asG[k] + h}</b><span>${asG[k]}+${h}</span>`; }
      html += `<div class="${cls}" onclick="asToggleWall(${x},${y})">${inner}</div>`;
    }
  }
  grid.innerHTML = html;
}

// Init all labs after page load
document.addEventListener('DOMContentLoaded', () => {
  c3dDraw();
  lcRender();
  dcDraw();
  uaRender();
  asPresetU();
});
"""
