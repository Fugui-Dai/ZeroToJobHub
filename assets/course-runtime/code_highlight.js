/* ZeroToJobHub offline code highlighter (zero dependency, inlined into every course page). */
(function () {
  if (window.__ZTJH_HL__) return;
  window.__ZTJH_HL__ = true;

  function W(s) { var o = Object.create(null); s.split(/\s+/).forEach(function (w) { if (w) o[w] = 1; }); return o; }

  var KW = W("abstract and as assert async await break case catch class const constexpr continue crate def default defer del delete do dyn elif else enum except explicit export extends extern final finally fn for foreach friend from func function go goto if impl implements import in inline instanceof interface internal is lambda let loop match mod module move mut namespace new noexcept nonlocal not of operator or override package pass private protected pub public raise readonly register return sealed self static struct super suspend switch template this throw throws trait try type typedef typeof typename union unsafe use using val var virtual void volatile when where while with yield fun companion lateinit init deinit guard protocol extension typealias convenience mutating inout fileprivate late factory mixin rethrow native transient synchronized record permits chan fallthrough range satisfies keyof declare abstract static_cast dynamic_cast reinterpret_cast const_cast");
  var SH_KW = W("if then else elif fi for while until do done case esac in function return export local readonly unset shift break continue exit source alias time trap eval exec declare set");
  var SQL_KW = W("select from where insert into values update delete create table drop alter add column index join left right inner outer full cross on group by order having limit offset as and or not is in like ilike between distinct union all exists primary key foreign references default case when then else end with recursive returning begin commit rollback transaction savepoint view materialized grant revoke count sum avg min max asc desc unique check constraint set over partition window rows preceding following current row explain analyze vacuum pragma if replace cascade truncate database schema use show describe int integer bigint smallint varchar char text boolean bool date time timestamp timestamptz numeric decimal float double real serial bigserial json jsonb uuid auto_increment engine charset collate lock unlock for share nowait skip locked do nothing conflict merge using matched fetch first next only top coalesce nullif cast extract interval rank dense_rank row_number lag lead filter within trigger procedure language returns declare loop raise exception strict");
  var TYPES = W("int long short byte char float double boolean bool string void unsigned signed size_t uint8_t uint16_t uint32_t uint64_t int8_t int16_t int32_t int64_t auto number bigint symbol unknown never any u8 u16 u32 u64 u128 i8 i16 i32 i64 i128 usize isize f32 f64 str dict list tuple frozenset bytes");
  var CONST = W("true false null None True False nil undefined NaN Infinity NULL nullptr TRUE FALSE");

  var RE_HTML = /^(html|htm|xml|svg|xhtml|vue|wxml|axml|plist|xaml|jsp|ejs|erb|hbs|template)$/;
  var RE_SQL = /^(sql|mysql|postgres|postgresql|psql|pgsql|plsql|sqlite|sqlite3|tsql|mssql|hive|hql|oracle|sparksql|clickhouse|cql)$/;
  var RE_SH = /^(bash|sh|shell|zsh|fish|console|terminal|shell-session|shellsession|powershell|ps|ps1|pwsh|cmd|bat|batch|dos|cli|command)$/;
  var RE_PY = /^(python|py|python3|ipython|pycon|gdscript)$/;
  var RE_HASH = /^(yaml|yml|toml|ini|cfg|conf|config|properties|env|dotenv|dockerfile|docker|containerfile|makefile|make|cmake|nginx|apache|r|ruby|rb|perl|pl|gitignore|editorconfig|hcl|terraform|tf|nix|julia|elixir|ex|coffee|graphql|gql|crontab|caddyfile|prometheus|promql|compose)$/;
  var RE_YAML = /^(yaml|yml|toml|ini|cfg|conf|config|properties|env|dotenv|hcl|terraform|tf|prometheus|compose)$/;
  var RE_SLASH = /^(c|h|cpp|cc|cxx|hpp|hh|c\+\+|java|kotlin|kt|kts|js|javascript|jsx|mjs|cjs|ts|typescript|tsx|swift|dart|go|golang|rust|rs|cs|csharp|php|groovy|gradle|scala|solidity|sol|glsl|hlsl|shader|wgsl|metal|arkts|ets|objc|objective-c|m|mm|proto|protobuf|zig|qml|verilog|sv|less|scss|sass|css|stylus|jsonc|json5|ino|arduino|cuda|cu|triton)$/;
  var RE_CSS = /^(css|less|scss|sass|stylus)$/;
  var RE_BT = /^(js|javascript|jsx|mjs|cjs|ts|typescript|tsx|go|golang|arkts|ets|dart)$/;
  var RE_CPRE = /^(c|h|cpp|cc|cxx|hpp|hh|c\+\+|cs|csharp|objc|objective-c|m|mm|ino|arduino|cuda|cu|glsl|hlsl|shader|metal)$/;

  var FAM = Object.create(null);
  function fam(l) {
    if (FAM[l]) return FAM[l];
    var f = { kw: null };
    if (l === "diff" || l === "patch") f.diff = true;
    else if (RE_HTML.test(l)) f.html = true;
    else if (/^(json|geojson|jsonl|ndjson|har)$/.test(l)) f.json = true;
    else if (RE_SQL.test(l)) { f.sql = true; f.dash = true; f.bc = true; f.kw = SQL_KW; f.ci = true; }
    else if (RE_SH.test(l)) { f.sh = true; f.hc = true; f.kw = SH_KW; f.bt = true; }
    else if (RE_PY.test(l)) { f.py = true; f.hc = true; f.kw = KW; f.types = true; f.deco = true; }
    else if (RE_HASH.test(l)) { f.hc = true; f.kw = KW; f.yaml = RE_YAML.test(l); f.vars = true; }
    else if (RE_SLASH.test(l)) {
      f.css = RE_CSS.test(l);
      f.bc = true;
      f.lc = !f.css || /^(less|scss|sass)$/.test(l);
      f.kw = f.css ? null : KW;
      f.types = !f.css;
      f.deco = !f.css;
      f.bt = RE_BT.test(l);
      f.cpre = RE_CPRE.test(l);
    } else f.generic = true;
    FAM[l] = f;
    return f;
  }

  var SHELL_HINT = /^\s*(?:\$ |PS [^>]*> |>>> |sudo |npm |npx |pnpm |yarn |pip3? |python3? |node |git |cd |ls |mkdir |cp |mv |rm |cat |echo |curl |wget |docker |docker-compose |kubectl |helm |brew |apt(?:-get)? |yum |dnf |winget |choco |scoop |mvn |gradle |\.\/|java |javac |go |cargo |rustup |flutter |adb |ollama |vllm |conda |export |chmod |chown |systemctl |journalctl |ssh |scp |redis-cli |psql |sqlite3 |ffmpeg |terraform |ansible|uv |hdc |ohpm |xcrun |pod |nvm |sdk |tar |unzip |grep |find |sed |awk |ps |top |kill |netstat |ss |ip |ping |nc |openssl |certbot |make |cmake |gcc |g\+\+ |clang |pwsh |Get-|Set-|New-)/m;

  function famOf(lang, src) {
    var l = String(lang || "").toLowerCase().replace(/^(?:language-|lang-)/, "");
    if (l && !/^(text|txt|plain|plaintext|output|log|out|md|markdown|none|nohighlight|ascii|tree|result|console-output)$/.test(l)) {
      var f = fam(l);
      if (!f.generic) return f;
    }
    if (SHELL_HINT.test(src)) return fam("bash");
    if (/^\s*(?:SELECT|INSERT|UPDATE|DELETE|CREATE|ALTER|WITH|DROP|EXPLAIN)\b/im.test(src) && /;\s*$/m.test(src)) return fam("sql");
    if (/^\s*[{\[]/.test(src) && /"\s*:/.test(src)) return fam("json");
    if (/^\s*<[!?A-Za-z]/.test(src) && /<\/?[A-Za-z][\w-]*[\s>]/.test(src)) return fam("html");
    if (/^\s*(?:import|from|def|class|public|private|protected|const|let|var|function|package|#include|fun|val|func|fn|use|struct|interface|export|async|return|if|for|while)\b/m.test(src) && /[{(:;=]/.test(src)) {
      if (/^\s*(?:def |from \S+ import |import [\w.]+\s*$|print\(|if __name__)/m.test(src)) return fam("python");
      return fam("js");
    }
    if (/^[ \t]*(?:- )?[\w.-]+:\s*(?:\S.*)?$/m.test(src) && !/[{};]/.test(src) && /^[ \t]*[\w.-]+:\s*$|^[ \t]*-\s+\S/m.test(src)) return fam("yaml");
    return fam("__generic");
  }

  var DQ = /"(?:\\[\s\S]|[^"\\\n])*"/.source;
  var SQ = /'(?:\\[\s\S]|[^'\\\n])*'/.source;
  var BT = /`(?:\\[\s\S]|[^`\\])*`/.source;

  function buildRe(f) {
    var parts = [], types = [];
    function add(src, t) { parts.push("(" + src + ")"); types.push(t); }
    if (f.html) {
      add("<!" + "--[\\s\\S]*?--" + ">", "c");
      add(/<\/?[A-Za-z][\w:.-]*/.source, "tg");
      add(/\/?>/.source, "tg");
      add(DQ, "s");
      add(SQ, "s");
      add(/[A-Za-z_:@][\w:.@-]*(?=\s*=)/.source, "at");
      add(/&[#\w]+;/.source, "n");
    } else {
      if (f.yaml) add(/^[ \t]*(?:- )?[\w.\-]+(?=[ \t]*[:=](?:\s|$))/.source, "key");
      if (f.css) add(/^[ \t]+[\w-]+(?=\s*:)/.source, "key");
      if (f.py) add(/"""[\s\S]*?"""|'''[\s\S]*?'''/.source, "s");
      if (f.bc) add(/\/\*[\s\S]*?\*\//.source, "c");
      if (f.lc) add(/\/\/[^\n]*/.source, "c");
      if (f.dash) add(/--[^\n]*/.source, "c");
      if (f.cpre) add(/^[ \t]*#[ \t]*[A-Za-z]+[^\n]*/.source, "p");
      if (f.sh || f.vars) add(/\$\{[^}\n]*\}|\$[A-Za-z_]\w*|\$[0-9#?@*!$]/.source, "v");
      if (f.hc) add(/#[^\n]*/.source, "c");
      if (f.generic) add(/^[ \t]*(?:#|\/\/)[^\n]*/.source, "c");
      add(DQ, "s");
      if (!f.generic) add(SQ, "s");
      if (f.bt) add(BT, "s");
      if (f.deco) add(/@[A-Za-z_][\w.]*/.source, "a");
      add(/\b(?:0[xX][\da-fA-F_]+|0[bB][01_]+|\d[\d_]*(?:\.\d+)?(?:[eE][+-]?\d+)?)(?:[a-zA-Z%]{0,3})\b/.source, "n");
      if (f.sh) add(/--?[A-Za-z][\w-]*/.source, "fl");
      add(/[A-Za-z_][\w]*/.source, "w");
      if (!f.generic) add(/=>|->|::|===|!==|==|!=|<=|>=|&&|\|\||\?\?|:=|\|>|\+\+|\|/.source, "o");
    }
    return { re: new RegExp(parts.join("|"), "gm"), types: types };
  }

  function esc(s) { return s.replace(/[&<>]/g, function (c) { return c === "&" ? "&amp;" : c === "<" ? "&lt;" : "&gt;"; }); }
  function nextChar(src, i) { while (i < src.length && (src[i] === " " || src[i] === "\t")) i++; return src[i] || ""; }
  function linePrefix(src, st) { return src.slice(src.lastIndexOf("\n", st - 1) + 1, st); }

  function classify(t, tok, st, src, f) {
    var end = st + tok.length;
    if (t === "s") return (!f.sh && !f.sql && !f.generic && nextChar(src, end) === ":") ? "key" : "s";
    if (t === "fl") return (st === 0 || /\s/.test(src[st - 1])) ? "fl" : "";
    if (t !== "w") return t;
    if (CONST[tok]) return "n";
    if (f.kw && f.kw[f.ci ? tok.toLowerCase() : tok]) return "k";
    if (f.sh) {
      var pre = linePrefix(src, st);
      if (/^\s*(?:(?:\$|>|PS[^>]*>)\s+)?(?:sudo\s+)?$/.test(pre) || /(?:\|\||&&|\||;|\$\(|`)\s*(?:sudo\s+)?$/.test(pre)) return "f";
      return "";
    }
    if (f.generic || f.sql || f.json || f.css) return "";
    if (nextChar(src, end) === "(") return "f";
    if (f.types && TYPES[tok]) return "t";
    if (f.types && /^[A-Z][A-Za-z0-9_]*$/.test(tok) && /[a-z]/.test(tok)) return "t";
    if (/^[A-Z][A-Z0-9_]{2,}$/.test(tok)) return "n";
    return "";
  }

  function tokenize(src, f) {
    if (f.diff) {
      return src.split("\n").map(function (ln) {
        var c = /^\+(?!\+\+)/.test(ln) ? "add" : /^-(?!--)/.test(ln) ? "del" : /^@@/.test(ln) ? "k" : /^(?:diff |index |\+\+\+|---)/.test(ln) ? "c" : "";
        return c ? '<span class="zh-' + c + '">' + esc(ln) + "</span>" : esc(ln);
      }).join("\n");
    }
    var R = f._R || (f._R = buildRe(f));
    var re = R.re, out = "", last = 0, m;
    re.lastIndex = 0;
    while ((m = re.exec(src))) {
      if (!m[0]) { re.lastIndex++; continue; }
      var idx = 1;
      while (idx < m.length && m[idx] === undefined) idx++;
      var tok = m[0], st = m.index;
      out += esc(src.slice(last, st));
      last = st + tok.length;
      var cls = classify(R.types[idx - 1], tok, st, src, f);
      out += cls ? '<span class="zh-' + cls + '">' + esc(tok) + "</span>" : esc(tok);
    }
    return out + esc(src.slice(last));
  }

  function langOf(pre, code) {
    var els = [code, pre];
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (!el) continue;
      var d = el.getAttribute("data-lang") || el.getAttribute("data-language");
      if (d) return d;
      var m = (el.getAttribute("class") || "").match(/(?:^|\s)lang(?:uage)?-([\w+#.-]+)/i);
      if (m) return m[1];
    }
    var cands = [pre.previousElementSibling];
    if (pre.parentElement && pre.parentElement.children.length <= 2) cands.push(pre.parentElement.previousElementSibling);
    for (var j = 0; j < cands.length; j++) {
      var c = cands[j];
      if (!c) continue;
      var lab = c.matches && c.matches(".code-lang,.code-label,.lang,.lang-tag") ? c : (c.querySelector && c.querySelector(".code-lang,.code-label,.lang,.lang-tag"));
      if (lab) {
        var tx = (lab.textContent || "").trim().split(/[\s·|/（(:：]/)[0];
        if (tx && tx.length < 20) return tx;
      }
    }
    return "";
  }

  var DONE = new WeakMap();
  function ownOnly(el) {
    for (var i = 0; i < el.children.length; i++) {
      var ch = el.children[i];
      if (ch.tagName !== "SPAN" || String(ch.className || "").indexOf("zh-") !== 0) return false;
    }
    return true;
  }
  function bgOf(el) {
    while (el && el.nodeType === 1) {
      var c = getComputedStyle(el).backgroundColor;
      var m = c && c.match(/rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?/);
      if (m && (m[4] === undefined || +m[4] > 0.35)) return [+m[1], +m[2], +m[3]];
      el = el.parentElement;
    }
    return [255, 255, 255];
  }
  function tone(pre) {
    var b = bgOf(pre);
    pre.classList.toggle("zh-light", (0.299 * b[0] + 0.587 * b[1] + 0.114 * b[2]) / 255 > 0.55);
  }
  function processPre(pre) {
    if (pre.isContentEditable || (pre.classList && pre.classList.contains("diagram-box")) || (pre.closest && pre.closest("[data-no-hl],.formula-box"))) return;
    var el = (pre.children.length === 1 && pre.firstElementChild.tagName === "CODE") ? pre.firstElementChild : pre;
    var txt = el.textContent;
    if (!txt || txt.length > 80000 || DONE.get(el) === txt) return;
    if (el.children.length && !ownOnly(el)) return;
    try {
      el.innerHTML = tokenize(txt, famOf(langOf(pre, el === pre ? null : el), txt));
      DONE.set(el, el.textContent);
      pre.classList.add("zh-pre");
      tone(pre);
    } catch (e) { /* keep original plain text on any failure */ }
  }

  var CSS =
    "pre .zh-k,pre .zh-p,pre .zh-o{color:#ff7b72}pre .zh-s{color:#a5d6ff}pre .zh-add{color:#7ee787}" +
    "pre .zh-n,pre .zh-at,pre .zh-fl{color:#79c0ff}pre .zh-c{color:#8b949e}" +
    "pre .zh-f,pre .zh-a{color:#d2a8ff}pre .zh-t,pre .zh-v{color:#ffa657}" +
    "pre .zh-tg,pre .zh-key{color:#7ee787}pre .zh-del{color:#ffa198}" +
    "pre.zh-light .zh-k,pre.zh-light .zh-p,pre.zh-light .zh-o{color:#cf222e}pre.zh-light .zh-s{color:#0a3069}" +
    "pre.zh-light .zh-n,pre.zh-light .zh-at,pre.zh-light .zh-key,pre.zh-light .zh-fl{color:#0550ae}" +
    "pre.zh-light .zh-c{color:#6e7781}pre.zh-light .zh-f,pre.zh-light .zh-a{color:#8250df}" +
    "pre.zh-light .zh-t,pre.zh-light .zh-v{color:#953800}pre.zh-light .zh-tg,pre.zh-light .zh-add{color:#116329}pre.zh-light .zh-del{color:#82071e}";

  var timer = null;
  function scan() {
    timer = null;
    var list = document.querySelectorAll("pre");
    for (var i = 0; i < list.length; i++) processPre(list[i]);
  }
  function retone() {
    var list = document.querySelectorAll("pre.zh-pre");
    for (var i = 0; i < list.length; i++) tone(list[i]);
  }
  function start() {
    if (!document.getElementById("ztjh-hl-css")) {
      var s = document.createElement("style");
      s.id = "ztjh-hl-css";
      s.textContent = CSS;
      (document.head || document.documentElement).appendChild(s);
    }
    scan();
    if (!window.MutationObserver) return;
    new MutationObserver(function () { if (!timer) timer = setTimeout(scan, 80); })
      .observe(document.body || document.documentElement, { childList: true, subtree: true });
    var themeObs = new MutationObserver(function () { setTimeout(retone, 40); setTimeout(retone, 260); });
    themeObs.observe(document.documentElement, { attributes: true, attributeFilter: ["class", "data-theme", "style"] });
    if (document.body) themeObs.observe(document.body, { attributes: true, attributeFilter: ["class", "data-theme"] });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
