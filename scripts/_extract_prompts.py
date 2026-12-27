import re, io, sys

path = r'E:\ZeroToJobHub\docs\doubao-prompts-all-306-complete.md'
lines = io.open(path, encoding='utf-8').read().splitlines()
start = int(sys.argv[1]); end = int(sys.argv[2])

cur = None
head = None
prompt = []
out = []
for L in lines:
    m = re.match(r'^#### #(\d+)', L)
    if m:
        if cur is not None and start <= cur <= end:
            out.append((cur, head, ' '.join(prompt).strip()))
        cur = int(m.group(1))
        head = L.strip()
        prompt = []
        continue
    if cur is None:
        continue
    s = L.strip()
    if not s:
        continue
    if s.startswith('- **') or s.startswith('```') or s.startswith('|'):
        continue
    prompt.append(s)
if cur is not None and start <= cur <= end:
    out.append((cur, head, ' '.join(prompt).strip()))

for n, h, p in out:
    print('#%03d' % n, h)
    print('   PROMPT:', p)
    print()
