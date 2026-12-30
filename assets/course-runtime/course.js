/* ZeroToJobHub shared native course reader runtime (single source of truth). */
(function () {
  try {
    if (window.self !== window.top) document.documentElement.classList.add("ztjh-embedded");
  } catch (_) {
    document.documentElement.classList.add("ztjh-embedded");
  }
  const _cfg = window.ZTJH_COURSE || {};
  const _pfx = String(_cfg.prefix || "course");
  const LS_DONE = String(_cfg.doneKey || (_pfx + "_done"));
  const LS_THEME = _pfx + "_theme";
  const LS_FONT = _pfx + "_font";
  const LS_LAST = _pfx + "_last";
  const LS_NOTES = "hub_notes_v1";
  const LS_ANCHORS = "hub_last_anchor_v1";
  const LS_JK_LANG = "hub_android_lang_v1";
  const TOTAL = Number(_cfg.total || 0);

  const COURSE_SLUG = (() => {
    try {
      const segs = decodeURIComponent(location.pathname || "").replace(/\\/g, "/").split("/").filter(Boolean);
      const ci = segs.lastIndexOf("courses");
      if (ci >= 0 && segs[ci + 1]) return segs[ci + 1];
      if (segs.length >= 2) return segs[segs.length - 2];
    } catch (_) {}
    return _pfx;
  })();
  const COURSE_TITLE = (document.querySelector(".book-title")?.textContent || document.querySelector(".brand")?.textContent || document.title || COURSE_SLUG).trim();

  const postHub = (payload) => {
    try {
      if (window.parent && window.parent !== window) window.parent.postMessage(payload, "*");
    } catch (_) {}
  };

  let doneSet = new Set();
  try {
    const raw = JSON.parse(localStorage.getItem(LS_DONE) || "[]");
    if (Array.isArray(raw)) doneSet = new Set(raw);
  } catch (_) {}
  const saveDone = () => { try { localStorage.setItem(LS_DONE, JSON.stringify([...doneSet])); } catch (_) {} };

  // Lightweight toast inside course reader
  const toastEl = document.createElement("div");
  toastEl.className = "ztjh-toast";
  toastEl.setAttribute("role", "status");
  document.body.appendChild(toastEl);
  let _toastT = 0;
  const rToast = (msg) => {
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(_toastT);
    _toastT = setTimeout(() => toastEl.classList.remove("show"), 1800);
  };

  // Theme (unified with portal themes g=light / h=dark, plus hub_prefs_v1 when same-origin)
  const applyTheme = (t) => {
    document.documentElement.setAttribute("data-theme", t);
    try {
      const hp = JSON.parse(localStorage.getItem("hub_prefs_v1") || "{}");
      const ui = t === "dark" ? (hp.lastDark || "h") : (hp.lastLight || "g");
      document.documentElement.setAttribute("data-ui-theme", ui);
      if (hp.font === "serif" || hp.font === "sans") document.documentElement.setAttribute("data-font", hp.font);
    } catch (_) {
      document.documentElement.setAttribute("data-ui-theme", t === "dark" ? "h" : "g");
    }
    try { localStorage.setItem(LS_THEME, t); } catch (_) {}
  };
  let savedTheme = null;
  try { savedTheme = localStorage.getItem(LS_THEME); } catch (_) {}
  if (savedTheme === "dark" || savedTheme === "light") {
    applyTheme(savedTheme);
  } else {
    try {
      const hp = JSON.parse(localStorage.getItem("hub_prefs_v1") || "{}");
      const darkIds = new Set(["d", "e", "f", "h"]);
      if (hp.uiTheme) {
        document.documentElement.setAttribute("data-ui-theme", hp.uiTheme);
        document.documentElement.setAttribute("data-theme", darkIds.has(hp.uiTheme) ? "dark" : "light");
      }
      if (hp.font === "serif" || hp.font === "sans") document.documentElement.setAttribute("data-font", hp.font);
    } catch (_) {}
  }
  const themeBtn = document.getElementById("themeBtn");
  if (themeBtn) themeBtn.addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    applyTheme(cur);
  });
  window.addEventListener("message", (ev) => {
    const m = ev.data;
    if (!m || typeof m !== "object" || m.type !== "ztjh:theme") return;
    if (m.mode === "dark" || m.mode === "light") document.documentElement.setAttribute("data-theme", m.mode);
    if (m.uiTheme) document.documentElement.setAttribute("data-ui-theme", m.uiTheme);
    if (m.font === "serif" || m.font === "sans") document.documentElement.setAttribute("data-font", m.font);
    if (m.size === "normal" || m.size === "large") document.documentElement.setAttribute("data-size", m.size);
  });

  // Font size
  let fontSize = 16;
  try { fontSize = parseInt(localStorage.getItem(LS_FONT) || "16", 10); } catch (_) {}
  if (isNaN(fontSize) || fontSize < 13 || fontSize > 22) fontSize = 16;
  const applyFont = () => {
    document.documentElement.style.setProperty("--font-size", fontSize + "px");
    try { localStorage.setItem(LS_FONT, String(fontSize)); } catch (_) {}
  };
  applyFont();
  const fontDown = document.getElementById("fontDown");
  const fontUp = document.getElementById("fontUp");
  if (fontDown) fontDown.addEventListener("click", () => { fontSize = Math.max(13, fontSize - 1); applyFont(); });
  if (fontUp) fontUp.addEventListener("click", () => { fontSize = Math.min(22, fontSize + 1); applyFont(); });

  // Sidebar toggle
  const toggleSidebar = () => {
    if (window.innerWidth <= 900) document.body.classList.toggle("sidebar-open-mobile");
    else document.body.classList.toggle("sidebar-collapsed");
  };
  const menuBtn = document.getElementById("menuBtn");
  if (menuBtn) menuBtn.addEventListener("click", toggleSidebar);

  // Cards & A3 reading time estimate
  const cards = [...document.querySelectorAll(".lesson-card")];
  const lessonMins = new Map();
  const estimateMins = (el) => {
    const txt = (el.textContent || "").replace(/\s+/g, "");
    return Math.max(1, Math.round(txt.length / 360));
  };
  cards.forEach((card) => {
    const id = card.dataset.lesson || card.id;
    lessonMins.set(id, estimateMins(card));
  });

  // Topbar remaining ETA pill
  let etaPill = null;
  const progPill = document.getElementById("progPill");
  if (progPill && progPill.parentElement && cards.length) {
    etaPill = document.createElement("span");
    etaPill.className = "read-eta-pill";
    etaPill.title = "按约 360 字/分钟估算剩余阅读时间";
    progPill.parentElement.insertBefore(etaPill, progPill);
  }

  // Progress render + A5 realtime sync to hub
  const updateProgress = (emitSync, delta) => {
    const pct = TOTAL ? Math.round((doneSet.size / TOTAL) * 100) : 0;
    if (progPill) progPill.textContent = doneSet.size + " / " + TOTAL + " (" + pct + "%)";
    const progFill = document.getElementById("progFill");
    if (progFill) progFill.style.width = pct + "%";
    let remainMins = 0;
    cards.forEach((card) => {
      const id = card.dataset.lesson;
      const done = doneSet.has(id);
      if (!done) remainMins += lessonMins.get(id) || 2;
      card.classList.toggle("is-done", done);
      const cb = card.querySelector("[data-done-check]");
      if (cb) cb.checked = done;
      const dot = document.querySelector('[data-dot="' + id + '"]');
      if (dot) dot.classList.toggle("done", done);
    });
    if (etaPill) {
      if (remainMins <= 0 && TOTAL > 0) etaPill.textContent = "已全部学完";
      else if (remainMins >= 60) etaPill.textContent = `剩 ${Math.floor(remainMins / 60)}h ${remainMins % 60}m`;
      else etaPill.textContent = `剩约 ${remainMins} 分钟`;
    }
    if (emitSync) {
      postHub({
        type: "ztjh:progress",
        slug: COURSE_SLUG,
        doneKey: LS_DONE,
        doneCount: doneSet.size,
        total: TOTAL,
        delta: typeof delta === "number" ? delta : 0,
      });
    }
  };

  document.addEventListener("change", (e) => {
    const cb = e.target.closest("[data-done-check]");
    if (!cb) return;
    const id = cb.dataset.doneCheck;
    const had = doneSet.has(id);
    if (cb.checked) doneSet.add(id); else doneSet.delete(id);
    const delta = cb.checked === had ? 0 : (cb.checked ? 1 : -1);
    saveDone();
    updateProgress(true, delta);
    applyFilter();
  });

  // Filter & Search
  let curFilter = "all";
  const searchInput = document.getElementById("searchInput");
  const searchStatus = document.getElementById("searchStatus");

  const applyFilter = () => {
    const q = searchInput ? searchInput.value.trim().toLowerCase() : "";
    let visible = 0;
    cards.forEach((card) => {
      const id = card.dataset.lesson;
      const tag = card.dataset.tag || "core";
      const matchTag = curFilter === "all"
        || (curFilter === "todo" && !doneSet.has(id))
        || (curFilter === tag);
      const matchText = !q || card.textContent.toLowerCase().includes(q);
      const show = matchTag && matchText;
      card.classList.toggle("hidden", !show);
      const tocLi = document.querySelector('[data-toc-id="' + id + '"]');
      if (tocLi) tocLi.classList.toggle("hidden", !show);
      if (show) visible++;
    });
    if (searchStatus) {
      searchStatus.textContent = q || curFilter !== "all"
        ? "匹配到 " + visible + " / " + TOTAL + " 课"
        : "共 " + TOTAL + " 节课程 / 附录";
    }
  };

  const filterRow = document.getElementById("filterRow");
  if (filterRow) filterRow.addEventListener("click", (e) => {
    const btn = e.target.closest(".filter-chip");
    if (!btn) return;
    curFilter = btn.dataset.filter;
    document.querySelectorAll(".filter-chip").forEach((b) => b.classList.toggle("active", b === btn));
    applyFilter();
  });
  if (searchInput) searchInput.addEventListener("input", applyFilter);

  // A4: Upgrade code blocks (language badge, line numbers, >25 lines collapse, copy ✓ animation)
  const upgradeCodeBlocks = () => {
    document.querySelectorAll(".code-block").forEach((blk) => {
      if (blk.dataset.ztjhUpgraded) return;
      const pre = blk.querySelector("pre");
      const code = pre && pre.querySelector("code");
      if (!pre || !code) return;
      blk.dataset.ztjhUpgraded = "1";

      const rawText = code.textContent || "";
      const lines = rawText.replace(/\n$/, "").split("\n");
      const lineCount = lines.length;

      // Language badge in .code-head
      const head = blk.querySelector(".code-head");
      if (head && !head.querySelector(".code-lang-badge")) {
        const clsMatch = ((code.className || "") + " " + (pre.className || "")).match(/(?:language-|lang-)([\w+#.-]+)/i);
        const langSpan = head.querySelector(".code-lang, span:first-child");
        const lang = (clsMatch && clsMatch[1]) || (code.getAttribute("data-lang")) || (langSpan && langSpan.textContent.trim()) || "code";
        const badge = document.createElement("span");
        badge.className = "code-lang-badge";
        badge.innerHTML = "";
        badge.appendChild(document.createTextNode(lang.slice(0, 18)));
        if (lineCount >= 3) {
          const cnt = document.createElement("span");
          cnt.className = "code-lines-cnt";
          cnt.textContent = `${lineCount} 行`;
          badge.appendChild(cnt);
        }
        if (langSpan && langSpan !== head.querySelector("[data-copy]")) langSpan.replaceWith(badge);
        else head.insertBefore(badge, head.firstChild);
      }

      // Wrap pre + line number gutter (keeps pre > code intact for code_highlight.js & copy)
      if (lineCount >= 3 && !pre.parentElement.classList.contains("code-body-wrap")) {
        const wrap = document.createElement("div");
        wrap.className = "code-body-wrap";
        const gutter = document.createElement("div");
        gutter.className = "code-lines-gutter";
        gutter.setAttribute("aria-hidden", "true");
        gutter.textContent = Array.from({ length: lineCount }, (_, i) => i + 1).join("\n");
        pre.parentNode.insertBefore(wrap, pre);
        wrap.appendChild(gutter);
        wrap.appendChild(pre);
      }

      // Auto-collapse blocks longer than 25 lines
      if (lineCount > 25) {
        blk.classList.add("is-collapsed");
        const expBtn = document.createElement("button");
        expBtn.type = "button";
        expBtn.className = "code-expand-btn";
        expBtn.textContent = `展开完整代码（共 ${lineCount} 行）▾`;
        expBtn.addEventListener("click", () => {
          const collapsed = blk.classList.toggle("is-collapsed");
          expBtn.textContent = collapsed ? `展开完整代码（共 ${lineCount} 行）▾` : `收起代码（共 ${lineCount} 行）▴`;
        });
        blk.appendChild(expBtn);
      }
    });
  };
  upgradeCodeBlocks();

  // Java <-> Kotlin dual-language switcher (auto-pairs adjacent java/kotlin code blocks)
  const upgradeDualLangBlocks = () => {
    const normLang = (blk) => {
      const code = blk && blk.querySelector("pre > code");
      if (!code) return "";
      const cls = ((code.className || "") + " " + (code.parentElement?.className || "")).match(/(?:language-|lang-)(java|kotlin|kt)\b/i);
      const raw = cls ? cls[1].toLowerCase() : (code.getAttribute("data-lang") || blk.querySelector(".code-lang-badge")?.childNodes[0]?.textContent || "").trim().toLowerCase();
      if (raw === "kt" || raw === "kotlin") return "kotlin";
      if (raw === "java") return "java";
      return "";
    };

    const pairs = [];
    const blocks = [...document.querySelectorAll(".code-block")];
    const used = new Set();
    for (let i = 0; i < blocks.length; i++) {
      const a = blocks[i];
      if (used.has(a) || a.closest(".code-lang-pair")) continue;
      const b = a.nextElementSibling;
      if (!b || !b.classList.contains("code-block") || used.has(b)) continue;
      const la = normLang(a);
      const lb = normLang(b);
      if (!la || !lb || la === lb) continue;
      if (!((la === "java" && lb === "kotlin") || (la === "kotlin" && lb === "java"))) continue;

      used.add(a);
      used.add(b);
      a.dataset.jkLang = la;
      b.dataset.jkLang = lb;

      const wrap = document.createElement("div");
      wrap.className = "code-lang-pair";
      wrap.dataset.langPair = "java-kotlin";

      const bar = document.createElement("div");
      bar.className = "code-lang-pair-bar";

      const seg = document.createElement("div");
      seg.className = "code-lang-seg";
      seg.setAttribute("role", "tablist");
      seg.setAttribute("aria-label", "切换 Kotlin / Java 代码");

      const mkBtn = (lang, label) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "code-lang-btn";
        btn.dataset.setLang = lang;
        btn.setAttribute("role", "tab");
        btn.textContent = label;
        return btn;
      };
      seg.appendChild(mkBtn("kotlin", "Kotlin"));
      seg.appendChild(mkBtn("java", "Java"));

      const cmpBtn = document.createElement("button");
      cmpBtn.type = "button";
      cmpBtn.className = "code-lang-compare-btn";
      cmpBtn.dataset.toggleCompare = "1";
      cmpBtn.setAttribute("aria-pressed", "false");
      cmpBtn.textContent = "同时对照";

      bar.appendChild(seg);
      bar.appendChild(cmpBtn);

      a.parentNode.insertBefore(wrap, a);
      wrap.appendChild(bar);
      wrap.appendChild(la === "kotlin" ? a : b);
      wrap.appendChild(la === "java" ? a : b);
      pairs.push(wrap);
    }

    if (!pairs.length) return;

    let activeLang = "kotlin";
    try {
      const saved = localStorage.getItem(LS_JK_LANG);
      if (saved === "java" || saved === "kotlin") activeLang = saved;
    } catch (_) {}

    const syncPairs = (lang) => {
      activeLang = lang === "java" ? "java" : "kotlin";
      pairs.forEach((wrap) => {
        const comparing = wrap.classList.contains("is-comparing");
        wrap.dataset.activeLang = activeLang;
        wrap.querySelectorAll(".code-lang-btn").forEach((btn) => {
          const on = !comparing && btn.dataset.setLang === activeLang;
          btn.classList.toggle("is-active", on);
          btn.setAttribute("aria-selected", on ? "true" : "false");
        });
        wrap.querySelectorAll(".code-block[data-jk-lang]").forEach((blk) => {
          const show = comparing || blk.dataset.jkLang === activeLang;
          blk.classList.toggle("is-lang-hidden", !show);
        });
      });
    };

    document.addEventListener("click", (e) => {
      const langBtn = e.target.closest(".code-lang-btn[data-set-lang]");
      if (langBtn) {
        const next = langBtn.dataset.setLang;
        try { localStorage.setItem(LS_JK_LANG, next); } catch (_) {}
        pairs.forEach((w) => {
          w.classList.remove("is-comparing");
          const cb = w.querySelector(".code-lang-compare-btn");
          if (cb) { cb.setAttribute("aria-pressed", "false"); cb.textContent = "同时对照"; }
        });
        syncPairs(next);
        return;
      }
      const cmpBtn = e.target.closest(".code-lang-compare-btn[data-toggle-compare]");
      if (cmpBtn) {
        const wrap = cmpBtn.closest(".code-lang-pair");
        if (!wrap) return;
        const on = wrap.classList.toggle("is-comparing");
        cmpBtn.setAttribute("aria-pressed", on ? "true" : "false");
        cmpBtn.textContent = on ? "收起对照" : "同时对照";
        syncPairs(activeLang);
      }
    });

    syncPairs(activeLang);
  };
  upgradeDualLangBlocks();

  // Copy code (with ✓ animation + execCommand fallback for file://)
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-copy]");
    if (!btn) return;
    const code = btn.closest(".code-block")?.querySelector("pre code")?.textContent || "";
    const ok = () => {
      btn.textContent = "✓ 已复制";
      btn.classList.add("copied");
      clearTimeout(btn._ct);
      btn._ct = setTimeout(() => { btn.textContent = "复制"; btn.classList.remove("copied"); }, 1500);
    };
    const fallback = () => {
      try {
        const ta = document.createElement("textarea");
        ta.value = code; ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.select();
        const copied = document.execCommand("copy");
        document.body.removeChild(ta);
        if (copied) ok(); else { btn.textContent = "请手动复制"; setTimeout(() => { btn.textContent = "复制"; }, 1500); }
      } catch (_) { btn.textContent = "请手动复制"; setTimeout(() => { btn.textContent = "复制"; }, 1500); }
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(code).then(ok).catch(fallback);
    } else fallback();
  });

  // A1: Scroll Spy + A3 anchor memory
  let activeLessonId = "";
  const saveAnchor = (lessonId, lessonTitle) => {
    if (!lessonId) return;
    try {
      const map = JSON.parse(localStorage.getItem(LS_ANCHORS) || "{}");
      if (map && typeof map === "object") {
        map[COURSE_SLUG] = { id: lessonId, title: String(lessonTitle || "").slice(0, 64), at: Date.now() };
        localStorage.setItem(LS_ANCHORS, JSON.stringify(map));
        postHub({ type: "ztjh:anchor", slug: COURSE_SLUG, id: lessonId, title: map[COURSE_SLUG].title });
      }
    } catch (_) {}
  };
  const setActiveToc = (id, save) => {
    if (!id || id === activeLessonId) return;
    activeLessonId = id;
    const links = document.querySelectorAll(".toc-link");
    let targetLink = null;
    links.forEach((a) => {
      const match = (a.getAttribute("href") || "") === "#" + id;
      a.classList.toggle("active", match);
      if (match) targetLink = a;
    });
    if (targetLink) {
      const det = targetLink.closest("details");
      if (det && !det.open) det.open = true;
      const scrollBox = targetLink.closest(".toc-scroll");
      if (scrollBox) {
        const lr = targetLink.getBoundingClientRect();
        const sr = scrollBox.getBoundingClientRect();
        if (lr.top < sr.top + 16 || lr.bottom > sr.bottom - 16) {
          targetLink.scrollIntoView({ block: "nearest" });
        }
      }
    }
    if (save) {
      const card = document.getElementById(id) || cards.find((c) => c.dataset.lesson === id);
      const t = card?.querySelector(".lesson-title")?.textContent?.trim() || "";
      saveAnchor(id, t);
    }
  };

  let _anchorTimer = 0;
  let _scrollRaf = false;
  const updateScrollState = () => {
    _scrollRaf = false;
    const backTopBtn = document.getElementById("backTop");
    if (backTopBtn) backTopBtn.classList.toggle("show", window.scrollY > 360);

    // Scroll spy: find topmost visible card near reading line
    if (cards.length) {
      let bestId = "";
      const refY = 128;
      for (const c of cards) {
        if (c.classList.contains("hidden")) continue;
        const r = c.getBoundingClientRect();
        if (r.top <= refY && r.bottom > 60) { bestId = c.id || c.dataset.lesson; break; }
        if (r.top > refY) { if (!bestId) bestId = c.id || c.dataset.lesson; break; }
        bestId = c.id || c.dataset.lesson;
      }
      if (bestId && bestId !== activeLessonId) {
        setActiveToc(bestId, false);
        clearTimeout(_anchorTimer);
        _anchorTimer = setTimeout(() => {
          const card = document.getElementById(bestId) || cards.find((c) => c.dataset.lesson === bestId);
          saveAnchor(bestId, card?.querySelector(".lesson-title")?.textContent?.trim() || "");
        }, 700);
      }
    }
  };
  window.addEventListener("scroll", () => {
    if (!_scrollRaf) { _scrollRaf = true; requestAnimationFrame(updateScrollState); }
  }, { passive: true });
  updateScrollState();

  // Track last visited TOC link & jump crisply
  const tocNav = document.getElementById("tocNav");
  if (tocNav) tocNav.addEventListener("click", (e) => {
    const a = e.target.closest(".toc-link");
    if (!a) return;
    const href = a.getAttribute("href") || "";
    try { localStorage.setItem(LS_LAST, href); } catch (_) {}
    if (href.startsWith("#")) {
      const id = href.slice(1);
      const target = document.getElementById(id);
      if (target) {
        e.preventDefault();
        if (target.classList.contains("hidden")) {
          curFilter = "all";
          if (searchInput) searchInput.value = "";
          document.querySelectorAll(".filter-chip").forEach((b) => b.classList.toggle("active", b.dataset.filter === "all"));
          applyFilter();
        }
        setActiveToc(id, true);
        target.scrollIntoView({ behavior: "auto", block: "start" });
      }
    }
    if (window.innerWidth <= 900) document.body.classList.remove("sidebar-open-mobile");
  });

  // Restore hash anchor if opened directly from "继续上次阅读位置"
  if (location.hash && location.hash.length > 1) {
    const hid = decodeURIComponent(location.hash.slice(1));
    const hTarget = document.getElementById(hid);
    if (hTarget) {
      setTimeout(() => {
        setActiveToc(hid, false);
        hTarget.scrollIntoView({ behavior: "auto", block: "start" });
      }, 60);
    }
  }

  // A2: Text Selection Highlights & Notes (shared localStorage hub_notes_v1)
  const readNotes = () => {
    try {
      const arr = JSON.parse(localStorage.getItem(LS_NOTES) || "[]");
      return Array.isArray(arr) ? arr : [];
    } catch (_) { return []; }
  };
  const saveNotes = (arr) => {
    try { localStorage.setItem(LS_NOTES, JSON.stringify(arr)); } catch (_) {}
    postHub({ type: "ztjh:notes", count: arr.length, slug: COURSE_SLUG });
  };

  const selPop = document.createElement("div");
  selPop.className = "ztjh-sel-pop";
  selPop.innerHTML = [
    '<button type="button" class="ztjh-hl-dot c-yellow" data-hl-c="yellow" title="黄色高亮"></button>',
    '<button type="button" class="ztjh-hl-dot c-blue" data-hl-c="blue" title="蓝色高亮"></button>',
    '<button type="button" class="ztjh-hl-dot c-green" data-hl-c="green" title="绿色高亮"></button>',
    '<button type="button" class="ztjh-hl-dot c-pink" data-hl-c="pink" title="粉色高亮"></button>',
    '<button type="button" class="ztjh-sel-btn" data-sel-act="note">笔记</button>',
    '<button type="button" class="ztjh-sel-btn" data-sel-act="copy">复制出处</button>',
  ].join("");
  document.body.appendChild(selPop);

  const notePop = document.createElement("div");
  notePop.className = "ztjh-note-pop";
  notePop.innerHTML = [
    '<div class="ztjh-note-quote" id="ztjhNoteQuote"></div>',
    '<textarea id="ztjhNoteInput" placeholder="写下你的理解、坑点或待验证的问题…"></textarea>',
    '<div class="ztjh-note-actions">',
    '<button type="button" class="danger" id="ztjhNoteDel">删除</button>',
    '<button type="button" id="ztjhNoteCancel">取消</button>',
    '<button type="button" class="primary" id="ztjhNoteSave">保存</button>',
    '</div>',
  ].join("");
  document.body.appendChild(notePop);

  let pendingSel = null;
  let editingNoteId = null;

  const hideSelPop = () => selPop.classList.remove("open");
  const hideNotePop = () => { notePop.classList.remove("open"); editingNoteId = null; };

  const wrapTextInNode = (root, text, hlObj) => {
    if (!root || !text || text.length < 2) return false;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_SKIP;
        const p = node.parentElement;
        if (!p || p.closest("mark.ztjh-hl, pre, code, script, style, .code-head, .lesson-head-meta")) return NodeFilter.FILTER_SKIP;
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    let node;
    while ((node = walker.nextNode())) {
      const idx = node.nodeValue.indexOf(text);
      if (idx >= 0) {
        try {
          const range = document.createRange();
          range.setStart(node, idx);
          range.setEnd(node, idx + text.length);
          const mk = document.createElement("mark");
          mk.className = "ztjh-hl";
          mk.dataset.hlId = hlObj.id;
          mk.dataset.hlColor = hlObj.color || "yellow";
          if (hlObj.note) mk.dataset.hasNote = "1";
          mk.title = hlObj.note ? `笔记：${hlObj.note}（点击编辑）` : "点击添加笔记或删除高亮";
          range.surroundContents(mk);
          return true;
        } catch (_) { return false; }
      }
    }
    return false;
  };

  const restoreCourseHighlights = () => {
    const notes = readNotes().filter((n) => n && n.slug === COURSE_SLUG);
    notes.forEach((n) => {
      const container = (n.lessonId && (document.getElementById(n.lessonId) || cards.find((c) => c.dataset.lesson === n.lessonId))) || document.querySelector(".main") || document.body;
      wrapTextInNode(container, n.text, n);
    });
  };
  restoreCourseHighlights();

  const openNoteEditor = (noteObj, x, y) => {
    editingNoteId = noteObj.id;
    document.getElementById("ztjhNoteQuote").textContent = noteObj.text;
    document.getElementById("ztjhNoteInput").value = noteObj.note || "";
    const left = Math.max(12, Math.min(window.innerWidth - 332, x - 150));
    const top = Math.max(60, Math.min(window.innerHeight - 200, y + 12));
    notePop.style.left = left + "px";
    notePop.style.top = top + "px";
    notePop.classList.add("open");
    setTimeout(() => document.getElementById("ztjhNoteInput").focus(), 20);
  };

  document.addEventListener("mouseup", (e) => {
    if (e.target.closest(".ztjh-sel-pop, .ztjh-note-pop")) return;
    setTimeout(() => {
      const sel = window.getSelection();
      if (!sel || sel.isCollapsed) { hideSelPop(); return; }
      const text = sel.toString().trim();
      if (text.length < 2 || text.length > 500) { hideSelPop(); return; }
      const range = sel.getRangeAt(0);
      const anc = range.commonAncestorContainer.nodeType === 1 ? range.commonAncestorContainer : range.commonAncestorContainer.parentElement;
      const card = anc && anc.closest ? anc.closest(".lesson-card") : null;
      if (!card || anc.closest("pre, .code-block")) { hideSelPop(); return; }
      const rect = range.getBoundingClientRect();
      if (!rect.width && !rect.height) { hideSelPop(); return; }
      pendingSel = {
        text,
        lessonId: card.id || card.dataset.lesson || "",
        lessonTitle: (card.querySelector(".lesson-title")?.textContent || "").trim(),
        x: rect.left + rect.width / 2,
        y: rect.top,
      };
      selPop.style.left = Math.max(120, Math.min(window.innerWidth - 120, pendingSel.x)) + "px";
      selPop.style.top = Math.max(48, pendingSel.y - 8) + "px";
      selPop.classList.add("open");
    }, 10);
  });

  const addHighlight = (color, openEditor) => {
    if (!pendingSel) return;
    const id = "hl_" + Date.now() + "_" + Math.random().toString(36).slice(2, 6);
    const obj = {
      id,
      slug: COURSE_SLUG,
      courseTitle: COURSE_TITLE,
      lessonId: pendingSel.lessonId,
      lessonTitle: pendingSel.lessonTitle,
      text: pendingSel.text,
      note: "",
      color: color || "yellow",
      at: Date.now(),
    };
    const arr = readNotes();
    arr.unshift(obj);
    saveNotes(arr);
    const card = (obj.lessonId && (document.getElementById(obj.lessonId) || cards.find((c) => c.dataset.lesson === obj.lessonId))) || document.querySelector(".main");
    wrapTextInNode(card, obj.text, obj);
    const px = pendingSel.x, py = pendingSel.y;
    window.getSelection()?.removeAllRanges();
    hideSelPop();
    pendingSel = null;
    if (openEditor) openNoteEditor(obj, px, py);
    else rToast("已高亮并保存到「我的笔记」");
  };

  selPop.addEventListener("click", (e) => {
    const dot = e.target.closest("[data-hl-c]");
    if (dot) { addHighlight(dot.dataset.hlC, false); return; }
    const act = e.target.closest("[data-sel-act]");
    if (!act || !pendingSel) return;
    if (act.dataset.selAct === "note") {
      addHighlight("yellow", true);
    } else if (act.dataset.selAct === "copy") {
      const citation = `「${pendingSel.text}」\n—— ${COURSE_TITLE}${pendingSel.lessonTitle ? " · " + pendingSel.lessonTitle : ""}`;
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(citation).catch(() => {});
      else {
        const ta = document.createElement("textarea");
        ta.value = citation; ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.select();
        try { document.execCommand("copy"); } catch (_) {}
        document.body.removeChild(ta);
      }
      window.getSelection()?.removeAllRanges();
      hideSelPop();
      rToast("已复制带出处摘录");
    }
  });

  document.addEventListener("click", (e) => {
    const mk = e.target.closest("mark.ztjh-hl");
    if (mk && mk.dataset.hlId) {
      const item = readNotes().find((n) => n && n.id === mk.dataset.hlId);
      if (item) {
        const r = mk.getBoundingClientRect();
        openNoteEditor(item, r.left + r.width / 2, r.bottom);
      }
      return;
    }
    if (!e.target.closest(".ztjh-sel-pop, .ztjh-note-pop")) {
      hideSelPop();
    }
  });

  document.getElementById("ztjhNoteCancel").addEventListener("click", hideNotePop);
  document.getElementById("ztjhNoteSave").addEventListener("click", () => {
    if (!editingNoteId) return;
    const val = document.getElementById("ztjhNoteInput").value.trim();
    const arr = readNotes();
    const idx = arr.findIndex((n) => n && n.id === editingNoteId);
    if (idx >= 0) {
      arr[idx].note = val;
      arr[idx].at = Date.now();
      saveNotes(arr);
      document.querySelectorAll("mark.ztjh-hl").forEach((mk) => {
        if (mk.dataset.hlId !== editingNoteId) return;
        if (val) { mk.dataset.hasNote = "1"; mk.title = `笔记：${val}（点击编辑）`; }
        else { mk.removeAttribute("data-has-note"); mk.title = "点击添加笔记或删除高亮"; }
      });
      rToast("笔记已保存");
    }
    hideNotePop();
  });
  document.getElementById("ztjhNoteDel").addEventListener("click", () => {
    if (!editingNoteId) return;
    const arr = readNotes().filter((n) => n && n.id !== editingNoteId);
    saveNotes(arr);
    document.querySelectorAll("mark.ztjh-hl").forEach((mk) => {
      if (mk.dataset.hlId !== editingNoteId) return;
      const parent = mk.parentNode;
      if (!parent) return;
      while (mk.firstChild) parent.insertBefore(mk.firstChild, mk);
      parent.removeChild(mk);
      parent.normalize();
    });
    hideNotePop();
    rToast("已删除该高亮");
  });

  // Export / Import
  const exportBtn = document.getElementById("exportBtn");
  if (exportBtn) exportBtn.addEventListener("click", () => {
    const data = {
      course: _pfx,
      exportedAt: new Date().toISOString(),
      done: [...doneSet],
      theme: document.documentElement.getAttribute("data-theme"),
      fontSize: fontSize,
    };
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = _pfx + "_progress.json"; a.click();
    URL.revokeObjectURL(url);
  });
  const importFile = document.getElementById("importFile");
  const importBtn = document.getElementById("importBtn");
  if (importBtn && importFile) importBtn.addEventListener("click", () => importFile.click());
  if (importFile) importFile.addEventListener("change", (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const obj = JSON.parse(String(reader.result || "{}"));
        if (Array.isArray(obj.done)) {
          const clean = obj.done.filter((x) => typeof x === "string" && /^lesson-\d+$/.test(x));
          doneSet = new Set(clean);
          saveDone();
          if (obj.theme === "dark" || obj.theme === "light") applyTheme(obj.theme);
          if (typeof obj.fontSize === "number" && obj.fontSize >= 13 && obj.fontSize <= 22) { fontSize = obj.fontSize; applyFont(); }
          updateProgress(true);
          applyFilter();
          rToast("进度已导入：" + doneSet.size + " 课已完成");
        }
      } catch (err) { rToast("导入失败：JSON 格式无效"); }
    };
    reader.readAsText(f);
    e.target.value = "";
  });

  // A3: Keyboard flow inside reader (/ search, J/K next/prev lesson, C mark done, M toggle TOC)
  const jumpLessonDelta = (delta) => {
    const visible = cards.filter((c) => !c.classList.contains("hidden"));
    if (!visible.length) return;
    let idx = visible.findIndex((c) => (c.id || c.dataset.lesson) === activeLessonId);
    if (idx < 0) idx = 0;
    else idx = Math.max(0, Math.min(visible.length - 1, idx + delta));
    const target = visible[idx];
    const id = target.id || target.dataset.lesson;
    visible.forEach((c) => c.classList.remove("is-kb-focus"));
    target.classList.add("is-kb-focus");
    setTimeout(() => target.classList.remove("is-kb-focus"), 900);
    setActiveToc(id, true);
    target.scrollIntoView({ behavior: "smooth", block: "start" });
  };
  document.addEventListener("keydown", (e) => {
    const tag = document.activeElement?.tagName;
    const typing = ["INPUT", "TEXTAREA", "SELECT"].includes(tag) || document.activeElement?.isContentEditable;
    if (e.key === "Escape") {
      if (notePop.classList.contains("open")) { hideNotePop(); return; }
      if (selPop.classList.contains("open")) { hideSelPop(); return; }
      if (document.activeElement === searchInput) {
        searchInput.value = ""; applyFilter(); searchInput.blur();
      }
      return;
    }
    if (typing || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === "/") { e.preventDefault(); searchInput && searchInput.focus(); }
    else if (e.key.toLowerCase() === "j") { e.preventDefault(); jumpLessonDelta(1); }
    else if (e.key.toLowerCase() === "k") { e.preventDefault(); jumpLessonDelta(-1); }
    else if (e.key.toLowerCase() === "m") { e.preventDefault(); toggleSidebar(); }
    else if (e.key.toLowerCase() === "c" && activeLessonId) {
      const card = document.getElementById(activeLessonId) || cards.find((c) => c.dataset.lesson === activeLessonId);
      const cb = card && card.querySelector("[data-done-check]");
      if (cb) {
        e.preventDefault();
        cb.checked = !cb.checked;
        cb.dispatchEvent(new Event("change", { bubbles: true }));
        rToast(cb.checked ? "已标记本节完成" : "已取消完成标记");
      }
    }
  });

  const backTopBtn = document.getElementById("backTop");
  if (backTopBtn) backTopBtn.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));

  // v8.0 Precision Docs: lightweight 2px top reading progress hairline
  const readProgBar = document.createElement("div");
  readProgBar.className = "ztjh-read-progress";
  readProgBar.setAttribute("aria-hidden", "true");
  const readProgFill = document.createElement("i");
  readProgBar.appendChild(readProgFill);
  document.body.appendChild(readProgBar);
  let _rpTick = 0;
  const updateReadProgress = () => {
    _rpTick = 0;
    const doc = document.documentElement;
    const max = Math.max(1, doc.scrollHeight - window.innerHeight);
    const pct = Math.max(0, Math.min(100, (window.scrollY / max) * 100));
    readProgFill.style.width = pct.toFixed(1) + "%";
  };
  window.addEventListener("scroll", () => {
    if (!_rpTick) _rpTick = requestAnimationFrame(updateReadProgress);
  }, { passive: true });
  window.addEventListener("resize", () => {
    if (!_rpTick) _rpTick = requestAnimationFrame(updateReadProgress);
  }, { passive: true });
  updateReadProgress();

  updateProgress(false);
})();
