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
  const groupCover = (c) => `assets/covers/${COVER_BY_GROUP[c.group] || "cover-dev"}.jpg`;
  const courseCover = (c) => `assets/covers/by-course/cover-${c.slug}.jpg`;
  const coverUrl = (c) => courseCover(c);

  const THEMES = [
    { id: "h", name: "暗夜竞技场", tag: "夜间", mode: "dark", meta: "#0c1018", accent: "#7c93ff", bg: "linear-gradient(135deg,#141a34,#0c1018 55%,#1b2340)", img: "covers/bg-anime-night.jpg" },
    { id: "g", name: "动漫清新", tag: "日间", mode: "light", meta: "#eef3fd", accent: "#5b6cf5", bg: "linear-gradient(135deg,#dfeaff,#eef3fd 50%,#ffe6ef)", img: "covers/bg-anime-day.jpg" },
    { id: "e", name: "极光液态玻璃", tag: "夜间", mode: "dark", meta: "#080c16", accent: "#6ee7d7", bg: "linear-gradient(135deg,#241f5c,#080c16 55%,#0f4c5c)", img: "covers/bg-anime-night.jpg" },
    { id: "f", name: "曜石工作台", tag: "夜间", mode: "dark", meta: "#0b0e14", accent: "#8f7cf8", bg: "linear-gradient(135deg,#0b0e14 50%,#2c2560)", img: "covers/bg-anime-night.jpg" },
    { id: "a", name: "极简云白", tag: "日间", mode: "light", meta: "#f7f8fb", accent: "#7f8aa3", img: "covers/bg-anime-day.jpg", thumbVeil: [0.6, 0.88], bg: "linear-gradient(135deg,#ffffff 55%,#c9d6ea)" },
    { id: "b", name: "护眼浅绿", tag: "日间", mode: "light", meta: "#eff5f1", accent: "#4fae8a", bg: "linear-gradient(135deg,#e8f5ee,#eff5f1 55%,#cfe6d8)", img: "covers/bg-anime-day.jpg" },
    { id: "c", name: "清爽暖白", tag: "日间", mode: "light", meta: "#faf9f6", accent: "#d9a86a", bg: "linear-gradient(135deg,#fffdf8,#faf9f6 55%,#e8dcc9)", img: "covers/bg-anime-day.jpg" },
    { id: "d", name: "柔和暗夜", tag: "夜间", mode: "dark", meta: "#10141d", accent: "#6f8cd8", bg: "linear-gradient(135deg,#10141d 55%,#31518f)", img: "covers/bg-anime-night.jpg" },
  ];
  const themesById = new Map(THEMES.map((t) => [t.id, t]));

  const DEFAULT_PREFS = {
    uiTheme: "g",
    lastLight: "g",
    lastDark: "h",
    layout: "grid",   // "grid" | "split" | "spines" | "list"
    font: "sans",     // "sans" | "serif"
    size: "normal",   // "normal" | "large"
    density: "clean", // "clean" | "full"
    hero: "show",     // "show" | "hide"
    scene: "strong",  // "strong" | "soft" | "off" —— 场景背景强度
  };

  const sanitizePrefs = (obj) => {
    const out = { ...DEFAULT_PREFS };
    if (obj && typeof obj === "object") {
      if (themesById.has(obj.uiTheme)) out.uiTheme = obj.uiTheme;
      if (themesById.has(obj.lastLight)) out.lastLight = obj.lastLight;
      if (themesById.has(obj.lastDark)) out.lastDark = obj.lastDark;
      if (["grid", "split", "spines", "list"].includes(obj.layout)) out.layout = obj.layout;
      if (["sans", "serif"].includes(obj.font)) out.font = obj.font;
      if (["normal", "large"].includes(obj.size)) out.size = obj.size;
      if (["clean", "full"].includes(obj.density)) out.density = obj.density;
      if (["show", "hide"].includes(obj.hero)) out.hero = obj.hero;
      if (["strong", "soft", "off"].includes(obj.scene)) out.scene = obj.scene;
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
      const ra = LEVEL_RANK[ca?.prereqLevel || "零基础"] ?? 1;
      const rb = LEVEL_RANK[cb?.prereqLevel || "零基础"] ?? 1;
      if (ra !== rb) return ra - rb;
      return CATALOG.courses.indexOf(ca) - CATALOG.courses.indexOf(cb);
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
    SEARCH_INDEX.forEach((x) => {
      indexBySlug.set(x.slug, x.titles || []);
      termsBySlug.set(x.slug, x.terms || "");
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
    sc.src = "data/search-index.js";
    sc.async = true;
    sc.onload = () => {
      hydrateSearchIndex(window.HUB_SEARCH_INDEX || []);
      if (searchQuery.trim() && activeView === "shelf") renderShelf();
      if (cb) cb();
    };
    sc.onerror = () => { searchIndexLoading = false; };
    document.body.appendChild(sc);
  };

  const ICONS = {
    "start-basics": '<circle cx="12" cy="12" r="9"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
    "start-growth": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    "dev-sys-lang": '<rect x="4" y="4" width="16" height="16" rx="2"/><polyline points="9 9 7 12 9 15"/><polyline points="15 9 17 12 15 15"/>',
    "dev-app-lang": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
    "dev-java": '<path d="M17 8h1a4 4 0 1 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z"/>',
    "dev-java-web": '<rect x="2" y="4" width="20" height="7" rx="1.5"/><rect x="2" y="13" width="20" height="7" rx="1.5"/><path d="M6 7.5h.01M6 16.5h.01"/>',
    "dev-web-base": '<rect x="3" y="4" width="18" height="16" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/>',
    "dev-web-fw": '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "dev-api-edge": '<path d="M8 9l3 3-3 3"/><line x1="13" y1="15" x2="16" y2="15"/><rect x="3" y="4" width="18" height="16" rx="2"/>',
    "dev-backend-arch": '<path d="M12 2l7 4v6c0 5-3.5 8.5-7 10-3.5-1.5-7-5-7-10V6l7-4z"/><path d="M9 12l2 2 4-4"/>',
    "dev-distributed-perf": '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
    "dev-db-sql": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>',
    "dev-db-nosql": '<path d="M12 2l9 5-9 5-9-5 9-5z"/><path d="M3 12l9 5 9-5"/><path d="M3 17l9 5 9-5"/>',
    "dev-db-mq": '<path d="M4 6h16M4 12h16M4 18h10"/><circle cx="19" cy="18" r="2"/>',
    "dev-linux-ops": '<rect x="2" y="3" width="20" height="7" rx="1"/><rect x="2" y="14" width="20" height="7" rx="1"/><line x1="6" y1="6.5" x2="6.01" y2="6.5"/><line x1="6" y1="17.5" x2="6.01" y2="17.5"/>',
    "dev-k8s-sec": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "dev-reverse-sec": '<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M7 9h2M11 9h2M15 9h2M7 13h4M13 13h4"/><path d="M8 21h8M12 18v3"/>',
    "dev-dfir-crypto": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/><circle cx="12" cy="16" r="1.3"/>',
    "dev-tools": '<circle cx="6" cy="6" r="3"/><circle cx="18" cy="18" r="3"/><path d="M8.6 8.6L15.4 15.4"/><circle cx="18" cy="6" r="3"/><path d="M18 9v6"/>',
    "dev-qa-career": '<path d="M9 3h6v4l4 8a2 2 0 0 1-1.8 3H6.8A2 2 0 0 1 5 15l4-8z"/>',
    "dev-algo-os": '<circle cx="12" cy="5" r="2.5"/><circle cx="6" cy="18" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M10.8 7.2L7.2 15.8M13.2 7.2l3.6 8.6M8.5 18h7"/>',
    "dev-design-comp": '<polygon points="12 2 22 8.5 22 15.5 12 22 2 15.5 2 8.5 12 2"/><line x1="12" y1="22" x2="12" y2="15.5"/>',
    "dev-product": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "mob-android": '<rect x="6" y="2" width="12" height="20" rx="2.5"/><line x1="12" y1="18" x2="12.01" y2="18"/>',
    "mob-ios-cross": '<rect x="3" y="4" width="10" height="16" rx="2"/><rect x="15" y="7" width="6" height="13" rx="1.5"/>',
    "mob-wireless-av": '<path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><circle cx="12" cy="20" r="1"/>',
    "gfx-3d-xr": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><path d="M2 7v10l10 5 10-5V7"/><line x1="12" y1="12" x2="12" y2="22"/>',
    "game-dev": '<rect x="2" y="6" width="20" height="12" rx="4"/><line x1="6" y1="12" x2="10" y2="12"/><line x1="8" y1="10" x2="8" y2="14"/>',
    "ai-agent-app": '<path d="M12 3l1.9 4.9L19 10l-5.1 2.1L12 17l-1.9-4.9L5 10l5.1-2.1z"/>',
    "ai-dl-llm": '<circle cx="6" cy="6" r="2.2"/><circle cx="6" cy="18" r="2.2"/><circle cx="18" cy="12" r="2.2"/><path d="M8 7l8 4M8 17l8-4M6 8.2v7.6"/>',
    "ai-multimodal": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="8.5" cy="10.5" r="1.5"/><path d="m21 15-5-5L5 19"/>',
    "data-ml": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
    "hw-chip-iot": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    "hw-robot-drone": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9L17 7M7 17l-2.1 2.1"/>',
    "hw-auto-ind": '<path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>',
    "hw-mold-elec-mfg": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    "sci-web3": '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
    "biz-ecom": '<circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.7 13.4a2 2 0 0 0 2 1.6h9.7a2 2 0 0 0 2-1.6L23 6H6"/>',
    "biz-crossborder": '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "biz-media": '<rect x="2" y="6" width="15" height="12" rx="2"/><polygon points="22 8 17 12 22 16 22 8"/>',
    "biz-adobe-editing": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "life-fin-law": '<circle cx="12" cy="12" r="9"/><path d="M12 7v10M9 10h6M9 14h6"/>',
    "fin-macro-invest": '<polyline points="3 17 9 11 13 15 21 7"/><polyline points="15 7 21 7 21 13"/>',
    "life-image": '<path d="M12 3a3 3 0 0 1 3 3c0 1.4-1.2 2-3 3l-8 5.5A1 1 0 0 0 4.6 16h14.8a1 1 0 0 0 .6-1.8L12 9"/>',
    "life-sports": '<polyline points="22 12 18 12 15 20 9 4 6 12 2 12"/>',
    "life-health-rehab": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.6l-1-1a5.5 5.5 0 0 0-7.8 7.8l1 1L12 21l7.8-7.6 1-1a5.5 5.5 0 0 0 0-7.8z"/>',
    "life-music-vocal": '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/>',
    "life-instruments": '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    "life-board-cards": '<rect x="3" y="4" width="12" height="16" rx="2"/><rect x="9" y="2" width="12" height="16" rx="2"/><path d="M15 7v6M12 10h6"/>',
  };
  const svgIcon = (trackId) =>
    `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${ICONS[trackId] || '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>'}</svg>`;

  let activeView = "shelf";
  let activeGroup = "all";
  let activeTrack = "all";
  let activeLevel = "all";
  let activeStatus = "all";
  let expandAllTracks = false;
  let activeDrawerTab = "info";
  let searchQuery = "";
  let currentCourse = null;
  let splitSelectedSlug = null;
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
  const spineTip = document.getElementById("spineTip");
  const toastEl = document.getElementById("toast");
  const todayRoot = document.getElementById("todayRoot");

  const esc = (s) =>
    String(s ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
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

    // Sync view switch & settings modal active states
    document.querySelectorAll(".view-btn").forEach((b) => b.classList.toggle("active", b.dataset.layout === prefs.layout));
    document.querySelectorAll("[data-set-theme]").forEach((b) => b.classList.toggle("active", b.dataset.setTheme === prefs.uiTheme));
    document.querySelectorAll("[data-set-layout]").forEach((b) => b.classList.toggle("active", b.dataset.setLayout === prefs.layout));
    document.querySelectorAll("[data-set-font]").forEach((b) => b.classList.toggle("active", b.dataset.setFont === prefs.font));
    document.querySelectorAll("[data-set-size]").forEach((b) => b.classList.toggle("active", b.dataset.setSize === prefs.size));
    document.querySelectorAll("[data-set-density]").forEach((b) => b.classList.toggle("active", b.dataset.setDensity === prefs.density));
    document.querySelectorAll("[data-set-hero]").forEach((b) => b.classList.toggle("active", b.dataset.setHero === prefs.hero));
    document.querySelectorAll("[data-set-scene]").forEach((b) => b.classList.toggle("active", b.dataset.setScene === prefs.scene));

    if (syncTheme && readerOverlay.classList.contains("open")) applyThemeToIframe(t.mode);
    savePrefs();
    if (reRenderShelf && activeView === "shelf") renderShelf();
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
  document.getElementById("footerSettingsBtn").addEventListener("click", openSettings);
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
    const lb = e.target.closest("[data-set-layout]");
    if (lb) { prefs.layout = lb.dataset.setLayout; applyPrefs(true); return; }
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

  // Sync theme into iframe
  const applyThemeToIframe = (mode) => {
    if (!currentCourse) return;
    try {
      const doc = readerFrame.contentDocument;
      if (!doc || !doc.documentElement) return;
      const adapter = currentCourse.themeAdapter || "data-theme";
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

  // Progress reader
  const getDoneCount = (course) => {
    if (!course.doneKey) return 0;
    try {
      const raw = localStorage.getItem(course.doneKey);
      if (!raw) return 0;
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed)) return parsed.length;
      if (parsed && typeof parsed === "object") {
        const target = course.isStateObj && parsed.done ? parsed.done : parsed;
        if (Array.isArray(target)) return target.length;
        if (target && typeof target === "object") return Object.values(target).filter(Boolean).length;
      }
    } catch (_) {}
    return 0;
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

  const countByDomain = (did) => CATALOG.courses.filter((c) => c.group === did).length;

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

    const lastSlug = (() => { try { return localStorage.getItem(LS_LAST); } catch (_) { return null; } })();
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

    const lastSlug = (() => { try { return localStorage.getItem(LS_LAST); } catch (_) { return null; } })();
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

    todayRoot.innerHTML = `
      <div class="td-greet">
        <div class="td-hello">
          <h1>${greeting()}，<em>${dateText()}</em></h1>
          <p>${lastSlug ? "上次停在《" + esc(cont.shortTitle.replace(/（.*?）/, "")) + "》" : "从零基础第一课开始就行"}
            <span class="td-dot"></span>连续 ${streakDays()} 天
            <span class="td-dot"></span>总进度 ${globalPct}%</p>
        </div>
        <div class="td-greet-actions">
          <button type="button" class="btn btn-accent" data-open="${esc(cont.slug)}">${contDone > 0 ? "继续学习" : "开始学习"} →</button>
          <button type="button" class="btn btn-ghost" id="tdShuffle">换一门</button>
        </div>
      </div>

      <div class="td-strip">
        <div class="td-chip"><span class="td-chip-ico">🔥</span><div><b>${streakDays()}</b><span>连续学习天数</span></div></div>
        <div class="td-chip"><span class="td-chip-ico">◎</span><div><b>${globalPct}%</b><span>总进度 · ${doneTotal.toLocaleString()} / ${s.totalLessons.toLocaleString()} 节</span></div></div>
        <div class="td-chip"><span class="td-chip-ico">✓</span><div><b>${finished}</b><span>门课已学完</span></div></div>
        <div class="td-chip"><span class="td-chip-ico">★</span><div><b>${favSet.size}</b><span>门已收藏</span></div></div>
      </div>

      <div class="td-grid">
        <article class="td-card td-main">
          <div class="td-card-head">
            <span class="td-kicker">继续学习</span>
            <span class="td-badge">${esc(tracksById.get(cont.track)?.short || "课程")}</span>
          </div>
          <div class="td-main-body">
            <div>
              <h2>${esc(cont.shortTitle.replace(/（.*?）/, ""))}</h2>
              <p class="td-meta">
                <span>${esc(cont.prereqLevel || "零基础")}</span><span class="td-dot"></span>
                <span>${contDone} / ${cont.lessons} 课</span><span class="td-dot"></span>
                <span>${esc(cont.summary || "").slice(0, 42)}…</span>
              </p>
              <div class="td-progress">
                <div class="card-prog-bar"><div class="card-prog-fill" style="width:${contPct}%;background:${esc(cont.accent)}"></div></div>
                <span style="font-size:12px;color:var(--muted);white-space:nowrap">${contPct}%</span>
              </div>
              <div class="td-main-actions">
                <button type="button" class="btn btn-accent" data-open="${esc(cont.slug)}">${contDone > 0 ? "接着上次读" : "开始第 1 课"} →</button>
                <button type="button" class="btn btn-ghost" data-fav="${esc(cont.slug)}">${favSet.has(cont.slug) ? "★ 已收藏" : "☆ 收藏"}</button>
              </div>
            </div>
            <div class="td-cover-wrap">
              <img src="${coverUrl(cont)}" onerror="this.onerror=null;this.src='${groupCover(cont)}'" alt="${esc(cont.shortTitle)} 课程封面">
            </div>
          </div>
        </article>

        <article class="td-card td-side">
          <div class="td-card-head">
            <span class="td-kicker">今日任务</span>
            <span class="td-badge">${doneTasks.length} / ${tasks.length}</span>
          </div>
          <div class="td-tasks">${tasksHtml}</div>
          <div class="td-heat" aria-label="近 28 天学习记录">${heatHtml}</div>
        </article>

        <article class="td-card td-mini td-reco">
          <div class="td-card-head"><h3>推荐下一门</h3><span class="td-badge">${esc(rec.prereqLevel || "零基础")}</span></div>
          <div class="td-reco-thumb" data-open="${esc(rec.slug)}" role="button" tabindex="0" aria-label="打开 ${esc(rec.shortTitle)}">
            <img src="${coverUrl(rec)}" onerror="this.onerror=null;this.src='${groupCover(rec)}'" alt="${esc(rec.shortTitle)} 课程封面">
            <span class="td-reco-tag">${esc(tracksById.get(rec.track)?.short || "课程")}</span>
          </div>
          <div class="td-reco-info">
            <h4>${esc(rec.shortTitle.replace(/（.*?）/, ""))}</h4>
            <p>${rec.lessons} 课 · ${esc((rec.summary || "").slice(0, 40))}…</p>
          </div>
          <div class="td-reco-foot">
            <button type="button" class="btn btn-accent" data-open="${esc(rec.slug)}">打开这门课 →</button>
            <span class="set-hint">排在你当前课程之后</span>
          </div>
        </article>

        <article class="td-card td-mini">
          <div class="td-card-head"><h3>路线进度</h3><span class="td-badge">${rmDone} / ${rmSteps.length}</span></div>
          <div class="td-mini-list">${rmStepsHtml || '<div class="set-hint">还没有路线数据。</div>'}</div>
          ${rm ? `<button type="button" class="td-road-cta" id="tdRoadmapBtn" title="看完整路线：${esc(rm.title)}"><span>看完整路线</span><span class="td-road-cta-sub">${esc(rm.title)}</span></button>` : ""}
        </article>

        <article class="td-card td-mini">
          <div class="td-card-head"><h3>最近阅读</h3><span class="td-badge">${historyList.length}</span></div>
          <div class="td-mini-list">${recentRows || '<div class="set-hint">还没有阅读记录，先打开一门课试试。</div>'}</div>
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
    activeGroup = "all"; activeTrack = "all"; activeLevel = "all"; activeStatus = "all";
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
      const zeroCount = CATALOG.courses.filter((c) => (c.prereqLevel || "零基础") === "零基础").length;
      toast(activeLevel === "零基础" ? `已筛选：零基础直达（共 ${zeroCount} 门零基础课）` : "已恢复显示全部难度");
    });
  }

  // Tabs & Layout Switcher
  const renderGroupTabs = () => {
    const tabs = [
      { id: "all", label: "全部", count: CATALOG.courses.length },
      { id: "favs", label: "收藏", count: favSet.size },
      ...DOMAINS.map((d) => ({ id: d.id, label: d.label, count: countByDomain(d.id) })),
    ];
    groupTabs.innerHTML = tabs.map((t) =>
      `<button type="button" class="group-tab ${activeGroup === t.id ? "active" : ""}" data-group="${esc(t.id)}">${esc(t.label)} <span class="tab-count">${t.count}</span></button>`
    ).join("");
  };
  groupTabs.addEventListener("click", (e) => {
    const tab = e.target.closest(".group-tab");
    if (!tab) return;
    activeGroup = tab.dataset.group; activeTrack = "all";
    renderGroupTabs(); renderTrackChips(); renderShelf(); renderSidebar();
  });

  document.querySelector(".view-switch").addEventListener("click", (e) => {
    const b = e.target.closest(".view-btn");
    if (!b) return;
    prefs.layout = b.dataset.layout;
    applyPrefs(true);
  });

  const renderTrackChips = () => {
    const visibleTracks = activeGroup === "favs" ? [] : CATALOG.tracks.filter((t) => activeGroup === "all" || t.group === activeGroup);
    if (activeTrack !== "all" && !visibleTracks.some((t) => t.id === activeTrack)) activeTrack = "all";
    const showTracks = activeGroup !== "all" || expandAllTracks || activeTrack !== "all";
    let chipsHtml = "";
    if (visibleTracks.length) {
      if (showTracks) {
        chipsHtml = `<button type="button" class="chip ${activeTrack === "all" ? "active" : ""}" data-track="all">全部子类</button>`
          + visibleTracks.map((t) => `<button type="button" class="chip ${activeTrack === t.id ? "active" : ""}" data-track="${esc(t.id)}">${esc(t.short)}</button>`).join("");
        if (activeGroup === "all") chipsHtml += `<button type="button" class="chip chip-toggle" data-toggle-tracks="1">收起分类 ▴</button>`;
      } else {
        chipsHtml = `<button type="button" class="chip chip-toggle" data-toggle-tracks="1">展开细分分类（${visibleTracks.length}）▾</button>`;
      }
    }
    const levelHtml = `<div class="status-chips level-chips" role="group" aria-label="难度分级">
      <button type="button" class="status-chip ${activeLevel === "all" ? "active" : ""}" data-level="all">全部难度</button>
      <button type="button" class="status-chip ${activeLevel === "零基础" ? "active" : ""}" data-level="零基础">零基础</button>
      <button type="button" class="status-chip ${activeLevel === "需先修" ? "active" : ""}" data-level="需先修">需先修</button>
      <button type="button" class="status-chip ${activeLevel === "进阶" ? "active" : ""}" data-level="进阶">进阶深入</button>
    </div>`;
    const statusHtml = IS_FILE ? "" : `<div class="status-chips" role="group" aria-label="学习状态">
      <button type="button" class="status-chip ${activeStatus === "all" ? "active" : ""}" data-status="all">全部</button>
      <button type="button" class="status-chip ${activeStatus === "doing" ? "active" : ""}" data-status="doing">在学</button>
      <button type="button" class="status-chip ${activeStatus === "todo" ? "active" : ""}" data-status="todo">未开始</button>
      <button type="button" class="status-chip ${activeStatus === "done" ? "active" : ""}" data-status="done">已学完</button>
    </div>`;
    trackChips.innerHTML = chipsHtml + levelHtml + statusHtml + `<span class="result-meta" id="resultMeta"></span>`;
    syncBeginnerBtn();
  };
  trackChips.addEventListener("click", (e) => {
    const tog = e.target.closest("[data-toggle-tracks]");
    if (tog) { expandAllTracks = !expandAllTracks; renderTrackChips(); return; }
    const lv = e.target.closest("[data-level]");
    if (lv) { activeLevel = lv.dataset.level; renderTrackChips(); renderShelf(); return; }
    const st = e.target.closest("[data-status]");
    if (st) { activeStatus = st.dataset.status; renderTrackChips(); renderShelf(); return; }
    const btn = e.target.closest(".chip");
    if (!btn || !btn.dataset.track) return;
    activeTrack = btn.dataset.track;
    if (activeTrack !== "all") expandedTracks.add(activeTrack);
    renderTrackChips(); renderShelf(); renderSidebar();
  });

  // Search matching (metadata + master craftsman tips + headings + extracted body keywords)
  const matchCourse = (course, q) => {
    if (!q) return { matched: true, hits: [] };
    const trackLabel = tracksById.get(course.track)?.label || "";
    const metaHay = [
      course.title, course.shortTitle, course.summary,
      course.versionBaseline || "", course.prereqLevel || "", course.prereqNote || "",
      trackLabel, course.slug,
    ].join(" ").toLowerCase();
    const masterHay = [
      ...(course.masterTips || []),
      ...(course.masterTools || []),
      course.masterPitfall || "",
      course.masterWorkflow || "",
      course.masterCheck || "",
    ].join(" ").toLowerCase();
    const hits = (indexBySlug.get(course.slug) || []).filter((t) => t.toLowerCase().includes(q)).slice(0, 3);
    const termHit = (termsBySlug.get(course.slug) || "").toLowerCase().includes(q);
    const masterHit = masterHay.includes(q);
    const labelHits = hits.length ? hits : (masterHit ? [`老师傅经验命中：${q}`] : (termHit ? [`正文关键词：${q}`] : []));
    return { matched: metaHay.includes(q) || masterHit || hits.length > 0 || termHit, hits: labelHits };
  };

  const prereqClass = (lvl) => lvl === "进阶" ? "pr-adv" : (lvl === "需先修" ? "pr-req" : "pr-zero");
  const prereqBadge = (c) => {
    const lvl = c.prereqLevel || "零基础";
    const tip = c.prereqNote || "无需先修基础";
    return `<span class="prereq-badge ${prereqClass(lvl)}" title="前置基础：${esc(tip)}">${esc(lvl)}</span>`;
  };

  // Card View
  const renderCard = (c, hits, showOrd) => {
    const done = Math.min(getDoneCount(c), c.lessons);
    const pct = c.lessons ? Math.round((done / c.lessons) * 100) : 0;
    const isFav = favSet.has(c.slug);
    const tags = [];
    if (c.versionBaseline) tags.push(`<span class="mini-tag">${esc(c.versionBaseline)}</span>`);
    if (c.officialLinks && c.officialLinks.length) tags.push(`<span class="mini-tag">${c.officialLinks.length} 官网</span>`);
    if (c.widgets && c.widgets.length) tags.push(`<span class="mini-tag">${c.widgets.length} 工具</span>`);
    const matchHtml = hits && hits.length ? `<div class="card-matches"><strong>命中：</strong>${hits.map((h) => esc(h)).join(" · ")}</div>` : "";
    const prereqLine = `<div class="card-prereq"><strong>前置：</strong>${esc(c.prereqNote || "无需先修基础")}</div>`;
    return `
      <article class="course-card" style="--card-accent:${esc(c.accent)}">
        <img class="card-cover" src="${coverUrl(c)}" onerror="this.onerror=null;this.src='${groupCover(c)}'" alt="${esc(c.shortTitle)} 课程封面" loading="lazy">
        <div class="card-top-row">
          <div class="card-squircle" aria-hidden="true">${svgIcon(c.track)}</div>
          <div class="card-top-right">${prereqBadge(c)}<button type="button" class="fav-btn ${isFav ? "active" : ""}" data-fav="${esc(c.slug)}" title="收藏">${isFav ? "★" : "☆"}</button></div>
        </div>
        <h3 class="card-title" data-open="${esc(c.slug)}" role="button" tabindex="0">${ordBadge(c, showOrd)}${esc(c.shortTitle.replace(/（.*?）/, ""))}</h3>
        <p class="card-summary" title="${esc(c.summary)}">${esc(c.summary)}</p>
        ${prereqLine}
        ${tags.length ? `<div class="card-tags">${tags.join("")}</div>` : ""}
        ${matchHtml}
        <div class="card-foot">
          <span class="card-lesson-cnt">${!IS_FILE && done > 0 ? `${done}/${c.lessons}` : `${c.lessons} 课`}</span>
          <div class="card-prog-bar"><div class="card-prog-fill" style="width:${pct}%"></div></div>
          <button type="button" class="btn btn-accent" data-open="${esc(c.slug)}">阅读</button>
        </div>
      </article>
    `;
  };

  // Option F: 3-Zone Live Split-Pane Studio!
  const renderSplitView = (items) => {
    if (!splitSelectedSlug || !items.some((x) => x.course.slug === splitSelectedSlug)) {
      splitSelectedSlug = items[0].course.slug;
    }
    const sel = coursesBySlug.get(splitSelectedSlug);
    const done = Math.min(getDoneCount(sel), sel.lessons);
    const pct = sel.lessons ? Math.round((done / sel.lessons) * 100) : 0;
    const isFav = favSet.has(sel.slug);
    const allCh = indexBySlug.get(sel.slug) || [];
    const chList = allCh.slice(0, 32);
    const chMore = allCh.length > 32 ? `<button type="button" class="sp-ch" data-open="${esc(sel.slug)}" style="color:var(--accent-text);font-weight:600">… 还有 ${allCh.length - 32} 章，进入阅读器查看全部 →</button>` : "";

    const showOrd = activeTrack !== "all";
    const listHtml = (showOrd ? sortByTrackOrder(items) : items).map(({ course: c }) => {
      const cd = Math.min(getDoneCount(c), c.lessons);
      const cp = c.lessons ? Math.round((cd / c.lessons) * 100) : 0;
      return `<button type="button" class="split-item ${c.slug === splitSelectedSlug ? "active" : ""}" data-split-pick="${esc(c.slug)}">
        <div class="split-item-head">
          <span class="split-item-title">${ordBadge(c, showOrd)}${esc(c.shortTitle.replace(/（.*?）/, ""))}</span>
          <span style="font-size:11.5px;color:var(--muted)">${c.lessons}课</span>
        </div>
        <div class="split-item-sub">${esc(c.summary)}</div>
        <div class="split-item-bar"><div class="card-prog-bar" style="flex:1"><div class="card-prog-fill" style="width:${cp}%;background:${esc(c.accent)}"></div></div><span>${cp}%</span></div>
      </button>`;
    }).join("");

    const linksHtml = (sel.officialLinks || []).map((l) =>
      `<a class="sp-link-pill" href="${esc(l.url)}" target="_blank" rel="noopener noreferrer">${esc(l.label)} ↗</a>`
    ).join("");
    const prPrefix = sel.prereqLevel === "零基础" ? "顺手看：" : "先学：";
    const prereqPills = (sel.prerequisites || []).map((pr) =>
      `<button type="button" class="sp-prereq-pill" data-open="${esc(pr.slug)}">${prPrefix}${esc(pr.label)} →</button>`
    ).join("");
    const prereqBox = `<div class="sp-prereq-box">
      <div class="sp-prereq-line">${prereqBadge(sel)}<span>${esc(sel.prereqNote || "无需先修基础")}</span></div>
      ${prereqPills ? `<div class="sp-prereq-pills">${prereqPills}</div>` : ""}
    </div>`;

    const chaptersHtml = chList.length
      ? chList.map((h) => `<button type="button" class="sp-ch" data-open="${esc(sel.slug)}" title="${esc(h)}">${esc(h)}</button>`).join("") + chMore
      : `<div style="color:var(--muted);font-size:13px">进入阅读器查看章节与工具。</div>`;
    const tipsBlock = (sel.masterTips && sel.masterTips.length)
      ? `<div class="sp-prereq-box" style="margin-top:8px">
          <div class="sp-prereq-line"><strong>老师傅绝招与随身工具</strong></div>
          <ul style="margin:6px 0 6px 18px;padding:0;font-size:12.5px;line-height:1.55;color:var(--text-soft)">${sel.masterTips.map((t) => `<li>${fmtInline(t)}</li>`).join("")}</ul>
          ${sel.masterPitfall ? `<div style="margin:5px 0;font-size:12.2px;line-height:1.5;color:var(--text-soft)"><strong>翻车救火：</strong>${fmtInline(sel.masterPitfall)}</div>` : ""}
          ${sel.masterTools && sel.masterTools.length ? `<div style="font-size:12px;color:var(--muted)"><strong>工具：</strong>${sel.masterTools.map((t) => fmtInline(t)).join(" · ")}</div>` : ""}
          ${sel.masterWorkflow ? `<div style="margin-top:4px;font-size:12px;color:var(--muted)"><strong>组合口诀：</strong>${fmtInline(sel.masterWorkflow)}</div>` : ""}
          ${sel.masterCheck ? `<div style="margin-top:4px;font-size:12px;color:var(--text-soft)"><strong>一招验真：</strong>${fmtInline(sel.masterCheck)}</div>` : ""}
        </div>`
      : "";

    return `<div class="split-shell">
      <div class="split-list">${listHtml}</div>
      <div class="split-preview">
        <img class="sp-cover" src="${coverUrl(sel)}" onerror="this.onerror=null;this.src='${groupCover(sel)}'" alt="课程封面" loading="lazy">
        <div class="sp-head">
          <div>
            <h2 class="sp-title">${esc(sel.title)}</h2>
            <p class="sp-desc">${esc(sel.summary)}</p>
          </div>
          <div class="sp-actions">
            <button type="button" class="btn btn-ghost" data-fav="${esc(sel.slug)}">${isFav ? "★ 已收藏" : "☆ 收藏"}</button>
            <button type="button" class="btn btn-accent" data-open="${esc(sel.slug)}">进入全屏阅读 →</button>
          </div>
        </div>
        ${prereqBox}
        ${tipsBlock}
        <div style="display:flex;align-items:center;gap:12px">
          <div class="card-prog-bar" style="height:7px"><div class="card-prog-fill" style="width:${pct}%;background:${esc(sel.accent)}"></div></div>
          <span style="font-size:12.5px;color:var(--muted);white-space:nowrap">${done} / ${sel.lessons} 课 (${pct}%)</span>
        </div>
        ${linksHtml ? `<div class="sp-links">${linksHtml}</div>` : ""}
        <div class="sp-chapters-head">章节目录（${(indexBySlug.get(sel.slug) || []).length}）</div>
        <div class="sp-chapters">${chaptersHtml}</div>
      </div>
    </div>`;
  };

  // Spines View
  const renderSpines = (items, showOrd) => {
    const spines = items.map(({ course: c }) => {
      const bh = Math.min(208, Math.max(156, 150 + Math.round(c.lessons * 0.5)));
      const bw = Math.min(58, Math.max(38, 36 + Math.round(c.lessons / 6)));
      const cleanTitle = c.shortTitle.replace(/（.*?）/, "");
      return `<button type="button" class="book-spine" data-open="${esc(c.slug)}" data-spine-slug="${esc(c.slug)}" style="--card-accent:${esc(c.accent)};--bh:${bh}px;--bw:${bw}px">
        ${showOrd ? `<span class="spine-ord">${ordGlyph(trackOrderMap.get(c.slug) || 0)}</span>` : ""}
        <span class="spine-title">${esc(cleanTitle)}</span>
        <span class="spine-foot">${c.lessons}课</span>
      </button>`;
    }).join("");
    return `<div class="shelf-case"><div class="spine-row">${spines}</div><div class="shelf-plank"></div></div>`;
  };

  document.addEventListener("mouseover", (e) => {
    const sp = e.target.closest("[data-spine-slug]");
    if (!sp) return;
    const c = coursesBySlug.get(sp.dataset.spineSlug);
    if (!c) return;
    spineTip.innerHTML = `<strong>${esc(c.shortTitle)}</strong>${esc(c.summary.slice(0, 66))}…`;
    spineTip.classList.add("show");
  });
  document.addEventListener("mousemove", (e) => {
    if (!spineTip.classList.contains("show")) return;
    spineTip.style.left = Math.max(10, Math.min(window.innerWidth - 295, e.clientX + 14)) + "px";
    spineTip.style.top = Math.max(10, e.clientY - 100) + "px";
  });
  document.addEventListener("mouseout", (e) => { if (e.target.closest("[data-spine-slug]")) spineTip.classList.remove("show"); });

  // List View
  const renderListRow = (c, showOrd) => {
    const track = tracksById.get(c.track);
    const done = Math.min(getDoneCount(c), c.lessons);
    const isFav = favSet.has(c.slug);
    return `<div class="list-row">
      <button type="button" class="fav-btn ${isFav ? "active" : ""}" data-fav="${esc(c.slug)}">${isFav ? "★" : "☆"}</button>
      <div class="list-title" data-open="${esc(c.slug)}" role="button" tabindex="0"><span>${ordBadge(c, showOrd)}${esc(c.shortTitle.replace(/（.*?）/, ""))} ${prereqBadge(c)}</span><small>${esc(c.prereqNote || c.summary)}</small></div>
      <div class="list-muted list-hide-sm">${esc(track ? track.short : "")}</div>
      <div class="list-muted list-hide-sm">${!IS_FILE && done > 0 ? `${done}/${c.lessons}` : `${c.lessons} 课`}</div>
      <div class="list-actions"><button type="button" class="btn btn-accent" data-open="${esc(c.slug)}">阅读</button></div>
    </div>`;
  };

  const renderShelf = () => {
    spineTip.classList.remove("show");
    const q = searchQuery.trim().toLowerCase();
    const filtered = [];
    CATALOG.courses.forEach((c) => {
      if (activeGroup === "favs" && !favSet.has(c.slug)) return;
      if (activeGroup !== "all" && activeGroup !== "favs" && c.group !== activeGroup) return;
      if (activeTrack !== "all" && c.track !== activeTrack) return;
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

    if (prefs.layout === "split") {
      if (!searchIndexLoaded) ensureSearchIndex(() => { if (prefs.layout === "split" && activeView === "shelf") renderShelf(); });
      shelfRoot.innerHTML = renderSplitView(filtered);
      return;
    }

    const wrap = (items, showOrd) => {
      const ordered = showOrd ? sortByTrackOrder(items) : items;
      if (prefs.layout === "spines") return renderSpines(ordered, showOrd);
      if (prefs.layout === "list") return `<div class="courses-list">${ordered.map((x) => renderListRow(x.course, showOrd)).join("")}</div>`;
      return `<div class="cards-grid">${ordered.map((x) => renderCard(x.course, x.hits, showOrd)).join("")}</div>`;
    };

    if (activeTrack !== "all" || activeGroup === "favs" || activeLevel !== "all" || activeStatus !== "all" || q) {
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

    const sections = [];
    CATALOG.tracks.forEach((t) => {
      if (activeGroup !== "all" && t.group !== activeGroup) return;
      const items = filtered.filter((x) => x.course.track === t.id);
      if (!items.length) return;
      sections.push(`<section>
        <div class="section-heading"><h2>${esc(t.label)}</h2><span>${items.length > 1 ? "① → ② 顺序 · " : ""}${items.length} 门</span></div>
        ${wrap(items, true)}
      </section>`);
    });
    shelfRoot.innerHTML = sections.join("");
  };

  // Roadmaps
  const renderRoadmaps = () => {
    roadmapRoot.innerHTML = DOMAINS.map((d) => {
      const maps = CATALOG.roadmaps.filter((r) => r.group === d.id);
      if (!maps.length) return "";
      const cards = maps.map((r) => {
        const coreCount = Number.isInteger(r.coreCount) && r.coreCount > 0 && r.coreCount < r.steps.length ? r.coreCount : 0;
        const renderStep = (sl, i, isOpt) => {
          const c = coursesBySlug.get(sl); if (!c) return "";
          const done = getDoneCount(c) >= c.lessons && c.lessons > 0;
          const meta = c.lessons ? `${c.lessons} 课` : "";
          const isStart = i === 0 && !isOpt;
          return `<button type="button" class="step-node ${done ? "done" : ""} ${isOpt ? "opt" : ""} ${isStart ? "start" : ""}" data-open="${esc(sl)}"><span class="step-num">${done ? "✓" : i + 1}</span><span class="step-body"><span class="step-name">${esc(c.shortTitle.replace(/（.*?）/, ""))}</span>${meta ? `<span class="step-meta">${meta}${isStart ? " · 从这里开始" : ""}</span>` : ""}</span><span class="step-go" aria-hidden="true">→</span></button>`;
        };
        let stepsHtml = "";
        if (coreCount) {
          stepsHtml = `<div class="rm-phase"><div class="rm-phase-label">必修主线 <span>${coreCount} 门</span></div>`
            + r.steps.slice(0, coreCount).map((sl, i) => renderStep(sl, i, false)).join("") + `</div>`
            + `<div class="rm-phase opt"><div class="rm-phase-label opt">进阶选修 / 深入专精 <span>${r.steps.length - coreCount} 门</span></div>`
            + r.steps.slice(coreCount).map((sl, i) => renderStep(sl, coreCount + i, true)).join("") + `</div>`;
        } else {
          stepsHtml = `<div class="rm-phase">` + r.steps.map((sl, i) => renderStep(sl, i, false)).join("") + `</div>`;
        }
        const doneCount = r.steps.filter((sl) => {
          const c = coursesBySlug.get(sl);
          return c && c.lessons > 0 && getDoneCount(c) >= c.lessons;
        }).length;
        const pct = r.steps.length ? Math.round((doneCount / r.steps.length) * 100) : 0;
        return `<div class="roadmap-card">
          <div class="rm-head">
            <div class="rm-head-main">
              <h3 class="roadmap-title">${esc(r.title)}</h3>
              <p class="roadmap-desc">${esc(r.desc)}</p>
              <div class="rm-prog" title="已完成 ${doneCount} / ${r.steps.length} 门">
                <div class="rm-prog-bar"><i style="width:${pct}%"></i></div>
                <span>${doneCount} / ${r.steps.length}</span>
              </div>
            </div>
            <span class="rm-badge">${r.steps.length} 门</span>
          </div>
          <div class="step-list">${stepsHtml}</div>
        </div>`;
      }).join("");
      return `<div class="section-heading"><h2>${esc(d.label)}学习路线</h2><span>${maps.length} 条</span></div><div class="roadmap-grid">${cards}</div>`;
    }).join("");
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
    if (open && currentCourse) buildExtrasMenu(currentCourse);
    extrasMenu.classList.toggle("open", open);
    if (extrasBackdrop) extrasBackdrop.classList.toggle("open", open);
  };
  const buildExtrasMenu = (course) => {
    if (drawerTabs) {
      drawerTabs.querySelectorAll("[data-dtab]").forEach((b) => b.classList.toggle("active", b.dataset.dtab === activeDrawerTab));
    }
    const target = drawerBody || extrasMenu;
    if (activeDrawerTab === "master") {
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
      if (course.masterCheck) {
        mParts.push(`<div class="drawer-sec"><div class="drawer-sec-title">四、「一招验真」自检</div><p class="drawer-p">${fmtInline(course.masterCheck)}</p></div>`);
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
      parts.push(`<div class="drawer-sec"><div class="drawer-sec-title">官网与权威文档</div><div class="drawer-chips">${course.officialLinks.map((lnk) => `<a class="drawer-link" href="${esc(lnk.url)}" target="_blank" rel="noopener noreferrer">${esc(lnk.label)} ↗</a>`).join("")}</div></div>`);
    }
    if (course.extras && course.extras.length) {
      parts.push(`<div class="drawer-sec"><div class="drawer-sec-title">配套速查 / 演示页</div><div class="drawer-chips"><button type="button" class="drawer-link" data-load-url="${esc(course.href)}">← 返回正课</button>${course.extras.map((ex) => `<button type="button" class="drawer-link" data-load-url="${esc(ex.href)}">${esc(ex.label)}</button>`).join("")}</div></div>`);
    }
    if (course.widgets && course.widgets.length) {
      parts.push(`<div class="drawer-sec"><div class="drawer-sec-title">内置离线互动工具</div><ul class="drawer-list">${course.widgets.map((w) => `<li>${esc(w)}</li>`).join("")}</ul></div>`);
    }
    target.innerHTML = parts.join("") || `<div class="drawer-sec"><p class="drawer-p">暂无资料</p></div>`;
  };

  const openReader = (slug, fromHistory) => {
    const course = coursesBySlug.get(slug);
    if (!course) return;
    spineTip.classList.remove("show");
    currentCourse = course;
    splitSelectedSlug = course.slug;
    courseSelect.value = course.slug;
    openTabLink.href = course.href;
    buildExtrasMenu(course);
    if (readerPrereqBtn) {
      const lvl = course.prereqLevel || "零基础";
      readerPrereqBtn.textContent = lvl;
      readerPrereqBtn.className = "prereq-badge hide-sm " + prereqClass(lvl);
      readerPrereqBtn.title = "前置基础：" + (course.prereqNote || "无需先修基础") + "（点击展开资料）";
    }
    updateReaderFavUI();
    setDrawerOpen(false);
    readerOverlay.classList.add("open");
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
    readerOverlay.classList.remove("open", "focus-mode");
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
    if (lb) { readerFrame.src = lb.dataset.loadUrl; openTabLink.href = lb.dataset.loadUrl; setDrawerOpen(false); }
  });

  // Delegated clicks & keyboard activation
  document.addEventListener("click", (e) => {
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
    const rf = e.target.closest("[data-reset-filters]");
    if (rf) { resetAllFilters(); toast("已重置全部筛选条件"); return; }
    const sp = e.target.closest("[data-split-pick]");
    if (sp) {
      splitSelectedSlug = sp.dataset.splitPick;
      if (!searchIndexLoaded) ensureSearchIndex(() => renderShelf());
      renderShelf();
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
    activeGroup = "all"; activeTrack = "all"; activeLevel = "all"; activeStatus = "all";
    searchQuery = ""; searchInput.value = ""; searchClear.classList.remove("show");
    if (readerOverlay.classList.contains("open")) closeReader(false);
    setView("today"); renderGroupTabs(); renderTrackChips();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
  window.addEventListener("storage", () => {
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
    if (searchQuery.trim()) ensureSearchIndex();
    clearTimeout(searchTimer);
    const run = () => { if (activeView !== "shelf") setView("shelf"); else renderShelf(); };
    if (immediate) run(); else searchTimer = setTimeout(run, 120);
  };
  searchInput.addEventListener("focus", () => ensureSearchIndex());
  searchInput.addEventListener("input", () => onSearch(false));
  searchClear.addEventListener("click", () => { searchInput.value = ""; onSearch(true); searchInput.focus(); });

  // Keyboard shortcuts
  document.addEventListener("keydown", (e) => {
    const tag = document.activeElement?.tagName;
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault(); if (readerOverlay.classList.contains("open")) closeReader(); ensureSearchIndex(); searchInput.focus();
    } else if (e.key === "/" && !readerOverlay.classList.contains("open") && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
      e.preventDefault(); ensureSearchIndex(); searchInput.focus();
    } else if (e.key === "Escape") {
      if (settingsModal.classList.contains("open")) closeSettings();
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
    const keys = [LS_PREFS, LS_LAST, LS_HISTORY, LS_SYNC_THEME, LS_FAVS];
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
        const allowed = new Set([LS_PREFS, LS_LAST, LS_HISTORY, LS_SYNC_THEME, LS_FAVS]);
        CATALOG.courses.forEach((c) => (c.allKeys || []).forEach((k) => allowed.add(k)));
        let n = 0;
        Object.entries(store).forEach(([k, v]) => { if (allowed.has(k) && typeof v === "string") { localStorage.setItem(k, v); n++; } });
        try {
          prefs = sanitizePrefs(JSON.parse(localStorage.getItem(LS_PREFS) || "null"));
          const fa = JSON.parse(localStorage.getItem(LS_FAVS) || "[]");
          if (Array.isArray(fa)) favSet = new Set(fa.filter((x) => typeof x === "string"));
          const hi = JSON.parse(localStorage.getItem(LS_HISTORY) || "[]");
          if (Array.isArray(hi)) historyList = hi.filter((x) => typeof x === "string");
          syncTheme = localStorage.getItem(LS_SYNC_THEME) !== "0";
          updateSyncBtnUI();
        } catch (_) {}
        applyPrefs(false); renderStats(); renderGroupTabs(); renderTrackChips(); renderShelf(); renderRoadmaps(); renderSidebar();
        backupModal.classList.remove("open"); toast(`已恢复 ${n} 项记录`);
      } catch (_) { alert("导入失败：请选择 ZeroToJobHub 导出的全库备份 JSON。"); }
    };
    reader.readAsText(f); e.target.value = "";
  });

  // 设置面板里的备份 / 清空本机记录
  const openBackupModal = () => backupModal.classList.add("open");
  const settingsBackupBtn = document.getElementById("settingsBackupBtn");
  if (settingsBackupBtn) settingsBackupBtn.addEventListener("click", () => { closeSettings(); openBackupModal(); });
  const footerBackupBtn = document.getElementById("footerBackupBtn");
  if (footerBackupBtn) footerBackupBtn.addEventListener("click", openBackupModal);
  const settingsResetBtn = document.getElementById("settingsResetBtn");
  if (settingsResetBtn) settingsResetBtn.addEventListener("click", () => {
    if (!window.confirm("确定清除本机的学习进度、收藏与阅读记录吗？不可撤销，建议先导出备份。")) return;
    const keys = [LS_PREFS, LS_LAST, LS_HISTORY, LS_FAVS, LS_DAYS, LS_TODAY, LS_SYNC_THEME];
    CATALOG.courses.forEach((c) => (c.allKeys || []).forEach((k) => keys.push(k)));
    try { keys.filter(Boolean).forEach((k) => localStorage.removeItem(k)); } catch (_) {}
    prefs = { ...DEFAULT_PREFS };
    favSet = new Set(); historyList = []; syncTheme = true;
    applyPrefs(false); updateSyncBtnUI();
    renderStats(); renderGroupTabs(); renderTrackChips(); setView(activeView); renderSidebar();
    closeSettings(); toast("已清除本机记录与外观设置");
  });

  // Sidebar
  const appShell = document.getElementById("appShell");
  const sidebarQuick = document.getElementById("sidebarQuick");
  const sidebarNav = document.getElementById("sidebarNav");
  const sidebarFilterInput = document.getElementById("sidebarFilterInput");
  const sidebarBackdrop = document.getElementById("sidebarBackdrop");
  const expandedTracks = new Set(["start-basics", "ai-agent-app"]);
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
      `<button type="button" class="sb-quick ${activeView === "shelf" && activeGroup === "all" ? "active" : ""}" data-sb-mode="all"><span>全部</span><span class="sb-cnt">${CATALOG.courses.length}</span></button>`,
      `<button type="button" class="sb-quick ${activeView === "shelf" && activeGroup === "favs" ? "active" : ""}" data-sb-mode="favs"><span>★ 收藏</span><span class="sb-cnt">${favSet.size}</span></button>`,
      `<button type="button" class="sb-quick ${activeView === "roadmap" ? "active" : ""}" data-sb-mode="roadmap"><span>学习路线</span><span class="sb-cnt">${(CATALOG.roadmaps || []).length}</span></button>`,
    ].join("");
    const q = sbFilter.trim().toLowerCase();
    sidebarNav.innerHTML = DOMAINS.map((d) => {
      const blocks = [];
      CATALOG.tracks.filter((t) => t.group === d.id).forEach((t) => {
        const allIn = trackSortedCourses.get(t.id) || [];
        const matched = q ? allIn.filter((c) => (c.shortTitle + " " + c.title + " " + c.slug + " " + t.label).toLowerCase().includes(q)) : allIn;
        if (q && !matched.length) return;
        const exp = q ? true : expandedTracks.has(t.id);
        const itemsHtml = matched.map((c) => {
          const done = Math.min(getDoneCount(c), c.lessons);
          return `<button type="button" class="sb-course ${currentCourse && currentCourse.slug === c.slug ? "active" : ""}" data-sb-open="${esc(c.slug)}">
            <span class="sb-course-title">${ordBadge(c, true)}${esc(c.shortTitle.replace(/（.*?）/, ""))}</span>
            <span class="sb-marks">${favSet.has(c.slug) ? '<span class="sb-star">★</span>' : ""}${done > 0 ? '<span class="sb-done-dot"></span>' : ""}</span>
          </button>`;
        }).join("");
        blocks.push(`<div class="sb-track ${exp ? "expanded" : ""}">
          <button type="button" class="sb-track-head ${activeView === "shelf" && activeTrack === t.id ? "active" : ""}" data-sb-track="${esc(t.id)}">
            <span class="sb-track-left"><span class="sb-caret">▸</span><span class="sb-track-name">${esc(t.short)}</span></span>
            <span class="sb-cnt">${allIn.length}</span>
          </button>
          <div class="sb-track-list">${itemsHtml}</div>
        </div>`);
      });
      return blocks.length ? `<div class="sb-domain-label"><span class="sb-domain-dot" style="background:${esc(d.accent)}"></span>${esc(d.label)}</div>${blocks.join("")}` : "";
    }).join("");
  };

  sidebarQuick.addEventListener("click", (e) => {
    const b = e.target.closest("[data-sb-mode]"); if (!b) return;
    if (b.dataset.sbMode === "roadmap") setView("roadmap");
    else {
      activeGroup = b.dataset.sbMode;
      activeTrack = "all";
      if (b.dataset.sbMode === "all") { activeLevel = "all"; activeStatus = "all"; }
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
      if (e.target.closest(".sb-caret") || (activeTrack === tid && activeView === "shelf")) {
        if (expandedTracks.has(tid)) expandedTracks.delete(tid); else expandedTracks.add(tid);
      } else {
        expandedTracks.add(tid);
        const t = tracksById.get(tid); activeGroup = t ? t.group : "all"; activeTrack = tid;
        setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf(); window.scrollTo({ top: 0, behavior: "smooth" });
      }
      renderSidebar();
    }
  });
  sidebarFilterInput.addEventListener("input", () => { sbFilter = sidebarFilterInput.value; renderSidebar(); });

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
