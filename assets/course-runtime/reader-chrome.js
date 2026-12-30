/* =====================================================================
   ZeroToJobHub · Universal Reader Chrome Bridge (v11.0)
   Lightweight, zero-dependency, idempotent shell enhancer for ALL 359 courses.
   - Safe on 341 native courses (skips anything course.js already manages)
   - Bridges 17 mirror courses + practical-english-course (embedded mode,
     theme sync, 2px scroll progress, back-to-top, Escape drawer close,
     responsive table scroll wrapper).
   ===================================================================== */
(function () {
  if (window.__ZTJH_CHROME_V11__) return;
  window.__ZTJH_CHROME_V11__ = true;

  var docEl = document.documentElement;
  var hasNativeRuntime = Boolean(window.ZTJH_COURSE);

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
    try {
      var curTheme = docEl.getAttribute("data-theme");
      if (curTheme !== "sepia") {
        var hp = JSON.parse(localStorage.getItem("hub_prefs_v1") || "{}");
        if (hp && (hp.uiTheme === "h" || hp.uiTheme === "g" || hp.font || hp.size)) {
          applyPortalPrefs(hp);
        }
      }
    } catch (_) {}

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
  });
})();
