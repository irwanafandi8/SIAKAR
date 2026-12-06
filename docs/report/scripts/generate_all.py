"""Pembangkit seluruh diagram SIAKAR: python generate_all.py [nomor ...]"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.abspath(os.path.join(HERE, "..", "diagrams"))
SRC = os.path.join(OUT, "source")
os.makedirs(SRC, exist_ok=True)

import render  # noqa: E402

DIAGRAMS = [
    ("01_gantt_chart", "d01_gantt"),
    ("02_arsitektur_sistem", "d02_arsitektur"),
    ("03_dfd_level_0", "d03_dfd0"),
    ("04_dfd_level_1", "d04_dfd1"),
    ("05_dfd_level_2_absensi", "d05_dfd2"),
    ("06_use_case", "d06_usecase"),
    ("07_activity_diagram", "d07_activity"),
    ("08_flowchart_verifikasi_ai", "d08_flowchart"),
    ("09_sequence_auth", "d09_seq_auth"),
    ("10_sequence_absensi_izin", "d10_seq_absensi"),
    ("11_erd_siakar", "d11_erd"),
    ("12_class_diagram", "d12_class"),
]

if __name__ == "__main__":
    only = set(sys.argv[1:])
    for i, (name, mod) in enumerate(DIAGRAMS, 1):
        if only and str(i) not in only and f"{i:02d}" not in only:
            continue
        m = importlib.import_module(mod)
        svg = os.path.join(SRC, name + ".svg")
        m.build(svg)
        png = os.path.join(OUT, name + ".png")
        px = render.render_png(svg, png)
        print(f"{name}.png  {px[0]}x{px[1]}  {os.path.getsize(png)//1024} KB")
