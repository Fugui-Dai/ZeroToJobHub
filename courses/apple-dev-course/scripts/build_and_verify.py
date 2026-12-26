import json
import pathlib
import re

base = pathlib.Path(r'C:\Users\11154\.gemini\antigravity\scratch\apple-dev-course')
md_path = base / 'apple_dev_curriculum.md'
html_path = base / 'apple_dev_course.html'

md = md_path.read_text(encoding='utf-8')
html = html_path.read_text(encoding='utf-8')

pattern = re.compile(r'(<script id="course-data" type="application/json">)(.*?)(</script>)', re.S)
assert pattern.search(html), 'Missing course-data script tag!'

payload = json.dumps(md, ensure_ascii=False).replace('</', r'<\/')
final_html = pattern.sub(lambda m: m.group(1) + payload + m.group(3), html, count=1)
html_path.write_text(final_html, encoding='utf-8')

# Verify 100% offline (no external stylesheet/script/img URLs in HTML shell)
shell_only = pattern.sub(r'\1\3', final_html, count=1)
ext_refs = re.findall(r'(?:src|href)=["\']https?://[^"\']+["\']', shell_only)
assert not ext_refs, f'Found external refs: {ext_refs}'

# Verify round-trip
m = pattern.search(final_html)
recovered = json.loads(m.group(2).replace(r'<\/', '</'))
assert recovered == md, 'Round-trip mismatch!'

stages = re.findall(r'^## 阶段 \d+：.+', recovered, re.M)
lessons = [int(x) for x in re.findall(r'^### 第 (\d+) 课：', recovered, re.M)]
appendices = re.findall(r'^## 附录\s*([A-Z])：(.+)$', recovered, re.M)
milestones = re.findall(r'^> ### 阶段 \d+', recovered, re.M)
details_open = len(re.findall(r'<details>', recovered))
details_close = len(re.findall(r'</details>', recovered))
fences = [l for l in recovered.splitlines() if l.strip().startswith('```')]

# Count Appendix D LeetCode problem rows
ap_d = recovered.split('## 附录 D：')[1].split('## 附录 E：')[0]
lc_rows = re.findall(r'\|\s*\d+\.\s+.+\|\s*(?:简单|中等|困难)\s*\|', ap_d)

# Count Appendix B checkboxes
ap_b = recovered.split('## 附录 B：')[1].split('## 附录 C：')[0]
checks = re.findall(r'^- \[ \] ', ap_b, re.M)

print('MD bytes:', len(md.encode('utf-8')))
print('HTML bytes:', len(final_html.encode('utf-8')))
print('Stages:', len(stages))
print('Lessons:', len(lessons), 'Missing:', sorted(set(range(1, 67)) - set(lessons)))
print('Milestones:', len(milestones))
print('Appendices:', [(a, b) for a, b in appendices])
print('Appendix B checklist items:', len(checks))
print('Appendix D LeetCode problems:', len(lc_rows))
print('Details open/close:', details_open, details_close)
print('Fenced code markers:', len(fences), 'Balanced:', len(fences) % 2 == 0)

assert len(stages) == 8
assert len(lessons) == 66 and set(lessons) == set(range(1, 67))
assert [a for a, _ in appendices] == ['A', 'B', 'C', 'D', 'E', 'F']
assert len(lc_rows) == 50, f'Expected 50 LeetCode problems, got {len(lc_rows)}'
assert details_open == details_close == 66
assert len(fences) % 2 == 0
print('PYTHON BUILD & AUDIT PASSED!')
