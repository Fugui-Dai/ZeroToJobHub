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
  const storage = (() => {
    let warned = false;
    const warnOnce = () => {
      if (warned) return;
      warned = true;
      console.warn("ZeroToJobHub: local storage is unavailable; progress will not be saved.");
    };
    const get = (key) => {
      try { return localStorage.getItem(key); } catch (_) { warnOnce(); return null; }
    };
    const set = (key, value) => {
      try { localStorage.setItem(key, value); return true; }
      catch (err) {
        warnOnce();
        if (err && (err.name === "QuotaExceededError" || err.code === 22 || err.code === 1014)) {
          if (typeof toast === "function") toast("本机存储空间已满，请导出备份或清理浏览器数据");
        }
        return false;
      }
    };
    const remove = (key) => {
      try { localStorage.removeItem(key); } catch (_) { warnOnce(); }
    };
    const getJson = (key, fallback) => {
      const raw = get(key);
      if (raw === null) return fallback;
      try { return JSON.parse(raw); } catch (_) { return fallback; }
    };
    const setJson = (key, value) => set(key, JSON.stringify(value));
    return { get, set, remove, getJson, setJson };
  })();
  const safeStorageGet = storage.get;
  const safeStorageSet = storage.set;
  const safeStorageRemove = storage.remove;
  const safeStorageGetJson = storage.getJson;
  const safeStorageSetJson = storage.setJson;
  const safeSessionGet = (key) => { try { return sessionStorage.getItem(key); } catch (_) { return null; } };
  const safeSessionSet = (key, value) => { try { sessionStorage.setItem(key, value); } catch (_) {} };
  const safeSessionRemove = (key) => { try { sessionStorage.removeItem(key); } catch (_) {} };
  const RING_CIRC = 226.19;
  const COVER_BY_GROUP = {
    start: "cover-start", dev: "cover-dev", client: "cover-client", ai: "cover-ai",
    hw: "cover-hw", biz: "cover-biz", finance: "cover-finance", life: "cover-life",
  };
  const groupCover = (c) => `assets/covers/thumbs-group/${COVER_BY_GROUP[c.group] || "cover-dev"}.webp`;
  const groupCoverJpg = (c) => `assets/covers/${COVER_BY_GROUP[c.group] || "cover-dev"}.jpg`;
  const courseCover = (c) => `assets/covers/thumbs/cover-${c.slug}.webp`;
  const hasCustomCover = (c) => Boolean(c.cover && c.cover.startsWith("assets/covers/by-course/"));
  const hashSlug = (s) => {
    let h = 2166136261;
    const str = String(s || "");
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  };
  const DOMAIN_HUES = {
    start: 204, dev: 224, client: 342, ai: 266,
    hw: 174, biz: 26, finance: 38, life: 152,
  };
  const GEO_PATTERNS = [
    (h) => `<svg class="geo-cover-svg" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><circle cx="268" cy="24" r="56" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="268" cy="24" r="98" fill="none" stroke="currentColor" stroke-width="1"/><circle cx="268" cy="24" r="142" fill="none" stroke="currentColor" stroke-width=".8"/><circle cx="${52 + (h % 36)}" cy="148" r="28" fill="currentColor" fill-opacity=".14"/></svg>`,
    (h) => `<svg class="geo-cover-svg" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><pattern id="gp${h}" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.4" fill="currentColor"/></pattern></defs><rect width="320" height="180" fill="url(#gp${h})"/><path d="M-20 120 Q90 ${40 + (h % 40)} 180 110 T350 70" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>`,
    (h) => `<svg class="geo-cover-svg" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path d="M0 ${132 - (h % 18)} C90 70, 210 175, 320 82" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M0 ${102 - (h % 16)} C100 35, 220 140, 320 52" fill="none" stroke="currentColor" stroke-width="1.1"/><path d="M0 ${72 - (h % 14)} C110 10, 230 110, 320 22" fill="none" stroke="currentColor" stroke-width=".9"/></svg>`,
    (h) => `<svg class="geo-cover-svg" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><pattern id="gg${h}" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="currentColor" stroke-width=".8"/></pattern></defs><rect width="320" height="180" fill="url(#gg${h})"/><polygon points="240,18 296,50 296,114 240,146 184,114 184,50" fill="currentColor" fill-opacity=".10" stroke="currentColor" stroke-width="1.2"/></svg>`,
    (h) => `<svg class="geo-cover-svg" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect x="205" y="18" width="90" height="90" rx="22" transform="rotate(${14 + (h % 20)} 250 63)" fill="currentColor" fill-opacity=".12" stroke="currentColor" stroke-width="1.2"/><rect x="172" y="48" width="66" height="66" rx="16" transform="rotate(-12 205 81)" fill="none" stroke="currentColor" stroke-width="1.1"/></svg>`,
  ];
  const renderGeoCover = (c) => {
    const h = hashSlug(c.slug);
    const baseHue = DOMAIN_HUES[c.group] ?? 215;
    const hue1 = (baseHue + (h % 34) - 17 + 360) % 360;
    const hue2 = (hue1 + 32 + (h % 24)) % 360;
    const style = `--g-base-a:hsl(${hue1} 52% 28%);--g-base-b:hsl(${hue2} 58% 18%);--g-c1:hsla(${(hue1 + 12) % 360},82%,62%,0.65);--g-c2:hsla(${(hue2 + 18) % 360},78%,54%,0.55);--g-x1:${12 + (h % 28)}%;--g-y1:${14 + ((h >> 3) % 24)}%;--g-x2:${72 + ((h >> 5) % 22)}%;--g-y2:${68 + ((h >> 7) % 24)}%;`;
    const svg = GEO_PATTERNS[h % GEO_PATTERNS.length](h % 997);
    const cleanTitle = String(c.shortTitle || c.title || "").replace(/（.*?）/, "").trim();
    const trackShort = (typeof tracksById !== "undefined" && tracksById.get(c.track)?.short) || "";
    const chip = trackShort ? `${trackShort} · ${c.lessons} 课` : `${c.lessons} 课`;
    return `<div class="geo-cover" style="${style}">${svg}<div class="geo-cover-meta"><span class="geo-cover-chip">${esc(chip)}</span><span class="geo-cover-mark">${esc(cleanTitle)}</span></div></div>`;
  };
  const renderCoverMedia = (c, imgClass, extraAttrs) => {
    if (hasCustomCover(c)) {
      return `<img class="${imgClass}" src="${courseCover(c)}" onerror="if(!this.dataset.fb){this.dataset.fb=1;this.src='${groupCover(c)}';}else{this.onerror=null;this.src='${groupCoverJpg(c)}';}" alt="${esc(c.shortTitle)} 课程封面" ${extraAttrs || ""}>`;
    }
    return renderGeoCover(c);
  };

  const THEMES = [
    { id: "g", name: "极光白纸", tag: "日间默认", mode: "light", meta: "#f6f8fa", accent: "#0969da", bg: "linear-gradient(135deg,#ffffff 0%,#f6f8fa 62%,#eaeef2 100%)", img: "covers/bg-anime-day.jpg", thumbVeil: [0.74, 0.94] },
    { id: "h", name: "曜石深空", tag: "夜间默认", mode: "dark", meta: "#0d1117", accent: "#58a6ff", bg: "linear-gradient(135deg,#161b22 0%,#0d1117 65%,#0c2038 100%)", img: "covers/bg-anime-night.jpg", thumbVeil: [0.68, 0.90] },
  ];
  const themesById = new Map(THEMES.map((t) => [t.id, t]));

  const DEFAULT_PREFS = {
    uiTheme: "g",
    font: "sans",     // "sans" | "serif"
    size: "normal",   // "normal" | "large"
    hero: "show",     // "show" | "hide"
    rmOutline: "expand", // "domain" | "expand"
    scene: "off",     // "strong" | "soft" | "off" —— v7.0 Apple HIG 默认纯净素底保对比度
    readerMode: "focus", // "focus" (上一节/下一节) | "scroll" (一直下滑连读)
  };

  const sanitizePrefs = (obj) => {
    const out = { ...DEFAULT_PREFS };
    if (obj && typeof obj === "object") {
      if (themesById.has(obj.uiTheme)) out.uiTheme = obj.uiTheme;
      if (["sans", "serif"].includes(obj.font)) out.font = obj.font;
      if (["normal", "large"].includes(obj.size)) out.size = obj.size;
      if (["show", "hide"].includes(obj.hero)) out.hero = obj.hero;
      if (["strong", "soft", "off"].includes(obj.scene)) out.scene = obj.scene;
      if (["focus", "scroll"].includes(obj.readerMode)) out.readerMode = obj.readerMode;
    }
    return out;
  };
  let prefs = { ...DEFAULT_PREFS };
  prefs = sanitizePrefs(safeStorageGetJson(LS_PREFS, null));
  const savePrefs = () => { safeStorageSetJson(LS_PREFS, prefs); };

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
  const coursesByTrack = new Map(CATALOG.tracks.map((t) => [t.id, []]));
  CATALOG.courses.forEach((c) => {
    const bucket = coursesByTrack.get(c.track);
    if (bucket) bucket.push(c);
  });
  const buildCatalogHash = () => encodeURIComponent((CATALOG.generatedAt || "").replace(/[^0-9]/g, "").slice(-8) || "v1");
  const normalizeCourse = (c) => ({
    ...c,
    themeAdapter: c.themeAdapter ?? "data-theme",
    isStateObj: c.isStateObj ?? false,
    isBundle: c.isBundle ?? false,
    illustrationCount: c.illustrationCount ?? 0,
    prereqLevel: c.prereqLevel ?? "零基础",
    prereqNote: c.prereqNote ?? "无需先修基础",
    accent: c.accent ?? "#0f766e",
    officialLinksCount: c.officialLinksCount ?? 0,
    versionBaseline: c.versionBaseline ?? "",
    verifiedDate: c.verifiedDate ?? "",
    extras: c.extras ?? [],
    prerequisites: c.prerequisites ?? [],
    widgets: c.widgets ?? [],
    tags: c.tags ?? [],
    allKeys: c.allKeys ?? [],
  });
  CATALOG.courses = CATALOG.courses.map(normalizeCourse);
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

  // Compute strict intra-track learning order (topological prereqs -> 零基础/需先修 -> manifest order)
  const LEVEL_RANK = { "零基础": 0, "入门": 0, "需先修": 1 };
  const CIRCLED_NUMS = ["", "①", "②", "③", "④", "⑤", "⑥", "⑦", "⑧", "⑨", "⑩", "⑪", "⑫", "⑬", "⑭", "⑮", "⑯", "⑰", "⑱", "⑲", "⑳"];
  const ordGlyph = (n) => (n >= 1 && n <= 20 ? CIRCLED_NUMS[n] : String(n));
  const trackOrderMap = new Map();
  const trackSortedCourses = new Map();
  CATALOG.tracks.forEach((t) => {
    const cs = coursesByTrack.get(t.id) || [];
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
  const indexFromEntry = (x) => Array.isArray(x) ? { slug: x[0], titles: x[1] || [], terms: x[2] || "" } : x;
  const indexBySlug = new Map(SEARCH_INDEX.map((x) => { const item = indexFromEntry(x); return [item.slug, item.titles]; }));
  const termsBySlug = new Map(SEARCH_INDEX.map((x) => { const item = indexFromEntry(x); return [item.slug, item.terms]; }));
  const hydrateSearchIndex = (arr) => {
    SEARCH_INDEX = Array.isArray(arr) ? arr : [];
    indexBySlug.clear();
    termsBySlug.clear();
    searchTermsCache.clear();
    searchTitlesCache.clear();
    SEARCH_INDEX.forEach((x) => {
      const item = indexFromEntry(x);
      const titles = item.titles || [];
      indexBySlug.set(item.slug, titles);
      searchTitlesCache.set(item.slug, titles.map((t) => [t, t.toLowerCase()]));
      const terms = (item.terms || "").toLowerCase();
      termsBySlug.set(item.slug, terms);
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
    sc.src = "data/search-index.js?v=" + buildCatalogHash();
    sc.async = true;
    sc.onload = () => {
      hydrateSearchIndex(window.HUB_SEARCH_INDEX || []);
      if (searchQuery.trim() && activeView === "shelf") renderShelf();
      if (cmdModal && cmdModal.classList.contains("open")) renderCmdList();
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
    if (cmdModal && cmdModal.classList.contains("open")) renderCmdList();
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
    sc.src = "data/course-details.js?v=" + buildCatalogHash();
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
  const LS_NOTES = "hub_notes_v1";
  const LS_ANCHORS = "hub_last_anchor_v1";
  const LS_PRIMARY_RM = "hub_primary_rm_v1";
  const LS_ACTIVITY = "hub_activity_v1";
  const LS_SHELF_MODE = "hub_shelf_mode_v1";
  let shelfViewMode = (() => {
    const m = safeStorageGet(LS_SHELF_MODE);
    return m === "list" || m === "board" ? m : "grid";
  })();
  let rmFilter = "all";
  let primaryRmId = safeStorageGet(LS_PRIMARY_RM) || "";
  const QUICK_TAGS = [
    "Python", "Java", "C语言", "C++", "Rust", "Go", "Kotlin", "JS/TS", "SQL/DB",
    "AI/LLM", "安全/逆向", "办公效率", "金融财法", "生活运动", "Adobe/剪辑", "电商/出海", "棋牌",
    "含图解", "互动工具", "合集",
  ];
  let searchQuery = "";
  let currentCourse = null;
  // Default syncTheme ON so dark-mode users never hit a jarring white iframe; respect explicit "0" override
  let syncTheme = safeStorageGet(LS_SYNC_THEME) !== "0";
  let historyList = (() => {
    const arr = safeStorageGetJson(LS_HISTORY, []);
    return Array.isArray(arr) ? arr.filter((x) => typeof x === "string") : [];
  })();
  const pushHistory = (slug) => {
    historyList = [slug, ...historyList.filter((s) => s !== slug)].slice(0, 6);
    safeStorageSetJson(LS_HISTORY, historyList);
  };
  let favSet = new Set((() => {
    const arr = safeStorageGetJson(LS_FAVS, []);
    return Array.isArray(arr) ? arr.filter((x) => typeof x === "string") : [];
  })());
  const saveFavs = () => { safeStorageSetJson(LS_FAVS, [...favSet]); };

  // DOM refs
  const shelfRoot = document.getElementById("shelfRoot");
  const roadmapRoot = document.getElementById("roadmapRoot");
  const cmdModal = document.getElementById("cmdModal");
  const cmdList = document.getElementById("cmdList");
  const cmdOpenBtn = document.getElementById("cmdOpenBtn");
  const cmdFilterShelfBtn = document.getElementById("cmdFilterShelfBtn");
  let tagsExpanded = false;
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
  const getLastSlug = () => safeStorageGet(LS_LAST);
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
  // N3: 极克制 Scramble 乱码解码文字特效（React Bits / Nothing 思路）
  const scrambleText = (el, finalStr, durationMs) => {
    if (!el || prefersReducedMotion()) return;
    const chars = "0123456789ABCDEF/+*#";
    const start = performance.now();
    const dur = durationMs || 420;
    const tick = (now) => {
      const p = Math.min(1, (now - start) / dur);
      const keep = Math.floor(p * finalStr.length);
      let out = "";
      for (let i = 0; i < finalStr.length; i++) {
        const ch = finalStr[i];
        if (i < keep || /[\s·%(),]/.test(ch)) out += ch;
        else out += chars[(Math.floor(now / 36) + i * 7) % chars.length];
      }
      el.textContent = out;
      if (p < 1) requestAnimationFrame(tick);
      else el.textContent = finalStr;
    };
    requestAnimationFrame(tick);
  };
  // N5: Stripe 风格可交互预览窗数据源（均对应真实课程）
  const PREVIEW_SNIPPETS = [
    {
      id: "py", label: "Python", slug: "python-zero-to-job", tag: "Zero to Job · Python",
      title: "3 行代码统计词频 Top 5",
      desc: "从零基础语法到自动化脚本与 FastAPI 后端，每节都有可直接抄走的实用代码。",
      code: `<span class="k">from</span> collections <span class="k">import</span> Counter\n\nwords = <span class="s">"AI 让学习更快，动手让 AI 真正有用"</span>.split()\n<span class="k">for</span> word, n <span class="k">in</span> Counter(words).most_common(<span class="n">5</span>):\n    <span class="f">print</span>(<span class="s">f"{word}: {n} 次"</span>)  <span class="c"># 结构清晰、直接出结果</span>`,
    },
    {
      id: "js", label: "JavaScript", slug: "javascript-core-course", tag: "Frontend Core · JS",
      title: "手写防抖函数（面试高频）",
      desc: "吃透闭包、原型链、事件循环与异步 Promise，不再只会照抄框架模板。",
      code: `<span class="k">const</span> <span class="f">debounce</span> = (fn, ms = <span class="n">250</span>) => {\n  <span class="k">let</span> timer;\n  <span class="k">return</span> (...args) => {\n    <span class="f">clearTimeout</span>(timer);\n    timer = <span class="f">setTimeout</span>(() => fn(...args), ms);\n  };\n};  <span class="c">// 搜索框与 resize 必备</span>`,
    },
    {
      id: "sql", label: "SQL", slug: "sql-zero-to-pro", tag: "Data · SQL",
      title: "窗口函数做组内排名",
      desc: "从 SELECT 到执行计划、索引调优与报表分析，覆盖后端和数据分析核心查询。",
      code: `<span class="k">SELECT</span> dept, name, salary,\n  <span class="f">RANK</span>() <span class="k">OVER</span> (<span class="k">PARTITION BY</span> dept <span class="k">ORDER BY</span> salary <span class="k">DESC</span>) <span class="k">AS</span> rk\n<span class="k">FROM</span> employees\n<span class="k">QUALIFY</span> rk <= <span class="n">3</span>;  <span class="c">-- 每个部门薪资前三</span>`,
    },
    {
      id: "en", label: "英语", slug: "practical-english-course", tag: "General · English",
      title: "高频职场反馈万能句",
      desc: "不背冷门长难词，专攻读懂英文文档、报错排查、邮件与会议表达。",
      code: `<span class="c">// 婉拒加需求，但给替代方案</span>\n<span class="s">"I'd love to help, though my plate is full this week."</span>\n<span class="s">"Could we revisit this on Monday, or narrow the scope?"</span>\n\n<span class="c">// 确认对齐</span>\n<span class="s">"Just to make sure we're on the same page..."</span>`,
    },
    {
      id: "eff", label: "效率", slug: "data-analysis-excel-bi", tag: "Data · Excel / SQL / BI",
      title: "XLOOKUP 告别脆弱 VLOOKUP",
      desc: "涵盖 Excel 公式、SQL 查询、Pandas 清洗与 BI 自动化看板，零基础直达数据提效。",
      code: `<span class="c">// 左侧查右侧、找不到自带兜底文案</span>\n=<span class="f">XLOOKUP</span>(A2, 员工表!B:B, 员工表!E:E, <span class="s">"未找到"</span>)\n\n<span class="c">// 多条件汇总（比手拉透视表更快）</span>\n=<span class="f">SUMIFS</span>(销售额, 区域, <span class="s">"华东"</span>, 月份, <span class="s">"12月"</span>)`,
    },
  ];
  let _activePreviewId = "py";

  // ---------- 今日视图所需：本地日期、连续天数、每日任务 ----------
  const LS_DAYS = "hub_days_v1";
  const LS_TODAY = "hub_today_v1";
  const pad2 = (n) => String(n).padStart(2, "0");
  const dayKey = (d) => `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
  const todayKey = () => dayKey(new Date());
  const readDays = () => {
    const arr = safeStorageGetJson(LS_DAYS, []);
    return Array.isArray(arr) ? arr.filter((x) => typeof x === "string") : [];
  };
  const markVisit = () => {
    const k = todayKey();
    const days = readDays();
    if (!days.includes(k)) {
      days.push(k);
      safeStorageSetJson(LS_DAYS, days.slice(-400));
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
    const o = safeStorageGetJson(LS_TODAY, null);
    return o && o.date === todayKey() && Array.isArray(o.done) ? o.done : [];
  };
  const saveTodayTasks = (arr) => {
    safeStorageSetJson(LS_TODAY, { date: todayKey(), done: arr });
  };
  // B2/A2/B4/E5 helpers: notes, anchors, daily activity, view transitions, Markdown export
  const readNotes = () => {
    const arr = safeStorageGetJson(LS_NOTES, []);
    return Array.isArray(arr) ? arr.filter((x) => x && typeof x.text === "string") : [];
  };
  const saveNotes = (arr) => {
    safeStorageSetJson(LS_NOTES, arr);
  };
  const readAnchors = () => {
    const o = safeStorageGetJson(LS_ANCHORS, null);
    return o && typeof o === "object" ? o : {};
  };
  const readActivity = () => {
    const o = safeStorageGetJson(LS_ACTIVITY, null);
    return o && typeof o === "object" ? o : {};
  };
  const bumpActivity = (delta) => {
    const act = readActivity();
    const k = todayKey();
    act[k] = Math.max(0, (Number(act[k]) || 0) + (delta || 1));
    // keep recent ~180 days
    const keys = Object.keys(act).sort();
    while (keys.length > 180) { delete act[keys.shift()]; }
    safeStorageSetJson(LS_ACTIVITY, act);
  };
  const withViewTransition = (fn) => {
    if (document.startViewTransition && !prefersReducedMotion()) {
      try { document.startViewTransition(fn); return; } catch (_) {}
    }
    fn();
  };
  const CURATED_TIPS = [
    { t: "学完一节立刻在心里复述 3 句「它解决什么问题、怎么用、最容易踩什么坑」，记忆留存率远超反复刷读。", src: "学习心法" },
    { t: "在阅读器里按 J / K 快速切换上一节 / 下一节，按 C 标记完成，按 M 收起目录，双手不离键盘。", src: "效率快捷键" },
    { t: "选中任意正文段落即可划词高亮、写笔记或复制带出处的金句，全部汇总在书架的「我的笔记」里。", src: "阅读器技巧" },
    { t: "遇到 >25 行的长代码先看首尾结构与关键变量，再点「展开完整代码」逐行精读，避免迷失在细节里。", src: "读码方法" },
    { t: "零基础起步优先走「学习路线」里设定的主修路线，把核心课（实线）先通关，选修（虚线）按需补齐。", src: "路线规划" },
    { t: "善用 Ctrl + K 全局命令面板：不仅能搜课程和章节，还能直接搜你的划线笔记、切换主题或跳主修路线。", src: "全站导航" },
  ];
  const exportMarkdownReport = () => {
    const s = CATALOG.stats;
    let doneTotal = 0;
    const finishedList = [];
    const doingList = [];
    CATALOG.courses.forEach((c) => {
      const d = Math.min(getDoneCount(c), c.lessons);
      doneTotal += d;
      if (c.lessons > 0 && d >= c.lessons) finishedList.push(c);
      else if (d > 0) doingList.push({ c, d });
    });
    const pct = s.totalLessons ? Math.round((doneTotal / s.totalLessons) * 1000) / 10 : 0;
    const notes = readNotes();
    const lines = [
      `# ZeroToJobHub 学习报告`,
      ``,
      `> 导出时间：${new Date().toLocaleString("zh-CN")}`,
      ``,
      `## 学习总览`,
      `- 课程总数：${s.totalCourses} 门（${s.totalLessons.toLocaleString()} 节正课）`,
      `- 已完成正课：${doneTotal.toLocaleString()} 节（**${pct}%**）`,
      `- 连续学习：${streakDays()} 天`,
      `- 已学完课程：${finishedList.length} 门`,
      `- 正在学习：${doingList.length} 门`,
      `- 收藏课程：${favSet.size} 门`,
      `- 划线笔记：${notes.length} 条`,
      ``,
    ];
    if (doingList.length) {
      lines.push(`## 正在学习`);
      doingList.forEach(({ c, d }) => lines.push(`- ${c.shortTitle}（${d} / ${c.lessons} 节）`));
      lines.push(``);
    }
    if (finishedList.length) {
      lines.push(`## 已学完课程`);
      finishedList.forEach((c) => lines.push(`- [x] ${c.shortTitle}（${c.lessons} 节）`));
      lines.push(``);
    }
    if (notes.length) {
      lines.push(`## 我的划线与笔记`);
      const grouped = new Map();
      notes.forEach((n) => {
        const k = n.courseTitle || n.slug || "未分类";
        if (!grouped.has(k)) grouped.set(k, []);
        grouped.get(k).push(n);
      });
      grouped.forEach((arr, title) => {
        lines.push(`### ${title}`);
        arr.forEach((n) => {
          lines.push(`> ${n.text}`);
          if (n.note) lines.push(`- **笔记**：${n.note}`);
          if (n.lessonTitle) lines.push(`- *章节*：${n.lessonTitle}`);
          lines.push(``);
        });
      });
    }
    const blob = new Blob([lines.join("\n")], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = `ZeroToJobHub_学习报告_${todayKey()}.md`; a.click();
    URL.revokeObjectURL(url);
    toast("已导出 Markdown 学习报告");
  };

  // Apply all preferences to <html>
  const applyPrefs = (reRenderShelf) => {
    const t = themesById.get(prefs.uiTheme) || THEMES[0];
    document.documentElement.setAttribute("data-ui-theme", t.id);
    document.documentElement.setAttribute("data-theme", t.mode);
    document.documentElement.setAttribute("data-font", prefs.font);
    document.documentElement.setAttribute("data-size", prefs.size);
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
    document.querySelectorAll("[data-set-hero]").forEach((b) => b.classList.toggle("active", b.dataset.setHero === prefs.hero));
    const rmMode = prefs.rmOutline === "domain" ? "domain" : "expand";
    document.documentElement.dataset.rmOutline = rmMode;
    document.querySelectorAll("[data-set-rm-outline]").forEach((b) => b.classList.toggle("active", b.dataset.setRmOutline === rmMode));
    document.querySelectorAll("[data-set-scene]").forEach((b) => b.classList.toggle("active", b.dataset.setScene === prefs.scene));
    document.querySelectorAll("[data-set-reader-mode]").forEach((b) => b.classList.toggle("active", b.dataset.setReaderMode === prefs.readerMode));
    safeStorageSet("hub_reader_mode_v1", prefs.readerMode || "focus");

    if (syncTheme && readerOverlay.classList.contains("open")) applyThemeToIframe(t.mode);
    savePrefs();
    if (reRenderShelf && activeView === "shelf") renderShelf();
    else if (activeView === "roadmap") renderRoadmaps();
    else if (activeView === "today" && document.getElementById("tdMeshCanvas")) initTodayVisuals();
    if (activeView === "shelf") {
      const sp = document.getElementById("shelfSphereStage");
      if (sp && sp._paint) sp._paint();
    }
    if (typeof syncAllDroplets === "function") requestAnimationFrame(() => syncAllDroplets(false));
  };

  const toggleDayNight = () => {
    const cur = themesById.get(prefs.uiTheme) || THEMES[0];
    prefs.uiTheme = cur.mode === "light" ? "h" : "g";
    applyPrefs(false);
    toast("已切换主题：" + (themesById.get(prefs.uiTheme)?.name || ""));
  };
  document.getElementById("themeBtn").addEventListener("click", toggleDayNight);
  document.getElementById("readerThemeBtn").addEventListener("click", toggleDayNight);

  // Open / close settings
  const openSettings = () => {
    applyPrefs(false);
    settingsModal.classList.add("open");
    requestAnimationFrame(() => syncAllDroplets(true));
  };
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
        applyPrefs(false);
        toast("主题：" + t.name);
      }
      return;
    }
    const fb = e.target.closest("[data-set-font]");
    if (fb) { prefs.font = fb.dataset.setFont; applyPrefs(false); return; }
    const sb = e.target.closest("[data-set-size]");
    if (sb) { prefs.size = sb.dataset.setSize; applyPrefs(false); return; }
    const hb = e.target.closest("[data-set-hero]");
    if (hb) { prefs.hero = hb.dataset.setHero; applyPrefs(false); setView(activeView); return; }
    const rob = e.target.closest("[data-set-rm-outline]");
    if (rob) { prefs.rmOutline = rob.dataset.setRmOutline; applyPrefs(false); syncRoadmapSpy(); return; }
    const scb = e.target.closest("[data-set-scene]");
    if (scb) { prefs.scene = scb.dataset.setScene; applyPrefs(false); return; }
    const rmb = e.target.closest("[data-set-reader-mode]");
    if (rmb) {
      prefs.readerMode = rmb.dataset.setReaderMode;
      applyPrefs(false);
      toast(prefs.readerMode === "focus" ? "课程翻页：上一节 · 下一节" : "课程翻页：一直下滑连读");
      return;
    }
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
          readerMode: prefs.readerMode || "focus",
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
    if (!msg || typeof msg !== "object") return;
    if (msg.type === "ztjh:readerMode" && (msg.mode === "focus" || msg.mode === "scroll")) {
      prefs.readerMode = msg.mode;
      safeStorageSet("hub_reader_mode_v1", msg.mode);
      document.querySelectorAll("[data-set-reader-mode]").forEach((b) => b.classList.toggle("active", b.dataset.setReaderMode === msg.mode));
      savePrefs();
      return;
    }
    if (msg.type === "ztjh:anchor" && msg.slug && msg.id) {
      try {
        const amap = readAnchors();
        amap[msg.slug] = {
          id: String(msg.id),
          title: String(msg.title || "").slice(0, 64),
          y: typeof msg.y === "number" && msg.y >= 0 ? Math.round(msg.y) : 0,
          at: Date.now(),
        };
        safeStorageSetJson(LS_ANCHORS, amap);
      } catch (_) {}
      return;
    }
    if (msg.type === "ztjh:progress") {
      invalidateDoneCache();
      if (typeof msg.delta === "number" && msg.delta !== 0) bumpActivity(msg.delta);
      renderStats();
      const newFinished = CATALOG.courses.filter((c) => c.lessons > 0 && getDoneCount(c) >= c.lessons).length;
      if (newFinished > lastFinishedCount) {
        launchConfetti();
        toast("恭喜学完一门新课程");
      }
      lastFinishedCount = newFinished;
      renderSidebar();
      return;
    }
    if (msg.type === "ztjh:notes") {
      const nc = document.getElementById("notesOpenBtn");
      if (nc) nc.textContent = `我的笔记${msg.count ? ` (${msg.count})` : ""}`;
      return;
    }
    if (msg.type !== "ztjh:key") return;
    if (msg.action === "search") { closeReader(false); openCmdPalette(); }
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
    safeStorageSet(LS_SYNC_THEME, syncTheme ? "1" : "0");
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
       const raw = safeStorageGet(course.doneKey);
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
      document.getElementById("heroSub").textContent = `${s.totalCourses} 门教程 · 24 种语言 · ${s.totalLessons.toLocaleString()} 节正课`;
      resumeBtn.onclick = () => openReader(coursesBySlug.has("html-css-js-foundation") ? "html-css-js-foundation" : CATALOG.courses[0].slug);
    }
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
  // ---------- 旗舰首页（GitHub × Linear × Vercel 工程风格） ----------
  const DOMAIN_GRADIENTS = {
    start: ["#0ea5e9", "#0369a1"],
    dev: ["#2563eb", "#1d4ed8"],
    client: ["#e11d48", "#9f1239"],
    ai: ["#7c3aed", "#4c1d95"],
    hw: ["#0d9488", "#115e59"],
    biz: ["#ea580c", "#9a3412"],
    finance: ["#d97706", "#92400e"],
    life: ["#059669", "#065f46"],
  };
  const renderToday = () => {
    if (!todayRoot) return;
    markVisit();
    const s = CATALOG.stats;
    let doneTotal = 0;
    CATALOG.courses.forEach((c) => { doneTotal += Math.min(getDoneCount(c), c.lessons); });
    const globalPct = s.totalLessons ? Math.round((doneTotal / s.totalLessons) * 1000) / 10 : 0;
    const finished = CATALOG.courses.filter((c) => c.lessons > 0 && getDoneCount(c) >= c.lessons).length;
    const streak = streakDays();
    const roadmaps = CATALOG.roadmaps || [];

    const lastSlug = getLastSlug();
    const cont = (lastSlug && coursesBySlug.get(lastSlug))
      || historyList.map((x) => coursesBySlug.get(x)).find(Boolean)
      || CATALOG.courses.find((c) => c.slug === "html-css-js-foundation")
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

    // ① Hero 3D 扇形封面叠放：优先挑选 3 门带真实插图封面的代表课
    const customCoverPool = CATALOG.courses.filter((c) => hasCustomCover(c));
    const pickWithCover = (preferredSlugs) => {
      const picked = [];
      const seen = new Set();
      const add = (c) => { if (c && !seen.has(c.slug) && hasCustomCover(c)) { seen.add(c.slug); picked.push(c); } };
      add(cont);
      preferredSlugs.forEach((sl) => add(coursesBySlug.get(sl)));
      for (const grp of ["ai", "dev", "life", "client", "biz"]) {
        if (picked.length >= 3) break;
        add(customCoverPool.find((c) => c.group === grp && !seen.has(c.slug)));
      }
      for (const c of customCoverPool) {
        if (picked.length >= 3) break;
        add(c);
      }
      while (picked.length < 3 && CATALOG.courses[picked.length]) {
        const fb = CATALOG.courses[picked.length];
        if (!seen.has(fb.slug)) { seen.add(fb.slug); picked.push(fb); }
      }
      return picked.slice(0, 3);
    };
    const deckCourses = pickWithCover(["vibe-coding-course", "python-zero-to-job", "ai-pm-course", "practical-english-course"]);
    const deckHtml = deckCourses.map((c, i) => `
      <button type="button" class="fl-deck-card c${i}" data-open="${esc(c.slug)}" title="${esc(c.shortTitle)}">
        ${renderCoverMedia(c, "fl-deck-img", 'width="640" height="360" decoding="async"')}
        <span class="fl-deck-cap">${esc(c.shortTitle.replace(/（.*?）/, ""))}</span>
      </button>`).join("");

    // ③ 今日精进清单 & 近 28 天热力图
    const doneTasks = readTodayTasks();
    const tasks = [
      { id: "continue", title: `继续《${cont.shortTitle.replace(/（.*?）/, "")}》`, sub: `第 ${Math.min(contDone + 1, cont.lessons)} / ${cont.lessons} 课 · 从断点接着读`, slug: cont.slug },
      { id: "new", title: `开一门新课：${rec.shortTitle.replace(/（.*?）/, "")}`, sub: `${rec.lessons} 课 · ${rec.prereqLevel || "零基础"} · 同分类顺序的下一门`, slug: rec.slug },
      { id: "favs", title: favSet.size ? `整理收藏夹（${favSet.size} 门）` : "挑 3 门课加入收藏", sub: favSet.size ? "学完的移出，留下真正要补的" : "在书架点卡片右上角 ☆ 建立自己的清单", slug: "" },
    ];
    const tasksHtml = tasks.map((t) => `
      <button type="button" class="td-task ${doneTasks.includes(t.id) ? "done" : ""}" data-td-task="${t.id}" data-td-open="${esc(t.slug)}">
        <span class="td-task-box" data-td-check="${t.id}">✓</span>
        <span><span class="td-task-title">${esc(t.title)}</span><span class="td-task-sub">${esc(t.sub)}</span></span>
      </button>`).join("");

    // B2: 12 周 GitHub 风格贡献热力日历 + 本周学习目标环
    const daysSet = new Set(readDays());
    const actMap = readActivity();
    const cells = [];
    let wkCount = 0;
    for (let i = 83; i >= 0; i--) {
      const d = new Date(); d.setDate(d.getDate() - i);
      const k = dayKey(d);
      const hits = Number(actMap[k]) || (daysSet.has(k) ? 1 : 0);
      if (i < 7) wkCount += hits;
      const lv = hits <= 0 ? "" : (hits >= 6 ? "lv4" : (hits >= 4 ? "lv3" : (hits >= 2 ? "lv2" : "lv1")));
      cells.push(`<i class="hm-cell ${lv}" title="${k} · ${hits ? hits + " 次学习动作" : "无记录"}"></i>`);
    }
    const wkTarget = 10;
    const wkPct = Math.min(1, wkCount / wkTarget);
    const wkCirc = 56.55;
    const heatHtml = `<div class="hm-wrap">
      <div class="hm-top">
        <span>近 12 周学习热力</span>
        <span class="wk-goal" title="本周学习动作目标 ${wkTarget} 次">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <circle class="wk-goal-bg" cx="12" cy="12" r="9" fill="none" stroke-width="2.6"/>
            <circle class="wk-goal-fg" cx="12" cy="12" r="9" fill="none" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="${wkCirc}" stroke-dashoffset="${(wkCirc * (1 - wkPct)).toFixed(2)}"/>
          </svg>
          本周 ${wkCount}/${wkTarget}
        </span>
      </div>
      <div class="hm-grid" aria-label="近 12 周学习贡献热力图">${cells.join("")}</div>
      <div class="hm-legend"><span>少</span><i class="hm-cell"></i><i class="hm-cell lv1"></i><i class="hm-cell lv2"></i><i class="hm-cell lv3"></i><i class="hm-cell lv4"></i><span>多</span></div>
    </div>`;

    // B4: 上次阅读的具体章节锚点直达
    const contAnchor = readAnchors()[cont.slug];
    const anchorChipHtml = (contAnchor && contAnchor.id && contAnchor.title)
      ? `<button type="button" class="fl-anchor-chip" data-open="${esc(cont.slug)}" data-open-anchor="${esc(contAnchor.id)}" title="直达上次停下的章节">↳ 上次读到：${esc(contAnchor.title.slice(0, 28))}</button>`
      : "";
    const tipObj = CURATED_TIPS[(new Date().getDate() + new Date().getMonth() * 3) % CURATED_TIPS.length];
    const tipStripHtml = `<div class="fl-tip-strip fl-scroll-reveal" aria-label="今日贴士">
      <span class="fl-tip-badge">今日贴士</span>
      <span class="fl-tip-text">${esc(tipObj.t)}</span>
      <span class="fl-tip-src">${esc(tipObj.src)}</span>
    </div>`;

    const recentSlugs = historyList.filter((x) => coursesBySlug.has(x) && x !== cont.slug).slice(0, 4);
    const recentStripHtml = recentSlugs.length
      ? `<div class="fl-recent-strip"><span class="fl-recent-label">最近阅读</span>${recentSlugs.map((sl) => {
          const c = coursesBySlug.get(sl);
          return `<button type="button" class="fl-recent-chip" data-open="${esc(sl)}"><span class="fl-dot" style="background:${esc(c.accent || "#0969da")}"></span>${esc(c.shortTitle.replace(/（.*?）/, ""))}</button>`;
        }).join("")}</div>`
      : "";

    // ⑤ 八大学科领域矩阵（配极简离线线性 SVG 图标）
    const DOMAIN_ICONS = {
      start: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><polygon points="16.2 7.8 14.1 14.1 7.8 16.2 9.9 9.9 16.2 7.8"/></svg>',
      dev: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>',
      client: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="2.5" width="12" height="19" rx="2.5"/><line x1="12" y1="18" x2="12.01" y2="18"/></svg>',
      ai: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.9 5.3L19 10.2l-5.1 1.9L12 17.4l-1.9-5.3L5 10.2l5.1-1.9z"/><path d="M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/></svg>',
      hw: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="7" width="10" height="10" rx="1.8"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/></svg>',
      biz: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="12 2.5 21 7.5 12 12.5 3 7.5 12 2.5"/><polyline points="3 12.5 12 17.5 21 12.5"/><polyline points="3 17 12 21.5 21 17"/></svg>',
      finance: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="12" y1="3" x2="12" y2="21"/><polyline points="4 17 8 10 12 14 16 8 20 12"/></svg>',
      life: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>',
    };
    const domCounts = s.domainCounts || {};
    const domainsHtml = DOMAINS.map((d) => {
      const cnt = domCounts[d.id] || CATALOG.courses.filter((c) => c.group === d.id).length;
      const [ca, cb] = DOMAIN_GRADIENTS[d.id] || [d.accent || "#0969da", "#0550ae"];
      const ico = DOMAIN_ICONS[d.id] || DOMAIN_ICONS.dev;
      return `<button type="button" class="fl-dom-tile" style="--dc-a:${ca};--dc-b:${cb}" data-fl-dom="${esc(d.id)}">
        <span class="fl-dom-top"><span class="fl-dom-ico">${ico}</span><span class="fl-dom-cnt">${cnt} 门</span></span>
        <span class="fl-dom-title"><span>${esc(d.label)}</span><span aria-hidden="true">›</span></span>
      </button>`;
    }).join("");

    // ⑥ 3 条横向课程海报橱窗轨
    const pickRail = (filterFn, limit) => {
      const withCover = [];
      const fallback = [];
      for (const c of CATALOG.courses) {
        if (!filterFn(c)) continue;
        if (hasCustomCover(c)) withCover.push(c);
        else fallback.push(c);
      }
      return withCover.concat(fallback).slice(0, limit);
    };
    const rails = [
      { id: "zero", title: "零基础人气起步", sub: "无需先修 · 直接开读", items: pickRail((c) => (c.prereqLevel || "零基础") === "零基础" && (c.group === "start" || c.group === "dev" || c.group === "ai"), 10) },
      { id: "ai-dev", title: "AI 与编程实战精选", sub: "大模型・全栈・工程落地", items: pickRail((c) => c.group === "ai" || c.group === "dev" || c.group === "client", 10) },
      { id: "biz-life", title: "商业・设计・生活好课", sub: "产品・财税・体态与兴趣", items: pickRail((c) => c.group === "biz" || c.group === "finance" || c.group === "life" || c.group === "hw", 10) },
    ];
    const renderRail = (r) => {
      if (!r.items.length) return "";
      const cards = r.items.map((c) => {
        const trName = tracksById.get(c.track)?.short || "";
        return `<button type="button" class="fl-poster" data-open="${esc(c.slug)}">
          <div class="fl-poster-media">${renderCoverMedia(c, "fl-poster-img", 'width="480" height="270" loading="lazy" decoding="async"')}</div>
          <div class="fl-poster-title">${esc(c.shortTitle.replace(/（.*?）/, ""))}</div>
          <div class="fl-poster-sub">${esc(trName)} · ${c.lessons} 课 · ${esc(c.prereqLevel || "零基础")}</div>
        </button>`;
      }).join("");
      return `<section class="fl-rail fl-scroll-reveal">
        <div class="fl-sec-head">
          <div><h2>${esc(r.title)}</h2><span>${esc(r.sub)}</span></div>
          <div class="fl-sec-head-right">
            <button type="button" class="fl-rail-btn" data-rail-scroll="flRail-${r.id}" data-rail-dir="-1" aria-label="向左滚动">‹</button>
            <button type="button" class="fl-rail-btn" data-rail-scroll="flRail-${r.id}" data-rail-dir="1" aria-label="向右滚动">›</button>
          </div>
        </div>
        <div class="fl-rail-wrap"><div class="fl-rail-track" id="flRail-${r.id}">${cards}</div></div>
      </section>`;
    };

    // ⑦ 精选学习路线（优先置顶主修路线，复用多彩紧凑椭圆胶囊链卡片）
    const isDarkMode = document.documentElement.getAttribute("data-theme") === "dark";
    const pillPalette = isDarkMode ? PILL_COLORS_DARK : PILL_COLORS_LIGHT;
    const featuredRms = [];
    const primaryRm = primaryRmId ? roadmaps.find((r) => r.id === primaryRmId) : null;
    if (primaryRm) featuredRms.push(primaryRm);
    const curRm = roadmaps.find((r) => (r.steps || []).includes(cont.slug));
    if (curRm && !featuredRms.includes(curRm)) featuredRms.push(curRm);
    for (const r of roadmaps) {
      if (featuredRms.length >= 3) break;
      if (!featuredRms.includes(r) && (r.steps || []).length >= 4) featuredRms.push(r);
    }
    const rmHtml = featuredRms.map((r) => renderRoadmapCard(r, pillPalette)).join("");

    todayRoot.innerHTML = `
      <section class="fl-hero" aria-label="首页精选橱窗">
        <canvas class="td-mesh-canvas" id="tdMeshCanvas" aria-hidden="true"></canvas>
        <div class="fl-horizon-grid" aria-hidden="true"></div>
        <div class="fl-hero-copy">
          <span class="fl-eyebrow"><i aria-hidden="true"></i><span id="flEyebrowTxt">${dateText()} · ${greeting()} · 100% 离线</span><span class="fl-live-clock" id="flLiveClock">${pad2(new Date().getHours())}:${pad2(new Date().getMinutes())}</span></span>
          <h1>从零基础到<span class="fl-grad-txt">实战精通</span></h1>
          <p class="fl-hero-sub">${CATALOG.courses.length} 门结构化课程、${s.totalLessons.toLocaleString()} 节正课、${roadmaps.length} 条学习路线。零广告、零联网依赖，打开即学。</p>
          <div class="fl-hero-actions">
            <button type="button" class="btn btn-accent btn-pill" data-open="${esc(cont.slug)}" ${contAnchor?.id ? `data-open-anchor="${esc(contAnchor.id)}"` : ""}>${contDone > 0 ? "继续阅读 →" : "开始第 1 课 →"}</button>
            <button type="button" class="btn btn-ghost btn-pill" data-fl-open-shelf="1">浏览全部课程</button>
            <button type="button" class="btn btn-pill" data-fl-open-zero="1">零基础直达</button>
            <button type="button" class="td-plain-action" id="tdShuffle">↻ 随机一门</button>
          </div>
        </div>
        <div class="fl-deck" id="flDeck" aria-label="精选课程封面展示"><div class="fl-deck-inner">${deckHtml}</div></div>
      </section>

      <div class="fl-metrics fl-scroll-reveal" aria-label="学习统计">
        <div><span class="fl-metric-idx">COURSES</span><b data-tick="${CATALOG.courses.length}">${CATALOG.courses.length}</b><span>门系统课程</span></div>
        <div><span class="fl-metric-idx">LESSONS</span><b data-tick="${s.totalLessons}" data-tick-comma="1">${s.totalLessons.toLocaleString()}</b><span>节正课内容</span></div>
        <div><span class="fl-metric-idx">STREAK</span><b data-tick="${streak}">${streak}</b><span>天连续学习</span></div>
        <div><span class="fl-metric-idx">COMPLETED</span><b data-tick="${finished}">${finished}</b><span>门课程已学完</span></div>
        <div><span class="fl-metric-idx">PROGRESS</span><b data-tick="${globalPct}" data-tick-suffix="%" data-tick-dec="${globalPct % 1 !== 0 ? 1 : 0}">${globalPct}%</b><span>总进度 (${doneTotal.toLocaleString()} 节)</span></div>
      </div>

      ${tipStripHtml}

      <div class="fl-bento fl-scroll-reveal">
        <article class="fl-continue">
          <div class="td-panel-head">
            <h3>断点续读</h3>
            <span class="td-muted-num">${esc(tracksById.get(cont.track)?.short || "精选")} · ${esc(cont.prereqLevel || "零基础")}</span>
          </div>
          <div class="fl-cont-body">
            <div class="fl-cont-media" data-open="${esc(cont.slug)}" ${contAnchor?.id ? `data-open-anchor="${esc(contAnchor.id)}"` : ""} role="button" tabindex="0" aria-label="打开 ${esc(cont.shortTitle)}">
              ${renderCoverMedia(cont, "fl-cont-img", 'width="480" height="270" decoding="async"')}
            </div>
            <div class="fl-cont-copy">
              <h3>${esc(cont.shortTitle.replace(/（.*?）/, ""))}</h3>
              <p>${esc((cont.summary || "").slice(0, 76))}</p>
              ${anchorChipHtml}
              <div class="td-featured-prog" style="margin-bottom:4px">
                <div class="td-prog-track"><i style="width:${contPct}%"></i></div>
                <span>${contDone}/${cont.lessons} · ${contPct}%</span>
              </div>
              <div class="fl-cont-actions">
                <button type="button" class="btn btn-accent btn-pill" style="height:36px;padding:0 18px;font-size:13.5px" data-open="${esc(cont.slug)}" ${contAnchor?.id ? `data-open-anchor="${esc(contAnchor.id)}"` : ""}>${contDone > 0 ? "接着学" : "开始学"}</button>
                <button type="button" class="td-plain-action" data-fav="${esc(cont.slug)}">${favSet.has(cont.slug) ? "★ 已收藏" : "☆ 收藏"}</button>
              </div>
            </div>
          </div>
          ${recentStripHtml}
        </article>

        <article class="td-panel">
          <div class="td-panel-head">
            <h3>今日精进清单</h3>
            <span class="td-muted-num">${doneTasks.length} / ${tasks.length}</span>
          </div>
          <div class="td-check-list">${tasksHtml}</div>
          <div class="td-rhythm">${heatHtml}</div>
        </article>
      </div>

      ${(() => {
        const pv = PREVIEW_SNIPPETS.find((x) => x.id === _activePreviewId) || PREVIEW_SNIPPETS[0];
        const slugOk = coursesBySlug.has(pv.slug) ? pv.slug : cont.slug;
        return `<section class="fl-preview-win fl-scroll-reveal" id="flPreviewWin" aria-label="精选课程代码与技巧预览">
          <div class="fpw-head">
            <span class="fpw-dots" aria-hidden="true"><i></i><i></i><i></i></span>
            <div class="fpw-tabs" role="tablist" aria-label="切换预览主题">
              ${PREVIEW_SNIPPETS.map((it) => `<button type="button" role="tab" aria-selected="${it.id === pv.id}" class="fpw-tab ${it.id === pv.id ? "active" : ""}" data-fpw-tab="${it.id}">${esc(it.label)}</button>`).join("")}
            </div>
          </div>
          <div class="fpw-body">
            <pre class="fpw-code"><code>${pv.code}</code></pre>
            <div class="fpw-side">
              <div>
                <div class="fpw-tag">${esc(pv.tag)}</div>
                <h3>${esc(pv.title)}</h3>
                <p>${esc(pv.desc)}</p>
              </div>
              <button type="button" class="btn btn-accent btn-pill" style="align-self:flex-start;height:36px;padding:0 18px;font-size:13px" data-open="${esc(slugOk)}">打开这门课 →</button>
            </div>
          </div>
        </section>`;
      })()}

      <section class="fl-scroll-reveal" aria-label="八大学科领域">
        <div class="fl-sec-head">
          <div><h2>探索八大领域</h2><span>覆盖工程、AI、硬件、商业、金融与生活全栈知识图谱</span></div>
          <button type="button" class="td-link-btn" data-fl-open-shelf="1">全部 ${CATALOG.courses.length} 门 ›</button>
        </div>
        <div class="fl-domains">${domainsHtml}</div>
      </section>

      ${rails.map(renderRail).join("")}

      <section class="fl-scroll-reveal" aria-label="精选学习路线">
        <div class="fl-sec-head">
          <div><h2>精选学习路线</h2><span>先修顺序闭环 · 设为「主修」后自动置顶</span></div>
          <button type="button" class="td-link-btn" data-fl-open-rm="1">查看全部 ${roadmaps.length} 条路线 ›</button>
        </div>
        <div class="fl-roadmaps">${rmHtml}</div>
      </section>`;
    initTodayVisuals();
  };

  const launchConfetti = () => {
    if (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches) return;
    if (document.getElementById("ztjhConfetti")) return;
    const cv = document.createElement("canvas");
    cv.id = "ztjhConfetti";
    cv.setAttribute("aria-hidden", "true");
    cv.style.cssText = "position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:260;";
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const W = window.innerWidth;
    const H = window.innerHeight;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    document.body.appendChild(cv);
    const ctx = cv.getContext("2d");
    if (!ctx) { cv.remove(); return; }
    ctx.scale(dpr, dpr);
    const colors = ["#0969da", "#1a7f37", "#d97706", "#8250df", "#cf222e", "#0e7490"];
    const pieces = Array.from({ length: 78 }, (_, idx) => {
      const fromLeft = idx % 2 === 0;
      return {
        x: fromLeft ? W * 0.24 : W * 0.76,
        y: H * 0.34,
        vx: (fromLeft ? 1 : -1) * (2 + Math.random() * 5.2) + (Math.random() - 0.5) * 3,
        vy: -5.5 - Math.random() * 6.5,
        w: 6 + Math.random() * 5,
        h: 4 + Math.random() * 4,
        rot: Math.random() * Math.PI * 2,
        vr: (Math.random() - 0.5) * 0.28,
        color: colors[idx % colors.length],
        life: 1,
      };
    });
    const tick = () => {
      ctx.clearRect(0, 0, W, H);
      let alive = 0;
      for (const p of pieces) {
        p.x += p.vx;
        p.y += p.vy;
        p.vy += 0.24;
        p.vx *= 0.992;
        p.rot += p.vr;
        p.life -= 0.013;
        if (p.life <= 0 || p.y > H + 24) continue;
        alive++;
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.rot);
        ctx.globalAlpha = Math.max(0, Math.min(1, p.life));
        ctx.fillStyle = p.color;
        ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
        ctx.restore();
      }
      if (alive > 0) requestAnimationFrame(tick);
      else cv.remove();
    };
    requestAnimationFrame(tick);
  };
  let lastFinishedCount = CATALOG.courses.filter((c) => c.lessons > 0 && getDoneCount(c) >= c.lessons).length;
  const toggleTodayTask = (id) => {
    const arr = readTodayTasks();
    const i = arr.indexOf(id);
    if (i >= 0) arr.splice(i, 1); else { arr.push(id); bumpActivity(1); }
    saveTodayTasks(arr);
    if (activeView === "today") renderToday();
    if (i < 0 && arr.length >= 3) {
      launchConfetti();
      toast("今日精进清单 3/3 全部完成，太棒了");
    } else {
      toast(i >= 0 ? "已取消该任务" : "任务打勾，继续保持");
    }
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
      
    </div>`;
    const statusHtml = IS_FILE ? "" : `<div class="status-chips" role="group" aria-label="学习状态">
      <button type="button" class="status-chip ${activeStatus === "doing" ? "active" : ""}" data-status="doing">在学</button>
      <button type="button" class="status-chip ${activeStatus === "todo" ? "active" : ""}" data-status="todo">未开始</button>
      <button type="button" class="status-chip ${activeStatus === "done" ? "active" : ""}" data-status="done">已学完</button>
    </div>`;
    const tagToggleBtn = `<button type="button" class="tag-toggle-btn ${tagsExpanded || activeTag !== "all" ? "active" : ""}" id="tagToggleBtn" aria-expanded="${tagsExpanded ? "true" : "false"}">${activeTag !== "all" ? `标签：${esc(activeTag)}` : "标签快筛"} ${tagsExpanded ? "▴" : "▾"}</button>`;
    const notesCnt = readNotes().length;
    const notesBtnHtml = `<button type="button" class="notes-open-btn" id="notesOpenBtn">我的笔记${notesCnt ? ` (${notesCnt})` : ""}</button>`;
    const vmSegHtml = `<div class="view-mode-seg" role="group" aria-label="书架视图">
      <button type="button" class="vm-btn ${shelfViewMode === "grid" ? "active" : ""}" data-shelf-mode="grid" title="海报网格">网格</button>
      <button type="button" class="vm-btn ${shelfViewMode === "list" ? "active" : ""}" data-shelf-mode="list" title="紧凑列表">列表</button>
      <button type="button" class="vm-btn ${shelfViewMode === "board" ? "active" : ""}" data-shelf-mode="board" title="进度看板">看板</button>
    </div>`;
    const tagChipsHtml = `<div class="tag-filter-row${tagsExpanded ? "" : " is-collapsed"}" id="tagFilterRow" role="group" aria-label="按语言与特性快筛">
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
    trackChips.innerHTML = levelHtml + statusHtml + tagToggleBtn + notesBtnHtml + vmSegHtml + `<span class="result-meta-wrap"><span class="result-meta" id="resultMeta"></span><button type="button" class="result-reset-btn hidden" id="inlineResetBtn" data-reset-filters="1">× 重置筛选</button></span>` + tagChipsHtml;
    syncBeginnerBtn();
    requestAnimationFrame(() => syncAllDroplets(false));
  };
  trackChips.addEventListener("change", (e) => {
    if (e.target && e.target.id === "shelfSortSelect") {
      activeSort = e.target.value;
      renderShelf();
    }
  });
  trackChips.addEventListener("click", (e) => {
    const tgb = e.target.closest("#tagToggleBtn");
    if (tgb) {
      tagsExpanded = !tagsExpanded;
      const row = document.getElementById("tagFilterRow");
      if (row) row.classList.toggle("is-collapsed", !tagsExpanded);
      tgb.setAttribute("aria-expanded", tagsExpanded ? "true" : "false");
      tgb.classList.toggle("active", tagsExpanded || activeTag !== "all");
      tgb.textContent = `${activeTag !== "all" ? `标签：${activeTag}` : "标签快筛"} ${tagsExpanded ? "▴" : "▾"}`;
      return;
    }
    const tg = e.target.closest("[data-tag]");
    if (tg) {
      activeTag = activeTag === tg.dataset.tag ? "all" : tg.dataset.tag;
      trackChips.querySelectorAll("[data-tag]").forEach((b) => b.classList.toggle("active", b.dataset.tag === activeTag));
      const tb = document.getElementById("tagToggleBtn");
      if (tb) {
        tb.classList.toggle("active", tagsExpanded || activeTag !== "all");
        tb.textContent = `${activeTag !== "all" ? `标签：${activeTag}` : "标签快筛"} ${tagsExpanded ? "▴" : "▾"}`;
      }
      renderShelf();
      return;
    }
    const lv = e.target.closest("[data-level]");
    if (lv) {
      activeLevel = lv.dataset.level;
      trackChips.querySelectorAll("[data-level]").forEach((b) => b.classList.toggle("active", b.dataset.level === activeLevel));
      syncBeginnerBtn();
      syncDropletContainer(lv.closest(".status-chips"), false);
      renderShelf();
      return;
    }
    const vm = e.target.closest("[data-shelf-mode]");
    if (vm) {
      shelfViewMode = vm.dataset.shelfMode;
    safeStorageSet(LS_SHELF_MODE, shelfViewMode);
      trackChips.querySelectorAll("[data-shelf-mode]").forEach((b) => b.classList.toggle("active", b.dataset.shelfMode === shelfViewMode));
      syncDropletContainer(vm.closest(".view-mode-seg"), false);
      renderShelf();
      return;
    }
    if (e.target.closest("#notesOpenBtn")) {
      openNotesModal();
      return;
    }
    const st = e.target.closest("[data-status]");
    if (st) {
      activeStatus = activeStatus === st.dataset.status ? "all" : st.dataset.status;
      trackChips.querySelectorAll("[data-status]").forEach((b) => b.classList.toggle("active", b.dataset.status === activeStatus));
      syncDropletContainer(st.closest(".status-chips"), false);
      renderShelf();
      return;
    }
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
    const labelHits = hits.length ? hits : (masterHit ? [`实战要点命中：${q}`] : (termHit ? [`正文关键词：${q}`] : []));
    return { matched: metaHit || masterHit || hits.length > 0 || termHit, hits: labelHits };
  };

  const prereqClass = (lvl) => lvl === "需先修" ? "pr-req" : "pr-zero";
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
      <article class="course-card shelf-stagger" data-preview-slug="${esc(c.slug)}" style="--card-accent:${esc(c.accent)}">
        <div class="card-cover-wrap" data-open="${esc(c.slug)}" role="button" tabindex="0" aria-label="打开 ${esc(c.shortTitle)}">
          ${renderCoverMedia(c, "card-cover", 'width="640" height="360" loading="lazy" decoding="async" fetchpriority="low"')}
          <button type="button" class="fav-overlay ${isFav ? "active" : ""}" data-fav="${esc(c.slug)}" title="${isFav ? "取消收藏" : "加入收藏"}" aria-label="${isFav ? "取消收藏" : "加入收藏"}">${isFav ? "★" : "☆"}</button>
        </div>
        <div class="card-body">
          <div class="card-eyebrow">${done > 0 && done < c.lessons ? '<span class="card-live-dot" title="正在学习"></span>' : `<span class="lvl-dot ${prereqClass(lvl)}" aria-hidden="true"></span>`}<span>${esc(metaParts.join(" · "))}</span></div>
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
        shelfRoot.innerHTML = `<div class="empty-box">当前筛选条件下暂无课程（例如该分类以需先修课为主）<div style="margin-top:12px"><button type="button" class="btn btn-ghost" data-reset-filters="1">重置全部筛选</button></div></div>`;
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
      if (shelfViewMode === "list") {
        const rows = ordered.map((x) => {
          const c = x.course;
          const d = Math.min(getDoneCount(c), c.lessons);
          const pct = c.lessons ? Math.round((d / c.lessons) * 100) : 0;
          const tr = tracksById.get(c.track)?.short || "";
          const isFav = favSet.has(c.slug);
          return `<div class="shelf-row shelf-stagger" data-preview-slug="${esc(c.slug)}">
            <button type="button" class="shelf-row-title" data-open="${esc(c.slug)}">${d > 0 && d < c.lessons ? '<span class="card-live-dot"></span>' : `<span class="shelf-row-dot" style="background:${esc(c.accent)}"></span>`}<span>${ordBadge(c, showOrd && activeSort === "default")}${esc(c.shortTitle.replace(/（.*?）/, ""))}</span></button>
            <span class="shelf-row-track">${esc(tr)}</span>
            <span class="shelf-row-lessons">${c.lessons} 节</span>
            <span class="shelf-row-prog"><span class="card-prog-bar"><span class="card-prog-fill" style="width:${pct}%"></span></span>${pct}%</span>
            <span>${prereqBadge(c)}</span>
            <button type="button" class="shelf-row-fav ${isFav ? "active" : ""}" data-fav="${esc(c.slug)}" title="${isFav ? "取消收藏" : "加入收藏"}">${isFav ? "★" : "☆"}</button>
          </div>`;
        }).join("");
        return `<div class="shelf-list-wrap">${rows}</div>`;
      }
      return `<div class="cards-grid">${ordered.map((x) => renderCard(x.course, x.hits, showOrd && activeSort === "default")).join("")}</div>`;
    };

    if (shelfViewMode === "board") {
      const cols = { todo: [], doing: [], done: [] };
      const allOrdered = activeSort !== "default" ? sortItems(filtered) : filtered;
      allOrdered.forEach((x) => {
        const d = Math.min(getDoneCount(x.course), x.course.lessons);
        if (x.course.lessons > 0 && d >= x.course.lessons) cols.done.push({ c: x.course, d });
        else if (d > 0) cols.doing.push({ c: x.course, d });
        else cols.todo.push({ c: x.course, d });
      });
      const renderCol = (key, title, arr) => {
        const cap = 60;
        const body = arr.slice(0, cap).map(({ c, d }) => {
          const pct = c.lessons ? Math.round((d / c.lessons) * 100) : 0;
          return `<button type="button" class="board-card shelf-stagger" data-open="${esc(c.slug)}" data-preview-slug="${esc(c.slug)}">
            <span class="board-card-title">${esc(c.shortTitle.replace(/（.*?）/, ""))}</span>
            <span class="card-prog-bar"><span class="card-prog-fill" style="width:${pct}%"></span></span>
            <span class="board-card-meta"><span>${esc(tracksById.get(c.track)?.short || "")}</span><span>${d}/${c.lessons} 节</span></span>
          </button>`;
        }).join("") || `<div class="board-more-hint">暂无课程</div>`;
        const extra = arr.length > cap ? `<div class="board-more-hint">仅显示前 ${cap} 门，可通过分类/搜索缩小范围</div>` : "";
        return `<div class="board-col"><div class="board-col-head"><span>${title}</span><b>${arr.length}</b></div><div class="board-list">${body}${extra}</div></div>`;
      };
      shelfRoot.innerHTML = `<div class="shelf-board">${renderCol("todo", "未开始", cols.todo)}${renderCol("doing", "学习中", cols.doing)}${renderCol("done", "已学完", cols.done)}</div>`;
      return;
    }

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

  // Roadmaps (Ultra-compact wrapping Oval Pill Chain with distinct per-step soft colors — pure CSS, zero JS layout cost)
  const PILL_COLORS_LIGHT = [
    "#0550ae", "#0e7490", "#116329", "#6639ba", "#a40e26", "#9a6700",
    "#0969da", "#0f766e", "#8250df", "#bc4c00", "#3730a3", "#0369a1",
  ];
  const PILL_COLORS_DARK = [
    "#5ea9ff", "#22d3ee", "#34d399", "#c084fc", "#fb7185", "#fbbf24",
    "#60a5fa", "#2dd4bf", "#d8b4fe", "#fb923c", "#a5b4fc", "#38bdf8",
  ];
  const renderRoadmapCard = (r, pillPalette) => {
    const validSteps = r.steps.filter((sl) => coursesBySlug.has(sl));
    const coreCount = Number.isInteger(r.coreCount) && r.coreCount > 0 && r.coreCount < r.steps.length ? r.coreCount : 0;
    const doneCount = validSteps.filter((sl) => {
      const c = coursesBySlug.get(sl);
      return c && c.lessons > 0 && getDoneCount(c) >= c.lessons;
    }).length;
    const pct = validSteps.length ? Math.round((doneCount / validSteps.length) * 100) : 0;
    const hasOpt = coreCount > 0 && coreCount < validSteps.length;
    const isPrimary = primaryRmId === r.id;

    const itemsHtml = validSteps.map((sl, idx) => {
      const c = coursesBySlug.get(sl);
      const nextC = idx < validSteps.length - 1 ? coursesBySlug.get(validSteps[idx + 1]) : null;
      const dc = getDoneCount(c);
      const done = c.lessons > 0 && dc >= c.lessons;
      const inProg = !done && dc > 0;
      const isOpt = coreCount > 0 && idx >= coreCount;
      const nextDone = Boolean(nextC && nextC.lessons > 0 && getDoneCount(nextC) >= nextC.lessons);
      const nextOpt = coreCount > 0 && (idx + 1) >= coreCount;
      const segCls = done && nextDone ? "seg-done" : (nextOpt ? "seg-opt" : (done || inProg ? "seg-active" : ""));
      const lp = c.lessons ? Math.round((dc / c.lessons) * 100) : 0;
      const title = c.shortTitle.replace(/（.*?）/, "");
      const cls = ["pill-oval", done ? "done" : "", inProg ? "prog" : "", isOpt ? "opt" : "", idx === 0 ? "is-start" : ""].filter(Boolean).join(" ");
      const pc = pillPalette[(idx + (hashSlug(r.id) % pillPalette.length)) % pillPalette.length];
      return `<li class="pill-step ${segCls}" style="--pc:${pc}">
        <button type="button" class="${cls}" style="--pill-pct:${done ? 100 : lp}%" data-open="${esc(sl)}" title="${esc(c.shortTitle)} · ${c.lessons} 课${isOpt ? "（选修）" : ""}">
          <span class="pill-num">${done ? "✓" : String(idx + 1).padStart(2, "0")}</span>
          <span class="pill-name">${esc(title)}</span>
          ${inProg ? `<span class="pill-pct">${lp}%</span>` : ""}
        </button>
      </li>`;
    }).join("");

    const rootTitle = r.title.replace(/（.*?）/, "");
    return `<article class="roadmap-card pill-rm-card" id="rm-card-${esc(r.id)}">
      <header class="pill-rm-head">
        <div class="pill-rm-title-wrap">
          <h3 class="pill-rm-title">${esc(rootTitle)}</h3>
          <p class="pill-rm-desc" title="${esc(r.desc)}">${esc(r.desc)}</p>
        </div>
        <div class="pill-rm-meta">
          <button type="button" class="rm-set-primary ${isPrimary ? "active" : ""}" data-set-primary-rm="${esc(r.id)}">${isPrimary ? "★ 当前主修" : "设为主修"}</button>
          ${hasOpt ? `<span class="pill-rm-opt-hint">虚线=选修</span>` : ""}
          <span>${doneCount}/${validSteps.length} · ${pct}%</span>
          <div class="pill-rm-bar"><i style="width:${pct}%"></i></div>
        </div>
      </header>
      <ol class="pill-chain" aria-label="${esc(rootTitle)}课程顺序">${itemsHtml}</ol>
    </article>`;
  };
  const renderRoadmaps = () => {
    const isDarkMode = document.documentElement.getAttribute("data-theme") === "dark";
    const pillPalette = isDarkMode ? PILL_COLORS_DARK : PILL_COLORS_LIGHT;
    const allRms = CATALOG.roadmaps || [];
    const getRmStats = (r) => {
      const validSteps = r.steps.filter((sl) => coursesBySlug.has(sl));
      const doneCnt = validSteps.filter((sl) => {
        const c = coursesBySlug.get(sl);
        return c && c.lessons > 0 && getDoneCount(c) >= c.lessons;
      }).length;
      const anyStarted = validSteps.some((sl) => {
        const c = coursesBySlug.get(sl);
        return c && getDoneCount(c) > 0;
      });
      const firstC = validSteps.length ? coursesBySlug.get(validSteps[0]) : null;
      const isZero = Boolean(firstC && (firstC.prereqLevel || "零基础") === "零基础");
      const nextSlug = validSteps.find((sl) => {
        const c = coursesBySlug.get(sl);
        return c && getDoneCount(c) < c.lessons;
      }) || validSteps[0] || "";
      return { validSteps, doneCnt, anyStarted, isZero, nextSlug };
    };
    const matchRmFilter = (r) => {
      if (rmFilter === "all") return true;
      const st = getRmStats(r);
      if (rmFilter === "zero") return st.isZero;
      if (rmFilter === "doing") return st.anyStarted && st.doneCnt < st.validSteps.length;
      if (rmFilter === "done") return st.validSteps.length > 0 && st.doneCnt >= st.validSteps.length;
      return true;
    };

    // D1: Pinned primary roadmap dashboard bar
    const primaryRm = (primaryRmId && allRms.find((r) => r.id === primaryRmId)) || allRms[0] || null;
    let primaryBarHtml = "";
    if (primaryRm) {
      const pst = getRmStats(primaryRm);
      const pct = pst.validSteps.length ? Math.round((pst.doneCnt / pst.validSteps.length) * 100) : 0;
      const nextC = pst.nextSlug ? coursesBySlug.get(pst.nextSlug) : null;
      primaryBarHtml = `<section class="rm-primary-bar" aria-label="当前主修路线">
        <div class="rm-primary-info">
          <span class="rm-primary-eyebrow">${primaryRmId === primaryRm.id ? "★ 我的主修路线" : "推荐主修路线（可在任意路线卡片点「设为主修」切换）"}</span>
          <h2 class="rm-primary-title">${esc(primaryRm.title.replace(/（.*?）/, ""))}</h2>
          <span class="rm-primary-sub">进度 ${pst.doneCnt}/${pst.validSteps.length} 门（${pct}%）${nextC ? ` · 下一门：${esc(nextC.shortTitle.replace(/（.*?）/, ""))}` : ""}</span>
        </div>
        <div class="rm-primary-actions">
          ${nextC ? `<button type="button" class="btn btn-accent btn-pill" data-open="${esc(nextC.slug)}">继续主修路线 →</button>` : ""}
        </div>
      </section>`;
    }

    const filterHtml = `<div class="rm-filter-row">
      <div class="rm-filter-seg" role="group" aria-label="路线筛选">
        <button type="button" class="rm-fbtn ${rmFilter === "all" ? "active" : ""}" data-rm-filter="all">全部路线</button>
        <button type="button" class="rm-fbtn ${rmFilter === "zero" ? "active" : ""}" data-rm-filter="zero">零基础可开</button>
        <button type="button" class="rm-fbtn ${rmFilter === "doing" ? "active" : ""}" data-rm-filter="doing">进行中</button>
        <button type="button" class="rm-fbtn ${rmFilter === "done" ? "active" : ""}" data-rm-filter="done">已学完</button>
      </div>
    </div>`;

    const jumpHtml = `<nav class="rm-jump-bar" aria-label="按域跳转到学习路线">${DOMAINS.map((d) => {
      const cnt = allRms.filter((r) => r.group === d.id && matchRmFilter(r)).length;
      if (!cnt) return "";
      return `<button type="button" class="rm-jump-pill" data-rm-jump="rm-dom-${esc(d.id)}"><span>${esc(d.label)}</span><b>${cnt}</b></button>`;
    }).join("")}</nav>`;

    const visibleGroups = DOMAINS.map((d) => ({
      domain: d,
      maps: allRms.filter((r) => r.group === d.id && matchRmFilter(r)),
    })).filter((g) => g.maps.length > 0);

    const timelineHtml = visibleGroups.length ? `<aside class="rm-timeline" aria-label="学习路线时间轴大纲">
      <div class="rm-tl-head">路线大纲 <span>${visibleGroups.reduce((a, g) => a + g.maps.length, 0)}</span></div>
      <ol class="rm-tl-list">${visibleGroups.map((g, gi) => {
        const subItems = g.maps.map((r) => {
          const shortRm = r.title.replace(/（.*?）/, "").replace(/组合线|路线$/, "");
          return `<li class="rm-tl-sub-item"><button type="button" class="rm-tl-sub-btn" data-rm-jump="rm-card-${esc(r.id)}" data-rm-spy-card="rm-card-${esc(r.id)}" title="${esc(r.title)}">${esc(shortRm)}</button></li>`;
        }).join("");
        return `<li class="rm-tl-group${gi === 0 ? " is-active" : ""}" data-rm-spy-group="rm-dom-${esc(g.domain.id)}">
          <button type="button" class="rm-tl-dom-btn" data-rm-jump="rm-dom-${esc(g.domain.id)}">
            <span class="rm-tl-dot" aria-hidden="true"></span>
            <span class="rm-tl-label">${esc(g.domain.label)}</span>
            <span class="rm-tl-cnt">${g.maps.length}</span>
          </button>
          <ol class="rm-tl-sub">${subItems}</ol>
        </li>`;
      }).join("")}</ol>
    </aside>` : "";

    const bodyHtml = visibleGroups.map((g) => {
      const cards = g.maps.map((r) => renderRoadmapCard(r, pillPalette)).join("");
      return `<div class="section-heading roadmap-anchor" id="rm-dom-${esc(g.domain.id)}"><h2>${esc(g.domain.label)}学习路线</h2><span>${g.maps.length} 条</span></div><div class="roadmap-grid">${cards}</div>`;
    }).join("") || `<div class="empty-box">当前筛选条件下暂无学习路线</div>`;

    const shellHtml = visibleGroups.length
      ? `<div class="rm-shell">${timelineHtml}<div class="rm-main">${bodyHtml}</div></div>`
      : bodyHtml;

    roadmapRoot.innerHTML = primaryBarHtml + filterHtml + jumpHtml + shellHtml;
    requestAnimationFrame(() => {
      syncAllDroplets(false);
      syncRoadmapSpy();
    });
  };

  let rmSpyRaf = 0;
  const syncRoadmapSpy = () => {
    const root = document.querySelector(".rm-timeline");
    if (!root || document.documentElement.dataset.view !== "roadmap") return;
    const anchorY = 148;
    const groups = Array.from(root.querySelectorAll("[data-rm-spy-group]"));
    let activeGroup = groups[0] || null;
    for (const g of groups) {
      const el = document.getElementById(g.dataset.rmSpyGroup);
      if (el && el.getBoundingClientRect().top <= anchorY) activeGroup = g;
    }
    groups.forEach((g) => g.classList.toggle("is-active", g === activeGroup));
    const cardBtns = Array.from(root.querySelectorAll("[data-rm-spy-card]"));
    let activeBtn = null;
    if (activeGroup && prefs.rmOutline !== "domain") {
      const scoped = Array.from(activeGroup.querySelectorAll("[data-rm-spy-card]"));
      activeBtn = scoped[0] || null;
      for (const b of scoped) {
        const el = document.getElementById(b.dataset.rmSpyCard);
        if (el && el.getBoundingClientRect().top <= anchorY + 40) activeBtn = b;
      }
    }
    cardBtns.forEach((b) => b.classList.toggle("is-active", b === activeBtn));
  };
  if (!window.__ztjhRmSpyBound) {
    window.__ztjhRmSpyBound = true;
    window.addEventListener("scroll", () => {
      if (rmSpyRaf || document.documentElement.dataset.view !== "roadmap") return;
      rmSpyRaf = requestAnimationFrame(() => {
        rmSpyRaf = 0;
        syncRoadmapSpy();
      });
    }, { passive: true });
  }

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
    if (open) requestAnimationFrame(() => syncAllDroplets(true));
  };
  const buildExtrasMenu = (course) => {
    if (drawerTabs) {
      drawerTabs.querySelectorAll("[data-dtab]").forEach((b) => b.classList.toggle("active", b.dataset.dtab === activeDrawerTab));
      requestAnimationFrame(() => syncDropletContainer(drawerTabs, false));
    }
    const target = drawerBody || extrasMenu;
    if (activeDrawerTab === "master") {
      if (!courseDetailsLoaded) {
        target.innerHTML = `<div class="drawer-sec"><p class="drawer-p">正在加载实战要点笔记…</p></div>`;
        ensureCourseDetails(() => { if (currentCourse) buildExtrasMenu(currentCourse); });
        return;
      }
      const mParts = [];
      if (course.masterTips && course.masterTips.length) {
        mParts.push(`<div class="drawer-sec"><div class="drawer-sec-title">一、3 条关键实战要点</div><ol class="drawer-list">${course.masterTips.map((t) => `<li>${fmtInline(t)}</li>`).join("")}</ol></div>`);
      }
      if (course.masterPitfall) {
        mParts.push(`<div class="drawer-sec"><div class="drawer-sec-title">二、常见问题与排查顺序</div><p class="drawer-p">${fmtInline(course.masterPitfall)}</p></div>`);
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

  const SS_ACTIVE_READ = "hub_active_read_v1";
  const getSavedAnchor = (slug) => {
    const amap = readAnchors();
    const entry = amap[slug];
    if (entry && entry.id) return entry;
    return null;
  };
  const setReadHash = (slug, replace) => {
    const targetHash = `#read=${slug}`;
    if (location.hash === targetHash) return;
    const base = location.href.split("#")[0];
    try {
      if (replace) history.replaceState({ read: slug }, "", base + targetHash);
      else history.pushState({ read: slug }, "", base + targetHash);
    } catch (_) {
      try { location.hash = `read=${slug}`; } catch (__) {}
    }
  };
  let _readerLoadSeq = 0;
  let _pendingRestore = null;
  const openReader = (slug, fromHistory, anchorId) => {
    const course = coursesBySlug.get(slug);
    if (!course) return;
    hideCardPreview();
    invalidateDoneCache();
    closeMobileSidebar();
    currentCourse = course;
    courseSelect.value = course.slug;
    const savedAnchor = getSavedAnchor(course.slug);
    const effectiveAnchor = anchorId || (savedAnchor ? savedAnchor.id : "");
    _pendingRestore = (!anchorId && savedAnchor && savedAnchor.id)
      ? { slug: course.slug, id: savedAnchor.id, y: typeof savedAnchor.y === "number" ? savedAnchor.y : 0 }
      : (anchorId ? { slug: course.slug, id: anchorId, y: 0 } : null);
    const targetHref = effectiveAnchor ? `${course.href}#${encodeURIComponent(effectiveAnchor)}` : course.href;
    openTabLink.href = targetHref;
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
    const curMode = document.documentElement.getAttribute("data-theme") || "light";
    readerFrame.style.colorScheme = curMode;
    readerOverlay.classList.add("open", "loading");
    readerOverlay.classList.remove("focus-mode");
    document.documentElement.classList.add("reading");
    document.body.classList.add("reading");
    _readerLoadSeq += 1;
    readerFrame.src = targetHref;
    safeStorageSet(LS_LAST, course.slug);
    safeSessionSet(SS_ACTIVE_READ, course.slug);
    pushHistory(course.slug);
    setReadHash(course.slug, !!fromHistory);
    renderStats(); renderSidebar();
  };
  const closeReader = (fromHistory) => {
    invalidateDoneCache();
    readerOverlay.classList.remove("open", "focus-mode", "loading");
    _readerLoadSeq += 1;
    _pendingRestore = null;
    document.documentElement.classList.remove("reading");
    document.body.classList.remove("reading");
    setDrawerOpen(false);
    readerFrame.src = "about:blank";
    safeSessionRemove(SS_ACTIVE_READ);
    if (!fromHistory && location.hash.startsWith("#read=")) {
      const base = location.href.split("#")[0];
      try {
        history.pushState(null, "", base + `#/${activeView}`);
      } catch (_) {
        try { location.hash = `/${activeView}`; } catch (__) {}
      }
    }
    renderStats();
    const newFinished = CATALOG.courses.filter((c) => c.lessons > 0 && getDoneCount(c) >= c.lessons).length;
    if (newFinished > lastFinishedCount) {
      launchConfetti();
      toast("恭喜学完一门新课程");
    }
    lastFinishedCount = newFinished;
    if (activeView === "shelf") renderShelf();
    else if (activeView === "roadmap") renderRoadmaps();
    else renderToday();
    renderSidebar();
  };
  window.addEventListener("popstate", () => {
    const hm = decodeURIComponent(location.hash || "").match(/^#read=([a-z0-9_.-]+)/i);
    if (hm && coursesBySlug.has(hm[1])) openReader(hm[1], true);
    else if (readerOverlay.classList.contains("open") && location.hash.match(/^#\/(today|shelf|roadmap)$/)) closeReader(true);
  });

  readerFrame.addEventListener("load", () => {
    const seq = _readerLoadSeq;
    const isReading = readerOverlay.classList.contains("open");
    const curMode = document.documentElement.getAttribute("data-theme") || "light";
    readerFrame.style.colorScheme = curMode;
    if (isReading) {
      if (syncTheme) applyThemeToIframe(curMode);
      if (_pendingRestore && currentCourse && _pendingRestore.slug === currentCourse.slug) {
        const pr = _pendingRestore;
        try {
          if (readerFrame.contentWindow) {
            readerFrame.contentWindow.postMessage({ type: "ztjh:restore", id: pr.id, y: pr.y }, "*");
          }
        } catch (_) {}
      }
      try {
        const idoc0 = readerFrame.contentDocument;
        if (idoc0 && idoc0.documentElement) {
          idoc0.documentElement.classList.add("ztjh-embedded");
          void idoc0.documentElement.offsetHeight;
        }
      } catch (_) {}
    }
    const reveal = () => {
      if (seq === _readerLoadSeq) readerOverlay.classList.remove("loading");
    };
    requestAnimationFrame(() => requestAnimationFrame(reveal));
    try {
      const idoc = readerFrame.contentDocument;
      if (!idoc) return;
      if (!idoc.__ztjhPortalKeyBound) {
        idoc.__ztjhPortalKeyBound = true;
        idoc.addEventListener("keydown", (e) => {
        const tag = idoc.activeElement?.tagName;
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
          e.preventDefault(); closeReader(false); openCmdPalette();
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
      }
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
      if (targetUrl) {
        _readerLoadSeq += 1;
        readerOverlay.classList.add("loading");
        readerFrame.src = targetUrl;
        openTabLink.href = targetUrl;
      }
      setDrawerOpen(false);
    }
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
    if (e.target.closest("[data-fl-open-rm]")) { setView("roadmap"); window.scrollTo({ top: 0, behavior: "smooth" }); return; }
    if (e.target.closest("[data-fl-open-shelf]")) {
      activeGroup = "all"; activeTrack = "all"; activeTag = "all"; activeLevel = "all"; activeStatus = "all";
      setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf(); window.scrollTo({ top: 0, behavior: "smooth" }); return;
    }
    if (e.target.closest("[data-fl-open-zero]")) {
      activeGroup = "all"; activeTrack = "all"; activeTag = "all"; activeLevel = "零基础"; activeStatus = "all";
      setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf(); window.scrollTo({ top: 0, behavior: "smooth" }); return;
    }
    const flDom = e.target.closest("[data-fl-dom]");
    if (flDom) {
      const domId = flDom.dataset.flDom;
      activeGroup = domId; activeTrack = "all"; activeTag = "all"; activeLevel = "all"; activeStatus = "all";
      setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf(); window.scrollTo({ top: 0, behavior: "smooth" });
      toast(`已筛选领域：${domainsById.get(domId)?.label || domId}`);
      return;
    }
    const railBtn = e.target.closest("[data-rail-scroll]");
    if (railBtn) {
      const track = document.getElementById(railBtn.dataset.railScroll);
      const dir = Number(railBtn.dataset.railDir || 1);
      if (track) track.scrollBy({ left: dir * Math.max(320, track.clientWidth * 0.72), behavior: "smooth" });
      return;
    }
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
      if (target) {
        target.scrollIntoView({ behavior: "smooth", block: "start" });
        if (target.classList.contains("roadmap-card")) {
          target.classList.remove("rm-flash");
          void target.offsetWidth;
          target.classList.add("rm-flash");
          setTimeout(() => target.classList.remove("rm-flash"), 1400);
        }
        setTimeout(() => syncRoadmapSpy(), 320);
      }
      return;
    }
    const prm = e.target.closest("[data-set-primary-rm]");
    if (prm) {
      const id = prm.dataset.setPrimaryRm;
      primaryRmId = primaryRmId === id ? "" : id;
    if (primaryRmId) safeStorageSet(LS_PRIMARY_RM, primaryRmId); else safeStorageRemove(LS_PRIMARY_RM);
      renderRoadmaps();
      toast(primaryRmId ? "已设为主修路线，首页已同步置顶" : "已取消主修路线");
      return;
    }
    const rmf = e.target.closest("[data-rm-filter]");
    if (rmf) {
      rmFilter = rmf.dataset.rmFilter;
      renderRoadmaps();
      return;
    }
    const fpwTab = e.target.closest("[data-fpw-tab]");
    if (fpwTab) {
      _activePreviewId = fpwTab.dataset.fpwTab;
      const pv = PREVIEW_SNIPPETS.find((x) => x.id === _activePreviewId);
      const win = document.getElementById("flPreviewWin");
      if (pv && win) {
        win.querySelectorAll("[data-fpw-tab]").forEach((b) => {
          const on = b.dataset.fpwTab === pv.id;
          b.classList.toggle("active", on);
          b.setAttribute("aria-selected", on ? "true" : "false");
        });
        const codeEl = win.querySelector(".fpw-code code");
        const tagEl = win.querySelector(".fpw-tag");
        const h3El = win.querySelector(".fpw-side h3");
        const pEl = win.querySelector(".fpw-side p");
        const ctaEl = win.querySelector("[data-open]");
        if (codeEl) codeEl.innerHTML = pv.code;
        if (tagEl) scrambleText(tagEl, pv.tag, 280);
        if (h3El) h3El.textContent = pv.title;
        if (pEl) pEl.textContent = pv.desc;
        if (ctaEl && coursesBySlug.has(pv.slug)) ctaEl.dataset.open = pv.slug;
      }
      return;
    }
    const fav = e.target.closest("[data-fav]");
    if (fav) { e.stopPropagation(); toggleFav(fav.dataset.fav); return; }
    const btn = e.target.closest("[data-open]");
    if (btn) openReader(btn.dataset.open, false, btn.dataset.openAnchor || "");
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
    const newFinished = CATALOG.courses.filter((c) => c.lessons > 0 && getDoneCount(c) >= c.lessons).length;
    if (newFinished > lastFinishedCount) {
      launchConfetti();
      toast("恭喜学完一门新课程");
    }
    lastFinishedCount = newFinished;
    if (activeView === "shelf") renderShelf();
    else if (activeView === "roadmap") renderRoadmaps();
    else renderToday();
    renderSidebar();
  });

  // ---------- 3D-1: 原生 WebGL 1.0 丝绸极光 Shader（Stripe MiniGl 思路 + Canvas 2D 降级） ----------
  // ---------- 3D-3: 仿 GitHub / cobe 发光点阵球 + 3D 弧光连线 + 惯性拖拽 ----------
  let _meshRaf = 0;
  let _sphereRaf = 0;
  let _meshVisible = true;
  let _sphereVisible = true;
  let _meshObs = null;
  let _sphereObs = null;
  let _heroMouse = { x: 0.5, y: 0.5, tx: 0.5, ty: 0.5 };
  const stopMesh = () => {
    if (_meshRaf) { cancelAnimationFrame(_meshRaf); _meshRaf = 0; }
    if (_meshObs) { _meshObs.disconnect(); _meshObs = null; }
  };
  const stopSphere = () => {
    if (_sphereRaf) { cancelAnimationFrame(_sphereRaf); _sphereRaf = 0; }
    if (_sphereObs) { _sphereObs.disconnect(); _sphereObs = null; }
  };
  const stopTodayVisuals = () => { stopMesh(); };
  const createSilkGL = (canvas) => {
    let gl = null;
    try { gl = canvas.getContext("webgl", { alpha: true, antialias: false, depth: false, stencil: false, powerPreference: "low-power" }); } catch (_) {}
    if (!gl) return null;
    const vsSrc = "attribute vec2 p;void main(){gl_Position=vec4(p,0.0,1.0);}";
    const fsSrc = `
      precision mediump float;
      uniform vec2 u_res;
      uniform float u_time;
      uniform float u_dark;
      uniform vec2 u_mouse;
      vec3 hash3(vec2 p){
        p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3)));
        return -1.0+2.0*fract(sin(p)*43758.5453123);
      }
      float vnoise(vec2 p){
        vec2 i=floor(p); vec2 f=fract(p);
        vec2 u=f*f*(3.0-2.0*f);
        float a=dot(hash3(i).xy,f);
        float b=dot(hash3(i+vec2(1.0,0.0)).xy,f-vec2(1.0,0.0));
        float c=dot(hash3(i+vec2(0.0,1.0)).xy,f-vec2(0.0,1.0));
        float d=dot(hash3(i+vec2(1.0,1.0)).xy,f-vec2(1.0,1.0));
        return mix(mix(a,b,u.x),mix(c,d,u.x),u.y)*0.5+0.5;
      }
      void main(){
        vec2 uv=gl_FragCoord.xy/u_res;
        vec2 m=(u_mouse-0.5)*0.22;
        float t=u_time*0.18;
        vec2 p=uv*vec2(1.8,1.25)+m;
        float n1=vnoise(p+vec2(t,t*0.6));
        float n2=vnoise(p*1.45-vec2(t*0.7,-t*0.5)+n1*1.1);
        float n3=vnoise(p*0.9+vec2(-t*0.4,t*0.9)+n2*0.85);
        vec3 lA=vec3(0.96,0.97,0.98);
        vec3 lB=vec3(0.82,0.90,0.99);
        vec3 lC=vec3(0.83,0.95,0.89);
        vec3 lD=vec3(0.89,0.87,0.98);
        vec3 dA=vec3(0.05,0.07,0.09);
        vec3 dB=vec3(0.07,0.20,0.42);
        vec3 dC=vec3(0.05,0.26,0.22);
        vec3 dD=vec3(0.18,0.14,0.36);
        vec3 cL=mix(mix(lA,lB,smoothstep(0.2,0.85,n1)),mix(lC,lD,smoothstep(0.25,0.8,n2)),n3*0.68);
        vec3 cD=mix(mix(dA,dB,smoothstep(0.22,0.82,n1)),mix(dC,dD,smoothstep(0.2,0.82,n2)),n3*0.72);
        float rim=smoothstep(0.1,0.9,uv.x*0.6+uv.y*0.5);
        vec3 col=mix(cL,cD,u_dark);
        float alpha=mix(0.62+rim*0.18,0.72+rim*0.18,u_dark);
        gl_FragColor=vec4(col,alpha);
      }`;
    const mk = (type, src) => {
      const s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { gl.deleteShader(s); return null; }
      return s;
    };
    const vs = mk(gl.VERTEX_SHADER, vsSrc);
    const fs = mk(gl.FRAGMENT_SHADER, fsSrc);
    if (!vs || !fs) return null;
    const prog = gl.createProgram();
    gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
    gl.useProgram(prog);
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const locP = gl.getAttribLocation(prog, "p");
    gl.enableVertexAttribArray(locP);
    gl.vertexAttribPointer(locP, 2, gl.FLOAT, false, 0, 0);
    const uRes = gl.getUniformLocation(prog, "u_res");
    const uTime = gl.getUniformLocation(prog, "u_time");
    const uDark = gl.getUniformLocation(prog, "u_dark");
    const uMouse = gl.getUniformLocation(prog, "u_mouse");
    return (t) => {
      const w = Math.max(1, Math.min(960, Math.round(canvas.clientWidth * 0.65)));
      const h = Math.max(1, Math.min(480, Math.round(canvas.clientHeight * 0.65)));
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; gl.viewport(0, 0, w, h); }
      const isDark = document.documentElement.getAttribute("data-theme") === "dark" ? 1.0 : 0.0;
      _heroMouse.x += (_heroMouse.tx - _heroMouse.x) * 0.06;
      _heroMouse.y += (_heroMouse.ty - _heroMouse.y) * 0.06;
      gl.uniform2f(uRes, w, h);
      gl.uniform1f(uTime, t);
      gl.uniform1f(uDark, isDark);
      gl.uniform2f(uMouse, _heroMouse.x, 1.0 - _heroMouse.y);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    };
  };
  const initTodayVisuals = () => {
    stopMesh();
    const mc = document.getElementById("tdMeshCanvas");
    if (!mc) return;
    const reduce = prefersReducedMotion();
    const heroSec = mc.closest(".fl-hero");
    let drawFrame = mc._glDraw || null;
    if (!drawFrame && !mc.dataset.glTried) {
      mc.dataset.glTried = "1";
      drawFrame = createSilkGL(mc);
      if (drawFrame) { mc._glDraw = drawFrame; mc.dataset.gl = "1"; }
    }
    if (!drawFrame) {
      // Canvas 2D fallback if WebGL isn't available
      const ctx = mc.getContext("2d");
      drawFrame = (t) => {
        const w = 140, h = 84;
        if (mc.width !== w || mc.height !== h) { mc.width = w; mc.height = h; }
        const isDark = document.documentElement.getAttribute("data-theme") === "dark";
        const cols = isDark
          ? ["rgba(41,151,255,0.75)", "rgba(94,92,230,0.65)", "rgba(48,209,88,0.45)", "rgba(100,210,255,0.52)"]
          : ["rgba(0,113,227,0.34)", "rgba(52,199,89,0.28)", "rgba(90,200,250,0.34)", "rgba(175,82,222,0.22)"];
        ctx.clearRect(0, 0, w, h);
        [
          [0.24 + Math.sin(t * 0.45) * 0.14, 0.28 + Math.cos(t * 0.35) * 0.16, 0.56],
          [0.78 + Math.cos(t * 0.38) * 0.13, 0.32 + Math.sin(t * 0.52) * 0.15, 0.58],
          [0.62 + Math.sin(t * 0.32 + 1.2) * 0.16, 0.78 + Math.cos(t * 0.41) * 0.12, 0.54],
          [0.22 + Math.cos(t * 0.5 + 2.1) * 0.12, 0.75 + Math.sin(t * 0.33) * 0.14, 0.48],
        ].forEach(([bx, by, br], i) => {
          const g = ctx.createRadialGradient(bx * w, by * h, 0, bx * w, by * h, br * Math.max(w, h));
          g.addColorStop(0, cols[i]); g.addColorStop(1, "rgba(0,0,0,0)");
          ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
        });
      };
    }

    // 3D-2: Mouse-tracking 3D parallax on Hero fanned deck
    const deck = document.getElementById("flDeck");
    if (heroSec && deck && !heroSec.dataset.deckBound && !reduce) {
      heroSec.dataset.deckBound = "1";
      heroSec.addEventListener("pointermove", (e) => {
        if (e.pointerType === "touch") return;
        const r = heroSec.getBoundingClientRect();
        if (!r.width || !r.height) return;
        const px = (e.clientX - r.left) / r.width;
        const py = (e.clientY - r.top) / r.height;
        _heroMouse.tx = px; _heroMouse.ty = py;
        const rx = ((0.5 - py) * 9.5).toFixed(2);
        const ry = ((px - 0.5) * 11.5).toFixed(2);
        const tx = ((px - 0.5) * 16).toFixed(1);
        const ty = ((py - 0.5) * 12).toFixed(1);
        deck.classList.add("is-tracking");
        deck.style.setProperty("--deck-rx", `${rx}deg`);
        deck.style.setProperty("--deck-ry", `${ry}deg`);
        deck.style.setProperty("--deck-tx", `${tx}px`);
        deck.style.setProperty("--deck-ty", `${ty}px`);
      }, { passive: true });
      heroSec.addEventListener("pointerleave", () => {
        deck.classList.remove("is-tracking");
        deck.style.setProperty("--deck-rx", "0deg");
        deck.style.setProperty("--deck-ry", "0deg");
        deck.style.setProperty("--deck-tx", "0px");
        deck.style.setProperty("--deck-ty", "0px");
        _heroMouse.tx = 0.5; _heroMouse.ty = 0.5;
      });
    }

    // 3D-4: IntersectionObserver pauses GPU loop when Hero scrolls offscreen
    _meshVisible = true;
    if (window.IntersectionObserver) {
      _meshObs = new IntersectionObserver((entries) => {
        _meshVisible = Boolean(entries[0]?.isIntersecting);
        if (_meshVisible && !_meshRaf && !reduce && activeView === "today" && mc.isConnected) startLoop();
      }, { threshold: 0.02 });
      _meshObs.observe(mc);
    }

    let t0 = 0;
    drawFrame(0);
    const startLoop = () => {
      if (reduce || _meshRaf) return;
      const tick = (now) => {
        if (activeView !== "today" || !mc.isConnected || !_meshVisible || document.hidden) { _meshRaf = 0; return; }
        if (!t0) t0 = now;
        drawFrame((now - t0) / 1000);
        _meshRaf = requestAnimationFrame(tick);
      };
      _meshRaf = requestAnimationFrame(tick);
    };
    startLoop();
  };

  const initShelfSphere = () => {
    stopSphere();
    const stage = document.getElementById("shelfSphereStage");
    if (!stage || prefs.hero === "hide") return;
    if (!stage.dataset.built) {
      const words = QUICK_TAGS.slice(0, 14).map((tg) => ({ label: tg, kind: "tag", id: tg }))
        .concat(CATALOG.tracks.slice(0, 8).map((tr) => ({ label: tr.short, kind: "track", id: tr.id })));
      const N = words.length;
      const pts = words.map((w, i) => {
        const phi = Math.acos(1 - (2 * (i + 0.5)) / N);
        const theta = Math.PI * (1 + Math.sqrt(5)) * i;
        return { ...w, x: Math.sin(phi) * Math.cos(theta), y: Math.sin(phi) * Math.sin(theta), z: Math.cos(phi), el: null };
      });
      // 3D-3: 240 Fibonacci lattice dot-matrix shell points (GitHub / cobe style)
      const DOTS = 240;
      const dots = Array.from({ length: DOTS }, (_, i) => {
        const phi = Math.acos(1 - (2 * (i + 0.5)) / DOTS);
        const theta = Math.PI * (1 + Math.sqrt(5)) * i;
        return { x: Math.sin(phi) * Math.cos(theta), y: Math.sin(phi) * Math.sin(theta), z: Math.cos(phi) };
      });
      // Precompute 10 glowing great-circle arcs between neighboring skill nodes
      const arcs = [];
      for (let i = 0; i < N; i += 2) {
        arcs.push([i, (i + 5) % N]);
      }

      const cv = document.createElement("canvas");
      cv.className = "td-sphere-canvas";
      cv.setAttribute("aria-hidden", "true");
      stage.innerHTML = pts.map((p, i) =>
        `<button type="button" class="td-sphere-tag" data-sp-idx="${i}">${esc(p.label)}</button>`
      ).join("");
      stage.insertBefore(cv, stage.firstChild);
      const ctx = cv.getContext("2d");
      stage.querySelectorAll(".td-sphere-tag").forEach((el, i) => { pts[i].el = el; });
      stage._pts = pts;
      stage._ax = 0.0014;
      stage._ay = 0.0038;
      let dragging = false, lx = 0, ly = 0, dragMoved = false;

      const rotArr = (arr, rx, ry) => {
        const cx = Math.cos(rx), sx = Math.sin(rx);
        const cy = Math.cos(ry), sy = Math.sin(ry);
        for (let i = 0; i < arr.length; i++) {
          const p = arr[i];
          const y1 = p.y * cx - p.z * sx;
          const z1 = p.y * sx + p.z * cx;
          const x2 = p.x * cy + z1 * sy;
          const z2 = -p.x * sy + z1 * cy;
          p.x = x2; p.y = y1; p.z = z2;
        }
      };
      const rotate = (rx, ry) => { rotArr(pts, rx, ry); rotArr(dots, rx, ry); };

      const paint = () => {
        const cw = Math.max(120, stage.clientWidth);
        const ch = Math.max(120, stage.clientHeight);
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        if (cv.width !== Math.round(cw * dpr) || cv.height !== Math.round(ch * dpr)) {
          cv.width = Math.round(cw * dpr); cv.height = Math.round(ch * dpr);
        }
        const cx0 = cw * 0.5, cy0 = ch * 0.5;
        const rad = Math.max(66, Math.min(cw, ch) * 0.42);
        if (ctx) {
          ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
          ctx.clearRect(0, 0, cw, ch);
          const isDark = document.documentElement.getAttribute("data-theme") === "dark";
          // Atmospheric rim glow
          const glow = ctx.createRadialGradient(cx0, cy0, rad * 0.55, cx0, cy0, rad * 1.18);
          if (isDark) {
            glow.addColorStop(0, "rgba(41,151,255,0.06)");
            glow.addColorStop(0.75, "rgba(56,189,248,0.14)");
            glow.addColorStop(1, "rgba(0,0,0,0)");
          } else {
            glow.addColorStop(0, "rgba(0,113,227,0.03)");
            glow.addColorStop(0.78, "rgba(0,113,227,0.10)");
            glow.addColorStop(1, "rgba(0,0,0,0)");
          }
          ctx.fillStyle = glow;
          ctx.beginPath(); ctx.arc(cx0, cy0, rad * 1.18, 0, Math.PI * 2); ctx.fill();

          // Dot-matrix globe points
          for (let i = 0; i < dots.length; i++) {
            const d = dots[i];
            const depth = (d.z + 1) * 0.5;
            const px = cx0 + d.x * rad;
            const py = cy0 + d.y * rad;
            const sz = 0.7 + depth * 1.35;
            ctx.fillStyle = isDark
              ? `rgba(125,211,252,${(0.10 + depth * 0.55).toFixed(2)})`
              : `rgba(0,102,204,${(0.08 + depth * 0.42).toFixed(2)})`;
            ctx.beginPath(); ctx.arc(px, py, sz, 0, Math.PI * 2); ctx.fill();
          }

          // Glowing 3D connection arcs across sphere surface
          ctx.lineWidth = 1;
          for (let a = 0; a < arcs.length; a++) {
            const p1 = pts[arcs[a][0]], p2 = pts[arcs[a][1]];
            if (p1.z < -0.35 && p2.z < -0.35) continue;
            const mx = (p1.x + p2.x) * 0.5, my = (p1.y + p2.y) * 0.5, mz = (p1.z + p2.z) * 0.5;
            const mLen = Math.hypot(mx, my, mz) || 1;
            const lift = 1.24;
            const cpx = cx0 + (mx / mLen) * rad * lift;
            const cpy = cy0 + (my / mLen) * rad * lift;
            const al = Math.max(0.06, Math.min(0.45, ((p1.z + p2.z) * 0.5 + 1) * 0.24));
            ctx.strokeStyle = isDark
              ? `rgba(56,189,248,${al.toFixed(2)})`
              : `rgba(0,113,227,${(al * 0.85).toFixed(2)})`;
            ctx.beginPath();
            ctx.moveTo(cx0 + p1.x * rad, cy0 + p1.y * rad);
            ctx.quadraticCurveTo(cpx, cpy, cx0 + p2.x * rad, cy0 + p2.y * rad);
            ctx.stroke();
          }
        }
        // Interactive skill tag overlays
        for (const p of pts) {
          const depth = (p.z + 1.65) / 2.65;
          const sc = (0.72 + depth * 0.36).toFixed(3);
          const op = (0.30 + depth * 0.70).toFixed(2);
          p.el.style.transform = `translate3d(${(p.x * rad).toFixed(1)}px, ${(p.y * rad).toFixed(1)}px, 0) translate(-50%, -50%) scale(${sc})`;
          p.el.style.opacity = op;
          p.el.style.zIndex = String(Math.round(depth * 100));
        }
      };
      stage._rotate = rotate;
      stage._paint = paint;
      stage.onpointerdown = (e) => {
        dragMoved = false; dragging = true; lx = e.clientX; ly = e.clientY;
        stage.setPointerCapture?.(e.pointerId);
      };
      stage.onpointermove = (e) => {
        if (!dragging) return;
        const dx = e.clientX - lx, dy = e.clientY - ly;
        if (Math.abs(dx) + Math.abs(dy) > 3) dragMoved = true;
        stage._ay = dx * 0.0058; stage._ax = -dy * 0.0058;
        rotate(stage._ax, stage._ay); paint();
        lx = e.clientX; ly = e.clientY;
      };
      stage.onpointerup = () => { dragging = false; };
      stage.onclick = (e) => {
        if (dragMoved) { dragMoved = false; return; }
        const btn = e.target.closest(".td-sphere-tag");
        if (!btn) return;
        const item = pts[Number(btn.dataset.spIdx)];
        if (!item) return;
        if (item.kind === "tag") {
          activeGroup = "all"; activeTrack = "all"; activeTag = item.id; activeLevel = "all"; activeStatus = "all";
        } else {
          activeGroup = "all"; activeTrack = item.id; activeTag = "all"; activeLevel = "all"; activeStatus = "all"; expandedTracks.add(item.id);
        }
        renderGroupTabs(); renderTrackChips(); renderShelf(); renderSidebar();
        toast(`已筛选：${item.label}`);
      };
      stage._isDragging = () => dragging;
      stage.dataset.built = "1";
    }
    stage._paint();
    _sphereVisible = true;
    const startSphereLoop = () => {
      if (prefersReducedMotion() || _sphereRaf) return;
      const tick = () => {
        if (activeView !== "shelf" || !stage.isConnected || !_sphereVisible || document.hidden) { _sphereRaf = 0; return; }
        if (!stage._isDragging()) {
          stage._ax += (0.0014 - stage._ax) * 0.032;
          stage._ay += (0.0038 - stage._ay) * 0.032;
          stage._rotate(stage._ax, stage._ay);
          stage._paint();
        }
        _sphereRaf = requestAnimationFrame(tick);
      };
      _sphereRaf = requestAnimationFrame(tick);
    };
    if (window.IntersectionObserver) {
      _sphereObs = new IntersectionObserver((entries) => {
        _sphereVisible = Boolean(entries[0]?.isIntersecting);
        if (_sphereVisible && !_sphereRaf && activeView === "shelf" && stage.isConnected) startSphereLoop();
      }, { threshold: 0.02 });
      _sphereObs.observe(stage);
    }
    startSphereLoop();
  };

  // View switches
  const setView = (view) => {
    const prevView = activeView;
    const apply = () => {
      activeView = view;
      document.documentElement.setAttribute("data-view", view);
      const isToday = view === "today";
      const isRoad = view === "roadmap";
      const isShelf = view === "shelf";
      const heroEl = document.getElementById("heroSection");
      const filterEl = document.getElementById("filterPanel");
      if (!isToday) {
        stopTodayVisuals();
        if (appShell) appShell.classList.remove("today-sidebar-open");
      }
      if (!isShelf) stopSphere();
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
      if (isToday) {
        renderToday();
        if (!setView._tickedOnce) {
          setView._tickedOnce = true;
          animateNumberTickers();
          const ey = document.getElementById("flEyebrowTxt");
          if (ey) scrambleText(ey, ey.textContent || "", 460);
        }
      }
      else if (isRoad) renderRoadmaps();
      else {
        renderShelf();
        requestAnimationFrame(initShelfSphere);
      }
      const activeSec = isToday ? todayRoot : (isRoad ? roadmapRoot : shelfRoot);
      if (activeSec && !prefersReducedMotion() && !document.startViewTransition) {
        activeSec.classList.remove("view-enter");
        void activeSec.offsetWidth;
        activeSec.classList.add("view-enter");
      }
      renderSidebar();
      requestAnimationFrame(() => syncAllDroplets(false));
      if (!location.hash.startsWith("#read=")) {
        try { history.replaceState(null, "", location.pathname + location.search + `#/${view}`); } catch (_) {}
      }
    };
    if (prevView !== view && setView._mounted) withViewTransition(apply);
    else { setView._mounted = true; apply(); }
  };
  document.getElementById("viewShelfBtn").addEventListener("click", () => setView("shelf"));
  document.getElementById("viewRoadmapBtn").addEventListener("click", () => setView("roadmap"));
  const viewTodayBtn = document.getElementById("viewTodayBtn");
  if (viewTodayBtn) viewTodayBtn.addEventListener("click", () => setView("today"));

  // ---------- ⌘K 全局命令面板（Raycast / Linear 风格） ----------
  let cmdActiveIdx = 0;
  let cmdItems = [];
  const buildQuickCommands = () => [
    { kind: "cmd", icon: "⇄", title: "切换日夜主题", sub: "在浅色晴空白与深空黑间切换", run: () => toggleDayNight() },
    { kind: "cmd", icon: "✎", title: "打开我的笔记与高亮", sub: `共 ${readNotes().length} 条课程划线与笔记`, run: () => openNotesModal() },
    { kind: "cmd", icon: "↓", title: "导出 Markdown 学习报告", sub: "汇总进度、已学完课程与全部划线笔记", run: () => exportMarkdownReport() },
    { kind: "cmd", icon: "◎", title: "查看全部学习路线", sub: `${(CATALOG.roadmaps || []).length} 条紧凑椭圆学习路线`, run: () => setView("roadmap") },
    { kind: "cmd", icon: "★", title: "打开收藏夹", sub: `已收藏 ${favSet.size} 门课程`, run: () => { activeGroup = "favs"; activeTrack = "all"; setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf(); } },
    { kind: "cmd", icon: "⚡", title: "只看零基础课程", sub: `筛选 ${zeroCountCache} 门零门槛起步课`, run: () => { activeGroup = "all"; activeTrack = "all"; activeLevel = "零基础"; setView("shelf"); renderGroupTabs(); renderTrackChips(); renderShelf(); } },
    { kind: "cmd", icon: "↻", title: "随机抽一门课", sub: "直接进入阅读器开始学", run: () => { const c = CATALOG.courses[Math.floor(Math.random() * CATALOG.courses.length)]; if (c) openReader(c.slug); } },
    { kind: "cmd", icon: "⚙", title: "打开外观与设置", sub: "外观 / 字体 / 翻页 / 备份", run: () => openSettings() },
    { kind: "cmd", icon: "⤓", title: "导出 / 导入备份", sub: "备份全部进度、收藏与笔记", run: () => backupModal.classList.add("open") },
    ...THEMES.map((t) => ({
      kind: "cmd", icon: "●", title: `切换主题：${t.name}`, sub: `${t.id.toUpperCase()} · ${t.tag}`,
      run: () => { prefs.uiTheme = t.id; applyPrefs(false); toast(`已切换主题：${t.name}`); },
    })),
  ];
  const renderCmdList = () => {
    if (!cmdList) return;
    const q = searchInput.value.trim().toLowerCase();
    const groups = [];
    cmdItems = [];
    if (q) {
      const matchedCourses = [];
      for (const c of CATALOG.courses) {
        const m = matchCourse(c, q);
        if (m.matched) matchedCourses.push({ c, hits: m.hits });
        if (matchedCourses.length >= 16) break;
      }
      if (matchedCourses.length) {
        groups.push(`<div class="cmd-group-label">匹配课程（前 ${matchedCourses.length} 门）</div>`);
        matchedCourses.forEach(({ c, hits }) => {
          const i = cmdItems.length;
          const tr = tracksById.get(c.track)?.short || "";
          const sub = hits.length ? hits[0] : (c.summary || "").slice(0, 48);
          cmdItems.push({ kind: "course", slug: c.slug, run: () => openReader(c.slug) });
          groups.push(`<button type="button" class="cmd-item" role="option" data-cmd-idx="${i}"><span class="cmd-item-dot" style="background:${esc(c.accent)}"></span><span class="cmd-item-main"><span class="cmd-item-title">${esc(c.shortTitle.replace(/（.*?）/, ""))}</span><span class="cmd-item-sub">${esc(sub)}</span></span><span class="cmd-item-badge">${esc(tr)} · ${c.lessons}课</span></button>`);
        });
      }
      const matchedNotes = readNotes().filter((n) => n.slug && coursesBySlug.has(n.slug) && `${n.text} ${n.note || ""} ${n.courseTitle || ""}`.toLowerCase().includes(q)).slice(0, 6);
      if (matchedNotes.length) {
        groups.push(`<div class="cmd-group-label">划线与笔记（前 ${matchedNotes.length} 条）</div>`);
        matchedNotes.forEach((n) => {
          const i = cmdItems.length;
          cmdItems.push({ kind: "note", run: () => openReader(n.slug, false, n.lessonId || "") });
          groups.push(`<button type="button" class="cmd-item" role="option" data-cmd-idx="${i}"><span class="cmd-item-ico">✎</span><span class="cmd-item-main"><span class="cmd-item-title">${esc(n.text.slice(0, 48))}</span><span class="cmd-item-sub">${esc(n.note || n.courseTitle || "")}</span></span></button>`);
        });
      }
      const matchedCmds = buildQuickCommands().filter((cm) => `${cm.title} ${cm.sub}`.toLowerCase().includes(q));
      if (matchedCmds.length) {
        groups.push(`<div class="cmd-group-label">快捷命令</div>`);
        matchedCmds.forEach((cm) => {
          const i = cmdItems.length;
          cmdItems.push(cm);
          groups.push(`<button type="button" class="cmd-item" role="option" data-cmd-idx="${i}"><span class="cmd-item-ico">${cm.icon}</span><span class="cmd-item-main"><span class="cmd-item-title">${esc(cm.title)}</span><span class="cmd-item-sub">${esc(cm.sub)}</span></span></button>`);
        });
      }
      if (!cmdItems.length) {
        cmdList.innerHTML = `<div class="cmd-empty">未找到与“<strong>${esc(searchInput.value)}</strong>”匹配的课程或命令</div>`;
        return;
      }
    } else {
      const recents = historyList.filter((s) => coursesBySlug.has(s)).slice(0, 4);
      if (recents.length) {
        groups.push(`<div class="cmd-group-label">最近阅读</div>`);
        recents.forEach((sl) => {
          const c = coursesBySlug.get(sl);
          const i = cmdItems.length;
          cmdItems.push({ kind: "course", slug: sl, run: () => openReader(sl) });
          groups.push(`<button type="button" class="cmd-item" role="option" data-cmd-idx="${i}"><span class="cmd-item-dot" style="background:${esc(c.accent)}"></span><span class="cmd-item-main"><span class="cmd-item-title">${esc(c.shortTitle.replace(/（.*?）/, ""))}</span><span class="cmd-item-sub">${esc(tracksById.get(c.track)?.label || "")}</span></span><span class="cmd-item-badge">${Math.min(getDoneCount(c), c.lessons)}/${c.lessons}</span></button>`);
        });
      }
      groups.push(`<div class="cmd-group-label">快捷命令</div>`);
      buildQuickCommands().forEach((cm) => {
        const i = cmdItems.length;
        cmdItems.push(cm);
        groups.push(`<button type="button" class="cmd-item" role="option" data-cmd-idx="${i}"><span class="cmd-item-ico">${cm.icon}</span><span class="cmd-item-main"><span class="cmd-item-title">${esc(cm.title)}</span><span class="cmd-item-sub">${esc(cm.sub)}</span></span></button>`);
      });
    }
    cmdActiveIdx = 0;
    cmdList.innerHTML = groups.join("");
    syncCmdActive();
  };
  const syncCmdActive = () => {
    if (!cmdList) return;
    cmdList.querySelectorAll(".cmd-item").forEach((el) => {
      const on = Number(el.dataset.cmdIdx) === cmdActiveIdx;
      el.classList.toggle("is-selected", on);
      if (on) el.scrollIntoView({ block: "nearest" });
    });
  };
  const openCmdPalette = () => {
    ensureSearchIndex();
    ensureCourseDetails();
    if (cmdModal) cmdModal.classList.add("open");
    renderCmdList();
    requestAnimationFrame(() => searchInput.focus());
  };
  const closeCmdPalette = () => {
    if (cmdModal) cmdModal.classList.remove("open");
  };
  if (cmdOpenBtn) cmdOpenBtn.addEventListener("click", openCmdPalette);
  if (cmdModal) cmdModal.addEventListener("click", (e) => { if (e.target === cmdModal) closeCmdPalette(); });
  if (cmdList) cmdList.addEventListener("click", (e) => {
    const it = e.target.closest("[data-cmd-idx]");
    if (!it) return;
    const item = cmdItems[Number(it.dataset.cmdIdx)];
    if (item) { closeCmdPalette(); item.run(); }
  });
  if (cmdFilterShelfBtn) cmdFilterShelfBtn.addEventListener("click", () => {
    searchQuery = searchInput.value;
    closeCmdPalette();
    setView("shelf");
    renderShelf();
  });

  // Search (updates Command Palette immediately & syncs Shelf filter when requested)
  let searchTimer = null;
  const onSearch = (immediate) => {
    searchQuery = searchInput.value;
    searchClear.classList.toggle("show", searchQuery.length > 0);
    if (searchQuery.trim()) { ensureSearchIndex(); ensureCourseDetails(); }
    clearTimeout(searchTimer);
    const run = () => {
      if (cmdModal && cmdModal.classList.contains("open")) renderCmdList();
      if (activeView === "shelf") renderShelf();
    };
    if (immediate) run(); else searchTimer = setTimeout(run, 130);
  };
  searchInput.addEventListener("focus", () => { ensureSearchIndex(); ensureCourseDetails(); });
  searchInput.addEventListener("input", () => onSearch(false));
  searchClear.addEventListener("click", () => { searchInput.value = ""; onSearch(true); searchInput.focus(); });
  searchInput.addEventListener("keydown", (e) => {
    if (!cmdModal || !cmdModal.classList.contains("open")) return;
    if (e.key === "ArrowDown") { e.preventDefault(); if (cmdItems.length) { cmdActiveIdx = (cmdActiveIdx + 1) % cmdItems.length; syncCmdActive(); } }
    else if (e.key === "ArrowUp") { e.preventDefault(); if (cmdItems.length) { cmdActiveIdx = (cmdActiveIdx - 1 + cmdItems.length) % cmdItems.length; syncCmdActive(); } }
    else if (e.key === "Enter") {
      const item = cmdItems[cmdActiveIdx];
      if (item) { e.preventDefault(); closeCmdPalette(); item.run(); }
    }
  });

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
      e.preventDefault(); if (readerOverlay.classList.contains("open")) closeReader(); openCmdPalette();
    } else if (e.key === "/" && !readerOverlay.classList.contains("open") && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
      e.preventDefault(); openCmdPalette();
    } else if (e.key.toLowerCase() === "g" && !e.ctrlKey && !e.metaKey && !e.altKey && !readerOverlay.classList.contains("open") && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
      e.preventDefault(); showAllCategoriesInline();
    } else if (e.key === "?" && !readerOverlay.classList.contains("open") && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
      e.preventDefault(); openShortcuts();
    } else if (e.key === "Escape") {
      if (cmdModal && cmdModal.classList.contains("open")) closeCmdPalette();
      else if (notesModal && notesModal.classList.contains("open")) closeNotesModal();
      else if (confirmModal && confirmModal.classList.contains("open")) closeConfirm();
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

  // Backup / Restore (accessible via Settings & ⌘K Command Palette)
  document.getElementById("closeModalBtn").addEventListener("click", () => backupModal.classList.remove("open"));
  backupModal.addEventListener("click", (e) => { if (e.target === backupModal) backupModal.classList.remove("open"); });

  document.getElementById("exportAllBtn").addEventListener("click", () => {
    const keys = [LS_PREFS, LS_LAST, LS_HISTORY, LS_SYNC_THEME, LS_FAVS, LS_DAYS, LS_TODAY, LS_NOTES, LS_ANCHORS, LS_PRIMARY_RM, LS_ACTIVITY];
    CATALOG.courses.forEach((c) => (c.allKeys || []).forEach((k) => { if (!keys.includes(k)) keys.push(k); }));
    const data = {}; let count = 0;
    keys.forEach((k) => { const v = safeStorageGet(k); if (v !== null) { data[k] = v; count++; } });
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
        const allowed = new Set([LS_PREFS, LS_LAST, LS_HISTORY, LS_SYNC_THEME, LS_FAVS, LS_DAYS, LS_TODAY, LS_NOTES, LS_ANCHORS, LS_PRIMARY_RM, LS_ACTIVITY]);
        CATALOG.courses.forEach((c) => (c.allKeys || []).forEach((k) => allowed.add(k)));
        let n = 0;
        Object.entries(store).forEach(([k, v]) => { if (allowed.has(k) && typeof v === "string" && safeStorageSet(k, v)) n++; });
        invalidateDoneCache();
        prefs = sanitizePrefs(safeStorageGetJson(LS_PREFS, null));
        const fa = safeStorageGetJson(LS_FAVS, []);
        if (Array.isArray(fa)) favSet = new Set(fa.filter((x) => typeof x === "string"));
        const hi = safeStorageGetJson(LS_HISTORY, []);
        if (Array.isArray(hi)) historyList = hi.filter((x) => typeof x === "string");
        primaryRmId = safeStorageGet(LS_PRIMARY_RM) || "";
        syncTheme = safeStorageGet(LS_SYNC_THEME) !== "0";
        updateSyncBtnUI();
        applyPrefs(false); renderStats(); renderGroupTabs(); renderTrackChips(); setView(activeView); renderSidebar();
        lastFinishedCount = CATALOG.courses.filter((c) => c.lessons > 0 && getDoneCount(c) >= c.lessons).length;
        backupModal.classList.remove("open"); toast(`已恢复 ${n} 项记录`);
      } catch (_) { toast("导入失败：请选择 ZeroToJobHub 导出的全库备份 JSON。"); }
    };
    reader.readAsText(f); e.target.value = "";
  });

  // 设置面板里的备份 / 清空本机记录
  const openBackupModal = () => backupModal.classList.add("open");
  const settingsBackupBtn = document.getElementById("settingsBackupBtn");
  if (settingsBackupBtn) settingsBackupBtn.addEventListener("click", () => { closeSettings(); openBackupModal(); });
  const settingsExportMdBtn = document.getElementById("settingsExportMdBtn");
  if (settingsExportMdBtn) settingsExportMdBtn.addEventListener("click", () => exportMarkdownReport());

  // C3: 我的笔记与高亮聚合弹窗
  const notesModal = document.getElementById("notesModal");
  const notesBody = document.getElementById("notesBody");
  const notesHeadCnt = document.getElementById("notesHeadCnt");
  const notesSearchInput = document.getElementById("notesSearchInput");
  const renderNotesList = () => {
    if (!notesBody) return;
    const all = readNotes();
    if (notesHeadCnt) notesHeadCnt.textContent = String(all.length);
    const q = (notesSearchInput?.value || "").trim().toLowerCase();
    const list = q ? all.filter((n) => `${n.text} ${n.note || ""} ${n.courseTitle || ""} ${n.lessonTitle || ""}`.toLowerCase().includes(q)) : all;
    if (!list.length) {
      notesBody.innerHTML = `<div class="empty-box">${all.length ? "没有匹配的笔记" : "还没有划线或笔记。打开任意课程，选中一段正文即可高亮或添加笔记。"}</div>`;
      return;
    }
    const grouped = new Map();
    list.forEach((n) => {
      const k = n.courseTitle || n.slug || "未分类";
      if (!grouped.has(k)) grouped.set(k, []);
      grouped.get(k).push(n);
    });
    notesBody.innerHTML = [...grouped.entries()].map(([title, arr]) => `
      <section class="note-group">
        <div class="note-group-head"><span>${esc(title)}</span><span>${arr.length} 条</span></div>
        ${arr.map((n) => `<div class="note-item">
          <div class="note-hl-bar c-${esc(n.color || "yellow")}">${esc(n.text)}</div>
          ${n.note ? `<div class="note-comment">${esc(n.note)}</div>` : ""}
          <div class="note-meta">
            <span>${esc(n.lessonTitle || "")}</span>
            <span class="note-meta-actions">
              ${n.slug ? `<button type="button" data-note-open="${esc(n.slug)}" data-note-anchor="${esc(n.lessonId || "")}">定位原文 ›</button>` : ""}
              <button type="button" class="del" data-note-del="${esc(n.id)}">删除</button>
            </span>
          </div>
        </div>`).join("")}
      </section>`).join("");
  };
  const openNotesModal = () => {
    if (!notesModal) return;
    renderNotesList();
    notesModal.classList.add("open");
  };
  const closeNotesModal = () => { if (notesModal) notesModal.classList.remove("open"); };
  const closeNotesBtn = document.getElementById("closeNotesBtn");
  if (closeNotesBtn) closeNotesBtn.addEventListener("click", closeNotesModal);
  if (notesModal) notesModal.addEventListener("click", (e) => { if (e.target === notesModal) closeNotesModal(); });
  const notesExportMdBtn = document.getElementById("notesExportMdBtn");
  if (notesExportMdBtn) notesExportMdBtn.addEventListener("click", exportMarkdownReport);
  if (notesSearchInput) notesSearchInput.addEventListener("input", renderNotesList);
  if (notesBody) notesBody.addEventListener("click", (e) => {
    const ob = e.target.closest("[data-note-open]");
    if (ob) { closeNotesModal(); openReader(ob.dataset.noteOpen, false, ob.dataset.noteAnchor || ""); return; }
    const db = e.target.closest("[data-note-del]");
    if (db) {
      const next = readNotes().filter((n) => n.id !== db.dataset.noteDel);
      saveNotes(next);
      renderNotesList();
      const btn = document.getElementById("notesOpenBtn");
      if (btn) btn.textContent = `我的笔记${next.length ? ` (${next.length})` : ""}`;
      toast("已删除笔记");
    }
  });

  // C4: 课程卡片悬停 320ms 快速预览浮层
  const cardPreviewPop = document.getElementById("cardPreviewPop");
  let _cpTimer = 0;
  let _cpSlug = "";
  const hideCardPreview = () => {
    clearTimeout(_cpTimer);
    _cpSlug = "";
    if (cardPreviewPop) cardPreviewPop.classList.remove("open");
  };
  const showCardPreview = (slug, rect) => {
    if (!cardPreviewPop || window.innerWidth <= 960) return;
    const c = coursesBySlug.get(slug);
    if (!c) return;
    if (!searchIndexLoaded) ensureSearchIndex();
    const titles = (indexBySlug.get(slug) || []).slice(0, 4);
    const tip = (c.masterTips && c.masterTips[0]) ? c.masterTips[0] : "";
    cardPreviewPop.innerHTML = `
      <h4>${esc(c.shortTitle.replace(/（.*?）/, ""))}</h4>
      <div class="cp-meta">${esc(tracksById.get(c.track)?.short || "")} · ${c.lessons} 节 · ${esc(c.prereqLevel || "零基础")}</div>
      <div>${esc((c.summary || "").slice(0, 96))}</div>
      ${titles.length ? `<ul>${titles.map((t) => `<li>${esc(t.slice(0, 32))}</li>`).join("")}</ul>` : ""}
      ${tip ? `<div class="cp-tip">💡 ${esc(tip.slice(0, 72))}</div>` : ""}`;
    const left = Math.min(window.innerWidth - 324, Math.max(12, rect.right + 12 > window.innerWidth - 12 ? rect.left - 322 : rect.right + 12));
    const top = Math.min(window.innerHeight - 240, Math.max(64, rect.top));
    cardPreviewPop.style.left = left + "px";
    cardPreviewPop.style.top = top + "px";
    cardPreviewPop.classList.add("open");
  };
  shelfRoot.addEventListener("pointerover", (e) => {
    if (e.pointerType === "touch") return;
    const el = e.target.closest("[data-preview-slug]");
    if (!el) return;
    const sl = el.dataset.previewSlug;
    if (sl === _cpSlug) return;
    clearTimeout(_cpTimer);
    _cpSlug = sl;
    _cpTimer = setTimeout(() => showCardPreview(sl, el.getBoundingClientRect()), 340);
  });
  shelfRoot.addEventListener("pointerout", (e) => {
    const el = e.target.closest("[data-preview-slug]");
    if (el && (!e.relatedTarget || !el.contains(e.relatedTarget))) hideCardPreview();
  });
  window.addEventListener("scroll", hideCardPreview, { passive: true });

  const settingsResetBtn = document.getElementById("settingsResetBtn");
  if (settingsResetBtn) settingsResetBtn.addEventListener("click", () => {
    showConfirm(
      "清除本机进度",
      "确定清除本机的学习进度、收藏与阅读记录吗？此操作不可撤销，建议先导出备份。",
      () => {
        const keys = [LS_PREFS, LS_LAST, LS_HISTORY, LS_FAVS, LS_DAYS, LS_TODAY, LS_SYNC_THEME, LS_NOTES, LS_ANCHORS, LS_PRIMARY_RM, LS_ACTIVITY];
        CATALOG.courses.forEach((c) => (c.allKeys || []).forEach((k) => keys.push(k)));
        keys.filter(Boolean).forEach(safeStorageRemove);
        invalidateDoneCache();
        prefs = { ...DEFAULT_PREFS };
        favSet = new Set(); historyList = []; syncTheme = true; primaryRmId = ""; rmFilter = "all";
        activeGroup = "all"; activeTrack = "all"; activeTag = "all"; activeSort = "default"; activeLevel = "all"; activeStatus = "all";
        searchQuery = ""; searchInput.value = ""; searchClear.classList.remove("show");
        applyPrefs(false); updateSyncBtnUI();
        lastFinishedCount = 0;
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
  const expandedTracks = new Set();
  let sbFilter = "";
  const isMobile = () => window.innerWidth <= 960;
  if (safeStorageGet(LS_SIDEBAR_COLLAPSED) === "1" && !isMobile()) {
    appShell.classList.add("sidebar-collapsed");
  }
  const closeMobileSidebar = () => appShell.classList.remove("mobile-sidebar-open");
  document.getElementById("sidebarToggleBtn").addEventListener("click", () => {
    if (isMobile()) appShell.classList.toggle("mobile-sidebar-open");
    else if (activeView === "today") appShell.classList.toggle("today-sidebar-open");
  else { const c = appShell.classList.toggle("sidebar-collapsed"); safeStorageSet(LS_SIDEBAR_COLLAPSED, c ? "1" : "0"); }
  });
  document.getElementById("sidebarCloseBtn").addEventListener("click", () => {
    if (isMobile()) closeMobileSidebar();
    else if (activeView === "today") appShell.classList.remove("today-sidebar-open");
  else { appShell.classList.add("sidebar-collapsed"); safeStorageSet(LS_SIDEBAR_COLLAPSED, "1"); }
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

  // Liquid Glass Water-Droplet Sliding Tabs & Pointer Specular Highlights
  const DROPLET_CONTAINERS = ".nav-seg, .status-chips, .drawer-tabs, .seg-row, .view-mode-seg, .rm-filter-seg";
  const DROPLET_ITEMS = ".nav-pill, .status-chip, .drawer-tab, .seg-btn, .vm-btn, .rm-fbtn";
  const dropPrevRect = new Map();
  const getDropKey = (c) => c.id || c.getAttribute("aria-label") || c.className;
  const syncDropletContainer = (container, instant) => {
    if (!container) return;
    const active = container.querySelector(":scope > .active");
    let thumb = container.querySelector(":scope > .drop-thumb");
    if (!thumb) {
      thumb = document.createElement("span");
      thumb.className = "drop-thumb";
      thumb.setAttribute("aria-hidden", "true");
      container.insertBefore(thumb, container.firstChild);
    }
    if (!active || active.offsetWidth === 0 || active.offsetHeight === 0) {
      thumb.classList.remove("is-visible");
      container.removeAttribute("data-drop-ready");
      return;
    }
    const tx = active.offsetLeft;
    const ty = active.offsetTop;
    const tw = active.offsetWidth;
    const th = active.offsetHeight;
    const key = getDropKey(container);
    const prev = dropPrevRect.get(key);
    const moved = Boolean(prev && (Math.abs(prev.x - tx) > 2 || Math.abs(prev.w - tw) > 2));
    const shouldInstant = Boolean(instant || !prev || (!thumb.dataset.x && !moved));
    if (shouldInstant) {
      thumb.classList.add("is-instant");
      thumb.style.width = tw + "px";
      thumb.style.height = th + "px";
      thumb.style.transform = `translate3d(${tx}px, ${ty}px, 0)`;
      thumb.classList.add("is-visible");
      container.setAttribute("data-drop-ready", "1");
      void thumb.offsetWidth;
      thumb.classList.remove("is-instant");
    } else if (!thumb.dataset.x && moved) {
      // Container was re-rendered (e.g. filter chips): start at previous droplet rect then glide!
      thumb.classList.add("is-instant");
      thumb.style.width = prev.w + "px";
      thumb.style.height = prev.h + "px";
      thumb.style.transform = `translate3d(${prev.x}px, ${prev.y}px, 0)`;
      thumb.classList.add("is-visible");
      container.setAttribute("data-drop-ready", "1");
      void thumb.offsetWidth;
      thumb.classList.remove("is-instant");
      thumb.style.width = tw + "px";
      thumb.style.height = th + "px";
      thumb.style.transform = `translate3d(${tx}px, ${ty}px, 0)`;
    } else {
      thumb.style.width = tw + "px";
      thumb.style.height = th + "px";
      thumb.style.transform = `translate3d(${tx}px, ${ty}px, 0)`;
      thumb.classList.add("is-visible");
      container.setAttribute("data-drop-ready", "1");
    }
    thumb.dataset.x = String(tx);
    dropPrevRect.set(key, { x: tx, y: ty, w: tw, h: th });
    if (!shouldInstant && moved) {
      thumb.classList.remove("is-moving");
      void thumb.offsetWidth;
      thumb.classList.add("is-moving");
      clearTimeout(thumb._mt);
      thumb._mt = setTimeout(() => thumb.classList.remove("is-moving"), 380);
    }
  };
  const syncAllDroplets = (instant) => {
    document.querySelectorAll(DROPLET_CONTAINERS).forEach((c) => syncDropletContainer(c, instant));
  };
  // Update droplet specular light, hero 3D tilt glare & magnetic CTA (rAF-throttled, desktop only)
  const prefersReducedMotion = () => Boolean(window.matchMedia?.("(prefers-reduced-motion: reduce)").matches);
  const animateNumberTickers = () => {
    if (prefersReducedMotion()) return;
    todayRoot.querySelectorAll("[data-tick]").forEach((el) => {
      const target = Number(el.dataset.tick || 0);
      if (!target || isNaN(target)) return;
      const dec = Number(el.dataset.tickDec || 0);
      const useComma = el.dataset.tickComma === "1";
      const suffix = el.dataset.tickSuffix || "";
      const dur = 640;
      const start = performance.now();
      const fmt = (val) => {
        const fixed = dec ? val.toFixed(dec) : String(Math.round(val));
        const numStr = useComma ? Number(fixed).toLocaleString() : fixed;
        return numStr + suffix;
      };
      const step = (now) => {
        const p = Math.min(1, (now - start) / dur);
        const eased = 1 - Math.pow(1 - p, 3);
        el.textContent = fmt(target * eased);
        if (p < 1) requestAnimationFrame(step);
        else el.textContent = fmt(target);
      };
      requestAnimationFrame(step);
    });
  };
  let specRaf = 0;
  let lastTiltEl = null;
  let lastMagEl = null;
  const resetTilt = (el) => {
    if (!el) return;
    el.classList.remove("is-tilting");
    el.style.transform = "";
  };
  const resetMag = (el) => {
    if (!el) return;
    el.style.translate = "";
  };
  // 3D-4: Linear 风格邻近卡片联动聚光边框 + 倾角/磁吸
  let _litSpotCards = [];
  const clearSpotCards = () => {
    for (let i = 0; i < _litSpotCards.length; i++) _litSpotCards[i].style.setProperty("--spot-op", "0");
    _litSpotCards = [];
  };
  document.addEventListener("pointermove", (e) => {
    if (e.pointerType === "touch") return;
    const target = e.target.closest?.(".btn, .icon-btn, .back-top-btn");
    const spotGrid = e.target.closest?.(".cards-grid, .fl-domains");
    const tiltEl = prefersReducedMotion() ? null : e.target.closest?.(".fl-cont-media");
    const magEl = prefersReducedMotion() ? null : e.target.closest?.(".fl-hero .btn-accent, .back-top-btn");
    if (lastTiltEl && lastTiltEl !== tiltEl) { resetTilt(lastTiltEl); lastTiltEl = null; }
    if (lastMagEl && lastMagEl !== magEl) { resetMag(lastMagEl); lastMagEl = null; }
    if (!spotGrid && _litSpotCards.length) clearSpotCards();
    if ((!target && !spotGrid && !tiltEl && !magEl) || specRaf) return;
    specRaf = requestAnimationFrame(() => {
      specRaf = 0;
      if (target) {
        const r = target.getBoundingClientRect();
        if (r.width && r.height) {
          target.style.setProperty("--mx", `${((e.clientX - r.left) / r.width * 100).toFixed(1)}%`);
          target.style.setProperty("--my", `${((e.clientY - r.top) / r.height * 100).toFixed(1)}%`);
        }
      }
      if (spotGrid) {
        clearSpotCards();
        const items = spotGrid.querySelectorAll(".course-card, .fl-dom-tile");
        for (let i = 0; i < items.length; i++) {
          const el = items[i];
          const cr = el.getBoundingClientRect();
          if (cr.bottom < -220 || cr.top > window.innerHeight + 220) continue;
          const dx = Math.max(cr.left - e.clientX, 0, e.clientX - cr.right);
          const dy = Math.max(cr.top - e.clientY, 0, e.clientY - cr.bottom);
          const dist = Math.hypot(dx, dy);
          if (dist < 220) {
            el.style.setProperty("--cmx", `${(e.clientX - cr.left).toFixed(1)}px`);
            el.style.setProperty("--cmy", `${(e.clientY - cr.top).toFixed(1)}px`);
            el.style.setProperty("--spot-op", (1 - dist / 220).toFixed(2));
            _litSpotCards.push(el);
          }
        }
      }
      if (tiltEl) {
        const tr = tiltEl.getBoundingClientRect();
        if (tr.width && tr.height) {
          const px = (e.clientX - tr.left) / tr.width;
          const py = (e.clientY - tr.top) / tr.height;
          const rx = ((0.5 - py) * 7.5).toFixed(2);
          const ry = ((px - 0.5) * 7.5).toFixed(2);
          tiltEl.classList.add("is-tilting");
          tiltEl.style.transform = `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg) scale(1.018)`;
          tiltEl.style.setProperty("--gx", `${(px * 100).toFixed(1)}%`);
          tiltEl.style.setProperty("--gy", `${(py * 100).toFixed(1)}%`);
          lastTiltEl = tiltEl;
        }
      }
      if (magEl) {
        const mr = magEl.getBoundingClientRect();
        if (mr.width && mr.height) {
          const mx = Math.max(-7, Math.min(7, (e.clientX - (mr.left + mr.width / 2)) * 0.22));
          const my = Math.max(-6, Math.min(6, (e.clientY - (mr.top + mr.height / 2)) * 0.22));
          magEl.style.translate = `${mx.toFixed(1)}px ${my.toFixed(1)}px`;
          lastMagEl = magEl;
        }
      }
    });
  }, { passive: true });
  document.addEventListener("pointerleave", () => {
    resetTilt(lastTiltEl); lastTiltEl = null;
    resetMag(lastMagEl); lastMagEl = null;
    clearSpotCards();
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) return;
    if (activeView === "today" && document.getElementById("tdMeshCanvas")) initTodayVisuals();
    else if (activeView === "shelf" && document.getElementById("shelfSphereStage")) initShelfSphere();
  });
  document.addEventListener("click", (e) => {
    if (e.target.closest?.(DROPLET_ITEMS)) {
      requestAnimationFrame(() => syncAllDroplets(false));
    }
  });
  let dropResizeTimer = null;
  window.addEventListener("resize", () => {
    clearTimeout(dropResizeTimer);
    dropResizeTimer = setTimeout(() => syncAllDroplets(true), 80);
  }, { passive: true });

  window.addEventListener("scroll", () => {
    document.body.classList.toggle("is-scrolled", window.scrollY > 40);
  }, { passive: true });
  // N4: 实时分钟时钟
  setInterval(() => {
    const ck = document.getElementById("flLiveClock");
    if (ck) {
      const d = new Date();
      ck.textContent = `${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
    }
  }, 30000);

  // Init
  populateSelect();
  applyPrefs(false);
  renderStats();
  renderGroupTabs();
  renderTrackChips();
  renderSidebar();

  const initialReadSlug = (() => {
    const decoded = decodeURIComponent(location.hash || "");
    const rm = decoded.match(/^#read=([a-z0-9_.-]+)/i);
    if (rm && coursesBySlug.has(rm[1])) return rm[1];
    try {
      const ss = safeSessionGet(SS_ACTIVE_READ);
      if (ss && coursesBySlug.has(ss) && !decoded.match(/^#\/(today|shelf|roadmap)$/)) return ss;
    } catch (_) {}
    return null;
  })();

  const initialView = (() => {
    const m = location.hash.match(/^#\/(today|shelf|roadmap)$/);
    if (m) return m[1];
    return "today";
  })();

  window.addEventListener("hashchange", () => {
    const decoded = decodeURIComponent(location.hash || "");
    const rm = decoded.match(/^#read=([a-z0-9_.-]+)/i);
    if (rm && coursesBySlug.has(rm[1])) {
      if (!readerOverlay.classList.contains("open") || currentCourse?.slug !== rm[1]) {
        openReader(rm[1], true);
      }
      return;
    }
    const m = decoded.match(/^#\/(today|shelf|roadmap)$/);
    if (m && m[1] !== activeView) setView(m[1]);
  });

  if (initialReadSlug) {
    // Restore active course directly WITHOUT flashing today view or overwriting #read= hash
    activeView = initialView;
    setReadHash(initialReadSlug, true);
    openReader(initialReadSlug, true);
  } else {
    setView(initialView);
    requestAnimationFrame(() => syncAllDroplets(true));
  }
})();
