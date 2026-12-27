import io, os, re

txt = io.open(r'E:\ZeroToJobHub\docs\doubao-prompts-all-306-complete.md', encoding='utf-8').read()
paths = re.findall('assets/illustrations/([^`\n]+)', txt)
root = r'E:\ZeroToJobHub\assets\illustrations'
uniq = []
for p in paths:
    p = p.strip()
    if p and p not in uniq:
        uniq.append(p)
miss = [p for p in uniq if not os.path.exists(os.path.join(root, p.replace('/', os.sep)))]
print('清单唯一条目', len(uniq), '缺失', len(miss))
for p in miss:
    print('MISS', p)

total = 0
cnt = 0
for dirpath, dirs, files in os.walk(root):
    for f in files:
        if f.lower().endswith('.webp'):
            cnt += 1
            total += os.path.getsize(os.path.join(dirpath, f))
print('webp 文件数', cnt, '总大小 MB', round(total / 1048576, 2))
