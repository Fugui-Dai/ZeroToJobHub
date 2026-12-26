import re
import pathlib

p = pathlib.Path(r'C:\Users\11154\.gemini\antigravity\scratch\apple-dev-course\apple_dev_curriculum.md')
lines = p.read_text(encoding='utf-8').splitlines()

open_f = None
cur_lesson = 'intro'
for i, l in enumerate(lines, 1):
    m = re.match(r'^### 第 (\d+) 课：(.+)$', l)
    if m:
        if open_f:
            print('UNCLOSED FENCE before lesson', m.group(1), 'opened at line', open_f)
        cur_lesson = m.group(1)
    if l.strip().startswith('```'):
        if open_f:
            open_f = None
        else:
            open_f = (i, cur_lesson, l)
if open_f:
    print('UNCLOSED AT EOF:', open_f)

print('--- Check inline/odd fences ---')
for i, l in enumerate(lines, 1):
    if '```' in l and not l.strip().startswith('```'):
        print(f'L{i}: {l}')

print('--- Check for duplicate stage/lesson headings or numbering ---')
titles = {}
for i, l in enumerate(lines, 1):
    m = re.match(r'^### 第 (\d+) 课：(.+)$', l)
    if m:
        titles[int(m.group(1))] = m.group(2)

print('Total lessons:', len(titles))
print('--- Cross-references ---')
for i, l in enumerate(lines, 1):
    if l.startswith('### 第 '):
        continue
    for ref in re.finditer(r'第\s*(\d+)\s*课', l):
        n = int(ref.group(1))
        t = titles.get(n, 'MISSING')
        print(f'L{i}: 第{n}课 -> {t} | {l.strip()[:80]}')
