import csv
from collections import defaultdict
import os

# Prefer the reset CSV if it exists (contains pass123), else use original
candidates = ['student_credentials_reset.csv', 'student_credentials.csv']
for c in candidates:
    if os.path.exists(c):
        infile = c
        break
else:
    raise SystemExit('No student credentials CSV found')

out_dir = '.'
by_course = defaultdict(list)
with open(infile, newline='', encoding='utf-8') as f:
    r = csv.DictReader(f)
    for row in r:
        course = (row.get('course') or '').strip() or 'Unassigned'
        by_course[course].append(row)

created = []
for course, rows in by_course.items():
    safe = course.replace(' ', '_').replace('/', '_')
    filename = os.path.join(out_dir, f'student_credentials_{safe}.csv')
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['username','password','course'])
        w.writeheader()
        for r in rows:
            w.writerow({'username': r.get('username',''), 'password': r.get('password',''), 'course': r.get('course','')})
    created.append((filename, len(rows)))

print('Created files:')
for fn, cnt in created:
    print(f' - {fn} ({cnt} rows)')
