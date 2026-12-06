"""Render SVG -> PNG memakai Microsoft Edge headless (tanpa dependensi pip)."""
import math
import os
import re
import subprocess
import tempfile

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def find_browser():
    for p in EDGE_CANDIDATES:
        if os.path.exists(p):
            return p
    raise RuntimeError("Edge/Chrome tidak ditemukan")


def render_png(svg_path, png_path, min_px=2400):
    with open(svg_path, encoding="utf-8") as f:
        head = f.read(400)
    m = re.search(r'width="(\d+)" height="(\d+)"', head)
    w, h = int(m.group(1)), int(m.group(2))
    scale = max(2, math.ceil(min_px / w))
    html = (f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0;background:#fff}}'
            f'img{{display:block}}</style></head><body><img src="{os.path.basename(svg_path)}" width="{w}" height="{h}"></body></html>')
    html_path = os.path.splitext(svg_path)[0] + ".tmp.html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    prof = tempfile.mkdtemp(prefix="siakar_edge_")
    cmd = [find_browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
           f"--user-data-dir={prof}", f"--force-device-scale-factor={scale}",
           f"--window-size={w},{h}", f"--screenshot={os.path.abspath(png_path)}",
           "file:///" + os.path.abspath(html_path).replace("\\", "/")]
    subprocess.run(cmd, check=True, capture_output=True, timeout=120)
    os.remove(html_path)
    return w * scale, h * scale
