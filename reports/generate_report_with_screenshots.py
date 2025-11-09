from pathlib import Path
import xml.etree.ElementTree as ET
import html
import os
from datetime import datetime

project_root = Path(__file__).resolve().parent.parent
combined_xml = project_root / 'reports' / 'junit' / 'combined.xml'
output_html = project_root / 'reports' / 'report_with_screenshots.html'
screenshots_dir = project_root / 'reports' / 'screenshots'

if not combined_xml.exists():
    print('combined.xml not found at', combined_xml)
    raise SystemExit(1)

# helper same as environment._safe_filename
def _safe_filename(s: str) -> str:
    return ''.join(c if c.isalnum() or c in '-._' else '_' for c in s)

# parse XML
tree = ET.parse(str(combined_xml))
root = tree.getroot()

# collect testcases
testcases = []
for testsuite in root.findall('.//testsuite'):
    for tc in testsuite.findall('testcase'):
        name = tc.get('name') or ''
        classname = tc.get('classname') or ''
        time = tc.get('time') or ''
        status = 'passed'
        # check for failure/error/skipped
        if tc.find('failure') is not None or tc.find('error') is not None:
            status = 'failed'
        elif tc.find('skipped') is not None:
            status = 'skipped'
        testcases.append({'name': name, 'classname': classname, 'time': time, 'status': status})

# map screenshots by prefix of safe name
screens_map = {}
if screenshots_dir.exists():
    for img in screenshots_dir.iterdir():
        if img.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.gif'):
            continue
        # assume naming: <safe_scenario>_YYYYMMDD_HHMMSS.png
        stem = img.stem
        # split on last '_' before timestamp pattern
        parts = stem.rsplit('_', 2)
        if parts:
            # reconstruct safe name guess
            safe_guess = parts[0]
            screens_map.setdefault(safe_guess, []).append(img.name)

# build HTML
lines = []
lines.append('<!doctype html>')
lines.append('<html><head><meta charset="utf-8"><title>Behave Report with Screenshots</title>')
lines.append('<style>body{font-family:Arial,Helvetica,sans-serif;padding:20px} table{border-collapse:collapse;width:100%} th,td{border:1px solid #ddd;padding:8px} th{background:#f4f4f4} .passed{background:#e6ffe6} .failed{background:#ffe6e6} .skipped{background:#fff5cc} img.thumb{max-width:300px;border:1px solid #ccc}</style>')
lines.append('</head><body>')
lines.append(f'<h1>Behave Report with Screenshots</h1>')
lines.append(f'<p>Generated: {datetime.now().isoformat()}</p>')
lines.append('<table>')
lines.append('<tr><th>Scenario</th><th>Class</th><th>Time(s)</th><th>Status</th><th>Screenshots</th></tr>')

for tc in testcases:
    safe = _safe_filename(tc['name'])
    imgs = screens_map.get(safe, [])
    status_class = 'passed' if tc['status']=='passed' else ('failed' if tc['status']=='failed' else 'skipped')
    lines.append(f'<tr class="{status_class}">')
    lines.append(f'<td>{html.escape(tc["name"])}</td>')
    lines.append(f'<td>{html.escape(tc["classname"])}</td>')
    lines.append(f'<td>{html.escape(tc["time"])}</td>')
    lines.append(f'<td>{html.escape(tc["status"])}</td>')
    if imgs:
        imgs_html = ''
        for img in sorted(imgs):
            rel = os.path.join('screenshots', img).replace('\\', '/')
            imgs_html += f'<div><a href="{rel}" target="_blank"><img src="{rel}" class="thumb"/></a></div>'
        lines.append(f'<td>{imgs_html}</td>')
    else:
        lines.append('<td>(no screenshot)</td>')
    lines.append('</tr>')

lines.append('</table>')
lines.append('</body></html>')

output_html.parent.mkdir(parents=True, exist_ok=True)
with open(output_html, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print('Wrote report:', output_html)
