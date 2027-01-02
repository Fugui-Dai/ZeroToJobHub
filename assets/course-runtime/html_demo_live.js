(function () {
  "use strict";

  var CSS_ID = "ztjh-html-demo-global-css";
  var frameSources = typeof WeakMap !== "undefined" ? new WeakMap() : null;

  function currentTheme() {
    return document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }

  function previewCss() {
    return [
      "html{color-scheme:light}",
      "body{font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;padding:12px 14px;margin:0;color:#0f172a;background:#fff;line-height:1.55;font-size:14px}",
      "h1{font-size:22px;margin:0 0 6px}h2{font-size:18px;margin:6px 0}h3{font-size:15px;margin:6px 0}",
      "p{margin:5px 0}ul,ol{margin:6px 0;padding-left:20px}hr{border:0;border-top:1px solid #cbd5e1;margin:8px 0}",
      "table{border-collapse:collapse;width:100%;font-size:13px}th,td{border:1px solid #cbd5e1;padding:5px 8px;text-align:left}th{background:#f1f5f9}",
      "img{max-width:100%;height:auto}figure{margin:6px 0}figcaption{font-size:12px;color:#475569;margin-top:4px}",
      "details{border:1px solid #cbd5e1;border-radius:6px;padding:6px 10px;margin:6px 0;background:#f8fafc}summary{cursor:pointer;font-weight:600}",
      "blockquote{margin:6px 0;padding:6px 10px;border-left:3px solid #e11d48;background:#f8fafc;color:#334155}",
      "pre{margin:6px 0;padding:8px 10px;border-radius:6px;background:#f1f5f9;overflow:auto;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px}",
      "code,samp{padding:1px 5px;border-radius:4px;background:#f1f5f9;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px}pre code{padding:0;background:transparent}",
      "kbd{padding:1px 5px;border:1px solid #cbd5e1;border-bottom-width:2px;border-radius:4px;background:#fff;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px}",
      "dl{margin:6px 0}dt{font-weight:700;margin-top:4px}dd{margin:2px 0 4px 16px;color:#334155}",
      "del{color:#b91c1c}ins{color:#047857;text-decoration:underline}abbr[title]{text-decoration:underline dotted;cursor:help}address{font-style:normal;color:#475569;margin:4px 0}",
      "ruby rt{font-size:11px;color:#e11d48}video{max-width:100%;border-radius:6px;background:#0f172a}",
      "input,select,textarea,button{font:inherit;font-size:13px}button{padding:4px 10px;cursor:pointer}"
    ].join("");
  }

  function buildPreviewDoc(snippet) {
    if (/^\s*<!doctype/i.test(snippet) || /<html[\s>]/i.test(snippet)) {
      return snippet;
    }
    return "<!doctype html><html lang='zh-CN' data-theme='light'><head><meta charset='utf-8'>" +
      "<meta name='viewport' content='width=device-width,initial-scale=1'>" +
      "<style>" + previewCss() + "</style></head><body>" + snippet + "</body></html>";
  }

  function ensureDemoCss() {
    if (document.getElementById(CSS_ID)) return;
    var st = document.createElement("style");
    st.id = CSS_ID;
    st.textContent = [
      ".ztjh-demo-card{margin:14px 0 18px;border:1px solid var(--border,#dbe4ee);border-radius:12px;overflow:hidden;background:var(--surface,#fff);box-shadow:0 1px 3px rgba(15,23,42,.05)}",
      ".ztjh-demo-bar{display:flex;align-items:center;flex-wrap:wrap;gap:8px;padding:7px 12px;background:var(--surface-2,#f1f5f9);border-bottom:1px solid var(--border,#dbe4ee);font-size:12px;color:var(--muted,#475569)}",
      ".ztjh-demo-badge{font-weight:700;color:#e11d48;background:rgba(225,29,72,.1);padding:2px 8px;border-radius:999px;font-size:11px}",
      ".ztjh-demo-actions{margin-left:auto;display:flex;gap:6px}",
      ".ztjh-demo-btn{font:inherit;font-size:11.5px;padding:3px 9px;border-radius:6px;border:1px solid var(--border,#cbd5e1);background:var(--surface,#fff);color:var(--text,#0f172a);cursor:pointer}",
      ".ztjh-demo-btn:hover,.ztjh-demo-btn:focus-visible{border-color:#e11d48;color:#e11d48;outline:none}",
      ".ztjh-demo-split{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr)}",
      ".ztjh-demo-left{display:flex;flex-direction:column;background:#0f172a;min-width:0;border-right:1px solid var(--border,#dbe4ee)}",
      ".ztjh-demo-pane-label{padding:5px 12px;font-size:11px;font-weight:600;color:#94a3b8;background:#0b1120;border-bottom:1px solid rgba(148,163,184,.2)}",
      ".ztjh-demo-pre{margin:0!important;padding:12px 14px!important;background:#0f172a!important;color:#f1f5f9!important;font-family:ui-monospace,'SF Mono',Menlo,Consolas,monospace!important;font-size:12.5px!important;line-height:1.6!important;overflow:auto;white-space:pre;flex:1;max-height:540px}",
      ".ztjh-demo-pre .tk-cmt{color:#64748b;font-style:italic}",
      ".ztjh-demo-pre .tk-doc{color:#c084fc;font-weight:600}",
      ".ztjh-demo-pre .tk-punc{color:#94a3b8}",
      ".ztjh-demo-pre .tk-tag{color:#fb7185;font-weight:600}",
      ".ztjh-demo-pre .tk-attr{color:#fbbf24}",
      ".ztjh-demo-pre .tk-val{color:#34d399}",
      ".ztjh-demo-editor{display:none;width:100%;min-height:280px;max-height:600px;border:0;outline:0;padding:12px 14px;background:#0b1120;color:#f8fafc;font-family:ui-monospace,'SF Mono',Menlo,Consolas,monospace;font-size:12.5px;line-height:1.58;resize:vertical;flex:1}",
      ".ztjh-demo-card.is-editing .ztjh-demo-pre{display:none}.ztjh-demo-card.is-editing .ztjh-demo-editor{display:block}",
      ".ztjh-demo-right{display:flex;flex-direction:column;background:var(--surface,#fff);min-width:0}",
      ".ztjh-demo-browser-bar{display:flex;align-items:center;gap:6px;padding:5px 10px;background:#f1f5f9;border-bottom:1px solid #e2e8f0;color:#64748b;font-size:11px}",
      ".ztjh-demo-dots{display:inline-flex;gap:4px;margin-right:4px}.ztjh-demo-dots i{width:7px;height:7px;border-radius:999px;display:inline-block}",
      ".ztjh-demo-frame{width:100%;border:0;background:#fff;min-height:200px;flex:1;display:block}",
      "@media (max-width:760px){.ztjh-demo-split{grid-template-columns:1fr}.ztjh-demo-left{border-right:0;border-bottom:1px solid var(--border,#dbe4ee)}}",
      "html[data-theme='dark'] .ztjh-demo-card{border-color:#334155;background:#111827}",
      "html[data-theme='dark'] .ztjh-demo-bar{background:#172033;border-color:#334155;color:#cbd5e1}",
      "html[data-theme='dark'] .ztjh-demo-right{background:#fff}",
      "html[data-theme='dark'] .ztjh-demo-frame{background:#fff}",
      "html[data-theme='dark'] .ztjh-demo-btn{background:#1e293b;color:#f1f5f9;border-color:#475569}"
    ].join("");
    (document.head || document.documentElement).appendChild(st);
  }

  function fallbackCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.left = "-9999px";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (ignore) {
      ok = false;
    }
    ta.parentNode.removeChild(ta);
    return ok;
  }

  function copyText(text, done) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () {
        fallbackCopy(text);
        done();
      });
      return;
    }
    fallbackCopy(text);
    done();
  }

  function appendTok(parent, cls, txt) {
    if (!txt) return;
    if (!cls) {
      parent.appendChild(document.createTextNode(txt));
      return;
    }
    var sp = document.createElement("span");
    sp.className = cls;
    sp.textContent = txt;
    parent.appendChild(sp);
  }

  function renderAttrs(el, attrs) {
    var are = /(\s+)([a-zA-Z_:][\w:.\-]*)(\s*=\s*)("[^"]*"|'[^']*'|[^\s"'>]+)|(\s+)([a-zA-Z_:][\w:.\-]*)/g;
    var alast = 0;
    var am;
    while ((am = are.exec(attrs)) !== null) {
      if (am.index > alast) appendTok(el, "", attrs.slice(alast, am.index));
      if (am[2]) {
        appendTok(el, "", am[1]);
        appendTok(el, "tk-attr", am[2]);
        appendTok(el, "tk-punc", am[3]);
        appendTok(el, "tk-val", am[4]);
      } else {
        appendTok(el, "", am[5]);
        appendTok(el, "tk-attr", am[6]);
      }
      alast = are.lastIndex;
    }
    if (alast < attrs.length) appendTok(el, "", attrs.slice(alast));
  }

  function flushCssChunk(el, buf, isDecl, isOpenBrace) {
    if (!buf) return;
    var leadMatch = buf.match(/^(\s*)/);
    var trailMatch = buf.match(/(\s*)$/);
    var lead = leadMatch ? leadMatch[1] : "";
    var trail = trailMatch ? trailMatch[1] : "";
    var body = buf.slice(lead.length, buf.length - trail.length);
    appendTok(el, "", lead);
    if (body) {
      if (isOpenBrace) {
        if (body.charAt(0) === "@") {
          var atM = body.match(/^(@[\w-]+)([\s\S]*)$/);
          if (atM) {
            appendTok(el, "tk-doc", atM[1]);
            appendTok(el, "tk-val", atM[2]);
          } else {
            appendTok(el, "tk-doc", body);
          }
        } else {
          appendTok(el, "tk-tag", body);
        }
      } else if (body.charAt(0) === "@") {
        var atS = body.match(/^(@[\w-]+)([\s\S]*)$/);
        if (atS) {
          appendTok(el, "tk-doc", atS[1]);
          appendTok(el, "tk-val", atS[2]);
        } else {
          appendTok(el, "tk-doc", body);
        }
      } else if (isDecl) {
        var ci = body.indexOf(":");
        if (ci > 0) {
          var prop = body.slice(0, ci);
          var propTrim = prop.trim();
          if (/^(?:--[\w-]+|[a-zA-Z-]+)$/.test(propTrim)) {
            appendTok(el, "tk-attr", prop);
            appendTok(el, "tk-punc", ":");
            appendTok(el, "tk-val", body.slice(ci + 1));
          } else {
            appendTok(el, "", body);
          }
        } else {
          appendTok(el, "", body);
        }
      } else {
        appendTok(el, "", body);
      }
    }
    appendTok(el, "", trail);
  }

  function renderHighlightedCss(el, src) {
    var stack = [];
    var buf = "";
    var i = 0;
    var n = src.length;
    var atGroupRe = /^@(?:media|supports|container|layer|keyframes|scope|starting-style)\b/i;

    while (i < n) {
      if (src.charAt(i) === "/" && src.charAt(i + 1) === "*") {
        var cend = src.indexOf("*/", i + 2);
        var ce = cend === -1 ? n : cend + 2;
        if (buf) {
          if (/^\s*$/.test(buf)) appendTok(el, "", buf);
          else flushCssChunk(el, buf, stack.length > 0 && !stack[stack.length - 1], false);
          buf = "";
        }
        appendTok(el, "tk-cmt", src.slice(i, ce));
        i = ce;
        continue;
      }
      var ch = src.charAt(i);
      if (ch === "{") {
        var isAtGroup = atGroupRe.test(buf.trim());
        flushCssChunk(el, buf, false, true);
        buf = "";
        appendTok(el, "tk-punc", "{");
        stack.push(isAtGroup);
        i += 1;
        continue;
      }
      if (ch === "}") {
        var inDeclEnd = stack.length > 0 && !stack[stack.length - 1];
        flushCssChunk(el, buf, inDeclEnd, false);
        buf = "";
        if (stack.length > 0) stack.pop();
        appendTok(el, "tk-punc", "}");
        i += 1;
        continue;
      }
      if (ch === ";") {
        var inDeclSemi = stack.length > 0 && !stack[stack.length - 1];
        flushCssChunk(el, buf, inDeclSemi, false);
        buf = "";
        appendTok(el, "tk-punc", ";");
        i += 1;
        continue;
      }
      buf += ch;
      i += 1;
    }
    if (buf) {
      flushCssChunk(el, buf, stack.length > 0 && !stack[stack.length - 1], false);
    }
  }

  function renderHighlightedHtml(el, src) {
    while (el.firstChild) el.removeChild(el.firstChild);
    var re = /(<!--[\s\S]*?-->)|(<!doctype[^>]*>)|(<style\b)([\s\S]*?)(>)([\s\S]*?)(<\/style>)|(<\/?)([a-zA-Z][\w:-]*)([\s\S]*?)(\/?>)/gi;
    var last = 0;
    var m;
    while ((m = re.exec(src)) !== null) {
      if (m.index > last) appendTok(el, "", src.slice(last, m.index));
      if (m[1]) {
        appendTok(el, "tk-cmt", m[1]);
      } else if (m[2]) {
        appendTok(el, "tk-doc", m[2]);
      } else if (m[3]) {
        appendTok(el, "tk-punc", "<");
        appendTok(el, "tk-tag", m[3].slice(1));
        renderAttrs(el, m[4] || "");
        appendTok(el, "tk-punc", m[5]);
        renderHighlightedCss(el, m[6] || "");
        appendTok(el, "tk-punc", "</");
        appendTok(el, "tk-tag", "style");
        appendTok(el, "tk-punc", ">");
      } else {
        appendTok(el, "tk-punc", m[8]);
        appendTok(el, "tk-tag", m[9]);
        renderAttrs(el, m[10] || "");
        appendTok(el, "tk-punc", m[11]);
      }
      last = re.lastIndex;
    }
    if (last < src.length) appendTok(el, "", src.slice(last));
  }

  function upgradeHtmlDemos() {
    ensureDemoCss();
    var blocks = document.querySelectorAll(".code-block");
    for (var i = 0; i < blocks.length; i += 1) {
      var blk = blocks[i];
      if (blk.getAttribute("data-ztjh-demo") === "1") continue;
      var codeEl = blk.querySelector("pre > code.lang-html-demo");
      if (!codeEl) continue;
      blk.setAttribute("data-ztjh-demo", "1");

      var raw = (codeEl.textContent || "").replace(/\n$/, "");
      var lineCnt = raw.split("\n").length;
      var frameH = Math.max(200, Math.min(540, lineCnt * 21 + 52));
      var isFragment = !(/^\s*<!doctype/i.test(raw) || /<html[\s>]/i.test(raw));

      var card = document.createElement("div");
      card.className = "ztjh-demo-card";

      var bar = document.createElement("div");
      bar.className = "ztjh-demo-bar";
      var actions = document.createElement("div");
      actions.className = "ztjh-demo-actions";

      var editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "ztjh-demo-btn";
      editBtn.textContent = "改改看";
      editBtn.setAttribute("aria-expanded", "false");
      var resetBtn = document.createElement("button");
      resetBtn.type = "button";
      resetBtn.className = "ztjh-demo-btn";
      resetBtn.textContent = "还原";
      resetBtn.style.display = "none";
      var copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "ztjh-demo-btn";
      copyBtn.textContent = "复制";

      actions.appendChild(editBtn);
      actions.appendChild(resetBtn);
      actions.appendChild(copyBtn);
      bar.appendChild(actions);

      var split = document.createElement("div");
      split.className = "ztjh-demo-split";

      var left = document.createElement("div");
      left.className = "ztjh-demo-left";
      var lLabel = document.createElement("div");
      lLabel.className = "ztjh-demo-pane-label";
      lLabel.textContent = "HTML 代码";
      var pre = document.createElement("pre");
      pre.className = "ztjh-demo-pre";
      var preCode = document.createElement("code");
      preCode.className = "lang-html";
      renderHighlightedHtml(preCode, raw);
      pre.appendChild(preCode);
      var editor = document.createElement("textarea");
      editor.className = "ztjh-demo-editor";
      editor.value = raw;
      editor.setAttribute("spellcheck", "false");
      editor.setAttribute("aria-label", "编辑 HTML 示例实时预览");
      left.appendChild(lLabel);
      left.appendChild(pre);
      left.appendChild(editor);

      var right = document.createElement("div");
      right.className = "ztjh-demo-right";
      var bbar = document.createElement("div");
      bbar.className = "ztjh-demo-browser-bar";
      var dots = document.createElement("span");
      dots.className = "ztjh-demo-dots";
      var colors = ["#ef4444", "#f59e0b", "#22c55e"];
      for (var c = 0; c < colors.length; c += 1) {
        var dot = document.createElement("i");
        dot.style.background = colors[c];
        dots.appendChild(dot);
      }
      var btitle = document.createElement("span");
      btitle.textContent = "浏览器预览（离线沙箱）";
      bbar.appendChild(dots);
      bbar.appendChild(btitle);

      var frame = document.createElement("iframe");
      frame.className = "ztjh-demo-frame";
      frame.setAttribute("sandbox", "");
      frame.setAttribute("title", "HTML 实时预览效果");
      frame.style.height = frameH + "px";
      frame.setAttribute("srcdoc", buildPreviewDoc(raw));
      if (isFragment) frame.setAttribute("data-ztjh-fragment", "1");
      if (frameSources) frameSources.set(frame, raw);
      right.appendChild(bbar);
      right.appendChild(frame);

      split.appendChild(left);
      split.appendChild(right);
      card.appendChild(bar);
      card.appendChild(split);

      (function (cardRef, edRef, frRef, preCodeRef, eBtn, rBtn, cBtn, origText, fragment) {
        eBtn.addEventListener("click", function () {
          var editing = cardRef.classList.toggle("is-editing");
          eBtn.textContent = editing ? "收起编辑" : "改改看";
          eBtn.setAttribute("aria-expanded", editing ? "true" : "false");
          rBtn.style.display = editing ? "inline-block" : "none";
          if (editing) edRef.focus();
        });
        edRef.addEventListener("input", function () {
          renderHighlightedHtml(preCodeRef, edRef.value);
          if (frameSources) frameSources.set(frRef, edRef.value);
          frRef.setAttribute("srcdoc", buildPreviewDoc(edRef.value));
          if (fragment) frRef.setAttribute("data-ztjh-fragment", "1");
          else frRef.removeAttribute("data-ztjh-fragment");
        });
        rBtn.addEventListener("click", function () {
          edRef.value = origText;
          renderHighlightedHtml(preCodeRef, origText);
          if (frameSources) frameSources.set(frRef, origText);
          frRef.setAttribute("srcdoc", buildPreviewDoc(origText));
          if (fragment) frRef.setAttribute("data-ztjh-fragment", "1");
          else frRef.removeAttribute("data-ztjh-fragment");
        });
        cBtn.addEventListener("click", function () {
          copyText(edRef.value, function () {
            cBtn.textContent = "已复制";
            setTimeout(function () { cBtn.textContent = "复制"; }, 1200);
          });
        });
      }(card, editor, frame, preCode, editBtn, resetBtn, copyBtn, raw, isFragment));

      blk.parentNode.replaceChild(card, blk);
    }
  }

  function refreshPreviewTheme() {
    if (!frameSources) return;
    var frames = document.querySelectorAll("iframe.ztjh-demo-frame[data-ztjh-fragment='1']");
    for (var i = 0; i < frames.length; i += 1) {
      var frame = frames[i];
      var raw = frameSources.get(frame);
      if (typeof raw === "string") frame.setAttribute("srcdoc", buildPreviewDoc(raw));
    }
  }

  function observeTheme() {
    if (typeof MutationObserver === "undefined" || !document.documentElement) return;
    var observer = new MutationObserver(function (records) {
      for (var i = 0; i < records.length; i += 1) {
        if (records[i].attributeName === "data-theme") {
          refreshPreviewTheme();
          break;
        }
      }
    });
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  }

  function initHtmlDemos() {
    upgradeHtmlDemos();
    observeTheme();
  }

  window.ZTJHHtmlDemo = {
    buildPreviewDoc: buildPreviewDoc,
    ensureDemoCss: ensureDemoCss,
    upgradeHtmlDemos: upgradeHtmlDemos,
    refreshPreviewTheme: refreshPreviewTheme
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initHtmlDemos, { once: true });
  } else {
    setTimeout(initHtmlDemos, 0);
  }
}());
