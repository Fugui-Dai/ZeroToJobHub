/* ZeroToJobHub shared native course reader runtime (single source of truth). */
(function() {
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
  const TOTAL = Number(_cfg.total || 0);

  let doneSet = new Set();
  try {
    const raw = JSON.parse(localStorage.getItem(LS_DONE) || "[]");
    if (Array.isArray(raw)) doneSet = new Set(raw);
  } catch (_) {}

  const saveDone = () => { try { localStorage.setItem(LS_DONE, JSON.stringify([...doneSet])); } catch (_) {} };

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
  document.getElementById("themeBtn").addEventListener("click", () => {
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
  document.getElementById("fontDown").addEventListener("click", () => { fontSize = Math.max(13, fontSize - 1); applyFont(); });
  document.getElementById("fontUp").addEventListener("click", () => { fontSize = Math.min(22, fontSize + 1); applyFont(); });

  // Sidebar toggle
  document.getElementById("menuBtn").addEventListener("click", () => {
    if (window.innerWidth <= 900) {
      document.body.classList.toggle("sidebar-open-mobile");
    } else {
      document.body.classList.toggle("sidebar-collapsed");
    }
  });

  // Progress render
  const cards = [...document.querySelectorAll(".lesson-card")];
  const updateProgress = () => {
    const pct = TOTAL ? Math.round((doneSet.size / TOTAL) * 100) : 0;
    document.getElementById("progPill").textContent = doneSet.size + " / " + TOTAL + " (" + pct + "%)";
    document.getElementById("progFill").style.width = pct + "%";
    cards.forEach((card) => {
      const id = card.dataset.lesson;
      const done = doneSet.has(id);
      card.classList.toggle("is-done", done);
      const cb = card.querySelector("[data-done-check]");
      if (cb) cb.checked = done;
      const dot = document.querySelector('[data-dot="' + id + '"]');
      if (dot) dot.classList.toggle("done", done);
    });
  };

  document.addEventListener("change", (e) => {
    const cb = e.target.closest("[data-done-check]");
    if (!cb) return;
    const id = cb.dataset.doneCheck;
    if (cb.checked) doneSet.add(id); else doneSet.delete(id);
    saveDone();
    updateProgress();
    applyFilter();
  });

  // Filter & Search
  let curFilter = "all";
  const searchInput = document.getElementById("searchInput");
  const searchStatus = document.getElementById("searchStatus");

  const applyFilter = () => {
    const q = searchInput.value.trim().toLowerCase();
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
    searchStatus.textContent = q || curFilter !== "all"
      ? "匹配到 " + visible + " / " + TOTAL + " 课"
      : "共 " + TOTAL + " 节课程 / 附录";
  };

  document.getElementById("filterRow").addEventListener("click", (e) => {
    const btn = e.target.closest(".filter-chip");
    if (!btn) return;
    curFilter = btn.dataset.filter;
    document.querySelectorAll(".filter-chip").forEach((b) => b.classList.toggle("active", b === btn));
    applyFilter();
  });
  searchInput.addEventListener("input", applyFilter);

  // Copy code (with execCommand fallback for file:// / restricted contexts)
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-copy]");
    if (!btn) return;
    const code = btn.closest(".code-block")?.querySelector("pre code")?.textContent || "";
    const ok = () => { btn.textContent = "已复制"; setTimeout(() => btn.textContent = "复制", 1500); };
    const fallback = () => {
      try {
        const ta = document.createElement("textarea");
        ta.value = code; ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.select();
        const copied = document.execCommand("copy");
        document.body.removeChild(ta);
        if (copied) ok(); else { btn.textContent = "请手动复制"; setTimeout(() => btn.textContent = "复制", 1500); }
      } catch (_) { btn.textContent = "请手动复制"; setTimeout(() => btn.textContent = "复制", 1500); }
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(code).then(ok).catch(fallback);
    } else fallback();
  });

  // Track last visited TOC link & jump crisply (avoids smooth-scroll blank frames inside iframes)
  document.getElementById("tocNav").addEventListener("click", (e) => {
    const a = e.target.closest(".toc-link");
    if (!a) return;
    const href = a.getAttribute("href") || "";
    try { localStorage.setItem(LS_LAST, href); } catch (_) {}
    document.querySelectorAll(".toc-link.active").forEach((el) => el.classList.remove("active"));
    a.classList.add("active");
    if (href.startsWith("#")) {
      const target = document.getElementById(href.slice(1));
      if (target) {
        e.preventDefault();
        // Expand hidden ancestor if filtered
        if (target.classList.contains("hidden")) {
          curFilter = "all";
          searchInput.value = "";
          document.querySelectorAll(".filter-chip").forEach((b) => b.classList.toggle("active", b.dataset.filter === "all"));
          applyFilter();
        }
        target.scrollIntoView({ behavior: "auto", block: "start" });
      }
    }
    if (window.innerWidth <= 900) document.body.classList.remove("sidebar-open-mobile");
  });

  // Export / Import
  document.getElementById("exportBtn").addEventListener("click", () => {
    const data = {
      course: _pfx,
      exportedAt: new Date().toISOString(),
      done: [...doneSet],
      theme: document.documentElement.getAttribute("data-theme"),
      fontSize: fontSize
    };
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = _pfx + "_progress.json"; a.click();
    URL.revokeObjectURL(url);
  });
  const importFile = document.getElementById("importFile");
  document.getElementById("importBtn").addEventListener("click", () => importFile.click());
  importFile.addEventListener("change", (e) => {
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
          updateProgress();
          applyFilter();
          alert("进度已成功导入：" + doneSet.size + " 课已完成");
        }
      } catch (err) { alert("导入失败：JSON 格式无效"); }
    };
    reader.readAsText(f);
    e.target.value = "";
  });

  // Shortcuts & Back to top
  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement !== searchInput && !["INPUT","TEXTAREA","SELECT"].includes(document.activeElement?.tagName)) {
      e.preventDefault(); searchInput.focus();
    } else if (e.key === "Escape" && document.activeElement === searchInput) {
      searchInput.value = ""; applyFilter(); searchInput.blur();
    }
  });
  const backTopBtn = document.getElementById("backTop");
  backTopBtn.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
  const onScrollTopBtn = () => backTopBtn.classList.toggle("show", window.scrollY > 360);
  window.addEventListener("scroll", onScrollTopBtn, { passive: true });
  onScrollTopBtn();

  updateProgress();
})();
