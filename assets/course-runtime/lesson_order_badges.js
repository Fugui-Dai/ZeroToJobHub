/* ZeroToJobHub offline lesson order badges (① ② ③ ... + stage flow, zero dependency). */
(function () {
  if (window.__ZTJH_ORDER__) return;
  window.__ZTJH_ORDER__ = true;

  var CIRCLED = [
    "", "①", "②", "③", "④", "⑤", "⑥", "⑦", "⑧", "⑨", "⑩",
    "⑪", "⑫", "⑬", "⑭", "⑮", "⑯", "⑰", "⑱", "⑲", "⑳"
  ];

  function fmt(n) {
    return (n >= 1 && n <= 20) ? CIRCLED[n] : String(n);
  }

  function makeBadge(n, cls) {
    var s = document.createElement("span");
    var isCircled = (n >= 1 && n <= 20);
    s.className = "ztjh-ord-num " + (cls || "") + (isCircled ? " ztjh-ord-glyph" : " ztjh-ord-pill");
    s.textContent = fmt(n);
    s.setAttribute("data-ord", String(n));
    return s;
  }

  function makeTag(label, cls) {
    var s = document.createElement("span");
    s.className = "ztjh-ord-num ztjh-ord-tag " + (cls || "");
    s.textContent = label;
    return s;
  }

  function isAppendixText(txt) {
    var t = (txt || "").trim();
    return /^(?:附录|附\s*[A-Z一二三四五六七八九十]|老师傅压箱底|实战要点与随身工具箱|参考答案|资源清单|术语|自测题库|面试|LeetCode|源码走读|简历|模拟演练|历史版本)/.test(t);
  }

  function isLessonLikeText(txt) {
    var t = (txt || "").trim();
    if (!t || t.length < 2) return false;
    if (/^(?:总览|首页|回总览|返回|学习概览|全部连读|搜索|筛选|目录|清空|导出|导入|重置|阶段)/.test(t)) return false;
    if (isAppendixText(t)) return false;
    return true;
  }

  var LEVELS = ["零基础", "入门", "进阶", "深入", "精通"];
  var LEVEL_CODE = {
    "零基础": "l0",
    "入门": "l1",
    "进阶": "l2",
    "深入": "l3",
    "精通": "l4"
  };

  function explicitStageLevelIndex(txt) {
    var t = (txt || "").trim();
    // Strip leading ordinal/badge glyphs and "阶段X：" prefix so only explicit tier labels match
    t = t.replace(/^[①-⑳\d\s.、附]+/, "").trim();
    t = t.replace(/^阶段\s*[一二三四五六七八九十百\d]+\s*[：:·\-—\/｜|]?\s*/, "").trim();
    t = t.replace(/^第\s*[一二三四五六七八九十\d]+\s*阶段\s*[：:·\-—\/｜|]?\s*/, "").trim();
    if (/^(?:零基础|破冰|启蒙|开机准备|前置准备|导学)/.test(t)) return 0;
    if (/^(?:入门|起步|快速上手|快速开始)/.test(t)) return 1;
    if (/^(?:进阶|提升)/.test(t)) return 2;
    if (/^(?:深入|高级|底层原理|源码剖析|内核剖析|架构攻坚)/.test(t)) return 3;
    if (/^(?:精通|终极|压轴|毕业通关|综合实战)/.test(t)) return 4;
    return -1;
  }

  function assignTierLevels(texts) {
    var total = texts.length;
    if (!total) return [];
    var raw = texts.map(explicitStageLevelIndex);
    var allExplicit = raw.every(function (v) { return v >= 0; });
    var mono = true;
    var uniq = Object.create(null);
    var uniqCount = 0;
    for (var i = 0; i < raw.length; i++) {
      if (i > 0 && raw[i] < raw[i - 1]) mono = false;
      if (raw[i] >= 0 && !uniq[raw[i]]) { uniq[raw[i]] = 1; uniqCount++; }
    }
    // Only emit tier groupings when ALL study stages explicitly declare monotonic levels (>= 2 distinct tiers).
    // Never force-label thematic / foundational courses positionally into 零基础→入门→进阶→深入→精通.
    if (allExplicit && mono && uniqCount >= 2) {
      return raw.map(function (v) { return LEVELS[v]; });
    }
    return texts.map(function () { return ""; });
  }

  function syncFilterChips(tocNav) {
    var filterRow = document.getElementById("filterRow");
    if (!filterRow || !tocNav) return;
    var items = tocNav.querySelectorAll("li[data-toc-id]");
    if (!items.length) return;
    var counts = Object.create(null);
    items.forEach(function (li) {
      var tag = li.getAttribute("data-tag") || "";
      if (tag) counts[tag] = (counts[tag] || 0) + 1;
    });
    var tierChips = Array.prototype.slice.call(filterRow.querySelectorAll(".filter-chip"));
    var contentKeys = ["core", "plus", "career", "opt"];
    var presentContent = contentKeys.filter(function (k) { return (counts[k] || 0) > 0; });
    var showContentChips = presentContent.length >= 2;
    var needReset = false;
    tierChips.forEach(function (btn) {
      var key = btn.getAttribute("data-filter") || "";
      if (contentKeys.indexOf(key) === -1) return;
      var visible = showContentChips && (counts[key] || 0) > 0;
      btn.style.display = visible ? "" : "none";
      if (!visible && btn.classList.contains("active")) needReset = true;
    });
    if (needReset) {
      var allBtn = filterRow.querySelector('.filter-chip[data-filter="all"]');
      if (allBtn) allBtn.click();
    }
  }

  function getTierGroups(headEl) {
    var cur = headEl && headEl.nextElementSibling;
    var grps = [];
    while (cur && !(cur.classList && cur.classList.contains("ztjh-tier-head"))) {
      if (cur.tagName === "DETAILS") grps.push(cur);
      cur = cur.nextElementSibling;
    }
    return grps;
  }

  function syncTierHeadState(headEl) {
    if (!headEl) return;
    var grps = getTierGroups(headEl);
    var isOpen = grps.length > 0 && grps.some(function (g) { return Boolean(g.open); });
    headEl.setAttribute("aria-expanded", isOpen ? "true" : "false");
    headEl.classList.toggle("is-collapsed", !isOpen);
    var caret = headEl.querySelector(".ztjh-tier-caret");
    if (caret) caret.textContent = isOpen ? "▾" : "▸";
  }

  function makeTierHead(label, code, metaText) {
    var div = document.createElement("div");
    div.className = "ztjh-tier-head ztjh-th-" + code;
    div.setAttribute("data-tier", label);
    div.setAttribute("role", "button");
    div.setAttribute("tabindex", "0");
    div.setAttribute("aria-expanded", "false");
    div.title = "点击展开/收起「" + label + "」分组";
    var dot = document.createElement("span");
    dot.className = "ztjh-tier-dot";
    var txt = document.createElement("span");
    txt.className = "ztjh-tier-label";
    txt.textContent = label;
    var meta = document.createElement("span");
    meta.className = "ztjh-tier-meta";
    meta.textContent = metaText || "";
    var caret = document.createElement("span");
    caret.className = "ztjh-tier-caret";
    caret.setAttribute("aria-hidden", "true");
    caret.textContent = "▸";
    div.appendChild(dot);
    div.appendChild(txt);
    if (metaText) div.appendChild(meta);
    else caret.style.marginLeft = "auto";
    div.appendChild(caret);
    var toggleTier = function () {
      var grps = getTierGroups(div);
      if (!grps.length) return;
      var lis = [];
      grps.forEach(function (g) {
        Array.prototype.push.apply(lis, g.querySelectorAll("li[data-toc-id]"));
      });
      var allHidden = lis.length > 0 && lis.every(function (li) { return li.classList && li.classList.contains("hidden"); });
      var shouldOpen = allHidden || grps.some(function (g) { return !g.open; });
      if (allHidden) {
        var allChip = document.querySelector('#filterRow .filter-chip[data-filter="all"]');
        if (allChip && !allChip.classList.contains("active")) allChip.click();
      }
      grps.forEach(function (g) { g.open = shouldOpen; });
      syncTierHeadState(div);
      if (shouldOpen && grps[0] && grps[0].scrollIntoView) {
        try { grps[0].scrollIntoView({ behavior: "smooth", block: "nearest" }); } catch (_) {}
      }
    };
    div.addEventListener("click", toggleTier);
    div.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggleTier(); }
    });
    return div;
  }

  function makeLevelPill(lvl, extraCls) {
    var s = document.createElement("span");
    s.className = "ztjh-lvl-pill ztjh-lvl-" + (LEVEL_CODE[lvl] || "l2") + (extraCls ? " " + extraCls : "");
    s.textContent = lvl;
    s.setAttribute("data-lvl", lvl);
    return s;
  }

  var CSS =
    ".ztjh-ord-hint{font-size:11.5px;font-weight:600;color:var(--muted,#57606a);padding:4px 10px 2px;display:flex;align-items:center;gap:4px;letter-spacing:0.2px}" +
    ".toc-group.ztjh-track-headless{margin-bottom:2px}" +
    ".toc-group.ztjh-track-headless>.toc-stage-head{display:none}" +
    ".ztjh-track-sep{display:flex;align-items:center;gap:8px;margin:14px 6px 6px;user-select:none;pointer-events:none}" +
    ".ztjh-track-sep:first-child{margin-top:6px}" +
    ".ztjh-track-sep::before,.ztjh-track-sep::after{content:'';flex:1;height:1px;background:var(--border,#d0d7de)}" +
    ".ztjh-track-label{font-size:11px;font-weight:800;letter-spacing:.6px;line-height:1;padding:3px 9px;border-radius:999px;border:1px solid transparent;white-space:nowrap}" +
    ".ztjh-tr-html .ztjh-track-label{color:#c2410c;background:rgba(227,79,38,.09);border-color:rgba(227,79,38,.25)}" +
    ".ztjh-tr-html::before,.ztjh-tr-html::after{background:rgba(227,79,38,.28)}" +
    ".ztjh-tr-css .ztjh-track-label{color:#1d4ed8;background:rgba(37,99,235,.09);border-color:rgba(37,99,235,.25)}" +
    ".ztjh-tr-css::before,.ztjh-tr-css::after{background:rgba(37,99,235,.28)}" +
    ".ztjh-tr-js .ztjh-track-label{color:#b45309;background:rgba(217,119,6,.10);border-color:rgba(217,119,6,.28)}" +
    ".ztjh-tr-js::before,.ztjh-tr-js::after{background:rgba(217,119,6,.30)}" +
    "html[data-theme='dark'] .ztjh-tr-html .ztjh-track-label,body.theme-dark .ztjh-tr-html .ztjh-track-label,html.dark .ztjh-tr-html .ztjh-track-label{color:#fb923c;background:rgba(251,146,60,.14);border-color:rgba(251,146,60,.32)}" +
    "html[data-theme='dark'] .ztjh-tr-css .ztjh-track-label,body.theme-dark .ztjh-tr-css .ztjh-track-label,html.dark .ztjh-tr-css .ztjh-track-label{color:#60a5fa;background:rgba(96,165,250,.14);border-color:rgba(96,165,250,.32)}" +
    "html[data-theme='dark'] .ztjh-tr-js .ztjh-track-label,body.theme-dark .ztjh-tr-js .ztjh-track-label,html.dark .ztjh-tr-js .ztjh-track-label{color:#fbbf24;background:rgba(251,191,36,.14);border-color:rgba(251,191,36,.32)}" +
    ".ztjh-ladder-bar{display:flex;align-items:center;flex-wrap:wrap;gap:3px;padding:4px 10px 8px;border-bottom:1px solid var(--border,#d0d7de)}" +
    ".ztjh-ladder-btn{font:inherit;font-size:11px;font-weight:650;line-height:1;padding:3.5px 7px;border-radius:999px;border:1px solid transparent;cursor:pointer;background:transparent;transition:transform .12s,filter .12s}" +
    ".ztjh-ladder-btn:hover:not(:disabled){transform:translateY(-1px);filter:brightness(.95)}" +
    ".ztjh-ladder-btn:disabled{opacity:.35;cursor:default}" +
    ".ztjh-ladder-sep{font-size:10px;color:var(--muted,#6e7781);user-select:none}" +
    ".ztjh-lvl-pill{display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;font-size:10.5px;font-weight:650;line-height:1;padding:2px 6px;border-radius:5px;margin-left:5px;white-space:nowrap;vertical-align:middle}" +
    ".ztjh-lvl-l0{background:rgba(26,127,55,.11);color:#116329;border-color:rgba(26,127,55,.24)}" +
    ".ztjh-lvl-l1{background:rgba(14,116,144,.11);color:#0e7490;border-color:rgba(14,116,144,.24)}" +
    ".ztjh-lvl-l2{background:rgba(9,105,218,.10);color:#0550ae;border-color:rgba(9,105,218,.24)}" +
    ".ztjh-lvl-l3{background:rgba(87,96,106,.11);color:#24292f;border-color:rgba(87,96,106,.24)}" +
    ".ztjh-lvl-l4{background:rgba(154,103,0,.12);color:#7d4e00;border-color:rgba(154,103,0,.26)}" +
    "html[data-theme='dark'] .ztjh-lvl-l0,body.theme-dark .ztjh-lvl-l0,html.dark .ztjh-lvl-l0{background:rgba(63,185,80,.18);color:#56d364;border-color:rgba(63,185,80,.32)}" +
    "html[data-theme='dark'] .ztjh-lvl-l1,body.theme-dark .ztjh-lvl-l1,html.dark .ztjh-lvl-l1{background:rgba(57,197,207,.18);color:#56d4dd;border-color:rgba(57,197,207,.32)}" +
    "html[data-theme='dark'] .ztjh-lvl-l2,body.theme-dark .ztjh-lvl-l2,html.dark .ztjh-lvl-l2{background:rgba(56,139,253,.18);color:#79c0ff;border-color:rgba(56,139,253,.32)}" +
    "html[data-theme='dark'] .ztjh-lvl-l3,body.theme-dark .ztjh-lvl-l3,html.dark .ztjh-lvl-l3{background:rgba(139,148,158,.20);color:#c9d1d9;border-color:rgba(139,148,158,.32)}" +
    "html[data-theme='dark'] .ztjh-lvl-l4,body.theme-dark .ztjh-lvl-l4,html.dark .ztjh-lvl-l4{background:rgba(210,153,34,.18);color:#e3b341;border-color:rgba(210,153,34,.32)}" +
    ".ztjh-tier-head{display:flex;align-items:center;gap:6px;margin:12px 4px 5px;padding:5px 9px;border-radius:7px;font-size:11px;font-weight:700;letter-spacing:.25px;line-height:1.2;user-select:none;cursor:pointer;transition:filter .12s}" +
    ".ztjh-tier-head:hover{filter:brightness(.95)}" +
    ".ztjh-tier-head:first-child{margin-top:4px}" +
    ".ztjh-tier-dot{width:7px;height:7px;border-radius:999px;flex-shrink:0}" +
    ".ztjh-tier-label{flex-shrink:0}" +
    ".ztjh-tier-meta{margin-left:auto;font-size:10px;font-weight:600;opacity:.78;font-variant-numeric:tabular-nums}" +
    ".ztjh-tier-caret{font-size:10px;line-height:1;opacity:.75;flex-shrink:0;margin-left:2px;transition:transform .14s ease}" +
    ".ztjh-tier-head.is-collapsed .ztjh-tier-meta{opacity:.68}" +
    ".ztjh-th-l0{background:rgba(26,127,55,.10);color:#116329;border:1px solid rgba(26,127,55,.22)}.ztjh-th-l0 .ztjh-tier-dot{background:#1a7f37}" +
    ".ztjh-th-l1{background:rgba(14,116,144,.10);color:#0e7490;border:1px solid rgba(14,116,144,.22)}.ztjh-th-l1 .ztjh-tier-dot{background:#0e7490}" +
    ".ztjh-th-l2{background:rgba(9,105,218,.09);color:#0550ae;border:1px solid rgba(9,105,218,.22)}.ztjh-th-l2 .ztjh-tier-dot{background:#0969da}" +
    ".ztjh-th-l3{background:rgba(87,96,106,.10);color:#24292f;border:1px solid rgba(87,96,106,.22)}.ztjh-th-l3 .ztjh-tier-dot{background:#57606a}" +
    ".ztjh-th-l4{background:rgba(154,103,0,.10);color:#7d4e00;border:1px solid rgba(154,103,0,.22)}.ztjh-th-l4 .ztjh-tier-dot{background:#9a6700}" +
    ".ztjh-th-app{background:rgba(110,118,129,.10);color:var(--muted,#57606a);border:1px dashed rgba(110,118,129,.34)}.ztjh-th-app .ztjh-tier-dot{background:#6e7781}" +
    "html[data-theme='dark'] .ztjh-th-l0,body.theme-dark .ztjh-th-l0,html.dark .ztjh-th-l0{background:rgba(63,185,80,.16);color:#56d364;border-color:rgba(63,185,80,.28)}" +
    "html[data-theme='dark'] .ztjh-th-l1,body.theme-dark .ztjh-th-l1,html.dark .ztjh-th-l1{background:rgba(57,197,207,.16);color:#56d4dd;border-color:rgba(57,197,207,.28)}" +
    "html[data-theme='dark'] .ztjh-th-l2,body.theme-dark .ztjh-th-l2,html.dark .ztjh-th-l2{background:rgba(56,139,253,.16);color:#79c0ff;border-color:rgba(56,139,253,.28)}" +
    "html[data-theme='dark'] .ztjh-th-l3,body.theme-dark .ztjh-th-l3,html.dark .ztjh-th-l3{background:rgba(139,148,158,.16);color:#c9d1d9;border-color:rgba(139,148,158,.28)}" +
    "html[data-theme='dark'] .ztjh-th-l3 .ztjh-tier-dot,body.theme-dark .ztjh-th-l3 .ztjh-tier-dot,html.dark .ztjh-th-l3 .ztjh-tier-dot{background:#8b949e}" +
    "html[data-theme='dark'] .ztjh-th-l4,body.theme-dark .ztjh-th-l4,html.dark .ztjh-th-l4{background:rgba(210,153,34,.16);color:#e3b341;border-color:rgba(210,153,34,.28)}" +
    ".ztjh-tier-group{margin-left:6px;padding-left:7px;border-left:2.5px solid rgba(110,118,129,.35)}" +
    ".ztjh-tg-l0{border-left-color:#1a7f37}" +
    ".ztjh-tg-l1{border-left-color:#0e7490}" +
    ".ztjh-tg-l2{border-left-color:#0969da}" +
    ".ztjh-tg-l3{border-left-color:#57606a}" +
    ".ztjh-tg-l4{border-left-color:#9a6700}" +
    ".ztjh-tg-app{border-left-color:#6e7781;border-left-style:dashed}" +
    "html[data-theme='dark'] .ztjh-tg-l3,body.theme-dark .ztjh-tg-l3,html.dark .ztjh-tg-l3{border-left-color:#8b949e}" +
    ".ztjh-ord-num{display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;vertical-align:middle;font-variant-numeric:tabular-nums;line-height:1;user-select:none}" +
    ".ztjh-ord-glyph{font-size:1.06em;font-weight:700;color:var(--accent,var(--primary,#0969da));margin-right:5px}" +
    ".ztjh-ord-pill{min-width:1.45em;height:1.45em;padding:0 4px;border-radius:999px;font-size:0.74em;font-weight:700;background:var(--accent-soft,rgba(9,105,218,.085));color:var(--accent-text,var(--accent,#0550ae));border:1px solid rgba(110,118,129,.22);margin-right:5px}" +
    ".ztjh-ord-tag{font-size:0.7em;font-weight:700;padding:2px 5px;border-radius:5px;background:rgba(110,118,129,.12);color:var(--muted,#57606a);margin-right:5px}" +
    ".ztjh-stage-ord{font-size:0.95em;margin-right:6px;opacity:0.95}" +
    ".lesson-card .lesson-title .ztjh-ord-glyph{font-size:1.02em;margin-right:6px}" +
    ".lesson-card .lesson-title .ztjh-ord-pill{font-size:0.68em;min-width:1.7em;height:1.7em;margin-right:7px}" +
    ".stage-banner h2 .ztjh-stage-ord{font-size:0.92em;margin-right:7px}" +
    ".stage-banner h2 .ztjh-lvl-pill{font-size:0.58em;padding:3px 7px;margin-left:8px;vertical-align:middle}";

  function ensureCss() {
    if (document.getElementById("ztjh-ord-css")) return;
    var st = document.createElement("style");
    st.id = "ztjh-ord-css";
    st.textContent = CSS;
    (document.head || document.documentElement).appendChild(st);
  }

  function addHint(container) {
    if (!container || container.querySelector(".ztjh-ord-hint")) return;
    var h = document.createElement("div");
    h.className = "ztjh-ord-hint";
    h.textContent = "学习顺序：① → ② → ③ 依次学";
    var controls = container.querySelector(".side-controls, .sidebar-controls, .sidebar-head");
    if (controls && controls.parentNode === container) {
      controls.insertAdjacentElement("afterend", h);
    } else if (container.firstChild) {
      container.insertBefore(h, container.firstChild);
    } else {
      container.appendChild(h);
    }
  }

  var lessonOrderMap = Object.create(null);
  var mirrorTitleToNum = Object.create(null);

  function addLadderBar(container, stageMap) {
    if (!container || container.querySelector(".ztjh-ladder-bar")) return;
    if (!stageMap) return;
    var activeLevels = LEVELS.filter(function (lvl) { return Boolean(stageMap[lvl]); });
    if (activeLevels.length < 2) return;
    var bar = document.createElement("div");
    bar.className = "ztjh-ladder-bar";
    bar.setAttribute("role", "group");
    bar.setAttribute("aria-label", "学习阶梯直达");
    activeLevels.forEach(function (lvl, i) {
      if (i > 0) {
        var sep = document.createElement("span");
        sep.className = "ztjh-ladder-sep";
        sep.textContent = "→";
        bar.appendChild(sep);
      }
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "ztjh-ladder-btn ztjh-lvl-" + LEVEL_CODE[lvl];
      btn.textContent = lvl;
      var target = stageMap[lvl];
      btn.title = "跳转到「" + lvl + "」分层";
      btn.addEventListener("click", function () {
        var headEl = target.tierHead || target.stageEl;
        var grp = target.groupEl;
        if (grp) grp.open = true;
        if (headEl && headEl.scrollIntoView) headEl.scrollIntoView({ behavior: "smooth", block: "start" });
        var firstLink = grp ? grp.querySelector(".toc-link") : null;
        if (firstLink) firstLink.click();
      });
      bar.appendChild(btn);
    });
    var hint = container.querySelector(".ztjh-ord-hint");
    if (hint && hint.parentNode === container) {
      hint.insertAdjacentElement("afterend", bar);
    } else {
      var controls = container.querySelector(".side-controls, .sidebar-controls, .sidebar-head");
      if (controls && controls.parentNode === container) {
        controls.insertAdjacentElement("afterend", bar);
      } else if (container.firstChild) {
        container.insertBefore(bar, container.firstChild);
      } else {
        container.appendChild(bar);
      }
    }
  }

  function annotateNative() {
    var tocNav = document.getElementById("tocNav");
    if (!tocNav) return false;
    var items = tocNav.querySelectorAll("li[data-toc-id]");
    if (!items.length) return false;

    var sidebar = document.getElementById("sidebar") || tocNav.parentElement;
    if (sidebar) addHint(sidebar);

    var groups = Array.prototype.slice.call(tocNav.querySelectorAll("details.toc-group"));
    var stageSpans = groups.map(function (g) { return g.querySelector(".toc-stage-head > span:first-child"); }).filter(Boolean);
    var isUnifiedWeb = groups.length >= 3 &&
      groups.some(function (g) {
        var s = g.querySelector(".toc-stage-head > span:first-child");
        return s && /第二部分[：:].*CSS/i.test((s.textContent || "").trim());
      }) &&
      groups.some(function (g) {
        var s = g.querySelector(".toc-stage-head > span:first-child");
        return s && /第[三五]部分[：:].*(?:JS|JavaScript)/i.test((s.textContent || "").trim());
      });
    var headlessHtmlGrp = null;
    if (isUnifiedWeb) {
      var firstGrp = groups[0];
      var firstSp = firstGrp.querySelector(".toc-stage-head > span:first-child");
      var firstTxt = firstSp ? (firstSp.textContent || "").trim() : "";
      if (/^第一部分[：:].*HTML5/i.test(firstTxt) || (firstTxt === "课程正文" && firstGrp.querySelector('li[data-toc-id="lesson-1"]'))) {
        headlessHtmlGrp = firstGrp;
        firstGrp.classList.add("ztjh-track-headless");
        firstGrp.open = true;
      }
    }
    var regularItems = [];
    stageSpans.forEach(function (sp) {
      var txt = (sp.textContent || "").trim();
      if (!isAppendixText(txt)) regularItems.push({ sp: sp, grp: sp.closest("details.toc-group"), txt: txt });
    });
    var assignedLevels = assignTierLevels(regularItems.map(function (x) { return x.txt; }));
    var tierCounts = Object.create(null);
    regularItems.forEach(function (item, idx) {
      var lv = assignedLevels[idx];
      if (!lv) return;
      if (!tierCounts[lv]) tierCounts[lv] = { stages: 0, lessons: 0 };
      tierCounts[lv].stages++;
      tierCounts[lv].lessons += item.grp ? item.grp.querySelectorAll("li[data-toc-id]").length : 0;
    });

    var stageIdx = 0;
    var regCursor = 0;
    var lastTier = "";
    var appInserted = false;
    var stageMap = Object.create(null);
    var appCount = 0;
    stageSpans.forEach(function (sp) {
      var grp = sp.closest("details.toc-group");
      var txt = (sp.textContent || "").trim();
      if (isAppendixText(txt)) {
        if (!sp.querySelector(".ztjh-ord-num")) sp.insertBefore(makeTag("附", "ztjh-stage-ord"), sp.firstChild);
        if (grp) {
          appCount++;
          grp.classList.add("ztjh-tier-group", "ztjh-tg-app");
          if (!appInserted && !tocNav.querySelector('.ztjh-tier-head[data-tier="附录与工具箱"]')) {
            grp.parentNode.insertBefore(makeTierHead("附录与工具箱", "app", ""), grp);
            appInserted = true;
          }
        }
      } else {
        if (grp && grp === headlessHtmlGrp) {
          stageIdx++;
          regCursor++;
          return;
        }
        if (!sp.querySelector(".ztjh-ord-num")) {
          stageIdx++;
          sp.insertBefore(makeBadge(stageIdx, "ztjh-stage-ord"), sp.firstChild);
        }
        var lvl = assignedLevels[regCursor++] || "";
        if (!lvl) return;
        var code = LEVEL_CODE[lvl] || "l2";
        if (grp) {
          grp.classList.add("ztjh-tier-group", "ztjh-tg-" + code);
          grp.setAttribute("data-tier", lvl);
        }
        if (lvl !== lastTier) {
          var existingHead = tocNav.querySelector('.ztjh-tier-head[data-tier="' + lvl + '"]');
          var headEl = existingHead;
          if (!headEl && grp && grp.parentNode) {
            var tc = tierCounts[lvl];
            var metaStr = tc ? (tc.stages + " 阶段 · " + tc.lessons + " 课") : "";
            headEl = makeTierHead(lvl, code, metaStr);
            grp.parentNode.insertBefore(headEl, grp);
          }
          if (!stageMap[lvl]) stageMap[lvl] = { tierHead: headEl, stageEl: sp, groupEl: grp };
          lastTier = lvl;
        }
      }
    });
    if (sidebar) addLadderBar(sidebar, stageMap);
    // Insert clean horizontal track dividers (HTML5 / CSS / JavaScript) for the unified web course
    if (groups.length && !tocNav.querySelector(".ztjh-track-sep")) {
      var trackDefs = [
        { key: "HTML5", cls: "html", re: /^第一部分[：:].*HTML5/i, grp: headlessHtmlGrp },
        { key: "CSS3", cls: "css", re: /第二部分[：:].*CSS/i },
        { key: "JavaScript", cls: "js", re: /第[三五]部分[：:].*(?:JS|JavaScript)/i }
      ];
      var trackTargets = trackDefs.map(function (d) {
        if (d.grp) return { def: d, grp: d.grp };
        var hit = null;
        for (var gi = 0; gi < groups.length; gi++) {
          var gsp = groups[gi].querySelector(".toc-stage-head > span:first-child");
          var gt = gsp ? (gsp.textContent || "").trim() : "";
          if (d.re.test(gt)) { hit = groups[gi]; break; }
        }
        return { def: d, grp: hit };
      });
      if (trackTargets.every(function (t) { return Boolean(t.grp && t.grp.parentNode); })) {
        trackTargets.forEach(function (t) {
          var sep = document.createElement("div");
          sep.className = "ztjh-track-sep ztjh-tr-" + t.def.cls;
          sep.setAttribute("data-track", t.def.key);
          sep.setAttribute("role", "separator");
          sep.setAttribute("aria-label", t.def.key);
          var lbl = document.createElement("span");
          lbl.className = "ztjh-track-label";
          lbl.textContent = t.def.key;
          sep.appendChild(lbl);
          t.grp.parentNode.insertBefore(sep, t.grp);
        });
      }
    }
    // On the unified HTML5/CSS/JS course, keep the Lesson-1 heading strictly focused on HTML5
    var isUnifiedTracks =
      tocNav.querySelector('.ztjh-track-sep[data-track="HTML5"]') &&
      tocNav.querySelector('.ztjh-track-sep[data-track="CSS3"]') &&
      tocNav.querySelector('.ztjh-track-sep[data-track="JavaScript"]');
    if (isUnifiedTracks) {
      var btEl = document.querySelector("h1.book-title");
      if (btEl) {
        if (!btEl.getAttribute("data-full-title")) btEl.setAttribute("data-full-title", btEl.textContent || "");
        btEl.textContent = document.documentElement.classList.contains("ztjh-focus-paused")
          ? btEl.getAttribute("data-full-title")
          : "HTML5";
      }
    }
    syncFilterChips(tocNav);
    Array.prototype.slice.call(tocNav.querySelectorAll(".ztjh-tier-head")).forEach(function (headEl) {
      syncTierHeadState(headEl);
      if (!headEl.getAttribute("data-ztjh-sync-bound")) {
        headEl.setAttribute("data-ztjh-sync-bound", "1");
        getTierGroups(headEl).forEach(function (g) {
          g.addEventListener("toggle", function () { syncTierHeadState(headEl); });
        });
      }
    });

    var seq = 0;
    items.forEach(function (li) {
      var id = li.getAttribute("data-toc-id") || "";
      var txtEl = li.querySelector(".toc-text");
      if (!txtEl) return;
      var raw = (txtEl.textContent || "").trim();
      var already = txtEl.querySelector(".ztjh-ord-num");
      if (isAppendixText(raw) || raw.indexOf("附录") === 0) {
        if (!already) txtEl.insertBefore(makeTag("附"), txtEl.firstChild);
        if (id) lessonOrderMap[id] = { tag: "附" };
      } else {
        seq++;
        var hasNumTitle = /^第\s*\d+\s*课/.test(raw);
        if (!already && !hasNumTitle) txtEl.insertBefore(makeBadge(seq), txtEl.firstChild);
        if (id) lessonOrderMap[id] = hasNumTitle ? { skip: true } : { num: seq };
      }
    });

    var banners = Array.prototype.slice.call(document.querySelectorAll(".stage-banner h2"));
    var regBanners = banners.filter(function (h2) { return !isAppendixText((h2.textContent || "").trim()); });
    var bannerLevels = assignTierLevels(regBanners.map(function (h2) { return (h2.textContent || "").trim(); }));
    var bStage = (headlessHtmlGrp && regBanners.length && /^第二部分[：:]/.test((regBanners[0].textContent || "").trim())) ? 1 : 0;
    var bCursor = 0;
    banners.forEach(function (h2) {
      var txt = (h2.textContent || "").trim();
      if (isAppendixText(txt)) {
        if (!h2.querySelector(".ztjh-ord-num")) h2.insertBefore(makeTag("附", "ztjh-stage-ord"), h2.firstChild);
      } else {
        if (!h2.querySelector(".ztjh-ord-num")) {
          bStage++;
          h2.insertBefore(makeBadge(bStage, "ztjh-stage-ord"), h2.firstChild);
        }
        var blvl = bannerLevels[bCursor++] || "";
        if (blvl && !h2.querySelector(".ztjh-lvl-pill")) {
          h2.appendChild(makeLevelPill(blvl));
        }
      }
    });

    document.querySelectorAll("article.lesson-card[id]").forEach(function (card) {
      var title = card.querySelector(".lesson-title");
      if (!title || title.querySelector(".ztjh-ord-num")) return;
      var info = lessonOrderMap[card.id];
      if (!info) return;
      if (info.num) title.insertBefore(makeBadge(info.num), title.firstChild);
      else if (info.tag) title.insertBefore(makeTag(info.tag), title.firstChild);
    });
    return true;
  }

  function annotateMirror() {
    var sidebar = document.querySelector("#sidebar, aside.sidebar, .sidebar, nav.sidebar");
    if (!sidebar) return;

    // Pick best matching lesson item selector for each mirror course's DOM
    var selectors = [
      ".toc-item .toc-label",
      ".toc-lesson .toc-title",
      ".toc-lesson a",
      ".toc-lesson",
      ".nav-lesson .nav-text",
      ".nav-lesson",
      ".nav-item .nav-text",
      ".nav-item .nav-label",
      ".nav-item",
      ".lesson-link .lesson-link-title",
      ".lesson-link",
      ".toc-link",
      ".nav-link",
      ".toc-scroll a",
      ".toc a"
    ];

    var nodes = [];
    for (var i = 0; i < selectors.length; i++) {
      var found = sidebar.querySelectorAll(selectors[i]);
      if (found.length >= 10) {
        nodes = Array.prototype.slice.call(found);
        break;
      }
    }
    if (!nodes.length) return;

    addHint(sidebar);

    var seq = 0;
    var titleToNum = mirrorTitleToNum;
    nodes.forEach(function (el) {
      // Avoid double-wrapping nested elements
      var txt = (el.textContent || "").trim();
      var already = el.querySelector(".ztjh-ord-num");
      if (already) {
        var existingOrd = parseInt(already.getAttribute("data-ord") || "0", 10);
        if (existingOrd > 0) seq = Math.max(seq, existingOrd);
        return;
      }
      if (isAppendixText(txt)) return;
      if (!isLessonLikeText(txt)) return;
      // Avoid tagging container rows that hold sub-lists
      if (el.querySelector("ul, ol, .toc-children, .nav-children, .nav-items")) return;

      seq++;
      el.insertBefore(makeBadge(seq), el.firstChild);

      // Map lesson identifier (e.g. "第 12 课" / "B03." / "03.") for dynamic main-card header
      var clean = txt.replace(/^[①-⑳\d\s.、B]+/, "").trim();
      if (clean) titleToNum[clean] = seq;
      var mNum = txt.match(/(?:第\s*(B?\d+)\s*课|\b(B\d{1,2})\b)/);
      if (mNum) titleToNum["K:" + (mNum[1] || mNum[2])] = seq;
    });

    // Sync ordinal badge to currently displayed mirror lesson card header
    document.querySelectorAll(".lesson-card .lesson-title, article.lesson-card h1, article.lesson-card h2").forEach(function (h) {
      if (h.querySelector(".ztjh-ord-num")) return;
      var raw = (h.textContent || "").trim();
      var ord = 0;
      var m = raw.match(/第\s*(B?\d+)\s*课/);
      if (m && titleToNum["K:" + m[1]]) ord = titleToNum["K:" + m[1]];
      if (!ord) {
        var stripped = raw.replace(/^第\s*B?\d+\s*课\s*[:：·\-]?\s*/, "").trim();
        if (titleToNum[stripped]) ord = titleToNum[stripped];
      }
      if (ord > 0) h.insertBefore(makeBadge(ord), h.firstChild);
    });
  }

  var timer = null;
  var running = false;
  function run() {
    timer = null;
    if (running) return;
    running = true;
    try {
      ensureCss();
      if (!annotateNative()) annotateMirror();
    } catch (e) { /* never break course page */ }
    running = false;
  }

  function start() {
    run();
    if (!window.MutationObserver) return;
    new MutationObserver(function (muts) {
      if (running || timer) return;
      for (var i = 0; i < muts.length; i++) {
        var nodes = muts[i].addedNodes;
        for (var j = 0; j < nodes.length; j++) {
          var nd = nodes[j];
          if (nd.nodeType === 1 && !(nd.classList && (nd.classList.contains("ztjh-ord-num") || nd.classList.contains("ztjh-ord-hint") || nd.classList.contains("ztjh-ladder-bar") || nd.classList.contains("ztjh-lvl-pill") || nd.classList.contains("ztjh-tier-head") || nd.classList.contains("ztjh-track-sep")))) {
            timer = setTimeout(run, 90);
            return;
          }
        }
      }
    }).observe(document.body || document.documentElement, { childList: true, subtree: true });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();

  // ZeroToJobHub cross-origin (file:// & http://) theme & keyboard bridge
  if (window.parent && window.parent !== window && !window.__ZTJH_MSG_BRIDGE__) {
    window.__ZTJH_MSG_BRIDGE__ = true;
    var ALLOWED_UI = { g: 1, h: 1 };
    window.addEventListener("message", function (ev) {
      if (ev.source !== window.parent) return;
      var msg = ev.data;
      if (!msg || typeof msg !== "object" || msg.type !== "ztjh:theme") return;
      var mode = msg.mode === "dark" ? "dark" : "light";
      var root = document.documentElement;
      if (ALLOWED_UI[msg.uiTheme]) root.setAttribute("data-ui-theme", msg.uiTheme);
      if (msg.font === "serif" || msg.font === "sans") root.setAttribute("data-font", msg.font);
      if (msg.size === "large" || msg.size === "normal") root.setAttribute("data-size", msg.size);
      var adapter = msg.adapter || "data-theme";
      if (adapter === "class-dark") {
        root.classList.toggle("dark", mode === "dark");
        if (document.body) document.body.classList.toggle("dark", mode === "dark");
      } else if (adapter === "body-theme") {
        if (document.body) {
          document.body.classList.remove("theme-light", "theme-dark");
          document.body.classList.add("theme-" + mode);
        }
      } else {
        root.setAttribute("data-theme", mode);
      }
    });
    document.addEventListener("keydown", function (e) {
      var tag = document.activeElement && document.activeElement.tagName;
      var inInput = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        window.parent.postMessage({ type: "ztjh:key", action: "search" }, "*");
      } else if (e.key === "Escape") {
        window.parent.postMessage({ type: "ztjh:key", action: "esc", inInput: inInput }, "*");
      } else if (!inInput) {
        if (e.key.toLowerCase() === "f") window.parent.postMessage({ type: "ztjh:key", action: "focus" }, "*");
        else if (e.key === "[") window.parent.postMessage({ type: "ztjh:key", action: "prev" }, "*");
        else if (e.key === "]") window.parent.postMessage({ type: "ztjh:key", action: "next" }, "*");
      }
    });
  }

  // v8.0 Precision Docs: ensure mirror courses also get the 2px top reading progress hairline
  function mountReadProgress() {
    if (!document.body || document.querySelector(".ztjh-read-progress")) return;
    var bar = document.createElement("div");
    bar.className = "ztjh-read-progress";
    bar.setAttribute("aria-hidden", "true");
    var fill = document.createElement("i");
    bar.appendChild(fill);
    document.body.appendChild(bar);
    var tick = 0;
    function upd() {
      tick = 0;
      var max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      fill.style.width = Math.max(0, Math.min(100, (window.scrollY / max) * 100)).toFixed(1) + "%";
    }
    window.addEventListener("scroll", function () { if (!tick) tick = requestAnimationFrame(upd); }, { passive: true });
    window.addEventListener("resize", function () { if (!tick) tick = requestAnimationFrame(upd); }, { passive: true });
    upd();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mountReadProgress);
  else setTimeout(mountReadProgress, 0);

  // In-lesson vertical timeline navigator (only current active lesson, sits between sidebar & content)
  var SEC_RAIL_CSS =
    ".ztjh-sec-rail{position:fixed;top:calc(var(--topbar-h,52px) + 52px);left:304px;z-index:45;" +
      "display:flex;flex-direction:column;max-height:calc(100dvh - var(--topbar-h,52px) - 88px);" +
      "overflow-y:auto;overflow-x:visible;scrollbar-width:none;padding:8px 6px 8px 4px;" +
      "user-select:none;transition:opacity .18s ease}" +
    ".ztjh-sec-rail::-webkit-scrollbar{display:none}" +
    ".ztjh-sec-rail.is-hidden{opacity:0;pointer-events:none;visibility:hidden}" +
    ".ztjh-sr-inner{position:relative;display:flex;flex-direction:column;gap:14px;padding:2px 0}" +
    ".ztjh-sr-track{position:absolute;left:7px;top:9px;bottom:9px;width:2px;border-radius:99px;" +
      "background:var(--border,rgba(148,163,184,.38))}" +
    ".ztjh-sr-fill{position:absolute;left:0;top:0;width:100%;height:0%;border-radius:99px;" +
      "background:var(--accent,#0969da);transition:height .18s ease}" +
    ".ztjh-sr-item{position:relative;display:flex;align-items:center;gap:8px;padding:0;margin:0;" +
      "border:0;background:transparent;cursor:pointer;text-align:left;font:inherit;color:var(--muted,#64748b);line-height:1.25}" +
    ".ztjh-sr-dot{position:relative;z-index:1;width:10px;height:10px;margin:0 3px;border-radius:999px;flex-shrink:0;" +
      "background:var(--surface,#fff);border:2px solid rgba(100,116,139,.55);transition:transform .16s ease,background .16s ease,border-color .16s ease,box-shadow .16s ease}" +
    ".ztjh-sr-item:hover .ztjh-sr-dot,.ztjh-sr-item:focus-visible .ztjh-sr-dot{transform:scale(1.22);border-color:var(--accent,#0969da)}" +
    ".ztjh-sr-item.is-passed .ztjh-sr-dot{background:var(--accent,#0969da);border-color:var(--accent,#0969da);opacity:.72}" +
    ".ztjh-sr-item.is-active .ztjh-sr-dot{width:12px;height:12px;margin:0 2px;background:var(--accent,#0969da);" +
      "border-color:var(--accent,#0969da);box-shadow:0 0 0 4px var(--accent-soft,rgba(9,105,218,.16))}" +
    ".ztjh-sr-label{font-size:11.5px;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;" +
      "max-width:146px;opacity:.76;transition:opacity .15s ease,color .15s ease}" +
    ".ztjh-sr-item.is-active .ztjh-sr-label{opacity:1;font-weight:700;color:var(--accent,#0969da)}" +
    ".ztjh-sr-item:hover .ztjh-sr-label,.ztjh-sr-item:focus-visible .ztjh-sr-label{opacity:1;color:var(--text,#0f172a)}" +
    ".ztjh-sec-rail.is-compact{padding:6px 4px;border-radius:999px}" +
    ".ztjh-sec-rail.is-compact .ztjh-sr-label{display:none}" +
    ".ztjh-sec-rail.is-compact .ztjh-sr-item:hover .ztjh-sr-label,.ztjh-sec-rail.is-compact .ztjh-sr-item:focus-visible .ztjh-sr-label{" +
      "display:block;position:fixed;transform:translateX(20px);z-index:80;max-width:240px;opacity:1;" +
      "padding:4px 9px;border-radius:7px;background:var(--surface,#fff);color:var(--text,#0f172a);" +
      "border:1px solid var(--border,#dbe4ee);box-shadow:0 6px 18px rgba(15,23,42,.12);pointer-events:none}" +
    ".ztjh-sec-rail.is-compact .ztjh-sr-item.is-active:hover .ztjh-sr-label{color:var(--accent,#0969da)}" +
    "html[data-theme='dark'] .ztjh-sr-dot,body.theme-dark .ztjh-sr-dot,html.dark .ztjh-sr-dot{" +
      "background:#0f172a;border-color:#64748b}" +
    "html[data-theme='dark'] .ztjh-sec-rail.is-compact .ztjh-sr-item:hover .ztjh-sr-label," +
    "body.theme-dark .ztjh-sec-rail.is-compact .ztjh-sr-item:hover .ztjh-sr-label," +
    "html.dark .ztjh-sec-rail.is-compact .ztjh-sr-item:hover .ztjh-sr-label{" +
      "background:#1e293b;color:#e2e8f0;border-color:#334155;box-shadow:0 8px 24px rgba(0,0,0,.45)}" +
    ".ztjh-sr-item:focus-visible{outline:none}" +
    "@media (max-width:1023px){.ztjh-sec-rail{display:none!important}}";

  function mountSectionTimeline() {
    if (!document.body || document.getElementById("ztjh-sec-rail")) return;
    var isNative = Boolean(document.querySelector("article.lesson-card"));
    if (!isNative && !document.querySelector("main.content, main.main, div.main, main")) return;

    if (!document.getElementById("ztjh-sec-rail-css")) {
      var st = document.createElement("style");
      st.id = "ztjh-sec-rail-css";
      st.textContent = SEC_RAIL_CSS;
      (document.head || document.documentElement).appendChild(st);
    }

    var rail = document.createElement("nav");
    rail.id = "ztjh-sec-rail";
    rail.className = "ztjh-sec-rail is-hidden is-compact";
    rail.setAttribute("aria-label", "当前章节时间轴导航");
    var inner = document.createElement("div");
    inner.className = "ztjh-sr-inner";
    var track = document.createElement("div");
    track.className = "ztjh-sr-track";
    var fill = document.createElement("div");
    fill.className = "ztjh-sr-fill";
    track.appendChild(fill);
    inner.appendChild(track);
    rail.appendChild(inner);
    document.body.appendChild(rail);

    var curSig = "";
    var curCard = null;
    var curHeadings = [];
    var curBtns = [];
    var rafId = 0;

    function getActiveCard() {
      var cards = document.querySelectorAll("article.lesson-card");
      if (cards.length) {
        var best = null;
        var bestDist = Infinity;
        var anchorY = Math.min(window.innerHeight * 0.28, 220);
        for (var i = 0; i < cards.length; i++) {
          var c = cards[i];
          if (c.classList.contains("hidden") || c.offsetParent === null) continue;
          var r = c.getBoundingClientRect();
          if (r.height <= 0) continue;
          if (r.top <= anchorY && r.bottom >= anchorY) return c;
          var dist = Math.min(Math.abs(r.top - anchorY), Math.abs(r.bottom - anchorY));
          if (dist < bestDist) {
            bestDist = dist;
            best = c;
          }
        }
        return best;
      }
      return document.querySelector("main.content, main.main, div.main, main");
    }

    function cleanLabel(el, isStrongLead) {
      var t = (el.textContent || "").replace(/\s+/g, " ").trim();
      if (isStrongLead) t = t.replace(/[：:]\s*$/, "").trim();
      return t;
    }

    function collectHeadings(card) {
      if (!card) return [];
      var root = card.querySelector(".lesson-body") || card;
      var seen = [];
      var add = function (el, isStrong) {
        if (!el || seen.indexOf(el) !== -1) return;
        if (el.closest(".widget-embed, .code-block, .h5-demo-card, .ztjh-illus-sec, .ztjh-ord-hint, .prereq-card, .origin-card")) return;
        var det = el.closest("details");
        if (det && !det.open && el.tagName !== "SUMMARY") return;
        var txt = cleanLabel(el, isStrong);
        if (!txt || txt.length < 2) return;
        seen.push(el);
      };

      if (isNative) {
        var h4s = root.querySelectorAll("h4");
        for (var i = 0; i < h4s.length; i++) add(h4s[i], false);
        if (seen.length < 2) {
          var h5s = root.querySelectorAll("h5");
          for (var j = 0; j < h5s.length; j++) add(h5s[j], false);
        }
        // Include deepdive / fold summary markers when subheadings are sparse
        if (seen.length < 3) {
          var sums = root.querySelectorAll("details.ztjh-deepdive > summary, details.qa-box > summary, details > summary");
          for (var k = 0; k < sums.length && seen.length < 14; k++) add(sums[k], false);
        }
        // Fallback: bold lead-in paragraphs like "**实操验收**：..."
        if (seen.length < 2) {
          var ps = root.querySelectorAll("p");
          for (var m = 0; m < ps.length && seen.length < 12; m++) {
            var p = ps[m];
            var first = p.firstElementChild;
            if (!first || first.tagName !== "STRONG") continue;
            var ft = (first.textContent || "").replace(/\s+/g, " ").trim();
            if (ft.length < 2 || ft.length > 22) continue;
            var full = (p.textContent || "").trim();
            if (full.indexOf(ft) === 0 && /^[：:]/.test(full.slice(ft.length).trim())) {
              add(first, true);
            }
          }
        }
      } else {
        // Mirror / non-native courses: scan h2/h3/h4 inside current main content
        var mhs = root.querySelectorAll("h2, h3, h4");
        for (var n = 0; n < mhs.length && seen.length < 16; n++) add(mhs[n], false);
      }

      // Sort strictly in document order
      seen.sort(function (a, b) {
        if (a === b) return 0;
        var pos = a.compareDocumentPosition ? a.compareDocumentPosition(b) : 0;
        return (pos & 4) ? -1 : ((pos & 2) ? 1 : 0);
      });
      return seen.length >= 2 ? seen : [];
    }

    function positionRail(card) {
      if (window.innerWidth < 1024) {
        rail.classList.add("is-hidden");
        return false;
      }
      var sb = document.querySelector("#sidebar, aside.sidebar, nav.sidebar, .sidebar");
      var sbRight = 0;
      if (sb) {
        var sr = sb.getBoundingClientRect();
        if (sr.width > 0 && sr.right > 0 && sr.right < window.innerWidth - 200) sbRight = sr.right;
      }
      var railLeft = Math.max(8, Math.round(sbRight + 8));
      rail.style.left = railLeft + "px";

      var cardLeft = card ? card.getBoundingClientRect().left : (sbRight + 36);
      var gap = cardLeft - railLeft;
      var isWide = gap >= 180;
      rail.classList.toggle("is-wide", isWide);
      rail.classList.toggle("is-compact", !isWide);
      return true;
    }

    function makeSig(card, hs) {
      if (!card) return "";
      var id = card.id || card.className || "main";
      return id + "|" + hs.length + "|" + hs.map(function (h) { return (h.textContent || "").trim().slice(0, 12); }).join(",");
    }

    function rebuildForCard(card, hs) {
      curCard = card;
      curHeadings = hs;
      curSig = makeSig(card, hs);
      curBtns = [];
      while (inner.children.length > 1) inner.removeChild(inner.lastChild);

      if (!card || curHeadings.length < 2 || card.scrollHeight < 450) {
        rail.classList.add("is-hidden");
        return;
      }

      curHeadings.forEach(function (hEl, idx) {
        var fullText = cleanLabel(hEl, hEl.tagName === "STRONG");
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "ztjh-sr-item";
        btn.setAttribute("data-sr-idx", String(idx));
        btn.setAttribute("aria-label", fullText);
        btn.title = fullText;

        var dot = document.createElement("span");
        dot.className = "ztjh-sr-dot";
        dot.setAttribute("aria-hidden", "true");

        var label = document.createElement("span");
        label.className = "ztjh-sr-label";
        label.textContent = fullText;

        btn.appendChild(dot);
        btn.appendChild(label);
        var alignTip = function () {
          if (!rail.classList.contains("is-compact")) { label.style.top = ""; return; }
          var dr = dot.getBoundingClientRect();
          label.style.top = Math.round(dr.top + dr.height / 2 - 12) + "px";
        };
        btn.addEventListener("mouseenter", alignTip);
        btn.addEventListener("focus", alignTip);
        btn.addEventListener("click", function () {
          var det = hEl.tagName === "SUMMARY" ? hEl.parentElement : hEl.closest("details");
          if (det && det.tagName === "DETAILS" && !det.open) det.open = true;
          hEl.style.scrollMarginTop = "76px";
          hEl.scrollIntoView({ behavior: "smooth", block: "start" });
        });
        inner.appendChild(btn);
        curBtns.push(btn);
      });

      if (positionRail(card)) rail.classList.remove("is-hidden");
    }

    function updateActive() {
      rafId = 0;
      if (window.innerWidth < 1024) {
        rail.classList.add("is-hidden");
        return;
      }
      var card = getActiveCard();
      var hs = collectHeadings(card);
      var sig = makeSig(card, hs);
      if (sig !== curSig) rebuildForCard(card, hs);
      else if (curHeadings.length >= 2 && card && card.scrollHeight >= 450) {
        if (positionRail(card)) rail.classList.remove("is-hidden");
      } else {
        rail.classList.add("is-hidden");
      }
      if (!curBtns.length) return;

      var anchorY = Math.min(window.innerHeight * 0.28, 220);
      var activeIdx = 0;
      for (var i = 0; i < curHeadings.length; i++) {
        if (curHeadings[i].getBoundingClientRect().top <= anchorY + 12) activeIdx = i;
        else break;
      }
      for (var j = 0; j < curBtns.length; j++) {
        curBtns[j].classList.toggle("is-active", j === activeIdx);
        curBtns[j].classList.toggle("is-passed", j < activeIdx);
      }
      var pct = curBtns.length > 1 ? (activeIdx / (curBtns.length - 1)) * 100 : 0;
      fill.style.height = pct.toFixed(1) + "%";
    }

    function schedule() {
      if (!rafId) rafId = requestAnimationFrame(updateActive);
    }

    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule, { passive: true });
    document.addEventListener("click", function (e) {
      if (e.target && e.target.closest && e.target.closest(".toc-link, .filter-chip, .ztjh-ladder-btn, .nav-item, .nav-link, .toc-item")) {
        setTimeout(schedule, 120);
      }
    });
    setTimeout(schedule, 160);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mountSectionTimeline);
  else setTimeout(mountSectionTimeline, 0);
})();
