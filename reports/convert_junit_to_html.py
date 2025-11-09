import sys
import subprocess
from pathlib import Path
import xml.etree.ElementTree as ET
import os

project_root = Path(__file__).resolve().parent.parent
junit_dir = project_root / "reports" / "junit"
output_html = project_root / "reports" / "report.html"
combined_xml = junit_dir / "combined.xml"

xml_files = sorted(junit_dir.glob("*.xml"))
if not xml_files:
    print("No JUnit XML files found in:", junit_dir)
    sys.exit(1)

# Build combined testsuites root
testsuites = ET.Element("testsuites")
for xf in xml_files:
    try:
        tree = ET.parse(xf)
        root = tree.getroot()
        if root.tag == "testsuites":
            for child in list(root):
                testsuites.append(child)
        elif root.tag == "testsuite":
            testsuites.append(root)
        else:
            testsuites.append(root)
    except ET.ParseError as e:
        print(f"Failed to parse {xf}: {e}")

# Write combined XML
ET.ElementTree(testsuites).write(combined_xml, encoding="utf-8", xml_declaration=True)
print("Wrote combined XML:", combined_xml)

# Try to convert using the installed junit2htmlreport package via -m
try:
    cmd = [sys.executable, "-m", "junit2htmlreport.runner", str(combined_xml), str(output_html)]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True)
    print("Generated HTML report:", output_html)
    sys.exit(0)
except subprocess.CalledProcessError as e:
    print("Conversion failed:", e)
    sys.exit(2)
except Exception as ex:
    print("Unexpected error:", ex)
    sys.exit(3)

# Also generate a simple index of screenshots (if any) so they are easy to open
screenshots_dir = project_root / 'reports' / 'screenshots'
index_html = project_root / 'reports' / 'screenshots' / 'index.html'
if screenshots_dir.exists():
    imgs = sorted([p for p in screenshots_dir.iterdir() if p.suffix.lower() in ('.png', '.jpg', '.jpeg')])
    if imgs:
        with open(index_html, 'w', encoding='utf-8') as f:
            f.write('<!doctype html>\n<html><head><meta charset="utf-8"><title>Screenshots</title></head><body>\n')
            f.write('<h1>Screenshots</h1>\n')
            for img in imgs:
                rel = os.path.relpath(img, project_root / 'reports')
                f.write(f'<div style="margin-bottom:20px"><h3>{img.name}</h3>')
                f.write(f'<img src="{rel}" style="max-width:100%;height:auto;border:1px solid #ccc" />')
                f.write('</div>\n')
            f.write('</body></html>')
        print('Generated screenshots index:', index_html)
