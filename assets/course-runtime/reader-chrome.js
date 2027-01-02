/* =====================================================================
   ZeroToJobHub · Universal Reader Chrome Bridge (v13.0)
   Lightweight, zero-dependency, idempotent shell enhancer for ALL 353 courses.
   - Safe on 335 native courses (skips anything course.js already manages)
   - Bridges 18 mirror/data-driven courses (embedded mode, theme sync,
     unified layout shell & sidebar search placement, 2px scroll progress,
     back-to-top, Escape drawer close, responsive table scroll wrapper,
     universal 6-layer semantic emphasis & callout styling).
   ===================================================================== */
(function () {
  if (window.__ZTJH_CHROME_V13__) return;
  window.__ZTJH_CHROME_V13__ = true;

  var docEl = document.documentElement;
  var hasNativeRuntime = Boolean(window.ZTJH_COURSE);

  // Restore saved sidebar width early to avoid layout flash
  var SB_KEY = "ztjh_sidebar_w";
  var SB_DEFAULT = 296;
  var SB_MIN = 200;
  var rcStorage = {
    get: function (key) { try { return localStorage.getItem(key); } catch (_) { return null; } },
    set: function (key, value) { try { localStorage.setItem(key, value); } catch (_) {} },
    remove: function (key) { try { localStorage.removeItem(key); } catch (_) {} },
    getJson: function (key, fallback) {
      var raw = this.get(key);
      if (raw === null) return fallback;
      try { return JSON.parse(raw); } catch (_) { return fallback; }
    }
  };
  function clampSidebarW(px) {
    var vw = window.innerWidth || 1280;
    var maxW = Math.max(SB_MIN, Math.min(560, Math.round(vw * 0.45)));
    return Math.max(SB_MIN, Math.min(maxW, Math.round(px)));
  }
  function hasHierarchyClass(el, names) {
    for (var i = 0; i < names.length; i++) {
      if (el.classList.contains(names[i])) return true;
    }
    return false;
  }
  function hasHierarchyClassPrefix(el, prefix) {
    for (var i = 0; i < el.classList.length; i++) {
      if (el.classList[i].indexOf(prefix) === 0) return true;
    }
    return false;
  }
  function applyHierarchyIndent(root) {
    var scope = root && root.querySelectorAll ? root : document;
    var containers = scope.querySelectorAll(".lesson-body");
    var contentTags = { P: true, UL: true, OL: true, DL: true, BLOCKQUOTE: true, DETAILS: true };
    var wideTags = { PRE: true, TABLE: true };
    var resetTags = { H2: true, H3: true, HR: true };
    var exemptTags = { FIGURE: true, IFRAME: true, STYLE: true, SCRIPT: true };
    var exemptClasses = [
      "stage-banner", "widget-embed", "h5v-card", "lesson-head",
      "lesson-meta", "lesson-nav", "topbar", "sidebar"
    ];
    var wideClasses = ["table-wrap", "ztjh-table-scroll", "code-block"];

    function clearLevel(el) {
      if (el.hasAttribute("data-ztjh-lvl")) el.removeAttribute("data-ztjh-lvl");
    }
    function setLevel(el, level) {
      var value = String(level);
      if (el.getAttribute("data-ztjh-lvl") !== value) {
        el.setAttribute("data-ztjh-lvl", value);
      }
    }

    for (var ci = 0; ci < containers.length; ci++) {
      var children = containers[ci].children;
      var hasHeading = false;
      for (var pre = 0; pre < children.length; pre++) {
        var preTag = children[pre].tagName;
        if (preTag === "H4" || preTag === "H5" || preTag === "H6") {
          hasHeading = true;
          break;
        }
      }
      if (!hasHeading) {
        for (var clear = 0; clear < children.length; clear++) clearLevel(children[clear]);
        continue;
      }

      var sectionLevel = 0;
      for (var i = 0; i < children.length; i++) {
        var el = children[i];
        var tag = el.tagName;
        if (
          resetTags[tag] ||
          hasHierarchyClass(el, ["stage-banner"])
        ) {
          sectionLevel = 0;
          clearLevel(el);
          continue;
        }
        if (tag === "H4") {
          sectionLevel = 1;
          setLevel(el, 0);
          continue;
        }
        if (tag === "H5") {
          sectionLevel = 2;
          setLevel(el, 1);
          continue;
        }
        if (tag === "H6") {
          sectionLevel = 3;
          setLevel(el, 2);
          continue;
        }
        if (
          exemptTags[tag] ||
          hasHierarchyClass(el, exemptClasses) ||
          hasHierarchyClassPrefix(el, "ztjh-origin") ||
          hasHierarchyClassPrefix(el, "toc-")
        ) {
          clearLevel(el);
          continue;
        }
        if (wideTags[tag] || hasHierarchyClass(el, wideClasses)) {
          setLevel(el, Math.min(sectionLevel, 1));
          continue;
        }
        if (contentTags[tag]) {
          setLevel(el, sectionLevel);
          continue;
        }
        clearLevel(el);
      }
    }
  }
  window.__ZTJH_APPLY_HIERARCHY_INDENT__ = applyHierarchyIndent;
  var savedSbW = parseInt(rcStorage.get(SB_KEY) || "", 10);
  if (savedSbW >= SB_MIN) {
    docEl.style.setProperty("--sidebar-w", clampSidebarW(savedSbW) + "px");
  }

  // 1. Detect iframe embedding inside the ZeroToJobHub portal
  try {
    if (window.self !== window.top) docEl.classList.add("ztjh-embedded");
  } catch (_) {
    docEl.classList.add("ztjh-embedded");
  }

  // 2. Sync theme/font/size preferences from portal for non-native courses
  function applyPortalPrefs(prefs) {
    if (!prefs || typeof prefs !== "object") return;
    if (prefs.mode === "dark" || prefs.mode === "light") {
      docEl.setAttribute("data-theme", prefs.mode);
      docEl.setAttribute("data-ui-theme", prefs.mode === "dark" ? "h" : "g");
      docEl.classList.toggle("dark", prefs.mode === "dark");
    } else if (prefs.uiTheme === "h" || prefs.uiTheme === "g") {
      var mode = prefs.uiTheme === "h" ? "dark" : "light";
      docEl.setAttribute("data-ui-theme", prefs.uiTheme);
      docEl.setAttribute("data-theme", mode);
      docEl.classList.toggle("dark", mode === "dark");
    }
    if (prefs.font === "serif" || prefs.font === "sans") {
      docEl.setAttribute("data-font", prefs.font);
    }
    if (prefs.size === "normal" || prefs.size === "large") {
      docEl.setAttribute("data-size", prefs.size);
    }
  }

  if (!hasNativeRuntime) {
    var curTheme = docEl.getAttribute("data-theme");
    if (curTheme !== "sepia") {
      var hp = rcStorage.getJson("hub_prefs_v1", null);
      if (hp && (hp.uiTheme === "h" || hp.uiTheme === "g" || hp.font || hp.size)) {
        applyPortalPrefs(hp);
      }
    }

    window.addEventListener("message", function (ev) {
      var m = ev && ev.data;
      if (!m || typeof m !== "object" || m.type !== "ztjh:theme") return;
      applyPortalPrefs(m);
    });
  }

  function onReady(fn) {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", fn, { once: true });
    } else {
      fn();
    }
  }

  onReady(function () {
    // 2b. Unify mirror/data-driven course outer shell with native reader layout
    if (!hasNativeRuntime) {
      docEl.classList.add("ztjh-is-mirror");
      var sbEl = document.querySelector("aside.sidebar, nav.sidebar, .sidebar");
      var tbEl = document.querySelector("header.topbar, div.topbar, .topbar");

      // Detect desktop fixed-sidebar mirrors so CSS restores sidebar offset cleanly
      if (sbEl && window.innerWidth > 900) {
        try {
          if (window.getComputedStyle(sbEl).position === "fixed") {
            docEl.classList.add("ztjh-fixed-sb");
          }
        } catch (_) {}
      }
      window.addEventListener("resize", function () {
        if (!sbEl || window.innerWidth <= 900) return;
        try {
          docEl.classList.toggle("ztjh-fixed-sb", window.getComputedStyle(sbEl).position === "fixed");
        } catch (_) {}
      }, { passive: true });

      // Move live search input box from topbar -> top of sidebar (matching SQL native layout)
      // Preserves 100% of attached DOM event listeners & element IDs!
      if (tbEl && sbEl && !sbEl.querySelector(".ztjh-mirror-side-search")) {
        var tbSearch = tbEl.querySelector(".search-box, .search-wrap");
        if (tbSearch && !tbSearch.closest(".sidebar")) {
          var host = document.createElement("div");
          host.className = "ztjh-mirror-side-search";
          host.appendChild(tbSearch);
          sbEl.insertBefore(host, sbEl.firstChild);
        }
      }

      // Ensure brand takes remaining space consistently across mirror topbars
      if (tbEl) {
        var brandEl = tbEl.querySelector(".brand, .brand-title, .brand-name, .topbar-title");
        if (brandEl) brandEl.classList.add("ztjh-mirror-brand");
      }
    }

    // 3. Ensure 2px top scroll-progress hairline exists (never duplicated)
    if (!document.querySelector(".ztjh-read-progress")) {
      var bar = document.createElement("div");
      bar.className = "ztjh-read-progress";
      bar.setAttribute("aria-hidden", "true");
      var fill = document.createElement("i");
      bar.appendChild(fill);
      document.body.appendChild(bar);

      var rafId = 0;
      var updateProg = function () {
        rafId = 0;
        var max = Math.max(1, docEl.scrollHeight - window.innerHeight);
        var pct = Math.max(0, Math.min(100, (window.scrollY / max) * 100));
        fill.style.width = pct.toFixed(1) + "%";
      };
      window.addEventListener("scroll", function () {
        if (!rafId) rafId = requestAnimationFrame(updateProg);
      }, { passive: true });
      window.addEventListener("resize", function () {
        if (!rafId) rafId = requestAnimationFrame(updateProg);
      }, { passive: true });
      updateProg();
    }

    // 4. Unified back-to-top button when a mirror course lacks one
    var existingBt = document.querySelector("#backTop, .back-top, .backtop, #toTop, .to-top");
    if (!existingBt) {
      var bt = document.createElement("button");
      bt.type = "button";
      bt.className = "ztjh-back-top";
      bt.setAttribute("aria-label", "回到顶部");
      bt.title = "回到顶部";
      bt.textContent = "↑";
      bt.addEventListener("click", function () {
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
      document.body.appendChild(bt);

      var btRaf = 0;
      var syncBt = function () {
        btRaf = 0;
        bt.classList.toggle("show", window.scrollY > 420);
      };
      window.addEventListener("scroll", function () {
        if (!btRaf) btRaf = requestAnimationFrame(syncBt);
      }, { passive: true });
      syncBt();
    }

    // 5. Wrap bare wide tables inside main content for clean horizontal scrolling
    var mainEl = document.querySelector("main, .main, .content, .content-wrap");
    if (mainEl) {
      var tables = mainEl.querySelectorAll("table");
      for (var i = 0; i < tables.length; i++) {
        var tbl = tables[i];
        var p = tbl.parentElement;
        if (
          p &&
          (p.classList.contains("table-wrap") ||
            p.classList.contains("tbl-wrap") ||
            p.classList.contains("ztjh-table-scroll"))
        ) {
          continue;
        }
        var wrap = document.createElement("div");
        wrap.className = "ztjh-table-scroll";
        tbl.parentNode.insertBefore(wrap, tbl);
        wrap.appendChild(tbl);
      }
    }

    try {
      if (!window.__ZTJH_HIER_INDENT__) {
        applyHierarchyIndent(document);
        window.__ZTJH_HIER_INDENT__ = true;
      }
    } catch (_) {}

    // 6. Close mobile sidebar drawer on Escape
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape") return;
      document.body.classList.remove("sidebar-open-mobile", "sidebar-open", "drawer-open", "nav-open");
      var sb = document.querySelector(".sidebar, aside.sidebar");
      if (sb) sb.classList.remove("open", "is-open", "show");
    });

    // 7. Mark wide code wrappers for subtle horizontal scroll fade cue
    if (!hasNativeRuntime) {
      var codeWraps = document.querySelectorAll(".code-wrap, .code-block pre");
      var syncCodeCues = function () {
        for (var j = 0; j < codeWraps.length; j++) {
          var el = codeWraps[j];
          el.classList.toggle("ztjh-is-scrollable", el.scrollWidth > el.clientWidth + 6);
        }
      };
      syncCodeCues();
      var cueTimer = 0;
      window.addEventListener("resize", function () {
        clearTimeout(cueTimer);
        cueTimer = setTimeout(syncCodeCues, 140);
      }, { passive: true });
    }

    // 8. Universal 6-Layer Semantic Emphasis & Callout Classifier (ALL 358 courses)
    //    - 80-85% stays clean ink bold (#0f172a / #f0f6fc)
    //    - High-precision colors strictly for Danger / Warn / Tip / Concept / Meta
    //    - Idempotent + lightweight MutationObserver covers 18 dynamic mirror courses
    var SEM_META = {
      danger: "红线 / 高危 / 严禁",
      deprecated: "替代 / 过期 / 已废弃",
      warn: "注意 / 易错 / 坑点",
      tip: "推荐 / 口诀 / 最佳实践",
      concept: "核心概念 / 原理",
      meta: "版本 / 辨析 / 自测"
    };
    var RE_SEM_SKIP = /^(?:一|二|三|四|五|六|七|八|九|十|\d+)[、.）)]?\s*$/;
    var RE_DANGER = /(?:安全与边界红线|安全与合规红线|合规与安全红线|安全红线|合规红线|隐私红线|心理求助红线|撤退红线|图表红线|硬红线|红线提醒|红线[：:！!]|严禁|绝对禁止|禁止使用|禁止直接|禁止执行|禁止补事实|禁止虚拟|禁止提交|禁止把|禁止在|切勿|绝对不要|千万不要|高危|致命|极危|安全漏洞|数据丢失|永久删除|不可逆|物理不可逆|强制推送|--force|rm\s+-rf|DROP\s+TABLE|SQL\s*注入|\bXSS\b|\bCSRF\b|密钥泄露|密码泄露|隐私泄露|触电|短路|烧毁|炸机|中毒|窒息|烫伤|误删|致死|火灾|爆炸|爆仓|死锁|内存泄漏|数组越界|\bOOM\b|空指针|StackOverflow|违法报复)/i;
    var RE_DEPRECATED = /(?:已废弃|已过期|过期|已弃用|弃用|已退役|已淘汰|已过时|过时|不再推荐|不再维护|旧写法|老旧|替代|取代|\bdeprecated\b)/i;
    var RE_WARN = /(?:常见误区|典型误区|误区复测|常见坑|新手最容易踩的坑|常见避坑|避坑|踩坑|坑点|陷阱|注意[：:！!要点个]|易错|容易混淆|错误写法|误操作|谨慎|切记|务必|提醒[：:]|留心|警告[：:！!]|风险[：:]|不支持|默认不|报错|异常排查|边界提醒|兼容性)/i;
    var RE_TIP = /(?:最佳实践|推荐写法|推荐方案|推荐工具|推荐结构|A（推荐）|（推荐）|正确做法|口诀|一句话看懂|黄金法则|通用规则|实用补漏技巧|技巧[：:]|小贴士|\bLTS\b|长期支持|防呆|为什么今天依然值得学|核心结论|优先选择|推荐[：:])/i;
    var RE_CONCEPT = /(?:大白话类比|核心框架|技术核心|教练核心|定义[：:]|核心定义|原理[：:]|底层原理|核心原理|本质[：:]|核心机制|简称|全称|三大特性|关键公式|核心概念|先把机制拆开)/i;
    var RE_VIOLET = /(?:为什么叫这个名字|和前代\s*\/\s*易混概念的区别|现行基线|版本基线|思考自测|过关小练习|面试高频|面试加分|加分项|区别\s*[：:]|易混区分|自测与复盘|误区复测)/i;

    var RE_PLAIN_LEAD = /^([^\s<：:]{2,10})[：:]/;
    var WATCH_LEAD_WORDS = /^(?:红线提醒|安全红线|合规红线|安全提示|安全提醒|警告|高危|严禁|禁止|切勿|已废弃|已过期|已弃用|已退役|已淘汰|过时|常见误区|常见坑|常见避坑|踩坑|避坑|坑点|陷阱|易错|注意要点|注意一个小细节|注意|切记|提醒|最佳实践|口诀|一句话看懂|一句话|核心结论|小贴士|技巧|定义|原理|本质)$/;
    var RE_DEP_INLINE = /(替代老旧|已废弃|已过期|已弃用|已退役|已淘汰|已过时|不再推荐|不再维护|替代|取代|过期)/g;

    function classifySemantic(text, isLead) {
      var s = (text || "").replace(/\s+/g, " ").trim();
      if (!s || s.length < 2 || RE_SEM_SKIP.test(s)) return "";
      // Restraint: do not paint long full sentences bright colors unless it's a compact red-line heading
      var maxLen = isLead ? 30 : 28;
      if (s.length > maxLen) {
        if (s.length <= 42 && /^(?:安全与边界红线|安全与合规红线|合规与安全红线|安全红线|合规红线|严禁|绝对禁止|红线)/.test(s)) {
          return "danger";
        }
        return "";
      }
      if (RE_DANGER.test(s)) return "danger";
      if (RE_VIOLET.test(s)) return "meta";
      if (RE_DEPRECATED.test(s)) return "deprecated";
      if (RE_WARN.test(s)) return "warn";
      if (RE_TIP.test(s)) return "tip";
      if (RE_CONCEPT.test(s)) return "concept";
      return "";
    }

    function isInsideExcluded(el) {
      return Boolean(
        el.closest(
          "pre, code, svg, script, style, .topbar, .sidebar, .toc-scroll, h1, h2, h3, h4, h5, h6, th, button, .badge, .pr-pill, .done-toggle, .done-btn, .ztjh-origin-card > summary, .code-head, .code-header, .code-bar, mark.ztjh-hl"
        )
      );
    }

    function isLeadingLabel(el) {
      var p = el.parentElement;
      if (!p) return false;
      var tag = p.tagName;
      if (tag !== "P" && tag !== "LI" && tag !== "BLOCKQUOTE" && tag !== "DIV") return false;
      if (p.firstElementChild !== el) return false;
      var prev = el.previousSibling;
      while (prev) {
        if (prev.nodeType === 3 && prev.textContent.trim().length > 0) return false;
        if (prev.nodeType === 1) return false;
        prev = prev.previousSibling;
      }
      return true;
    }

    function applySemanticsIn(root) {
      if (!root || !root.querySelectorAll) return;

      // 8a. Semantic Callout classification for generic .callout & danger-upgraded .callout-warning
      var callouts = root.querySelectorAll(".callout:not([data-ztjh-co-checked])");
      for (var c = 0; c < callouts.length; c++) {
        var co = callouts[c];
        co.setAttribute("data-ztjh-co-checked", "1");
        if (co.closest("pre, code, .code-block")) continue;
        var cls = " " + (co.className || "") + " ";
        var hasExplicit = / callout-(?:tip|try|warn|warning|caution|danger|red|security|pit|gist|goal|note|info|quiz|task|done|celebrate) | ztjh-me-/.test(cls);
        var headText = (co.textContent || "").replace(/\s+/g, " ").trim().slice(0, 32);
        if (RE_DANGER.test(headText)) {
          co.setAttribute("data-ztjh-co", "danger");
        } else if (!hasExplicit) {
          if (RE_VIOLET.test(headText) || /^(?:🎯\s*)?(?:过关小练习|思考自测|自测|任务|练习)/.test(headText)) {
            co.setAttribute("data-ztjh-co", "meta");
          } else if (RE_WARN.test(headText) || /^(?:⚠|❗|注[：:]|新手常见坑|踩坑)/.test(headText)) {
            co.setAttribute("data-ztjh-co", "warn");
          } else if (RE_TIP.test(headText) || /^(?:💡|记住|口诀|推荐|最佳实践)/.test(headText)) {
            co.setAttribute("data-ztjh-co", "tip");
          } else if (RE_CONCEPT.test(headText) || /^(?:一句话看懂|核心)/.test(headText)) {
            co.setAttribute("data-ztjh-co", "concept");
          }
        }
      }

      // 8b. Classify existing <strong> / <b> elements
      var bolds = root.querySelectorAll("strong:not([data-ztjh-sem-checked]), b:not([data-ztjh-sem-checked])");
      for (var b = 0; b < bolds.length; b++) {
        var el = bolds[b];
        el.setAttribute("data-ztjh-sem-checked", "1");
        if (isInsideExcluded(el)) continue;
        var lead = isLeadingLabel(el);
        var txt = (el.textContent || "").trim();
        var sem = classifySemantic(txt, lead);
        if (sem) {
          el.setAttribute("data-ztjh-sem", sem);
          if (lead) el.classList.add("ztjh-sem-lead");
          if (!el.getAttribute("title")) el.setAttribute("title", SEM_META[sem]);
        }
      }

      // 8c. Wrap un-bolded short semantic lead labels in <p>/<li> (e.g. "注意：...", "红线提醒：...", "口诀：...")
      var blocks = root.querySelectorAll("p:not([data-ztjh-lead-checked]), li:not([data-ztjh-lead-checked])");
      for (var k = 0; k < blocks.length; k++) {
        var blk = blocks[k];
        blk.setAttribute("data-ztjh-lead-checked", "1");
        if (isInsideExcluded(blk)) continue;
        var first = blk.firstChild;
        if (!first || first.nodeType !== 3) continue;
        var raw = first.nodeValue;
        var m = raw.match(/^\s*/);
        var pad = m ? m[0] : "";
        var rest = raw.slice(pad.length);
        var lm = rest.match(RE_PLAIN_LEAD);
        if (!lm) continue;
        var label = lm[1].trim();
        if (!WATCH_LEAD_WORDS.test(label)) continue;
        var colonLen = rest.charAt(lm[0].length - 1) === "：" || rest.charAt(lm[0].length - 1) === ":" ? lm[0].length : label.length;
        var leadText = rest.slice(0, colonLen);
        var lsem = classifySemantic(leadText, true);
        if (!lsem) continue;
        var tailText = rest.slice(colonLen);
        var strongEl = document.createElement("strong");
        strongEl.className = "ztjh-sem-lead";
        strongEl.setAttribute("data-ztjh-sem", lsem);
        strongEl.setAttribute("data-ztjh-sem-checked", "1");
        strongEl.setAttribute("title", SEM_META[lsem]);
        strongEl.textContent = leadText;
        if (pad) blk.insertBefore(document.createTextNode(pad), first);
        blk.insertBefore(strongEl, first);
        first.nodeValue = tailText;
      }

      // 8d. Highlight inline deprecation/replacement keywords (e.g. "替代", "已过期", "已废弃", "已退役")
      var depNodes = root.querySelectorAll("p:not([data-ztjh-dep-checked]), li:not([data-ztjh-dep-checked]), td:not([data-ztjh-dep-checked]), blockquote:not([data-ztjh-dep-checked])");
      for (var d = 0; d < depNodes.length; d++) {
        var dn = depNodes[d];
        dn.setAttribute("data-ztjh-dep-checked", "1");
        if (isInsideExcluded(dn)) continue;
        var tNodes = [];
        var walker = document.createTreeWalker(dn, NodeFilter.SHOW_TEXT, null);
        var tn;
        while ((tn = walker.nextNode())) {
          var par = tn.parentElement;
          if (!par || par.closest("pre, code, a, strong[data-ztjh-sem], b[data-ztjh-sem], .ztjh-sem-dep, script, style")) continue;
          RE_DEP_INLINE.lastIndex = 0;
          if (RE_DEP_INLINE.test(tn.nodeValue)) tNodes.push(tn);
        }
        for (var ti = 0; ti < tNodes.length; ti++) {
          var node = tNodes[ti];
          var val = node.nodeValue;
          var frag = document.createDocumentFragment();
          var lastIdx = 0;
          RE_DEP_INLINE.lastIndex = 0;
          var dm;
          while ((dm = RE_DEP_INLINE.exec(val)) !== null) {
            if (dm.index > lastIdx) frag.appendChild(document.createTextNode(val.slice(lastIdx, dm.index)));
            var sp = document.createElement("span");
            sp.className = "ztjh-sem-dep";
            sp.title = SEM_META.deprecated;
            sp.textContent = dm[0];
            frag.appendChild(sp);
            lastIdx = dm.index + dm[0].length;
          }
          if (lastIdx < val.length) frag.appendChild(document.createTextNode(val.slice(lastIdx)));
          if (node.parentNode) node.parentNode.replaceChild(frag, node);
        }
      }
    }

    var semRoot = mainEl || document.body;
    applySemanticsIn(semRoot);

    // 9. Draggable left sidebar width resizer (desktop, persisted via localStorage)
    (function initSidebarResizer() {
      var sb = document.querySelector("aside.sidebar, nav.sidebar, .sidebar");
      if (!sb || sb.querySelector(".ztjh-sb-resizer")) return;
      var handle = document.createElement("div");
      handle.className = "ztjh-sb-resizer";
      handle.setAttribute("role", "separator");
      handle.setAttribute("aria-orientation", "vertical");
      handle.setAttribute("aria-label", "拖拽调节左侧导航栏宽度（双击恢复默认）");
      handle.setAttribute("tabindex", "0");
      handle.title = "拖拽调节宽度 · 双击恢复默认";
      sb.appendChild(handle);

      function applyW(w, save) {
        var cw = clampSidebarW(w);
        docEl.style.setProperty("--sidebar-w", cw + "px");
        if (save) {
          rcStorage.set(SB_KEY, String(cw));
        }
        return cw;
      }

      function resetW() {
        docEl.style.setProperty("--sidebar-w", SB_DEFAULT + "px");
        rcStorage.remove(SB_KEY);
      }

      var dragging = false;
      var sbLeft = 0;

      function stopDrag(ev) {
        if (!dragging) return;
        dragging = false;
        docEl.classList.remove("ztjh-sb-resizing");
        try {
          if (ev && ev.pointerId != null && handle.hasPointerCapture(ev.pointerId)) {
            handle.releasePointerCapture(ev.pointerId);
          }
        } catch (_) {}
        var cur = parseInt(getComputedStyle(docEl).getPropertyValue("--sidebar-w") || "", 10);
        if (cur >= SB_MIN) {
          rcStorage.set(SB_KEY, String(clampSidebarW(cur)));
        }
      }

      handle.addEventListener("pointerdown", function (ev) {
        if (ev.button !== 0 || window.innerWidth <= 900) return;
        ev.preventDefault();
        dragging = true;
        sbLeft = sb.getBoundingClientRect().left;
        docEl.classList.add("ztjh-sb-resizing");
        try { handle.setPointerCapture(ev.pointerId); } catch (_) {}
      });

      handle.addEventListener("pointermove", function (ev) {
        if (!dragging) return;
        applyW(ev.clientX - sbLeft, false);
      });

      handle.addEventListener("pointerup", stopDrag);
      handle.addEventListener("pointercancel", stopDrag);
      window.addEventListener("blur", function () { stopDrag(null); });

      handle.addEventListener("dblclick", function (ev) {
        ev.preventDefault();
        resetW();
      });

      handle.addEventListener("keydown", function (ev) {
        var cur = parseInt(getComputedStyle(sb).width || "", 10) || SB_DEFAULT;
        if (ev.key === "ArrowLeft") { ev.preventDefault(); applyW(cur - 16, true); }
        else if (ev.key === "ArrowRight") { ev.preventDefault(); applyW(cur + 16, true); }
        else if (ev.key === "Home") { ev.preventDefault(); resetW(); }
      });

      window.addEventListener("resize", function () {
        if (window.innerWidth <= 900) return;
        var saved = 0;
        saved = parseInt(rcStorage.get(SB_KEY) || "", 10) || 0;
        if (saved >= SB_MIN) docEl.style.setProperty("--sidebar-w", clampSidebarW(saved) + "px");
      });
    })();

    // Watch dynamic lesson renders on the 18 mirror/data-driven courses
    if (!hasNativeRuntime && window.MutationObserver && semRoot) {
      var semQueued = false;
      var semMo = new MutationObserver(function () {
        if (semQueued) return;
        semQueued = true;
        requestAnimationFrame(function () {
          semQueued = false;
          applySemanticsIn(semRoot);
          try { applyHierarchyIndent(document); } catch (_) {}
        });
      });
      semMo.observe(semRoot, { childList: true, subtree: true });
    }
  });
})();
