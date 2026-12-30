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
    if (/零基础|破冰|启蒙|地基|开篇|导学|前置准备|开机准备/.test(t)) return 0;
    if (/入门|起步|上手|快速开始|必修|基础/.test(t)) return 1;
    if (/进阶|提升|工程化|业务|协作/.test(t)) return 2;
    if (/深入|底层|源码|原理|内核|架构|高级|攻坚|调优|安全|并发|分布式|框架/.test(t)) return 3;
    if (/精通|毕业|通关|综合实战|终极|压轴|求职|面试|项目实战/.test(t)) return 4;
    return -1;
  }

  function assignTierLevels(texts) {
    var total = texts.length;
    if (!total) return [];
    var raw = texts.map(explicitStageLevelIndex);
    // Keep explicit labels when ALL stages declare one and stay monotonically non-decreasing
    var allExplicit = raw.every(function (v) { return v >= 0; });
    var mono = true;
    for (var i = 1; i < raw.length; i++) {
      if (raw[i] < raw[i - 1]) { mono = false; break; }
    }
    if (allExplicit && mono) {
      return raw.map(function (v) { return LEVELS[v]; });
    }
    // Otherwise distribute smoothly along 零基础 → 入门 → 进阶 → 深入 → 精通
    if (total === 1) return ["入门"];
    if (total === 2) return ["入门", "进阶"];
    if (total === 3) return ["入门", "进阶", "精通"];
    if (total === 4) return ["零基础", "入门", "进阶", "精通"];
    return texts.map(function (_, idx) {
      var pos = Math.min(4, Math.floor((idx * 5) / total));
      return LEVELS[pos];
    });
  }

  function makeTierHead(label, code, metaText) {
    var div = document.createElement("div");
    div.className = "ztjh-tier-head ztjh-th-" + code;
    div.setAttribute("data-tier", label);
    div.setAttribute("role", "button");
    div.setAttribute("tabindex", "0");
    div.title = "点击展开/收起「" + label + "」分组";
    var dot = document.createElement("span");
    dot.className = "ztjh-tier-dot";
    var txt = document.createElement("span");
    txt.className = "ztjh-tier-label";
    txt.textContent = label;
    var meta = document.createElement("span");
    meta.className = "ztjh-tier-meta";
    meta.textContent = metaText || "";
    div.appendChild(dot);
    div.appendChild(txt);
    if (metaText) div.appendChild(meta);
    var toggleTier = function () {
      var cur = div.nextElementSibling;
      var grps = [];
      while (cur && !(cur.classList && cur.classList.contains("ztjh-tier-head"))) {
        if (cur.tagName === "DETAILS") grps.push(cur);
        cur = cur.nextElementSibling;
      }
      if (!grps.length) return;
      var shouldOpen = grps.some(function (g) { return !g.open; });
      grps.forEach(function (g) { g.open = shouldOpen; });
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
    if (!activeLevels.length) return;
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
    var regularItems = [];
    stageSpans.forEach(function (sp) {
      var txt = (sp.textContent || "").trim();
      if (!isAppendixText(txt)) regularItems.push({ sp: sp, grp: sp.closest("details.toc-group"), txt: txt });
    });
    var assignedLevels = assignTierLevels(regularItems.map(function (x) { return x.txt; }));
    var tierCounts = Object.create(null);
    regularItems.forEach(function (item, idx) {
      var lv = assignedLevels[idx];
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
        if (!sp.querySelector(".ztjh-ord-num")) {
          stageIdx++;
          sp.insertBefore(makeBadge(stageIdx, "ztjh-stage-ord"), sp.firstChild);
        }
        var lvl = assignedLevels[regCursor++] || "进阶";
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
        if (!already) txtEl.insertBefore(makeBadge(seq), txtEl.firstChild);
        if (id) lessonOrderMap[id] = { num: seq };
      }
    });

    var banners = Array.prototype.slice.call(document.querySelectorAll(".stage-banner h2"));
    var regBanners = banners.filter(function (h2) { return !isAppendixText((h2.textContent || "").trim()); });
    var bannerLevels = assignTierLevels(regBanners.map(function (h2) { return (h2.textContent || "").trim(); }));
    var bStage = 0;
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
        var blvl = bannerLevels[bCursor++] || "进阶";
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
          if (nd.nodeType === 1 && !(nd.classList && (nd.classList.contains("ztjh-ord-num") || nd.classList.contains("ztjh-ord-hint") || nd.classList.contains("ztjh-ladder-bar") || nd.classList.contains("ztjh-lvl-pill") || nd.classList.contains("ztjh-tier-head")))) {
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
    var ALLOWED_UI = { a: 1, b: 1, c: 1, d: 1, e: 1, f: 1, g: 1, h: 1 };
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
})();
