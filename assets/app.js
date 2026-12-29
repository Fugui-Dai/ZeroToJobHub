(function () {
  "use strict";

  const CATALOG = window.HUB_CATALOG;
  let SEARCH_INDEX = window.HUB_SEARCH_INDEX || [];
  let searchIndexLoaded = SEARCH_INDEX.length > 0;
  let searchIndexLoading = false;
  if (!CATALOG || !Array.isArray(CATALOG.courses)) {
    document.getElementById("shelfRoot").innerHTML =
      '<div class="empty-box">未加载到课程目录数据（<code>data/catalog.js</code>）。请先运行 <code>python scripts/build_catalog.py</code>。</div>';
    return;
  }

  const LS_PREFS = "hub_prefs_v1";
  const LS_LAST = "hub_last_course_v1";
  const LS_HISTORY = "hub_history_v1";
  const LS_SYNC_THEME = "hub_sync_course_theme_v1";
  const LS_SIDEBAR_COLLAPSED = "hub_sidebar_collapsed_v1";
  const LS_FAVS = "hub_bookmarks_v1";
  const IS_FILE = location.protocol === "file:";
  const RING_CIRC = 226.19;
  const COVER_BY_GROUP = {
    start: "cover-start", dev: "cover-dev", client: "cover-client", ai: "cover-ai",
    hw: "cover-hw", biz: "cover-biz", finance: "cover-finance", life: "cover-life",
  };
  const groupCover = (c) => `assets/covers/thumbs-group/${COVER_BY_GROUP[c.group] || "cover-dev"}.webp`;
  const groupCoverJpg = (c) => `assets/covers/${COVER_BY_GROUP[c.group] || "cover-dev"}.jpg`;
  const courseCover = (c) => `assets/covers/thumbs/cover-${c.slug}.webp`;
  const coverUrl = (c) => (c.cover && c.cover.startsWith("assets/covers/by-course/"))
    ? courseCover(c)
    : groupCover(c);

  const THEMES = [
    { id: "g", name: "Apple 晴空白", tag: "日间默认", mode: "light", meta: "#f5f5f7", accent: "#0071e3", bg: "linear-gradient(135deg,#ffffff,#f5f5f7 65%,#e8e8ed)", img: "covers/bg-anime-day.jpg", thumbVeil: [0.65, 0.90] },
    { id: "h", name: "Apple 深空黑", tag: "夜间默认", mode: "dark", meta: "#000000", accent: "#2997ff", bg: "linear-gradient(135deg,#161617,#000000 70%,#082038)", img: "covers/bg-anime-night.jpg", thumbVeil: [0.62, 0.88] },
    { id: "a", name: "极简纯白", tag: "日间", mode: "light", meta: "#fbfbfd", accent: "#1d1d1f", img: "", bg: "linear-gradient(135deg,#ffffff 55%,#ececef)" },
    { id: "b", name: "护眼浅绿", tag: "日间", mode: "light", meta: "#eff5f1", accent: "#1c785c", bg: "linear-gradient(135deg,#e4f1e8,#eff5f1 55%,#d2e4d8)", img: "covers/bg-anime-day.jpg", thumbVeil: [0.66, 0.90] },
    { id: "c", name: "清爽暖纸", tag: "日间", mode: "light", meta: "#f6f3ed", accent: "#2c5b78", bg: "linear-gradient(135deg,#fffdf8,#f6f3ed 55%,#e5ddd0)", img: "covers/bg-anime-day.jpg", thumbVeil: [0.66, 0.90] },
    { id: "d", name: "深海石墨", tag: "夜间", mode: "dark", meta: "#0e131b", accent: "#64a8ff", bg: "linear-gradient(135deg,#161d29,#0e131b 60%,#1c2b42)", img: "covers/bg-anime-night.jpg", thumbVeil: [0.62, 0.88] },
    { id: "e", name: "极光蓝黑", tag: "夜间", mode: "dark", meta: "#081018", accent: "#4ec5ff", bg: "linear-gradient(135deg,#101b27,#081018 55%,#0e334a)", img: "covers/bg-anime-night.jpg", thumbVeil: [0.62, 0.88] },
    { id: "f", name: "曜石黑曜", tag: "夜间", mode: "dark", meta: "#0a0a0d", accent: "#70d7ff", bg: "linear-gradient(135deg,#141418,#0a0a0d 60%,#1a2230)", img: "covers/bg-anime-night.jpg", thumbVeil: [0.62, 0.88] },
  ];
  const themesById = new Map(THEMES.map((t) => [t.id, t]));

  const DEFAULT_PREFS = {
    uiTheme: "g",
    lastLight: "g",
    lastDark: "h",
    font: "sans",     // "sans" | "serif"
    size: "normal",   // "normal" | "large"
    density: "clean", // "clean" | "full"
    hero: "show",     // "show" | "hide"
    scene: "off",     // "strong" | "soft" | "off" —— v7.0 Apple HIG 默认纯净素底保对比度
    onboard: "show",  // "show" | "hide" —— 今日新用户 3 步导览
  };

  const sanitizePrefs = (obj) => {
    const out = { ...DEFAULT_PREFS };
    if (obj && typeof obj === "object") {
      if (themesById.has(obj.uiTheme)) out.uiTheme = obj.uiTheme;
      if (themesById.has(obj.lastLight)) out.lastLight = obj.lastLight;
      if (themesById.has(obj.lastDark)) out.lastDark = obj.lastDark;
      if (["sans", "serif"].includes(obj.font)) out.font = obj.font;
      if (["normal", "large"].includes(obj.size)) out.size = obj.size;
      if (["clean", "full"].includes(obj.density)) out.density = obj.density;
      if (["show", "hide"].includes(obj.hero)) out.hero = obj.hero;
      if (["strong", "soft", "off"].includes(obj.scene)) out.scene = obj.scene;
      if (["show", "hide"].includes(obj.onboard)) out.onboard = obj.onboard;
    }
    return out;
  };
  let prefs = { ...DEFAULT_PREFS };
  try { prefs = sanitizePrefs(JSON.parse(localStorage.getItem(LS_PREFS) || "null")); } catch (_) {}
  const savePrefs = () => { try { localStorage.setItem(LS_PREFS, JSON.stringify(prefs)); } catch (_) {} };

  const DOMAINS = Array.isArray(CATALOG.domains) && CATALOG.domains.length
    ? CATALOG.domains
    : [
        { id: "start", label: "起步与通识", accent: "#0284c7" },
        { id: "dev", label: "编程与工程", accent: "#2563eb" },
        { id: "client", label: "移动·图形·游戏", accent: "#be123c" },
        { id: "ai", label: "AI 与数据", accent: "#7c3aed" },
        { id: "hw", label: "硬件与硬科技", accent: "#0f766e" },
        { id: "biz", label: "商业·产品·创作", accent: "#ea580c" },
        { id: "finance", label: "财务与法务", accent: "#b45309" },
        { id: "life", label: "生活与艺术", accent: "#059669" },
      ];

  const coursesBySlug = new Map(CATALOG.courses.map((c) => [c.slug, c]));
  const tracksById = new Map(CATALOG.tracks.map((t) => [t.id, t]));
  // v6.0 O(1) precomputed caches (zero per-keystroke string alloc / array scan)
  const trackCountMap = new Map();
  let zeroCountCache = 0;
  const searchMetaCache = new Map();
  const searchMasterCache = new Map();
  const searchTermsCache = new Map();
  const searchTitlesCache = new Map();
  const sidebarTextCache = new Map();
  CATALOG.courses.forEach((c) => {
    trackCountMap.set(c.track, (trackCountMap.get(c.track) || 0) + 1);
    if ((c.prereqLevel || "零基础") === "零基础") zeroCountCache++;
    const trackLabel = tracksById.get(c.track)?.label || "";
    const meta = [
      c.title, c.shortTitle, c.summary,
      c.versionBaseline || "", c.prereqLevel || "", c.prereqNote || "",
      trackLabel, c.slug, ...(c.tags || []),
    ].join(" ").toLowerCase();
    const master = [
      ...(c.masterTips || []),
      ...(c.masterTools || []),
      c.masterPitfall || "",
      c.masterWorkflow || "",
    ].join(" ").toLowerCase();
    searchMetaCache.set(c.slug, meta);
    searchMasterCache.set(c.slug, master);
    sidebarTextCache.set(c.slug, `${c.shortTitle} ${c.title} ${c.slug} ${trackLabel} ${(c.tags || []).join(" ")}`.toLowerCase());
  });

  // Compute strict intra-track learning order (topological prereqs -> 零基础/需先修/进阶 -> manifest order)
  const LEVEL_RANK = { "零基础": 0, "需先修": 1, "进阶": 2 };
  const CIRCLED_NUMS = ["", "①", "②", "③", "④", "⑤", "⑥", "⑦", "⑧", "⑨", "⑩", "⑪", "⑫", "⑬", "⑭", "⑮", "⑯", "⑰", "⑱", "⑲", "⑳"];
  const ordGlyph = (n) => (n >= 1 && n <= 20 ? CIRCLED_NUMS[n] : String(n));
  const trackOrderMap = new Map();
  const trackSortedCourses = new Map();
  CATALOG.tracks.forEach((t) => {
    const cs = CATALOG.courses.filter((c) => c.track === t.id);
    const slugSet = new Set(cs.map((c) => c.slug));
    const indeg = new Map();
    const adj = new Map();
    cs.forEach((c) => { indeg.set(c.slug, 0); adj.set(c.slug, []); });
    cs.forEach((c) => {
      (c.prerequisites || []).forEach((pr) => {
        if (pr && slugSet.has(pr.slug) && pr.slug !== c.slug) {
          adj.get(pr.slug).push(c.slug);
          indeg.set(c.slug, indeg.get(c.slug) + 1);
        }
      });
    });
    const cmpSlug = (a, b) => {
      const ca = coursesBySlug.get(a), cb = coursesBySlug.get(b);
      const ia = CATALOG.courses.indexOf(ca), ib = CATALOG.courses.indexOf(cb);
      if (ia !== ib) return ia - ib;
      const ra = LEVEL_RANK[ca?.prereqLevel || "零基础"] ?? 1;
      const rb = LEVEL_RANK[cb?.prereqLevel || "零基础"] ?? 1;
      return ra - rb;
    };
    const avail = cs.filter((c) => indeg.get(c.slug) === 0).map((c) => c.slug).sort(cmpSlug);
    const sorted = [];
    while (avail.length) {
      const u = avail.shift();
      sorted.push(coursesBySlug.get(u));
      adj.get(u).forEach((v) => {
        indeg.set(v, indeg.get(v) - 1);
        if (indeg.get(v) === 0) avail.push(v);
      });
      avail.sort(cmpSlug);
    }
    if (sorted.length < cs.length) {
      const seen = new Set(sorted.map((c) => c.slug));
      cs.filter((c) => !seen.has(c.slug)).sort((a, b) => cmpSlug(a.slug, b.slug)).forEach((c) => sorted.push(c));
    }
    trackSortedCourses.set(t.id, sorted);
    sorted.forEach((c, i) => trackOrderMap.set(c.slug, i + 1));
  });
  const ordBadge = (c, show) => {
    if (!show) return "";
    const n = trackOrderMap.get(c.slug);
    if (!n) return "";
    return `<span class="track-ord" title="本分类建议第 ${n} 门学习">${ordGlyph(n)}</span>`;
  };
  const sortByTrackOrder = (arr) => arr.slice().sort((a, b) => {
    const ca = a.course || a, cb = b.course || b;
    return (trackOrderMap.get(ca.slug) || 999) - (trackOrderMap.get(cb.slug) || 999);
  });
  const domainsById = new Map(DOMAINS.map((d) => [d.id, d]));
  const indexBySlug = new Map(SEARCH_INDEX.map((x) => [x.slug, x.titles || []]));
  const termsBySlug = new Map(SEARCH_INDEX.map((x) => [x.slug, x.terms || ""]));
  const hydrateSearchIndex = (arr) => {
    SEARCH_INDEX = Array.isArray(arr) ? arr : [];
    indexBySlug.clear();
    termsBySlug.clear();
    searchTermsCache.clear();
    searchTitlesCache.clear();
    SEARCH_INDEX.forEach((x) => {
      const titles = x.titles || [];
      indexBySlug.set(x.slug, titles);
      searchTitlesCache.set(x.slug, titles.map((t) => [t, t.toLowerCase()]));
      const terms = (x.terms || "").toLowerCase();
      termsBySlug.set(x.slug, terms);
      searchTermsCache.set(x.slug, terms);
    });
    searchIndexLoaded = true;
    searchIndexLoading = false;
  };
  const ensureSearchIndex = (cb) => {
    if (searchIndexLoaded) { if (cb) cb(); return; }
    if (Array.isArray(window.HUB_SEARCH_INDEX) && window.HUB_SEARCH_INDEX.length) {
      hydrateSearchIndex(window.HUB_SEARCH_INDEX);
      if (cb) cb();
      return;
    }
    if (searchIndexLoading) return;
    searchIndexLoading = true;
    const sc = document.createElement("script");
    sc.src = "data/search-index.js?v=2";
    sc.async = true;
    sc.onload = () => {
      hydrateSearchIndex(window.HUB_SEARCH_INDEX || []);
      if (searchQuery.trim() && activeView === "shelf") renderShelf();
      if (cb) cb();
    };
    sc.onerror = () => { searchIndexLoading = false; };
    document.body.appendChild(sc);
  };
  let courseDetailsLoaded = false;
  let courseDetailsLoading = false;
  const courseDetailsCbs = [];
  const hydrateCourseDetails = (mapObj) => {
    if (!mapObj || typeof mapObj !== "object") return;
    Object.keys(mapObj).forEach((slug) => {
      const c = coursesBySlug.get(slug);
      if (!c) return;
      const d = mapObj[slug];
      if (!d || typeof d !== "object") return;
      c.officialLinks = d.officialLinks || [];
      c.masterTips = d.masterTips || [];
      c.masterTools = d.masterTools || [];
      c.masterPitfall = d.masterPitfall || "";
      c.masterWorkflow = d.masterWorkflow || "";
      searchMasterCache.set(slug, [
        ...c.masterTips,
        ...c.masterTools,
        c.masterPitfall,
        c.masterWorkflow,
      ].join(" ").toLowerCase());
    });
    courseDetailsLoaded = true;
    courseDetailsLoading = false;
    if (searchQuery.trim() && activeView === "shelf") renderShelf();
    while (courseDetailsCbs.length) {
      const fn = courseDetailsCbs.shift();
      try { fn(); } catch (_) {}
    }
  };
  const ensureCourseDetails = (cb) => {
    if (courseDetailsLoaded) { if (cb) cb(); return; }
    if (window.HUB_COURSE_DETAILS && typeof window.HUB_COURSE_DETAILS === "object") {
      hydrateCourseDetails(window.HUB_COURSE_DETAILS);
      if (cb) cb();
      return;
    }
    if (cb) courseDetailsCbs.push(cb);
    if (courseDetailsLoading) return;
    courseDetailsLoading = true;
    const sc = document.createElement("script");
    sc.src = "data/course-details.js?v=1";
    sc.async = true;
    sc.onload = () => hydrateCourseDetails(window.HUB_COURSE_DETAILS || {});
    sc.onerror = () => { courseDetailsLoading = false; courseDetailsCbs.length = 0; };
    document.body.appendChild(sc);
  };

  let activeView = "shelf";
  let activeGroup = "all";
  let activeTrack = "all";
  let activeTag = "all";
  let activeSort = "default";
  let activeLevel = "all";
  let activeStatus = "all";
  let activeDrawerTab = "info";
  const QUICK_TAGS = [
    "Python", "Java", "C语言", "C++", "Rust", "Go", "Kotlin", "JS/TS", "SQL/DB",
    "AI/LLM", "安全/逆向", "办公效率", "金融财法", "生活运动", "Adobe/剪辑", "电商/出海", "棋牌",
    "含图解", "互动工具", "合集",
  ];
  let searchQuery = "";
  let currentCourse = null;
  // Default syncTheme ON so dark-mode users never hit a jarring white iframe; respect explicit "0" override
  let syncTheme = (() => { try { return localStorage.getItem(LS_SYNC_THEME) !== "0"; } catch (_) { return true; } })();
  let historyList = (() => {
    try {
      const arr = JSON.parse(localStorage.getItem(LS_HISTORY) || "[]");
      return Array.isArray(arr) ? arr.filter((x) => typeof x === "string") : [];
    } catch (_) { return []; }
  })();
  const pushHistory = (slug) => {
    historyList = [slug, ...historyList.filter((s) => s !== slug)].slice(0, 6);
    try { localStorage.setItem(LS_HISTORY, JSON.stringify(historyList)); } catch (_) {}
  };
  let favSet = new Set((() => {
    try {
      const arr = JSON.parse(localStorage.getItem(LS_FAVS) || "[]");
      return Array.isArray(arr) ? arr.filter((x) => typeof x === "string") : [];
    } catch (_) { return []; }
  })());
  const saveFavs = () => { try { localStorage.setItem(LS_FAVS, JSON.stringify([...favSet])); } catch (_) {} };

  // DOM refs
  const shelfRoot = document.getElementById("shelfRoot");
  const roadmapRoot = document.getElementById("roadmapRoot");
  const groupTabs = document.getElementById("groupTabs");
  const trackChips = document.getElementById("trackChips");
  const searchInput = document.getElementById("searchInput");
  const searchClear = document.getElementById("searchClear");
  const readerOverlay = document.getElementById("readerOverlay");
  const readerFrame = document.getElementById("readerFrame");
  const courseSelect = document.getElementById("courseSelect");
  const readerFavBtn = document.getElementById("readerFavBtn");
  const readerPrereqBtn = document.getElementById("readerPrereqBtn");
  const extrasBtn = document.getElementById("extrasBtn");
  const extrasMenu = document.getElementById("extrasMenu");
  const extrasBackdrop = document.getElementById("extrasBackdrop");
  const drawerBody = document.getElementById("drawerBody");
  const drawerTabs = document.getElementById("drawerTabs");
  const drawerCloseBtn = document.getElementById("drawerCloseBtn");
  const openTabLink = document.getElementById("openTabLink");
  const syncThemeBtn = document.getElementById("syncThemeBtn");
  const settingsModal = document.getElementById("settingsModal");
  const backupModal = document.getElementById("backupModal");
  const toastEl = document.getElementById("toast");
  const todayRoot = document.getElementById("todayRoot");

  const esc = (s) =>
    String(s ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
  const safeHref = (url) => {
    const s = String(url ?? "").trim();
    return /^https?:\/\//i.test(s) ? s : "#";
  };
  const safeLocalHref = (url) => {
    const s = String(url ?? "").trim();
    if (!s || /^(?:[a-z][a-z0-9+.-]*:|\/\/)/i.test(s) || s.includes("\\")) return "";
    return s;
  };
  const getLastSlug = () => { try { return localStorage.getItem(LS_LAST); } catch (_) { return null; } };
  const fmtInline = (raw) => {
    const stash = [];
    const safe = String(raw ?? "").replace(/`([^`]+)`/g, (_, code) => {
      const idx = stash.length;
      stash.push(`<code>${esc(code)}</code>`);
      return `\u0000C${idx}\u0000`;
    });
    let out = esc(safe).replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    stash.forEach((html, idx) => { out = out.replace(`\u0000C${idx}\u0000`, html); });
    return out;
  };
  const toast = (msg) => {
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toast._t);
    toast._t = setTimeout(() => toastEl.classList.remove("show"), 1900);
  };

  // ---------- 今日视图所需：本地日期、连续天数、每日任务 ----------
  const LS_DAYS = "hub_days_v1";
  const LS_TODAY = "hub_today_v1";
  const pad2 = (n) => String(n).padStart(2, "0");
  const dayKey = (d) => `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
  const todayKey = () => dayKey(new Date());
  const readDays = () => {
    try {
      const arr = JSON.parse(localStorage.getItem(LS_DAYS) || "[]");
      return Array.isArray(arr) ? arr.filter((x) => typeof x === "string") : [];
    } catch (_) { return []; }
  };
  const markVisit = () => {
    const k = todayKey();
    const days = readDays();
    if (!days.includes(k)) {
      days.push(k);
      try { localStorage.setItem(LS_DAYS, JSON.stringify(days.slice(-400))); } catch (_) {}
    }
  };
  const streakDays = () => {
    const set = new Set(readDays());
    const d = new Date();
    if (!set.has(todayKey())) d.setDate(d.getDate() - 1); // 今天还没学时，从昨天往回数
    let n = 0;
    while (set.has(dayKey(d))) { n++; d.setDate(d.getDate() - 1); }
    return n;
  };
  const readTodayTasks = () => {
    try {
      const o = JSON.parse(localStorage.getItem(LS_TODAY) || "{}");
      return o && o.date === todayKey() && Array.isArray(o.done) ? o.done : [];
    } catch (_) { return []; }
  };
  const saveTodayTasks = (arr) => {
    try { localStorage.setItem(LS_TODAY, JSON.stringify({ date: todayKey(), done: arr })); } catch (_) {}
  };

  // Apply all preferences to <html>
  const applyPrefs = (reRenderShelf) => {
    const t = themesById.get(prefs.uiTheme) || THEMES[0];
    document.documentElement.setAttribute("data-ui-theme", t.id);
    document.documentElement.setAttribute("data-theme", t.mode);
    document.documentElement.setAttribute("data-font", prefs.font);
    document.documentElement.setAttribute("data-size", prefs.size);
    document.documentElement.setAttribute("data-density", prefs.density);
    document.documentElement.setAttribute("data-hero", prefs.hero);
    document.documentElement.setAttribute("data-scene", prefs.scene);
    const meta = document.getElementById("metaThemeColor");
    if (meta) meta.setAttribute("content", t.meta);
    const appleMeta = document.querySelector('meta[name="apple-mobile-web-app-status-bar-style"]');
    if (appleMeta) appleMeta.setAttribute("content", t.mode === "dark" ? "black-translucent" : "default");

    // Sync settings modal active states
    document.querySelectorAll("[data-set-theme]").forEach((b) => b.classList.toggle("active", b.dataset.setTheme === prefs.uiTheme));
    document.querySelectorAll("[data-set-font]").forEach((b) => b.classList.toggle("active", b.dataset.setFont === prefs.font));
    document.querySelectorAll("[data-set-size]").forEach((b) => b.classList.toggle("active", b.dataset.setSize === prefs.size));
    document.querySelectorAll("[data-set-density]").forEach((b) => b.classList.toggle("active", b.dataset.setDensity === prefs.density));
    document.querySelectorAll("[data-set-hero]").forEach((b) => b.classList.toggle("active", b.dataset.setHero === prefs.hero));
    document.querySelectorAll("[data-set-scene]").forEach((b) => b.classList.toggle("active", b.dataset.setScene === prefs.scene));

    if (syncTheme && readerOverlay.classList.contains("open")) applyThemeToIframe(t.mode);
    savePrefs();
    if (reRenderShelf && activeView === "shelf") renderShelf();
    else if (activeView === "roadmap") renderRoadmaps();
  };

  const toggleDayNight = () => {
    const cur = themesById.get(prefs.uiTheme) || THEMES[0];
    if (cur.mode === "light") prefs.uiTheme = prefs.lastDark || "h";
    else prefs.uiTheme = prefs.lastLight || "g";
    applyPrefs(false);
    toast("已切换主题：" + (themesById.get(prefs.uiTheme)?.name || ""));
  };
  document.getElementById("themeBtn").addEventListener("click", toggleDayNight);
  document.getElementById("readerThemeBtn").addEventListener("click", toggleDayNight);

  // Build Settings Theme Grid
  const renderThemeGrid = () => {
    document.getElementById("themeGrid").innerHTML = THEMES.map((t) => {
      const veil = t.thumbVeil || (t.mode === "dark" ? [0.06, 0.62] : [0.04, 0.5]);
      const overlay = t.mode === "dark"
        ? `linear-gradient(165deg, rgba(4,8,18,${veil[0]}), rgba(4,8,18,${(veil[0] + veil[1]) / 2}) 62%, rgba(4,8,18,${veil[1]}))`
        : `linear-gradient(165deg, rgba(255,255,255,${veil[0]}), rgba(255,255,255,${(veil[0] + veil[1]) / 2}) 62%, rgba(255,255,255,${veil[1]}))`;
      const thumb = t.img ? `${overlay}, url('assets/${t.img}')` : t.bg;
      return `<button type="button" class="theme-swatch ${prefs.uiTheme === t.id ? "active" : ""}" data-set-theme="${t.id}">
        <div class="swatch-preview" style="background-image:${thumb};background-size:cover;background-position:center 45%"></div>
        <span class="swatch-name"><i class="swatch-dot" style="background:${t.accent || "var(--accent)"}"></i>${t.id.toUpperCase()} · ${esc(t.name)}</span>
        <span class="swatch-tag">${esc(t.tag)}</span>
      </button>`;
    }).join("");
  };
  renderThemeGrid();

  // Open / close settings
  const openSettings = () => { applyPrefs(false); settingsModal.classList.add("open"); };
  const closeSettings = () => settingsModal.classList.remove("open");
  document.getElementById("settingsBtn").addEventListener("click", openSettings);
  document.getElementById("closeSettingsBtn").addEventListener("click", closeSettings);
  document.getElementById("doneSettingsBtn").addEventListener("click", closeSettings);
  settingsModal.addEventListener("click", (e) => { if (e.target === settingsModal) closeSettings(); });

  settingsModal.addEventListener("click", (e) => {
    const tb = e.target.closest("[data-set-theme]");
    if (tb) {
      const id = tb.dataset.setTheme;
      const t = themesById.get(id);
      if (t) {
        prefs.uiTheme = id;
        if (t.mode === "light") prefs.lastLight = id; else prefs.lastDark = id;
        applyPrefs(false);
        toast("主题：" + t.name);
      }
      return;
    }
    const fb = e.target.closest("[data-set-font]");
    if (fb) { prefs.font = fb.dataset.setFont; applyPrefs(false); return; }
    const sb = e.target.closest("[data-set-size]");
    if (sb) { prefs.size = sb.dataset.setSize; applyPrefs(false); return; }
    const db = e.target.closest("[data-set-density]");
    if (db) { prefs.density = db.dataset.setDensity; applyPrefs(false); return; }
    const hb = e.target.closest("[data-set-hero]");
    if (hb) { prefs.hero = hb.dataset.setHero; applyPrefs(false); setView(activeView); return; }
    const scb = e.target.closest("[data-set-scene]");
    if (scb) { prefs.scene = scb.dataset.setScene; applyPrefs(false); return; }
  });
  document.getElementById("resetSettingsBtn").addEventListener("click", () => {
    prefs = { ...DEFAULT_PREFS };
    applyPrefs(true);
    toast("已恢复默认外观与布局");
  });

  // Custom styled confirmation dialog (replaces native window.confirm)
  const confirmModal = document.getElementById("confirmModal");
  const confirmTitleEl = document.getElementById("confirmTitle");
  const confirmMsgEl = document.getElementById("confirmMsg");
  const confirmOkBtn = document.getElementById("confirmOkBtn");
  const confirmCancelBtn = document.getElementById("confirmCancelBtn");
  const closeConfirmBtn = document.getElementById("closeConfirmBtn");
  let _confirmCb = null;
  const closeConfirm = () => { if (confirmModal) confirmModal.classList.remove("open"); _confirmCb = null; };
  const showConfirm = (title, msg, onOk) => {
    if (!confirmModal) { onOk && onOk(); return; }
    if (confirmTitleEl) confirmTitleEl.textContent = title || "请确认操作";
    if (confirmMsgEl) confirmMsgEl.textContent = msg || "";
    _confirmCb = onOk;
    confirmModal.classList.add("open");
    if (confirmCancelBtn) confirmCancelBtn.focus();
  };
  if (confirmCancelBtn) confirmCancelBtn.addEventListener("click", closeConfirm);
  if (closeConfirmBtn) closeConfirmBtn.addEventListener("click", closeConfirm);
  if (confirmModal) confirmModal.addEventListener("click", (e) => { if (e.target === confirmModal) closeConfirm(); });
  if (confirmOkBtn) confirmOkBtn.addEventListener("click", () => { const fn = _confirmCb; closeConfirm(); if (fn) fn(); });

  // Sync theme (mode + exact ui-theme a-h + font + size) into iframe (same-origin + file:// postMessage)
  const applyThemeToIframe = (mode) => {
    if (!currentCourse) return;
    const adapter = currentCourse.themeAdapter || "data-theme";
    try {
      if (readerFrame.contentWindow) {
        readerFrame.contentWindow.postMessage({
          type: "ztjh:theme",
          mode,
          uiTheme: prefs.uiTheme || "g",
          font: prefs.font || "sans",
          size: prefs.size || "normal",
          adapter,
        }, "*");
      }
    } catch (_) {}
    try {
      const doc = readerFrame.contentDocument;
      if (!doc || !doc.documentElement) return;
      doc.documentElement.setAttribute("data-ui-theme", prefs.uiTheme || "g");
      doc.documentElement.setAttribute("data-font", prefs.font || "sans");
      doc.documentElement.setAttribute("data-size", prefs.size || "normal");
      if (adapter === "class-dark") {
        doc.documentElement.classList.toggle("dark", mode === "dark");
        if (doc.body) doc.body.classList.toggle("dark", mode === "dark");
      } else if (adapter === "body-theme") {
        if (doc.body) { doc.body.classList.remove("theme-light", "theme-dark"); doc.body.classList.add("theme-" + mode); }
      } else {
        doc.documentElement.setAttribute("data-theme", mode);
      }
    } catch (_) {}
  };
  window.addEventListener("message", (ev) => {
    if (!readerOverlay.classList.contains("open") || ev.source !== readerFrame.contentWindow) return;
    const msg = ev.data;
    if (!msg || typeof msg !== "object" || msg.type !== "ztjh:key") return;
    if (msg.action === "search") { closeReader(false); ensureSearchIndex(); searchInput.focus(); }
    else if (msg.action === "esc") {
      if (readerOverlay.classList.contains("focus-mode")) readerOverlay.classList.remove("focus-mode");
      else if (extrasMenu.classList.contains("open")) setDrawerOpen(false);
      else if (!msg.inInput) closeReader(false);
    } else if (msg.action === "focus") readerOverlay.classList.toggle("focus-mode");
    else if (msg.action === "prev") stepCourse(-1);
    else if (msg.action === "next") stepCourse(1);
  });
  const updateSyncBtnUI = () => {
    syncThemeBtn.classList.toggle("active", syncTheme);
    syncThemeBtn.textContent = syncTheme ? "联动: 开" : "联动: 关";
  };
  updateSyncBtnUI();
  syncThemeBtn.addEventListener("click", () => {
    syncTheme = !syncTheme;
    try { localStorage.setItem(LS_SYNC_THEME, syncTheme ? "1" : "0"); } catch (_) {}
    updateSyncBtnUI();
    if (syncTheme) applyThemeToIframe(document.documentElement.getAttribute("data-theme") || "light");
    toast(syncTheme ? "已开启课程深浅色联动" : "已关闭联动");
  });

  // Progress reader (with per-batch memo cache to avoid repeated JSON.parse on 364 courses)
  let _doneCache = null;
  const invalidateDoneCache = () => { _doneCache = null; };
  const getDoneCount = (course) => {
    if (!course.doneKey) return 0;
    if (_doneCache && _doneCache.has(course.slug)) return _doneCache.get(course.slug);
    let cnt = 0;
    try {
      const raw = localStorage.getItem(course.doneKey);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) cnt = parsed.length;
        else if (parsed && typeof parsed === "object") {
          const target = course.isStateObj && parsed.done ? parsed.done : parsed;
          if (Array.isArray(target)) cnt = target.length;
          else if (target && typeof target === "object") cnt = Object.values(target).filter(Boolean).length;
        }
      }
    } catch (_) {}
    if (!_doneCache) _doneCache = new Map();
    _doneCache.set(course.slug, cnt);
    return cnt;
  };

  const toggleFav = (slug) => {
    if (!coursesBySlug.has(slug)) return;
    if (favSet.has(slug)) { favSet.delete(slug); toast("已取消收藏"); }
    else { favSet.add(slug); toast("已加入收藏"); }
    saveFavs();
    updateReaderFavUI();
    renderStats();
    renderGroupTabs();
    if (activeView === "shelf") renderShelf();
    renderSidebar();
  };
  const updateReaderFavUI = () => {
    if (!currentCourse) return;
    const isFav = favSet.has(currentCourse.slug);
    readerFavBtn.textContent = isFav ? "★" : "☆";
    readerFavBtn.style.color = isFav ? "var(--amber)" : "";
  };

  // Hero stats & quick picks
  const renderStats = () => {
    const s = CATALOG.stats;
    document.getElementById("statTotalCourses").textContent = s.totalCourses;
    document.getElementById("statTotalLessons").textContent = s.totalLessons.toLocaleString();
    document.getElementById("favCountHero").textContent = favSet.size;

    let doneTotal = 0;
    CATALOG.courses.forEach((c) => { doneTotal += Math.min(getDoneCount(c), c.lessons); });
    const pct = s.totalLessons ? Math.round((doneTotal / s.totalLessons) * 1000) / 10 : 0;
    document.getElementById("globalRingPct").textContent = pct + "%";
    document.getElementById("globalRingFg").style.strokeDashoffset = String(RING_CIRC * (1 - Math.min(1, pct / 100)));

    const lastSlug = getLastSlug();
    const lastCourse = lastSlug ? coursesBySlug.get(lastSlug) : null;
    const resumeBtn = document.getElementById("resumeBtn");
    if (lastCourse) {
      document.getElementById("heroHeading").textContent = "继续学习";
      document.getElementById("heroSub").textContent = `${lastCourse.shortTitle.replace(/（.*?）/, "")} · ${lastCourse.lessons} 课`;
      resumeBtn.onclick = () => openReader(lastCourse.slug);
    } else {
      document.getElementById("heroHeading").textContent = "开始学习";
      document.getElementById("heroSub").textContent = `${s.totalCourses} 门 · ${s.totalLessons.toLocaleString()} 课`;
      resumeBtn.onclick = () => openReader(coursesBySlug.has("computer-basics-first-mile") ? "computer-basics-first-mile" : CATALOG.courses[0].slug);
    }

    const fallbackSlugs = ["practical-english-course", "vibe-coding-course", "python-zero-to-job"];
    const recentSlugs = historyList.filter((x) => coursesBySlug.has(x));
    const displaySlugs = recentSlugs.length ? recentSlugs.slice(0, 3) : fallbackSlugs.filter((x) => coursesBySlug.has(x));
    const recentHead = document.querySelector(".recent-head");
    if (recentHead) recentHead.textContent = recentSlugs.length ? "最近阅读" : "快速起步";
    document.getElementById("heroQuickList").innerHTML = displaySlugs.map((sl) => {
      const c = coursesBySlug.get(sl);
      return `<button type="button" class="recent-pill" data-open="${esc(sl)}"><span class="recent-dot" style="background:${esc(c.accent)}"></span><span>${esc(c.shortTitle.replace(/（.*?）/, ""))}</span></button>`;
    }).join("");
  };

  // ---------- 今日视图（新增主视图） ----------
  const greeting = () => {
    const h = new Date().getHours();
    if (h < 5) return "夜深了";
    if (h < 11) return "早上好";
    if (h < 14) return "中午好";
    if (h < 18) return "下午好";
    return "晚上好";
  };
  const dateText = () => {
    const d = new Date();
    const wd = "日一二三四五六"[d.getDay()];
    return `${d.getMonth() + 1} 月 ${d.getDate()} 日 · 周${wd}`;
  };
  const renderToday = () => {
    if (!todayRoot) return;
    markVisit();
    const s = CATALOG.stats;
    let doneTotal = 0;
    CATALOG.courses.forEach((c) => { doneTotal += Math.min(getDoneCount(c), c.lessons); });
    const globalPct = s.totalLessons ? Math.round((doneTotal / s.totalLessons) * 1000) / 10 : 0;
    const finished = CATALOG.courses.filter((c) => c.lessons > 0 && getDoneCount(c) >= c.lessons).length;

    const lastSlug = getLastSlug();
    const cont = (lastSlug && coursesBySlug.get(lastSlug))
      || historyList.map((x) => coursesBySlug.get(x)).find(Boolean)
      || CATALOG.courses.find((c) => c.slug === "computer-basics-first-mile")
      || CATALOG.courses[0];
    const contDone = Math.min(getDoneCount(cont), cont.lessons);
    const contPct = cont.lessons ? Math.round((contDone / cont.lessons) * 100) : 0;

    // 推荐：同一条分类学习顺序里的下一门未完成课（没有就退到零基础新课）
    const trackList = trackSortedCourses.get(cont.track) || [];
    const tIdx = trackList.findIndex((c) => c.slug === cont.slug);
    let rec = trackList.slice(tIdx + 1).find((c) => c.slug !== cont.slug && getDoneCount(c) < c.lessons);
    if (!rec) rec = trackList.find((c) => c.slug !== cont.slug && getDoneCount(c) < c.lessons);
    if (!rec) rec = CATALOG.courses.find((c) => c.slug !== cont.slug && (c.prereqLevel || "零基础") === "零基础");
    if (!rec) rec = CATALOG.courses.find((c) => c.slug !== cont.slug) || cont;

    // 路线进度：优先取包含当前课程的路线
    const roadmaps = CATALOG.roadmaps || [];
    const rm = roadmaps.find((r) => (r.steps || []).includes(cont.slug))
      || roadmaps.find((r) => r.group === cont.group) || roadmaps[0] || null;
    const rmSteps = rm ? (rm.steps || []) : [];
    const rmDone = rmSteps.filter((sl) => {
      const c = coursesBySlug.get(sl);
      return c && c.lessons > 0 && getDoneCount(c) >= c.lessons;
    }).length;
    const rmStepsHtml = rmSteps.slice(0, 5).map((sl, i) => {
      const c = coursesBySlug.get(sl); if (!c) return "";
      const isDone = c.lessons > 0 && getDoneCount(c) >= c.lessons;
      const isOpt = Number.isInteger(rm.coreCount) && rm.coreCount > 0 && i >= rm.coreCount;
      return `<button type="button" class="td-mini-row" data-open="${esc(sl)}">
        <span class="td-node ${isDone ? "done" : (isOpt ? "opt" : "")}"></span>
        <b>${i + 1}. ${esc(c.shortTitle.replace(/（.*?）/, ""))}</b>
        <span class="muted">${isDone ? "✓ 已完成" : c.lessons + " 课"}</span>
      </button>`;
    }).join("");

    // 今日任务
    const doneTasks = readTodayTasks();
    const tasks = [
      { id: "continue", title: `继续《${cont.shortTitle.replace(/（.*?）/, "")}》`, sub: `第 ${contDone + 1} / ${cont.lessons} 课 · 从断点接着读`, slug: cont.slug },
      { id: "new", title: `开一门新课：${rec.shortTitle.replace(/（.*?）/, "")}`, sub: `${rec.lessons} 课 · ${rec.prereqLevel || "零基础"} · 同分类顺序的下一门`, slug: rec.slug },
      { id: "favs", title: favSet.size ? `整理收藏夹（${favSet.size} 门）` : "挑 3 门课加入收藏", sub: favSet.size ? "学完的移出，留下真正要补的" : "在书架点卡片右上角 ☆ 建立自己的清单", slug: "" },
    ];
    const tasksHtml = tasks.map((t) => `
      <button type="button" class="td-task ${doneTasks.includes(t.id) ? "done" : ""}" data-td-task="${t.id}" data-td-open="${esc(t.slug)}">
        <span class="td-task-box" data-td-check="${t.id}">✓</span>
        <span><span class="td-task-title">${esc(t.title)}</span><span class="td-task-sub">${esc(t.sub)}</span></span>
      </button>`).join("");

    // 近 28 天学习热力（真实访问记录，从今天起始记录）
    const daysSet = new Set(readDays());
    let heatHtml = "";
    for (let i = 27; i >= 0; i--) {
      const d = new Date(); d.setDate(d.getDate() - i);
      const k = dayKey(d);
      heatHtml += `<i class="${daysSet.has(k) ? "on" : ""}" title="${k}${daysSet.has(k) ? " 有学习记录" : ""}"></i>`;
    }
    const recentRows = historyList.filter((x) => coursesBySlug.has(x)).slice(0, 3).map((sl) => {
      const c = coursesBySlug.get(sl);
      return `<button type="button" class="td-mini-row td-recent-row" data-open="${esc(sl)}"><img src="${coverUrl(c)}" onerror="this.onerror=null;this.src='${groupCover(c)}'" alt="" class="td-recent-thumb"><b>${esc(c.shortTitle.replace(/（.*?）/, ""))}</b><span class="muted">${Math.min(getDoneCount(c), c.lessons)}/${c.lessons}</span></button>`;
    }).join("");

    const onboardHtml = prefs.onboard === "hide" ? "" : `
      <section class="td-onboard" aria-label="新用户三步起步">
        <div class="td-ob-head">
          <strong>新用户 3 步快速起步（不会迷路）</strong>
          <button type="button" class="td-ob-close" id="tdOnboardClose" title="不再显示">✕</button>
        </div>
        <div class="td-ob-steps">
          <button type="button" class="td-ob-step" id="tdObZero">
            <span class="td-ob-num">1</span>
            <span><b>只看零基础课程</b><span>一键筛选 ${zeroCountCache} 门零门槛起步课</span></span>
          </button>
          <button type="button" class="td-ob-step" id="tdObRoute">
            <span class="td-ob-num">2</span>
            <span><b>按学习路线走</b><span>${(CATALOG.roadmaps || []).length} 条路线全部从零基础起步</span></span>
          </button>
          <button type="button" class="td-ob-step" data-open="office-wps-excel-word-ppt">
            <span class="td-ob-num">3</span>
            <span><b>打开热门第一课</b><span>办公三件套 / 做饭 / 英语 / Python</span></span>
          </button>
        </div>
      </section>`;

    todayRoot.innerHTML = `
      <header class="td-hero-head">
        <div class="td-hello">
          <span class="td-eyebrow">今日学习 · ${dateText()}</span>
          <h1>${greeting()}，继续你的精进。</h1>
        </div>
        <button type="button" class="td-link-btn" id="tdShuffle">换一门试试 ›</button>
      </header>

      <article class="td-featured">
        <div class="td-featured-copy">
          <span class="td-eyebrow-accent">${esc(tracksById.get(cont.track)?.short || "精选课程")} · ${esc(cont.prereqLevel || "零基础")}</span>
          <h2>${esc(cont.shortTitle.replace(/（.*?）/, ""))}</h2>
          <p class="td-featured-desc">${esc(cont.summary || "").slice(0, 76)}</p>
          <div class="td-featured-prog">
            <div class="td-prog-track"><i style="width:${contPct}%"></i></div>
            <span>${contDone} / ${cont.lessons} 课 · ${contPct}%</span>
          </div>
          <div class="td-featured-actions">
            <button type="button" class="btn btn-accent btn-pill" data-open="${esc(cont.slug)}">${contDone > 0 ? "继续阅读" : "开始第 1 课"}</button>
            <button type="button" class="td-plain-action" data-fav="${esc(cont.slug)}">${favSet.has(cont.slug) ? "★ 已收藏" : "☆ 加入收藏"}</button>
          </div>
        </div>
        <div class="td-featured-media" data-open="${esc(cont.slug)}" role="button" tabindex="0" aria-label="打开 ${esc(cont.shortTitle)}">
          <img src="${coverUrl(cont)}" onerror="this.onerror=null;this.src='${groupCover(cont)}'" alt="${esc(cont.shortTitle)} 课程封面">
        </div>
      </article>

      <div class="td-kpi-line" aria-label="学习统计">
        <div><b>${CATALOG.courses.length}</b><span>门精选课程</span></div>
        <div><b>${s.totalLessons.toLocaleString()}</b><span>节正课内容</span></div>
        <div><b>${streakDays()}</b><span>天连续学习</span></div>
        <div><b>${finished}</b><span>门课程已学完</span></div>
        <div><b>${globalPct}%</b><span>总进度 (${doneTotal.toLocaleString()} 节)</span></div>
      </div>

      ${onboardHtml}

      <div class="td-editorial-grid">
        <article class="td-panel td-panel-wide">
          <div class="td-panel-head">
            <h3>今日精进清单</h3>
            <span class="td-muted-num">${doneTasks.length} / ${tasks.length}</span>
          </div>
          <div class="td-check-list">${tasksHtml}</div>
          <div class="td-rhythm">
            <span>近 28 天节奏</span>
            <div class="td-heat" aria-label="近 28 天学习记录">${heatHtml}</div>
          </div>
        </article>

        <article class="td-panel td-panel-narrow td-story">
          <div class="td-panel-head">
            <h3>下一门推荐</h3>
            <span class="td-muted-num">${esc(rec.prereqLevel || "零基础")}</span>
          </div>
          <div class="td-story-cover" data-open="${esc(rec.slug)}" role="button" tabindex="0" aria-label="打开 ${esc(rec.shortTitle)}">
            <img src="${coverUrl(rec)}" onerror="this.onerror=null;this.src='${groupCover(rec)}'" alt="${esc(rec.shortTitle)} 课程封面">
          </div>
          <div class="td-story-body">
            <span class="td-eyebrow">${esc(tracksById.get(rec.track)?.short || "推荐")} · ${rec.lessons} 课</span>
            <h4>${esc(rec.shortTitle.replace(/（.*?）/, ""))}</h4>
            <p>${esc((rec.summary || "").slice(0, 56))}</p>
          </div>
          <div class="td-story-foot">
            <button type="button" class="td-link-btn" data-open="${esc(rec.slug)}">打开这门课 ›</button>
          </div>
        </article>
      </div>

      <div class="td-bottom-grid">
        <article class="td-panel">
          <div class="td-panel-head">
            <h3>当前路线进度</h3>
            <span class="td-muted-num">${rmDone} / ${rmSteps.length}</span>
          </div>
          <div class="td-inset-rows">${rmStepsHtml || '<div class="set-hint">还没有路线数据。</div>'}</div>
          ${rm ? `<button type="button" class="td-link-btn td-row-cta" id="tdRoadmapBtn" title="${esc(rm.title)}">查看全部横向路线 ›</button>` : ""}
        </article>

        <article class="td-panel">
          <div class="td-panel-head">
            <h3>最近阅读</h3>
            <span class="td-muted-num">${historyList.length}</span>
          </div>
          <div class="td-inset-rows">${recentRows || '<div class="set-hint">还没有阅读记录，先从上方开始一门课吧。</div>'}</div>
        </article>
      </div>`;
  };

  const toggleTodayTask = (id) => {
    const arr = readTodayTasks();
    const i = arr.indexOf(id);
    if (i >= 0) arr.splice(i, 1); else arr.push(id);
    saveTodayTasks(arr);
    if (activeView === "today") renderToday();
    toast(i >= 0 ? "已取消该任务" : "任务打勾，继续保持");
  };

  document.getElementById("shufflePickBtn").addEventListener("click", () => {
    const c = CATALOG.courses[Math.floor(Math.random() * CATALOG.courses.length)];
    if (c) openReader(c.slug);
  });
  const beginnerOnlyBtn = document.getElementById("beginnerOnlyBtn");
  const syncBeginnerBtn = () => {
    if (!beginnerOnlyBtn) return;
    const on = activeLevel === "零基础";
    beginnerOnlyBtn.classList.toggle("active", on);
    beginnerOnlyBtn.setAttribute("aria-pressed", on ? "true" : "false");
    beginnerOnlyBtn.textContent = on ? "✓ 零基础直达" : "零基础直达";
  };
  const resetAllFilters = () => {
    activeGroup = "all"; activeTrack = "all"; activeTag = "all"; activeSort = "default"; activeLevel = "all"; activeStatus = "all";
    searchQuery = ""; searchInput.value = ""; searchClear.classList.remove("show");
    if (activeView !== "shelf") setView("shelf");
    renderGroupTabs(); renderTrackChips(); renderShelf(); renderSidebar();
  };
  if (beginnerOnlyBtn) {
    beginnerOnlyBtn.addEventListener("click", () => {
      activeLevel = activeLevel === "零基础" ? "all" : "零基础";
      if (activeLevel === "零基础") {
        const hasMatchInCurrent = CATALOG.courses.some((c) => {
          if (activeGroup === "favs" && !favSet.has(c.slug)) return false;
          if (activeGroup !== "all" && activeGroup !== "favs" && c.group !== activeGroup) return false;
          if (activeTrack !== "all" && c.track !== activeTrack) return false;
          return (c.prereqLevel || "零基础") === "零基础";
        });
        if (!hasMatchInCurrent) {
          activeGroup = "all";
          activeTrack = "all";
          renderGroupTabs();
        }
      }
      if (activeView !== "shelf") setView("shelf");
      renderTrackChips();
      renderShelf();
      renderSidebar();
      const zeroCount = zeroCountCache;
      toast(activeLevel === "零基础" ? `已筛选：零基础直达（共 ${zeroCount} 门零基础课）` : "已恢复显示全部难度");
    });
  }

  // Tabs (strictly single-level: 全部 / 收藏 / flat categories, all shown inline by default)
  const renderGroupTabs = () => {
    const tabs = [
      { id: "all", kind: "mode", label: "全部", count: CATALOG.courses.length, active: activeGroup === "all" && activeTrack === "all" },
      { id: "favs", kind: "mode", label: "收藏", count: favSet.size, active: activeGroup === "favs" },
      ...CATALOG.tracks.map((t) => ({
        id: t.id, kind: "cat", label: t.short, count: trackCountMap.get(t.id) || 0, active: activeGroup !== "favs" && activeTrack === t.id,
      })),
    ];
    groupTabs.innerHTML = tabs.map((t) =>
      `<button type="button" class="group-tab ${t.active ? "active" : ""}" aria-pressed="${t.active ? "true" : "false"}" data-cat-kind="${t.kind}" data-cat-id="${esc(t.id)}">${esc(t.label)} <span class="tab-count">${t.count}</span></button>`
    ).join("");
  };
  groupTabs.addEventListener("click", (e) => {
    const tab = e.target.closest(".group-tab");
    if (!tab) return;
    const kind = tab.dataset.catKind;
    const id = tab.dataset.catId;
    if (kind === "mode") {
      activeGroup = id === "favs" ? "favs" : "all";
      activeTrack = "all";
    } else {
      activeGroup = "all";
      activeTrack = id;
      expandedTracks.add(id);
    }
    renderGroupTabs(); renderTrackChips(); renderShelf(); renderSidebar();
  });

  const renderTrackChips = () => {
    const levelHtml = `<div class="status-chips level-chips" role="group" aria-label="难度分级">
      <button type="button" class="status-chip ${activeLevel === "all" ? "active" : ""}" data-level="all">全部难度</button>
      <button type="button" class="status-chip ${activeLevel === "零基础" ? "active" : ""}" data-level="零基础">零基础</button>
      <button type="button" class="status-chip ${activeLevel === "需先修" ? "active" : ""}" data-level="需先修">需先修</button>
      <button type="button" class="status-chip ${activeLevel === "进阶" ? "active" : ""}" data-level="进阶">进阶深入</button>
    </div>`;
    const statusHtml = IS_FILE ? "" : `<div class="status-chips" role="group" aria-label="学习状态">
      <button type="button" class="status-chip ${activeStatus === "doing" ? "active" : ""}" data-status="doing">在学</button>
      <button type="button" class="status-chip ${activeStatus === "todo" ? "active" : ""}" data-status="todo">未开始</button>
      <button type="button" class="status-chip ${activeStatus === "done" ? "active" : ""}" data-status="done">已学完</button>
    </div>`;
    const tagChipsHtml = `<div class="tag-filter-row" role="group" aria-label="按语言与特性快筛">
      <span class="tag-filter-label">快筛：</span>
      <button type="button" class="tag-chip ${activeTag === "all" ? "active" : ""}" data-tag="all">全部标签</button>
      ${QUICK_TAGS.map((tg) => `<button type="button" class="tag-chip ${activeTag === tg ? "active" : ""}" data-tag="${esc(tg)}">${esc(tg)}</button>`).join("")}
      <select class="shelf-sort" id="shelfSortSelect" aria-label="排序方式">
        <option value="default" ${activeSort === "default" ? "selected" : ""}>默认顺序</option>
        <option value="lessons_asc" ${activeSort === "lessons_asc" ? "selected" : ""}>课数最少优先</option>
        <option value="illus_desc" ${activeSort === "illus_desc" ? "selected" : ""}>图解最多优先</option>
        <option value="recent" ${activeSort === "recent" ? "selected" : ""}>最近阅读优先</option>
      </select>
    </div>`;
    trackChips.innerHTML = levelHtml + statusHtml + `<span class="result-meta-wrap"><span class="result-meta" id="resultMeta"></span><button type="button" class="result-reset-btn hidden" id="inlineResetBtn" data-reset-filters="1">× 重置筛选</button></span>` + tagChipsHtml;
    syncBeginnerBtn();
  };
  trackChips.addEventListener("change", (e) => {
    if (e.target && e.target.id === "shelfSortSelect") {
      activeSort = e.target.value;
      renderShelf();
    }
  });
  trackChips.addEventListener("click", (e) => {
    const tg = e.target.closest("[data-tag]");
    if (tg) { activeTag = activeTag === tg.dataset.tag ? "all" : tg.dataset.tag; renderTrackChips(); renderShelf(); return; }
    const lv = e.target.closest("[data-level]");
    if (lv) { activeLevel = lv.dataset.level; renderTrackChips(); renderShelf(); return; }
    const st = e.target.closest("[data-status]");
    if (st) { activeStatus = activeStatus === st.dataset.status ? "all" : st.dataset.status; renderTrackChips(); renderShelf(); return; }
    const btn = e.target.closest(".chip");
    if (!btn || !btn.dataset.track) return;
    activeTrack = btn.dataset.track;
    if (activeTrack !== "all") expandedTracks.add(activeTrack);
    renderTrackChips(); renderShelf(); renderSidebar();
  });

  // Search matching (v6.0 zero-allocation precomputed lowercase caches)
  const matchCourse = (course, q) => {
    if (!q) return { matched: true, hits: [] };
    const slug = course.slug;
    const metaHit = (searchMetaCache.get(slug) || "").indexOf(q) !== -1;
    const masterHit = (searchMasterCache.get(slug) || "").indexOf(q) !== -1;
    const titlePairs = searchTitlesCache.get(slug);
    const hits = [];
    if (titlePairs) {
      for (let i = 0; i < titlePairs.length && hits.length < 3; i++) {
        if (titlePairs[i][1].indexOf(q) !== -1) hits.push(titlePairs[i][0]);
      }
    }
    const termHit = (searchTermsCache.get(slug) || "").indexOf(q) !== -1;
    const labelHits = hits.length ? hits : (masterHit ? [`老师傅经验命中：${q}`] : (termHit ? [`正文关键词：${q}`] : []));
    return { matched: metaHit || masterHit || hits.length > 0 || termHit, hits: labelHits };
  };

  const prereqClass = (lvl) => lvl === "进阶" ? "pr-adv" : (lvl === "需先修" ? "pr-req" : "pr-zero");
  const prereqBadge = (c) => {
    const lvl = c.prereqLevel || "零基础";
    const tip = c.prereqNote || "无需先修基础";
    return `<span class="prereq-badge ${prereqClass(lvl)}" title="前置基础：${esc(tip)}">${esc(lvl)}</span>`;
  };

  // Card View (Apple Books / App Store editorial craft: clean artwork + calm 4-line typography)
  const renderCard = (c, hits, showOrd) => {
    const done = Math.min(getDoneCount(c), c.lessons);
    const pct = c.lessons ? Math.round((done / c.lessons) * 100) : 0;
    const isFav = favSet.has(c.slug);
    const lvl = c.prereqLevel || "零基础";
    const metaParts = [lvl, `${c.lessons} 课`];
    if (c.illustrationCount > 0) metaParts.push(`${c.illustrationCount} 图`);
    if (c.widgets && c.widgets.length) metaParts.push(`${c.widgets.length} 工具`);
    if (c.isBundle) metaParts.push("合集");
    const detailTags = [];
    if (c.versionBaseline) detailTags.push(`<span class="mini-tag">${esc(c.versionBaseline)}</span>`);
    const _offCnt = c.officialLinksCount != null ? c.officialLinksCount : (c.officialLinks ? c.officialLinks.length : 0);
    if (_offCnt > 0) detailTags.push(`<span class="mini-tag">${_offCnt} 官网</span>`);
    const matchHtml = hits && hits.length ? `<div class="card-matches"><strong>命中：</strong>${hits.map((h) => esc(h)).join(" · ")}</div>` : "";
    const prereqLine = `<div class="card-prereq"><strong>前置：</strong>${esc(c.prereqNote || "无需先修基础")}</div>`;
    return `
      <article class="course-card" style="--card-accent:${esc(c.accent)}">
        <div class="card-cover-wrap" data-open="${esc(c.slug)}" role="button" tabindex="0" aria-label="打开 ${esc(c.shortTitle)}">
          <img class="card-cover" src="${coverUrl(c)}" onerror="if(!this.dataset.fb){this.dataset.fb=1;this.src='${groupCover(c)}';}else{this.onerror=null;this.src='${groupCoverJpg(c)}';}" alt="${esc(c.shortTitle)} 课程封面" width="640" height="360" loading="lazy" decoding="async" fetchpriority="low">
          <button type="button" class="fav-overlay ${isFav ? "active" : ""}" data-fav="${esc(c.slug)}" title="${isFav ? "取消收藏" : "加入收藏"}" aria-label="${isFav ? "取消收藏" : "加入收藏"}">${isFav ? "★" : "☆"}</button>
        </div>
        <div class="card-body">
          <div class="card-eyebrow"><span class="lvl-dot ${prereqClass(lvl)}" aria-hidden="true"></span><span>${esc(metaParts.join(" · "))}</span></div>
          <h3 class="card-title" data-open="${esc(c.slug)}" role="button" tabindex="0">${ordBadge(c, showOrd)}${esc(c.shortTitle.replace(/（.*?）/, ""))}</h3>
          <p class="card-summary" title="${esc(c.summary)}">${esc(c.summary)}</p>
          ${prereqLine}
          ${detailTags.length ? `<div class="card-tags">${detailTags.join("")}</div>` : ""}
          ${matchHtml}
          <div class="card-foot">
            <div class="card-prog-wrap">
              <div class="card-prog-bar"><div class="card-prog-fill" style="width:${pct}%"></div></div>
              <span class="card-lesson-cnt">${!IS_FILE && done > 0 ? `${done}/${c.lessons}` : `${pct > 0 ? pct + "%" : "未开始"}`}</span>
            </div>
            <button type="button" class="card-cta" data-open="${esc(c.slug)}">${done > 0 ? "继续 ›" : "阅读 ›"}</button>
          </div>
        </div>
      </article>
    `;
  };

  const renderShelf = () => {
    const q = searchQuery.trim().toLowerCase();
    const filtered = [];
    CATALOG.courses.forEach((c) => {
      if (activeGroup === "favs" && !favSet.has(c.slug)) return;
      if (activeGroup !== "all" && activeGroup !== "favs" && c.group !== activeGroup) return;
      if (activeTrack !== "all" && c.track !== activeTrack) return;
      if (activeTag !== "all" && !(c.tags || []).includes(activeTag)) return;
      if (activeLevel !== "all" && (c.prereqLevel || "零基础") !== activeLevel) return;
      if (activeStatus !== "all") {
        const d = Math.min(getDoneCount(c), c.lessons);
        if (activeStatus === "todo" && d > 0) return;
        if (activeStatus === "doing" && !(d > 0 && d < c.lessons)) return;
        if (activeStatus === "done" && !(c.lessons > 0 && d >= c.lessons)) return;
      }
      const m = matchCourse(c, q);
      if (m.matched) filtered.push({ course: c, hits: m.hits });
    });

    const resultMeta = document.getElementById("resultMeta");
    if (resultMeta) resultMeta.textContent = `${filtered.length} 门课程`;
    const inlineResetBtn = document.getElementById("inlineResetBtn");
    if (inlineResetBtn) {
      const hasAnyFilter = activeGroup !== "all" || activeTrack !== "all" || activeTag !== "all" || activeLevel !== "all" || activeStatus !== "all" || activeSort !== "default" || Boolean(q);
      inlineResetBtn.classList.toggle("hidden", !hasAnyFilter);
    }

    if (!filtered.length) {
      if (activeGroup === "favs" && !q && activeLevel === "all" && activeStatus === "all") {
        shelfRoot.innerHTML = `<div class="empty-box">暂无收藏，点击任意课程卡片右上角 ☆ 即可加入收藏。</div>`;
      } else if (q) {
        shelfRoot.innerHTML = `<div class="empty-box">未找到与“<strong>${esc(searchQuery)}</strong>”匹配的课程<div style="margin-top:12px"><button type="button" class="btn btn-ghost" data-reset-filters="1">重置全部筛选</button></div></div>`;
      } else {
        shelfRoot.innerHTML = `<div class="empty-box">当前筛选条件下暂无课程（例如该分类以需先修或进阶深入课为主）<div style="margin-top:12px"><button type="button" class="btn btn-ghost" data-reset-filters="1">重置全部筛选</button></div></div>`;
      }
      return;
    }

    const sortItems = (items) => {
      if (activeSort === "lessons_asc") return items.slice().sort((a, b) => a.course.lessons - b.course.lessons);
      if (activeSort === "illus_desc") return items.slice().sort((a, b) => (b.course.illustrationCount || 0) - (a.course.illustrationCount || 0));
      if (activeSort === "recent") {
        return items.slice().sort((a, b) => {
          const ia = historyList.indexOf(a.course.slug);
          const ib = historyList.indexOf(b.course.slug);
          return (ia === -1 ? 9999 : ia) - (ib === -1 ? 9999 : ib);
        });
      }
      return items;
    };
    const wrap = (items, showOrd) => {
      const ordered = activeSort !== "default" ? sortItems(items) : (showOrd ? sortByTrackOrder(items) : items);
      return `<div class="cards-grid">${ordered.map((x) => renderCard(x.course, x.hits, showOrd && activeSort === "default")).join("")}</div>`;
    };

    if (activeTrack !== "all" || activeTag !== "all" || activeSort !== "default" || activeGroup === "favs" || activeLevel !== "all" || activeStatus !== "all" || q) {
      const singleTrack = activeTrack !== "all" && tracksById.get(activeTrack);
      if (singleTrack) {
        shelfRoot.innerHTML = `<section>
          <div class="section-heading"><h2>${esc(singleTrack.label)}</h2><span>${filtered.length > 1 ? "建议按 ① → ② 顺序学 · " : ""}${filtered.length} 门</span></div>
          ${wrap(filtered, true)}
        </section>`;
      } else {
        shelfRoot.innerHTML = wrap(filtered, false);
      }
      return;
    }

    const byTrack = new Map();
    filtered.forEach((x) => {
      const tid = x.course.track;
      if (!byTrack.has(tid)) byTrack.set(tid, []);
      byTrack.get(tid).push(x);
    });
    const sections = [];
    CATALOG.tracks.forEach((t) => {
      if (activeGroup !== "all" && t.group !== activeGroup) return;
      const items = byTrack.get(t.id);
      if (!items || !items.length) return;
      sections.push(`<section class="shelf-sec">
        <div class="section-heading"><h2>${esc(t.label)}</h2><div class="section-heading-right"><span>${items.length > 1 ? "① → ② 顺序 · " : ""}${items.length} 门</span><button type="button" class="sec-only-btn" data-jump-track="${esc(t.id)}">仅看本类 →</button></div></div>
        ${wrap(items, true)}
      </section>`);
    });
    shelfRoot.innerHTML = sections.join("");
  };

  // Roadmaps (true XMind / MindNode horizontal curved-bezier Mind Map with WCAG AA dual-mode palette)
  const MM_COLORS_LIGHT = ["#0066cc", "#047857", "#a15c00", "#6d28d9", "#be123c", "#0e7490"];
  const MM_COLORS_DARK  = ["#5ea9ff", "#34d399", "#fbbf24", "#c084fc", "#fb7185", "#22d3ee"];
  const getMmPalette = () => document.documentElement.getAttribute("data-theme") === "dark" ? MM_COLORS_DARK : MM_COLORS_LIGHT;
  const drawMindMapLines = () => {
    const MM_COLORS = getMmPalette();
    const isDarkMode = document.documentElement.getAttribute("data-theme") === "dark";
    const doneStroke = isDarkMode ? "#34d399" : "#047857";
    const NS = "http://www.w3.org/2000/svg";
    roadmapRoot.querySelectorAll(".mm-map").forEach((map) => {
      const svg = map.querySelector(".mm-svg");
      if (!svg) return;
      const mRect = map.getBoundingClientRect();
      if (!mRect.width || !mRect.height) return;
      svg.setAttribute("viewBox", `0 0 ${mRect.width} ${mRect.height}`);
      svg.setAttribute("width", String(mRect.width));
      svg.setAttribute("height", String(mRect.height));
      const frag = document.createDocumentFragment();
      const addCurve = (x1, y1, x2, y2, color, width, dashed) => {
        const dx = Math.max(24, (x2 - x1) * 0.52);
        const path = document.createElementNS(NS, "path");
        path.setAttribute("d", `M ${x1.toFixed(1)},${y1.toFixed(1)} C ${(x1 + dx).toFixed(1)},${y1.toFixed(1)} ${(x2 - dx).toFixed(1)},${y2.toFixed(1)} ${x2.toFixed(1)},${y2.toFixed(1)}`);
        path.setAttribute("fill", "none");
        path.setAttribute("stroke", color);
        path.setAttribute("stroke-width", String(width));
        path.setAttribute("stroke-linecap", "round");
        if (dashed) path.setAttribute("stroke-dasharray", "5 4");
        frag.appendChild(path);
      };
      const addDot = (cx, cy, color, r) => {
        const c = document.createElementNS(NS, "circle");
        c.setAttribute("cx", cx.toFixed(1));
        c.setAttribute("cy", cy.toFixed(1));
        c.setAttribute("r", String(r));
        c.setAttribute("fill", color);
        frag.appendChild(c);
      };
      const rootEl = map.querySelector(".mm-root");
      if (!rootEl) return;
      const rRect = rootEl.getBoundingClientRect();
      const rx = rRect.right - mRect.left;
      const ry = rRect.top + rRect.height / 2 - mRect.top;

      const branches = map.querySelectorAll(".mm-branch");
      if (branches.length) {
        branches.forEach((br) => {
          const pill = br.querySelector(".mm-branch-pill");
          if (!pill) return;
          const color = br.dataset.mmColor || MM_COLORS[0];
          const isOpt = br.classList.contains("opt");
          const pRect = pill.getBoundingClientRect();
          const px1 = pRect.left - mRect.left;
          const px2 = pRect.right - mRect.left;
          const py = pRect.top + pRect.height / 2 - mRect.top;
          addCurve(rx, ry, px1, py, color, 2.5, isOpt);
          addDot(px1, py, color, 3);
          br.querySelectorAll(".mm-leaf").forEach((lf) => {
            const lRect = lf.getBoundingClientRect();
            const lx = lRect.left - mRect.left;
            const ly = lRect.bottom - mRect.top - 1;
            const lColor = lf.classList.contains("done") ? doneStroke : color;
            addCurve(px2, py, lx, ly, lColor, 1.8, isOpt);
          });
        });
      } else {
        map.querySelectorAll(".mm-leaf").forEach((lf, idx) => {
          const lRect = lf.getBoundingClientRect();
          const lx = lRect.left - mRect.left;
          const ly = lRect.bottom - mRect.top - 1;
          const lColor = lf.classList.contains("done") ? doneStroke : (lf.dataset.mmColor || MM_COLORS[idx % MM_COLORS.length]);
          addCurve(rx, ry, lx, ly, lColor, 2.1, false);
        });
      }
      svg.replaceChildren(frag);
    });
  };
  let mmResizeTimer = null;
  window.addEventListener("resize", () => {
    if (activeView !== "roadmap") return;
    clearTimeout(mmResizeTimer);
    mmResizeTimer = setTimeout(drawMindMapLines, 80);
  });

  const renderRoadmaps = () => {
    const MM_COLORS = getMmPalette();
    const isDarkMode = document.documentElement.getAttribute("data-theme") === "dark";
    const doneColor = isDarkMode ? "#34d399" : "#047857";
    const jumpHtml = `<nav class="rm-jump-bar" aria-label="按域跳转到思维导图">${DOMAINS.map((d) => {
      const cnt = CATALOG.roadmaps.filter((r) => r.group === d.id).length;
      if (!cnt) return "";
      return `<button type="button" class="rm-jump-pill" data-rm-jump="rm-dom-${esc(d.id)}"><span>${esc(d.label)}</span><b>${cnt}</b></button>`;
    }).join("")}</nav>`;
    roadmapRoot.innerHTML = jumpHtml + DOMAINS.map((d) => {
      const maps = CATALOG.roadmaps.filter((r) => r.group === d.id);
      if (!maps.length) return "";
      const cards = maps.map((r) => {
        const validSteps = r.steps.filter((sl) => coursesBySlug.has(sl));
        const coreCount = Number.isInteger(r.coreCount) && r.coreCount > 0 && r.coreCount < r.steps.length ? r.coreCount : 0;
        const doneCount = validSteps.filter((sl) => {
          const c = coursesBySlug.get(sl);
          return c && c.lessons > 0 && getDoneCount(c) >= c.lessons;
        }).length;
        const pct = validSteps.length ? Math.round((doneCount / validSteps.length) * 100) : 0;

        const renderLeaf = (sl, idx, color, isOpt) => {
          const c = coursesBySlug.get(sl); if (!c) return "";
          const dc = getDoneCount(c);
          const done = c.lessons > 0 && dc >= c.lessons;
          const inProg = !done && dc > 0;
          const lp = c.lessons ? Math.round((dc / c.lessons) * 100) : 0;
          const metaTxt = done ? "✓ 已完" : (inProg ? `${lp}%` : (c.lessons ? `${c.lessons}课` : ""));
          const title = c.shortTitle.replace(/（.*?）/, "");
          const useColor = done ? doneColor : color;
          return `<button type="button" class="mm-leaf ${done ? "done" : ""} ${inProg ? "prog" : ""} ${isOpt ? "opt" : ""}" data-open="${esc(sl)}" data-mm-color="${useColor}" style="--mc:${useColor}" title="${esc(c.shortTitle)}">
            <span class="mm-leaf-idx">${done ? "✓" : String(idx + 1).padStart(2, "0")}</span>
            <span class="mm-leaf-name">${esc(title)}</span>
            ${metaTxt ? `<span class="mm-leaf-meta">${metaTxt}</span>` : ""}
          </button>`;
        };

        // 自动组织思维导图主分支：有必修/选修按阶段分枝；无分层按规模分成 1-3 条彩虹分支
        const branches = [];
        if (coreCount) {
          const coreSteps = r.steps.slice(0, coreCount).filter((sl) => coursesBySlug.has(sl));
          const optSteps = r.steps.slice(coreCount).filter((sl) => coursesBySlug.has(sl));
          if (coreSteps.length > 7) {
            const mid = Math.ceil(coreSteps.length / 2);
            branches.push({ label: "必修 · 基础", steps: coreSteps.slice(0, mid), offset: 0, opt: false });
            branches.push({ label: "必修 · 进阶", steps: coreSteps.slice(mid), offset: mid, opt: false });
          } else if (coreSteps.length) {
            branches.push({ label: "必修主线", steps: coreSteps, offset: 0, opt: false });
          }
          if (optSteps.length > 7) {
            const mid = Math.ceil(optSteps.length / 2);
            branches.push({ label: "选修 · 拓展", steps: optSteps.slice(0, mid), offset: coreSteps.length, opt: true });
            branches.push({ label: "选修 · 深化", steps: optSteps.slice(mid), offset: coreSteps.length + mid, opt: true });
          } else if (optSteps.length) {
            branches.push({ label: "进阶选修", steps: optSteps, offset: coreSteps.length, opt: true });
          }
        } else if (validSteps.length >= 9) {
          const sz = Math.ceil(validSteps.length / 3);
          branches.push({ label: "基础起步", steps: validSteps.slice(0, sz), offset: 0, opt: false });
          branches.push({ label: "核心进阶", steps: validSteps.slice(sz, sz * 2), offset: sz, opt: false });
          branches.push({ label: "实战精通", steps: validSteps.slice(sz * 2), offset: sz * 2, opt: false });
        } else if (validSteps.length >= 5) {
          const mid = Math.ceil(validSteps.length / 2);
          branches.push({ label: "基础入门", steps: validSteps.slice(0, mid), offset: 0, opt: false });
          branches.push({ label: "进阶实战", steps: validSteps.slice(mid), offset: mid, opt: false });
        }

        const rootTitle = r.title.replace(/（.*?）/, "");
        const treeHtml = branches.length
          ? `<div class="mm-branches">${branches.map((br, bi) => {
              const color = MM_COLORS[bi % MM_COLORS.length];
              return `<div class="mm-branch${br.opt ? " opt" : ""}" data-mm-color="${color}" style="--mc:${color}">
                <div class="mm-branch-pill"><span>${esc(br.label)}</span><b>${br.steps.length}</b></div>
                <div class="mm-leaves">${br.steps.map((sl, j) => renderLeaf(sl, br.offset + j, color, br.opt)).join("")}</div>
              </div>`;
            }).join("")}</div>`
          : `<div class="mm-leaves direct">${validSteps.map((sl, i) => renderLeaf(sl, i, MM_COLORS[i % MM_COLORS.length], false)).join("")}</div>`;

        return `<article class="roadmap-card mm-card">
          <div class="mm-canvas">
            <div class="mm-map">
              <svg class="mm-svg" aria-hidden="true"></svg>
              <div class="mm-root-col">
                <div class="mm-root" title="${esc(r.desc)}">
                  <div class="mm-root-title">${esc(rootTitle)}</div>
                  <div class="mm-root-sub">${doneCount}/${validSteps.length} 门 · ${pct}%</div>
                  <div class="mm-root-bar"><i style="width:${pct}%"></i></div>
                </div>
                <p class="mm-root-desc">${esc(r.desc)}</p>
              </div>
              ${treeHtml}
            </div>
          </div>
        </article>`;
      }).join("");
      return `<div class="section-heading roadmap-anchor" id="rm-dom-${esc(d.id)}"><h2>${esc(d.label)}思维导图</h2><span>${maps.length} 张</span></div><div class="roadmap-grid">${cards}</div>`;
    }).join("");
    requestAnimationFrame(drawMindMapLines);
  };

  // Reader
  const orderedSlugs = CATALOG.courses.map((c) => c.slug);
  const populateSelect = () => {
    courseSelect.innerHTML = CATALOG.tracks.map((t) => {
      const opts = (trackSortedCourses.get(t.id) || [])
        .map((c, i) => `<option value="${esc(c.slug)}">${ordGlyph(i + 1)} ${esc(c.shortTitle)}</option>`).join("");
      return `<optgroup label="${esc(t.label)}">${opts}</optgroup>`;
    }).join("");
  };
  const stepCourse = (delta) => {
    if (!currentCourse) return;
    const i = orderedSlugs.indexOf(currentCourse.slug);
    if (i < 0) return;
    openReader(orderedSlugs[(i + delta + orderedSlugs.length) % orderedSlugs.length]);
  };
  document.getElementById("prevCourseBtn").addEventListener("click", () => stepCourse(-1));
  document.getElementById("nextCourseBtn").addEventListener("click", () => stepCourse(1));
  readerFavBtn.addEventListener("click", () => { if (currentCourse) toggleFav(currentCourse.slug); });

  const setDrawerOpen = (open, tab) => {
    if (tab) activeDrawerTab = tab;
    if (open && currentCourse) {
      buildExtrasMenu(currentCourse);
      if (!courseDetailsLoaded) ensureCourseDetails(() => { if (currentCourse) buildExtrasMenu(currentCourse); });
    }
    extrasMenu.classList.toggle("open", open);
    if (extrasBackdrop) extrasBackdrop.classList.toggle("open", open);
  };
  const buildExtrasMenu = (course) => {
    if (drawerTabs) {
      drawerTabs.querySelectorAll("[data-dtab]").forEach((b) => b.classList.toggle("active", b.dataset.dtab === activeDrawerTab));
    }
    const target = drawerBody || extrasMenu;
    if (activeDrawerTab === "master") {
      if (!courseDetailsLoaded) {
        target.innerHTML = `<div class="drawer-sec"><p class="drawer-p">正在加载老师傅实战笔记…</p></div>`;
        ensureCourseDetails(() => { if (currentCourse) buildExtrasMenu(currentCourse); });
        return;
      }
      const mParts = [];
      if (course.masterTips && course.masterTips.length) {
        mParts.push(`<div class="drawer-sec"><div class="drawer-sec-title">一、3 条保命 / 提效绝招</div><ol class="drawer-list">${course.masterTips.map((t) => `<li>${fmtInline(t)}</li>`).join("")}</ol></div>`);
      }
      if (course.masterPitfall) {
        mParts.push(`<div class="drawer-sec"><div class="drawer-sec-title">二、翻车复盘 &amp; 标准救火顺序</div><p class="drawer-p">${fmtInline(course.masterPitfall)}</p></div>`);
      }
      if (course.masterTools && course.masterTools.length) {
        const wf = course.masterWorkflow ? `<p class="drawer-p" style="margin-top:8px"><strong>组合口诀：</strong>${fmtInline(course.masterWorkflow)}</p>` : "";
        mParts.push(`<div class="drawer-sec"><div class="drawer-sec-title">三、随身工具箱与组合口诀</div><ul class="drawer-list">${course.masterTools.map((t) => `<li>${fmtInline(t)}</li>`).join("")}</ul>${wf}</div>`);
      }
      target.innerHTML = mParts.join("") || `<div class="drawer-sec"><p class="drawer-p">暂无内容</p></div>`;
      return;
    }
    const parts = [];
    const prPrefix = (course.prereqLevel || "零基础") === "零基础" ? "顺手看：" : "先学：";
    const prChips = (course.prerequisites || []).map((pr) => `<button type="button" class="drawer-link" data-open="${esc(pr.slug)}">${prPrefix}${esc(pr.label)} →</button>`).join("");
    parts.push(`<div class="drawer-sec">
      <div class="drawer-sec-title">前置基础${course.versionBaseline ? " · " + esc(course.versionBaseline) : ""}</div>
      <p class="drawer-p" style="margin-bottom:${prChips ? "8px" : "0"}">${prereqBadge(course)} ${esc(course.prereqNote || "无需先修基础")}</p>
      ${prChips ? `<div class="drawer-chips">${prChips}</div>` : ""}
    </div>`);
    if (course.officialLinks && course.officialLinks.length) {
      const validLinks = course.officialLinks.filter((lnk) => safeHref(lnk.url) !== "#");
      if (validLinks.length) {
        parts.push(`<div class="drawer-sec"><div class="drawer-sec-title">官网与权威文档</div><div class="drawer-chips">${validLinks.map((lnk) => `<a class="drawer-link" href="${esc(safeHref(lnk.url))}" target="_blank" rel="noopener noreferrer">${esc(lnk.label)} ↗</a>`).join("")}</div></div>`);
      }
    }
    if (course.extras && course.extras.length) {
      const validExtras = course.extras
        .map((ex) => ({ label: ex.label, href: safeLocalHref(ex.href) }))
        .filter((ex) => ex.href);
      const mainSafe = safeLocalHref(course.href);
      if (validExtras.length) {
        parts.push(`<div class="drawer-sec"><div class="drawer-sec-title">配套速查 / 演示页</div><div class="drawer-chips">${mainSafe ? `<button type="button" class="drawer-link" data-load-url="${esc(mainSafe)}">← 返回正课</button>` : ""}${validExtras.map((ex) => `<button type="button" class="drawer-link" data-load-url="${esc(ex.href)}">${esc(ex.label)}</button>`).join("")}</div></div>`);
      }
    }
    if (course.illustrationCount > 0) {
      parts.push(`<div class="drawer-sec"><div class="drawer-sec-title">离线图解资源</div><p class="drawer-p">本课正文底部已内嵌 <strong>${course.illustrationCount} 张</strong> 本地高清 WebP 图解（支持点击放大、深浅色自适应）。</p></div>`);
    }
    if (course.widgets && course.widgets.length) {
      parts.push(`<div class="drawer-sec"><div class="drawer-sec-title">内置离线互动工具</div><ul class="drawer-list">${course.widgets.map((w) => `<li>${esc(w)}</li>`).join("")}</ul></div>`);
    }
    target.innerHTML = parts.join("") || `<div class="drawer-sec"><p class="drawer-p">暂无资料</p></div>`;
  };

  const openReader = (slug, fromHistory) => {
    const course = coursesBySlug.get(slug);
    if (!course) return;
    invalidateDoneCache();
    closeMobileSidebar();
    currentCourse = course;
    courseSelect.value = course.slug;
    openTabLink.href = course.href;
    if (!courseDetailsLoaded) ensureCourseDetails(() => { if (currentCourse === course) buildExtrasMenu(course); });
    buildExtrasMenu(course);
    if (readerPrereqBtn) {
      const lvl = course.prereqLevel || "零基础";
      readerPrereqBtn.textContent = lvl;
      readerPrereqBtn.className = "prereq-badge hide-sm " + prereqClass(lvl);
      readerPrereqBtn.title = "前置基础：" + (course.prereqNote || "无需先修基础") + "（点击展开资料）";
    }
    updateReaderFavUI();
    setDrawerOpen(false);
    readerOverlay.classList.add("open", "loading");
    readerOverlay.classList.remove("focus-mode");
    document.documentElement.classList.add("reading");
    document.body.classList.add("reading");
    readerFrame.src = course.href;
    try { localStorage.setItem(LS_LAST, course.slug); } catch (_) {}
    pushHistory(course.slug);
    if (!fromHistory && location.hash !== `#read=${course.slug}`) {
      try { history.pushState({ read: course.slug }, "", `#read=${course.slug}`); } catch (_) {}
    }
    renderStats(); renderSidebar();
  };
  const closeReader = (fromHistory) => {
    invalidateDoneCache();
    readerOverlay.classList.remove("open", "focus-mode", "loading");
    document.documentElement.classList.remove("reading");
    document.body.classList.remove("reading");
    setDrawerOpen(false);
    readerFrame.src = "about:blank";
    if (!fromHistory && location.hash.startsWith("#read=")) {
      try { history.pushState(null, "", location.pathname + location.search + `#/${activeView}`); } catch (_) {}
    }
    renderStats();
    if (activeView === "shelf") renderShelf();
    else if (activeView === "roadmap") renderRoadmaps();
    else renderToday();
    renderSidebar();
  };
  window.addEventListener("popstate", () => {
    const hm = location.hash.match(/^#read=([a-z0-9-]+)$/);
    if (hm && coursesBySlug.has(hm[1])) openReader(hm[1], true);
    else if (readerOverlay.classList.contains("open")) closeReader(true);
  });

  readerFrame.addEventListener("load", () => {
    readerOverlay.classList.remove("loading");
    if (syncTheme && readerOverlay.classList.contains("open")) applyThemeToIframe(document.documentElement.getAttribute("data-theme") || "light");
    try {
      const idoc = readerFrame.contentDocument;
      if (!idoc) return;
      idoc.addEventListener("keydown", (e) => {
        const tag = idoc.activeElement?.tagName;
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
          e.preventDefault(); closeReader(false); ensureSearchIndex(); searchInput.focus();
        } else if (e.key === "Escape") {
          if (readerOverlay.classList.contains("focus-mode")) readerOverlay.classList.remove("focus-mode");
          else if (extrasMenu.classList.contains("open")) setDrawerOpen(false);
          else if (!["INPUT", "TEXTAREA", "SELECT"].includes(tag)) closeReader(false);
        } else if (!["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
          if (e.key.toLowerCase() === "f") readerOverlay.classList.toggle("focus-mode");
          else if (e.key === "[") stepCourse(-1);
          else if (e.key === "]") stepCourse(1);
        }
      });
    } catch (_) {}
  });
  document.getElementById("backShelfBtn").addEventListener("click", () => closeReader(false));
  courseSelect.addEventListener("change", () => openReader(courseSelect.value));
  document.getElementById("focusBtn").addEventListener("click", () => readerOverlay.classList.add("focus-mode"));
  document.getElementById("focusRestoreBtn").addEventListener("click", () => readerOverlay.classList.remove("focus-mode"));
  extrasBtn.addEventListener("click", (e) => { e.stopPropagation(); setDrawerOpen(!extrasMenu.classList.contains("open"), "info"); });
  if (readerPrereqBtn) readerPrereqBtn.addEventListener("click", (e) => { e.stopPropagation(); setDrawerOpen(true, "info"); });
  if (drawerCloseBtn) drawerCloseBtn.addEventListener("click", () => setDrawerOpen(false));
  if (extrasBackdrop) extrasBackdrop.addEventListener("click", () => setDrawerOpen(false));
  if (drawerTabs) {
    drawerTabs.addEventListener("click", (e) => {
      const tb = e.target.closest("[data-dtab]");
      if (tb && currentCourse) { activeDrawerTab = tb.dataset.dtab; buildExtrasMenu(currentCourse); }
    });
  }
  extrasMenu.addEventListener("click", (e) => {
    const lb = e.target.closest("[data-load-url]");
    if (lb) {
      const targetUrl = safeLocalHref(lb.dataset.loadUrl);
      if (targetUrl) { readerFrame.src = targetUrl; openTabLink.href = targetUrl; }
      setDrawerOpen(false);
    }
  });

  // Delegated clicks & keyboard activation
  document.addEventListener("click", (e) => {
    if (e.target.closest("#tdOnboardClose")) { prefs.onboard = "hide"; savePrefs(); renderToday(); return; }
    if (e.target.closest("#tdObZero")) {
      activeGroup = "all"; activeTrack = "all"; activeTag = "all"; activeLevel = "零基础"; activeStatus = "all";
      setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf(); return;
    }
    if (e.target.closest("#tdObRoute")) { setView("roadmap"); window.scrollTo({ top: 0, behavior: "smooth" }); return; }
    const chk = e.target.closest("[data-td-check]");
    if (chk) { e.stopPropagation(); toggleTodayTask(chk.dataset.tdCheck); return; }
    if (e.target.closest("#tdShuffle")) {
      const c = CATALOG.courses[Math.floor(Math.random() * CATALOG.courses.length)];
      if (c) openReader(c.slug);
      return;
    }
    if (e.target.closest("#tdRoadmapBtn")) { setView("roadmap"); window.scrollTo({ top: 0, behavior: "smooth" }); return; }
    const td = e.target.closest("[data-td-task]");
    if (td) {
      const go = td.dataset.tdOpen;
      if (go) { openReader(go); return; }
      activeGroup = "favs"; activeTrack = "all"; activeLevel = "all"; activeStatus = "all";
      setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf();
      toast("已跳到收藏夹，点卡片右上角 ☆ 收藏/取消");
      return;
    }
    const jt = e.target.closest("[data-jump-track]");
    if (jt) {
      const tid = jt.dataset.jumpTrack;
      activeGroup = "all"; activeTrack = tid; expandedTracks.add(tid);
      setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf(); renderSidebar();
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    const rf = e.target.closest("[data-reset-filters]");
    if (rf) { resetAllFilters(); toast("已重置全部筛选条件"); return; }
    const rmj = e.target.closest("[data-rm-jump]");
    if (rmj) {
      const target = document.getElementById(rmj.dataset.rmJump);
      if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
      return;
    }
    const fav = e.target.closest("[data-fav]");
    if (fav) { e.stopPropagation(); toggleFav(fav.dataset.fav); return; }
    const btn = e.target.closest("[data-open]");
    if (btn) openReader(btn.dataset.open);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Enter" && e.key !== " ") return;
    const el = e.target.closest?.('[role="button"][data-open]');
    if (!el) return;
    e.preventDefault();
    openReader(el.dataset.open);
  });
  const brandHome = document.getElementById("brandHome");
  if (brandHome) brandHome.addEventListener("click", (e) => {
    e.preventDefault();
    activeGroup = "all"; activeTrack = "all"; activeTag = "all"; activeSort = "default"; activeLevel = "all"; activeStatus = "all";
    searchQuery = ""; searchInput.value = ""; searchClear.classList.remove("show");
    if (readerOverlay.classList.contains("open")) closeReader(false);
    setView("today"); renderGroupTabs(); renderTrackChips();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
  window.addEventListener("storage", () => {
    invalidateDoneCache();
    renderStats();
    if (activeView === "shelf") renderShelf();
    else if (activeView === "roadmap") renderRoadmaps();
    else renderToday();
    renderSidebar();
  });

  // View switches
  const setView = (view) => {
    activeView = view;
    const isToday = view === "today";
    const isRoad = view === "roadmap";
    const isShelf = view === "shelf";
    const heroEl = document.getElementById("heroSection");
    const filterEl = document.getElementById("filterPanel");
    if (todayRoot) todayRoot.classList.toggle("hidden", !isToday);
    if (heroEl) heroEl.classList.toggle("hidden", !isShelf || prefs.hero === "hide");
    shelfRoot.classList.toggle("hidden", !isShelf);
    if (filterEl) filterEl.classList.toggle("hidden", !isShelf);
    roadmapRoot.classList.toggle("hidden", !isRoad);
    const bT = document.getElementById("viewTodayBtn");
    const bS = document.getElementById("viewShelfBtn");
    const bR = document.getElementById("viewRoadmapBtn");
    if (bT) bT.classList.toggle("active", isToday);
    if (bS) bS.classList.toggle("active", isShelf);
    if (bR) bR.classList.toggle("active", isRoad);
    if (isToday) renderToday();
    else if (isRoad) renderRoadmaps();
    else renderShelf();
    renderSidebar();
    if (!location.hash.startsWith("#read=")) {
      try { history.replaceState(null, "", location.pathname + location.search + `#/${view}`); } catch (_) {}
    }
  };
  document.getElementById("viewShelfBtn").addEventListener("click", () => setView("shelf"));
  document.getElementById("viewRoadmapBtn").addEventListener("click", () => setView("roadmap"));
  const viewTodayBtn = document.getElementById("viewTodayBtn");
  if (viewTodayBtn) viewTodayBtn.addEventListener("click", () => setView("today"));

  // Search (debounced + lazy-loaded search-index.js)
  let searchTimer = null;
  const onSearch = (immediate) => {
    searchQuery = searchInput.value;
    searchClear.classList.toggle("show", searchQuery.length > 0);
    if (searchQuery.trim()) { ensureSearchIndex(); ensureCourseDetails(); }
    clearTimeout(searchTimer);
    const run = () => { if (activeView !== "shelf") setView("shelf"); else renderShelf(); };
    if (immediate) run(); else searchTimer = setTimeout(run, 120);
  };
  searchInput.addEventListener("focus", () => { ensureSearchIndex(); ensureCourseDetails(); });
  searchInput.addEventListener("input", () => onSearch(false));
  searchClear.addEventListener("click", () => { searchInput.value = ""; onSearch(true); searchInput.focus(); });

  // v6.0 全部分类默认内联展开（点击不弹框，直接切回全部并定位筛选区）/ 快捷键速查 / 回到顶部
  const shortcutModal = document.getElementById("shortcutModal");
  const backTopBtn = document.getElementById("backTopBtn");
  const showAllCategoriesInline = () => {
    activeGroup = "all";
    activeTrack = "all";
    if (activeView !== "shelf") setView("shelf");
    renderGroupTabs(); renderTrackChips(); renderShelf(); renderSidebar();
    const fp = document.getElementById("filterPanel");
    if (fp) fp.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  const openShortcuts = () => { if (shortcutModal) shortcutModal.classList.add("open"); };
  const closeShortcutBtn = document.getElementById("closeShortcutBtn");
  if (closeShortcutBtn) closeShortcutBtn.addEventListener("click", () => shortcutModal.classList.remove("open"));
  if (shortcutModal) shortcutModal.addEventListener("click", (e) => { if (e.target === shortcutModal) shortcutModal.classList.remove("open"); });

  if (backTopBtn) {
    let btTick = false;
    window.addEventListener("scroll", () => {
      if (btTick) return;
      btTick = true;
      requestAnimationFrame(() => {
        backTopBtn.classList.toggle("show", window.scrollY > 420);
        btTick = false;
      });
    }, { passive: true });
    backTopBtn.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
  }

  // Keyboard shortcuts
  document.addEventListener("keydown", (e) => {
    const tag = document.activeElement?.tagName;
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault(); if (readerOverlay.classList.contains("open")) closeReader(); ensureSearchIndex(); searchInput.focus();
    } else if (e.key === "/" && !readerOverlay.classList.contains("open") && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
      e.preventDefault(); ensureSearchIndex(); searchInput.focus();
    } else if (e.key.toLowerCase() === "g" && !e.ctrlKey && !e.metaKey && !e.altKey && !readerOverlay.classList.contains("open") && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
      e.preventDefault(); showAllCategoriesInline();
    } else if (e.key === "?" && !readerOverlay.classList.contains("open") && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
      e.preventDefault(); openShortcuts();
    } else if (e.key === "Escape") {
      if (confirmModal && confirmModal.classList.contains("open")) closeConfirm();
      else if (shortcutModal && shortcutModal.classList.contains("open")) shortcutModal.classList.remove("open");
      else if (settingsModal.classList.contains("open")) closeSettings();
      else if (backupModal.classList.contains("open")) backupModal.classList.remove("open");
      else if (readerOverlay.classList.contains("focus-mode")) readerOverlay.classList.remove("focus-mode");
      else if (extrasMenu.classList.contains("open")) setDrawerOpen(false);
      else if (readerOverlay.classList.contains("open")) closeReader(false);
      else if (document.activeElement === searchInput && searchInput.value) { searchInput.value = ""; onSearch(true); }
    } else if (readerOverlay.classList.contains("open") && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
      if (e.key.toLowerCase() === "f") readerOverlay.classList.toggle("focus-mode");
      else if (e.key === "[") stepCourse(-1);
      else if (e.key === "]") stepCourse(1);
    }
  });

  // Backup / Restore
  document.getElementById("backupBtn").addEventListener("click", () => backupModal.classList.add("open"));
  document.getElementById("closeModalBtn").addEventListener("click", () => backupModal.classList.remove("open"));
  backupModal.addEventListener("click", (e) => { if (e.target === backupModal) backupModal.classList.remove("open"); });

  document.getElementById("exportAllBtn").addEventListener("click", () => {
    const keys = [LS_PREFS, LS_LAST, LS_HISTORY, LS_SYNC_THEME, LS_FAVS, LS_DAYS, LS_TODAY];
    CATALOG.courses.forEach((c) => (c.allKeys || []).forEach((k) => { if (!keys.includes(k)) keys.push(k); }));
    const data = {}; let count = 0;
    keys.forEach((k) => { try { const v = localStorage.getItem(k); if (v !== null) { data[k] = v; count++; } } catch (_) {} });
    const payload = { app: "ZeroToJobHub", exportedAt: new Date().toISOString(), keysCount: count, storage: data };
    const a = document.createElement("a");
    const url = URL.createObjectURL(new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" }));
    a.href = url; a.download = `ZeroToJobHub_backup_${new Date().toISOString().slice(0, 10)}.json`; a.click();
    URL.revokeObjectURL(url); toast(`已导出 ${count} 项记录与设置`);
  });

  const importInput = document.getElementById("importAllFile");
  document.getElementById("importAllBtn").addEventListener("click", () => importInput.click());
  importInput.addEventListener("change", (e) => {
    const f = e.target.files?.[0]; if (!f) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const obj = JSON.parse(String(reader.result || "{}"));
        const store = obj && obj.app === "ZeroToJobHub" && obj.storage ? obj.storage : null;
        if (!store || typeof store !== "object") throw new Error("格式无效");
        const allowed = new Set([LS_PREFS, LS_LAST, LS_HISTORY, LS_SYNC_THEME, LS_FAVS, LS_DAYS, LS_TODAY]);
        CATALOG.courses.forEach((c) => (c.allKeys || []).forEach((k) => allowed.add(k)));
        let n = 0;
        Object.entries(store).forEach(([k, v]) => { if (allowed.has(k) && typeof v === "string") { try { localStorage.setItem(k, v); n++; } catch (_) {} } });
        invalidateDoneCache();
        try {
          prefs = sanitizePrefs(JSON.parse(localStorage.getItem(LS_PREFS) || "null"));
          const fa = JSON.parse(localStorage.getItem(LS_FAVS) || "[]");
          if (Array.isArray(fa)) favSet = new Set(fa.filter((x) => typeof x === "string"));
          const hi = JSON.parse(localStorage.getItem(LS_HISTORY) || "[]");
          if (Array.isArray(hi)) historyList = hi.filter((x) => typeof x === "string");
          syncTheme = localStorage.getItem(LS_SYNC_THEME) !== "0";
          updateSyncBtnUI();
        } catch (_) {}
        applyPrefs(false); renderStats(); renderGroupTabs(); renderTrackChips(); setView(activeView); renderSidebar();
        backupModal.classList.remove("open"); toast(`已恢复 ${n} 项记录`);
      } catch (_) { toast("导入失败：请选择 ZeroToJobHub 导出的全库备份 JSON。"); }
    };
    reader.readAsText(f); e.target.value = "";
  });

  // 设置面板里的备份 / 清空本机记录
  const openBackupModal = () => backupModal.classList.add("open");
  const settingsBackupBtn = document.getElementById("settingsBackupBtn");
  if (settingsBackupBtn) settingsBackupBtn.addEventListener("click", () => { closeSettings(); openBackupModal(); });
  const settingsResetBtn = document.getElementById("settingsResetBtn");
  if (settingsResetBtn) settingsResetBtn.addEventListener("click", () => {
    showConfirm(
      "清除本机进度",
      "确定清除本机的学习进度、收藏与阅读记录吗？此操作不可撤销，建议先导出备份。",
      () => {
        const keys = [LS_PREFS, LS_LAST, LS_HISTORY, LS_FAVS, LS_DAYS, LS_TODAY, LS_SYNC_THEME];
        CATALOG.courses.forEach((c) => (c.allKeys || []).forEach((k) => keys.push(k)));
        try { keys.filter(Boolean).forEach((k) => localStorage.removeItem(k)); } catch (_) {}
        invalidateDoneCache();
        prefs = { ...DEFAULT_PREFS };
        favSet = new Set(); historyList = []; syncTheme = true;
        activeGroup = "all"; activeTrack = "all"; activeTag = "all"; activeSort = "default"; activeLevel = "all"; activeStatus = "all";
        searchQuery = ""; searchInput.value = ""; searchClear.classList.remove("show");
        applyPrefs(false); updateSyncBtnUI();
        renderStats(); renderGroupTabs(); renderTrackChips(); setView(activeView); renderSidebar();
        closeSettings(); toast("已清除本机记录与外观设置");
      }
    );
  });

  // Sidebar
  const appShell = document.getElementById("appShell");
  const sidebarQuick = document.getElementById("sidebarQuick");
  const sidebarNav = document.getElementById("sidebarNav");
  const sidebarFilterInput = document.getElementById("sidebarFilterInput");
  const sidebarBackdrop = document.getElementById("sidebarBackdrop");
  const expandedTracks = new Set(["cat-start-office", "cat-frontend", "cat-ai-app"]);
  let sbFilter = "";
  const isMobile = () => window.innerWidth <= 960;
  if ((() => { try { return localStorage.getItem(LS_SIDEBAR_COLLAPSED) === "1"; } catch (_) { return false; } })() && !isMobile()) {
    appShell.classList.add("sidebar-collapsed");
  }
  const closeMobileSidebar = () => appShell.classList.remove("mobile-sidebar-open");
  document.getElementById("sidebarToggleBtn").addEventListener("click", () => {
    if (isMobile()) appShell.classList.toggle("mobile-sidebar-open");
    else { const c = appShell.classList.toggle("sidebar-collapsed"); try { localStorage.setItem(LS_SIDEBAR_COLLAPSED, c ? "1" : "0"); } catch (_) {} }
  });
  document.getElementById("sidebarCloseBtn").addEventListener("click", () => {
    if (isMobile()) closeMobileSidebar();
    else { appShell.classList.add("sidebar-collapsed"); try { localStorage.setItem(LS_SIDEBAR_COLLAPSED, "1"); } catch (_) {} }
  });
  sidebarBackdrop.addEventListener("click", closeMobileSidebar);
  document.getElementById("sbExpandAllBtn").addEventListener("click", () => { CATALOG.tracks.forEach((t) => expandedTracks.add(t.id)); renderSidebar(); });
  document.getElementById("sbCollapseAllBtn").addEventListener("click", () => { expandedTracks.clear(); renderSidebar(); });

  const renderSidebar = () => {
    sidebarQuick.innerHTML = [
      `<button type="button" class="sb-quick ${activeView === "shelf" && activeGroup === "all" && activeTrack === "all" && activeTag === "all" ? "active" : ""}" data-sb-mode="all"><span>全部</span><span class="sb-cnt">${CATALOG.courses.length}</span></button>`,
      `<button type="button" class="sb-quick ${activeView === "shelf" && activeGroup === "favs" ? "active" : ""}" data-sb-mode="favs"><span>★ 收藏</span><span class="sb-cnt">${favSet.size}</span></button>`,
      `<button type="button" class="sb-quick ${activeView === "roadmap" ? "active" : ""}" data-sb-mode="roadmap"><span>学习路线</span><span class="sb-cnt">${(CATALOG.roadmaps || []).length}</span></button>`,
    ].join("");
    const q = sbFilter.trim().toLowerCase();
    // Strictly single-level categories with non-clickable horizontal divider headers (NO parent accordion!)
    let lastGroup = "";
    sidebarNav.innerHTML = CATALOG.tracks.map((t) => {
      const allIn = trackSortedCourses.get(t.id) || [];
      const matched = q ? allIn.filter((c) => (sidebarTextCache.get(c.slug) || "").indexOf(q) !== -1) : allIn;
      if (q && !matched.length) return "";
      const exp = q ? true : expandedTracks.has(t.id);
      const dom = domainsById.get(t.group);
      const dotColor = dom?.accent || "#5b6cf5";
      let sepHtml = "";
      if (t.group !== lastGroup) {
        const gLabel = dom?.label || t.group;
        sepHtml = `<div class="sb-group-sep" role="separator"><span>${esc(gLabel)}</span></div>`;
        lastGroup = t.group;
      }
      const itemsHtml = matched.map((c) => {
        const done = Math.min(getDoneCount(c), c.lessons);
        return `<button type="button" class="sb-course ${currentCourse && currentCourse.slug === c.slug ? "active" : ""}" data-sb-open="${esc(c.slug)}">
          <span class="sb-course-title">${ordBadge(c, true)}${esc(c.shortTitle.replace(/（.*?）/, ""))}</span>
          <span class="sb-marks">${favSet.has(c.slug) ? '<span class="sb-star">★</span>' : ""}${done > 0 ? '<span class="sb-done-dot"></span>' : ""}</span>
        </button>`;
      }).join("");
      return `${sepHtml}<div class="sb-track ${exp ? "expanded" : ""}">
        <button type="button" class="sb-track-head ${activeView === "shelf" && activeGroup !== "favs" && activeTrack === t.id ? "active" : ""}" data-sb-track="${esc(t.id)}">
          <span class="sb-track-left"><span class="sb-caret">▸</span><span class="sb-domain-dot" style="background:${esc(dotColor)}"></span><span class="sb-track-name">${esc(t.short)}</span></span>
          <span class="sb-cnt">${allIn.length}</span>
        </button>
        <div class="sb-track-list">${itemsHtml}</div>
      </div>`;
    }).join("");
  };

  sidebarQuick.addEventListener("click", (e) => {
    const b = e.target.closest("[data-sb-mode]"); if (!b) return;
    if (b.dataset.sbMode === "roadmap") setView("roadmap");
    else {
      activeGroup = b.dataset.sbMode === "favs" ? "favs" : "all";
      activeTrack = "all";
      if (b.dataset.sbMode === "all") { activeTag = "all"; activeSort = "default"; activeLevel = "all"; activeStatus = "all"; }
      setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf();
    }
    renderSidebar(); closeMobileSidebar(); window.scrollTo({ top: 0, behavior: "smooth" });
  });
  sidebarNav.addEventListener("click", (e) => {
    const cb = e.target.closest("[data-sb-open]");
    if (cb) { closeMobileSidebar(); openReader(cb.dataset.sbOpen); return; }
    const tb = e.target.closest("[data-sb-track]");
    if (tb) {
      const tid = tb.dataset.sbTrack;
      if (e.target.closest(".sb-caret") || (activeTrack === tid && activeGroup !== "favs" && activeView === "shelf")) {
        if (expandedTracks.has(tid)) expandedTracks.delete(tid); else expandedTracks.add(tid);
      } else {
        expandedTracks.add(tid);
        activeGroup = "all"; activeTrack = tid;
        setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf(); window.scrollTo({ top: 0, behavior: "smooth" });
      }
      renderSidebar();
    }
  });
  let sbFilterTimer = null;
  sidebarFilterInput.addEventListener("input", () => {
    sbFilter = sidebarFilterInput.value;
    clearTimeout(sbFilterTimer);
    sbFilterTimer = setTimeout(renderSidebar, 80);
  });

  // Init
  populateSelect();
  applyPrefs(false);
  renderStats();
  renderGroupTabs();
  renderTrackChips();
  renderSidebar();

  const initialView = (() => {
    const m = location.hash.match(/^#\/(today|shelf|roadmap)$/);
    if (m) return m[1];
    return "today";
  })();
  setView(initialView);
  window.addEventListener("hashchange", () => {
    if (location.hash.startsWith("#read=")) return;
    const m = location.hash.match(/^#\/(today|shelf|roadmap)$/);
    if (m && m[1] !== activeView) setView(m[1]);
  });

  const m = location.hash.match(/^#read=([a-z0-9-]+)$/);
  if (m && coursesBySlug.has(m[1])) openReader(m[1], true);
})();
