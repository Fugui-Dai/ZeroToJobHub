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
    return /^(?:附录|附\s*[A-Z一二三四五六七八九十]|老师傅压箱底|参考答案|资源清单|术语|自测题库|面试|LeetCode|源码走读|简历|模拟演练|历史版本)/.test(t);
  }

  function isLessonLikeText(txt) {
    var t = (txt || "").trim();
    if (!t || t.length < 2) return false;
    if (/^(?:总览|首页|回总览|返回|学习概览|全部连读|搜索|筛选|目录|清空|导出|导入|重置|阶段)/.test(t)) return false;
    if (isAppendixText(t)) return false;
    return true;
  }

  var CSS =
    ".ztjh-ord-hint{font-size:11.5px;font-weight:600;color:var(--muted,#64748b);padding:3px 2px 1px;display:flex;align-items:center;gap:4px;letter-spacing:0.2px}" +
    ".ztjh-ord-num{display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;vertical-align:middle;font-variant-numeric:tabular-nums;line-height:1;user-select:none}" +
    ".ztjh-ord-glyph{font-size:1.06em;font-weight:700;color:var(--accent,var(--primary,#2563eb));margin-right:5px}" +
    ".ztjh-ord-pill{min-width:1.45em;height:1.45em;padding:0 4px;border-radius:999px;font-size:0.74em;font-weight:700;background:var(--accent-soft,rgba(37,99,235,.14));color:var(--accent,var(--primary,#2563eb));border:1px solid rgba(100,116,139,.22);margin-right:5px}" +
    ".ztjh-ord-tag{font-size:0.7em;font-weight:700;padding:2px 5px;border-radius:5px;background:rgba(100,116,139,.14);color:var(--muted,#64748b);margin-right:5px}" +
    ".ztjh-stage-ord{font-size:0.95em;margin-right:6px;opacity:0.95}" +
    ".lesson-card .lesson-title .ztjh-ord-glyph{font-size:1.02em;margin-right:6px}" +
    ".lesson-card .lesson-title .ztjh-ord-pill{font-size:0.68em;min-width:1.7em;height:1.7em;margin-right:7px}" +
    ".stage-banner h2 .ztjh-stage-ord{font-size:0.92em;margin-right:7px}";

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

  function annotateNative() {
    var tocNav = document.getElementById("tocNav");
    if (!tocNav) return false;
    var items = tocNav.querySelectorAll("li[data-toc-id]");
    if (!items.length) return false;

    var sidebar = document.getElementById("sidebar") || tocNav.parentElement;
    if (sidebar) addHint(sidebar);

    var stageIdx = 0;
    tocNav.querySelectorAll(".toc-group > .toc-stage-head > span:first-child").forEach(function (sp) {
      if (sp.querySelector(".ztjh-ord-num")) return;
      var txt = (sp.textContent || "").trim();
      if (isAppendixText(txt)) {
        sp.insertBefore(makeTag("附", "ztjh-stage-ord"), sp.firstChild);
      } else {
        stageIdx++;
        sp.insertBefore(makeBadge(stageIdx, "ztjh-stage-ord"), sp.firstChild);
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
        if (!already) txtEl.insertBefore(makeBadge(seq), txtEl.firstChild);
        if (id) lessonOrderMap[id] = { num: seq };
      }
    });

    var bStage = 0;
    document.querySelectorAll(".stage-banner h2").forEach(function (h2) {
      if (h2.querySelector(".ztjh-ord-num")) return;
      var txt = (h2.textContent || "").trim();
      if (isAppendixText(txt)) {
        h2.insertBefore(makeTag("附", "ztjh-stage-ord"), h2.firstChild);
      } else {
        bStage++;
        h2.insertBefore(makeBadge(bStage, "ztjh-stage-ord"), h2.firstChild);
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
          if (nd.nodeType === 1 && !(nd.classList && (nd.classList.contains("ztjh-ord-num") || nd.classList.contains("ztjh-ord-hint")))) {
            timer = setTimeout(run, 90);
            return;
          }
        }
      }
    }).observe(document.body || document.documentElement, { childList: true, subtree: true });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
