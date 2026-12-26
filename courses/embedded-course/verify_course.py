# -*- coding: utf-8 -*-
import json
import os
import re
import subprocess
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MD_PATH = os.path.join(BASE_DIR, "embedded_curriculum.md")
HTML_PATH = os.path.join(BASE_DIR, "embedded_course.html")

md = open(MD_PATH, encoding="utf-8").read()
ht = open(HTML_PATH, encoding="utf-8").read()

assert "__COURSE_JSON__" not in ht and "__APPENDIX_JSON__" not in ht, "Placeholder left!"
sc_cnt = ht.count("</script>")
assert sc_cnt == 3, f"Unexpected </script> count: {sc_cnt}"

m = re.search(r'<script id="course-data" type="application/json">(.*?)</script>', ht, re.S)
ma = re.search(r'<script id="appendix-data" type="application/json">(.*?)</script>', ht, re.S)
assert m and ma, "JSON block missing!"
data = json.loads(m.group(1).replace("<\\/script>", "</script>"))
apps = json.loads(ma.group(1).replace("<\\/script>", "</script>"))
assert len(apps) == 5, f"Expected 5 appendices, got {len(apps)}"
nums = [l["num"] for s in data for l in s["lessons"]]
assert nums == list(range(1, 101)), f"Bad lesson nums: {nums}"

leaks = []
for s in data:
    for l in s["lessons"]:
        bh = l["bodyHtml"]
        if "### " in bh:
            leaks.append((l["num"], "raw ###"))
        if bh.count("<pre>") != bh.count("</pre>"):
            leaks.append((l["num"], "unclosed pre"))
        if bh.count("<code>") != bh.count("</code>"):
            leaks.append((l["num"], "unclosed code"))
        if bh.count("<table>") != bh.count("</table>"):
            leaks.append((l["num"], "unclosed table"))
        if "```" in bh:
            leaks.append((l["num"], "raw code fence"))
        no_pre = re.sub(r"<pre>.*?</pre>", "", bh, flags=re.S)
        no_code = re.sub(r"<code>.*?</code>", "", no_pre, flags=re.S)
        if "**" in no_code:
            leaks.append((l["num"], "raw **"))
        if "`" in no_code:
            leaks.append((l["num"], "raw backtick"))
        if not l["quiz"] or not l["quiz"]["q"] or not l["quiz"]["a"]:
            leaks.append((l["num"], "missing quiz"))
        if not l["glossary"]:
            leaks.append((l["num"], "missing glossary"))
        if not l["pitfall"]:
            leaks.append((l["num"], "missing pitfall"))
        # Verify pre-rendered HTML fields have zero raw markdown or double backslashes
        for fname in ("analogyHtml", "pitfallHtml", "bodyHtml"):
            val = l.get(fname, "")
            if any(pat in val for pat in ("\\\\n", "\\\\r", "\\\\0", "\\\\t")):
                leaks.append((l["num"], f"{fname} double-bs"))
            np = re.sub(r"<pre>.*?</pre>", "", val, flags=re.S)
            nc = re.sub(r"<code>.*?</code>", "", np, flags=re.S)
            if "**" in nc or "`" in nc:
                leaks.append((l["num"], f"{fname} raw-md"))
        for g in l.get("glossaryHtml", []):
            for idx, part in enumerate(g):
                nc = re.sub(r"<code>.*?</code>", "", part, flags=re.S)
                if "**" in nc or "`" in nc:
                    leaks.append((l["num"], f"glossaryHtml[{idx}] raw-md"))
        qh = l.get("quizHtml") or {}
        for k in ("q", "a"):
            nc = re.sub(r"<code>.*?</code>", "", qh.get(k, ""), flags=re.S)
            if "**" in nc or "`" in nc:
                leaks.append((l["num"], f"quizHtml.{k} raw-md"))

for a in apps:
    bh = a["bodyHtml"]
    if "### " in bh or "```" in bh:
        leaks.append((a["id"], "raw md in appendix"))
    if bh.count("<pre>") != bh.count("</pre>") or bh.count("<table>") != bh.count("</table>"):
        leaks.append((a["id"], "unclosed tag in appendix"))
    np = re.sub(r"<pre>.*?</pre>", "", bh, flags=re.S)
    nc = re.sub(r"<code>.*?</code>", "", np, flags=re.S)
    if "**" in nc or "`" in nc:
        leaks.append((a["id"], "raw inline md in appendix"))
    for ex in a.get("exercises", []):
        nc_d = re.sub(r"<code>.*?</code>", "", ex["descHtml"], flags=re.S)
        if "**" in nc_d or "`" in nc_d:
            leaks.append((f"ex{ex['num']}", "raw inline md in exercise desc"))

total_ex = sum(len(a.get("exercises", [])) for a in apps)
assert total_ex == 20, f"Expected 20 exercises, got {total_ex}"

if leaks:
    print("LEAKS FOUND:", leaks)
    raise SystemExit(1)
else:
    print("Zero HTML/Markdown leaks across all 100 lessons + 5 appendices + 20 exercises!")

# Check MD structure
md_details_open = md.count("<details>")
md_details_close = md.count("</details>")
md_lesson_h = len(re.findall(r"^### \[[ x]\] 第 \d+ 课：", md, re.M))
print(f"MD details: {md_details_open}/{md_details_close}, lesson headings: {md_lesson_h}")
assert md_details_open == 120 and md_details_close == 120
assert md_lesson_h == 100
assert len(re.findall(r'<a id="app-[^"]+"></a>', md)) == 5

# Compile & run all 20 C exercises if gcc exists
import shutil
gcc = shutil.which("gcc")
if gcc:
    fail_ex = []
    with tempfile.TemporaryDirectory() as td:
        for a in apps:
            for ex in a.get("exercises", []):
                cfile = os.path.join(td, f"ex{ex['num']}.c")
                exe = os.path.join(td, f"ex{ex['num']}.exe" if os.name == "nt" else f"ex{ex['num']}")
                open(cfile, "w", encoding="utf-8").write(ex["code"] + "\n")
                r = subprocess.run([gcc, "-Wall", "-Wextra", "-std=c11", cfile, "-o", exe], capture_output=True, text=True)
                if r.returncode != 0:
                    fail_ex.append((ex["num"], "compile", r.stderr))
                else:
                    rr = subprocess.run([exe], capture_output=True, text=True, timeout=5)
                    if rr.returncode != 0:
                        fail_ex.append((ex["num"], "run", rr.stderr))
    print(f"GCC compile+run check (20 exercises): {'ALL 20 PASSED!' if not fail_ex else fail_ex}")
    assert not fail_ex
else:
    print("gcc not installed; skipped compiling 20 C exercises")

# Check inline JS syntax with node
jm = re.search(r"</script>\s*<script>(.*?)</script>\s*</body>", ht, re.S)
assert jm, "Main JS block missing!"
js_file = os.path.join(tempfile.gettempdir(), "emb_check.js")
with open(js_file, "w", encoding="utf-8") as f:
    f.write(jm.group(1))

try:
    res = subprocess.run(["node", "--check", js_file], capture_output=True, text=True)
    if res.returncode == 0:
        print("NODE JS SYNTAX CHECK: PASSED")
    else:
        print("NODE JS SYNTAX ERROR:", res.stderr)
        raise SystemExit(1)
except FileNotFoundError:
    print("node not installed; skipped JS syntax check")

# Spot-check a few external/CDN refs in HTML (should be zero!)
ext_refs = re.findall(r'(?:src|href)=["\']https?://[^"\']+', ht)
print("External HTTP refs in HTML:", ext_refs)
assert not ext_refs, f"Found external refs: {ext_refs}"

# Spot-check standalone demo file exists alongside outputs
demo_path = os.path.join(BASE_DIR, "mcu_gpio_demo.html")
assert os.path.exists(demo_path), f"Missing demo: {demo_path}"
print("Standalone demo file: OK")
print("ALL CHECKS PASSED!")
