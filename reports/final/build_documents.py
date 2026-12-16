"""Rebuild the two PDFs with XeLaTeX and run document verification.

From the repository root:
    .venv/Scripts/python.exe reports/final/build_documents.py
Requires XeLaTeX, Times New Roman, Arial, and Poppler's pdfinfo/pdftotext on PATH.
"""
import os
import subprocess
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent

with (OUT / "build_assets_output.txt").open("w", encoding="utf-8") as log:
    subprocess.run([sys.executable, str(OUT / "build_assets.py")], cwd=OUT.parents[1],
                   stdout=log, stderr=subprocess.STDOUT, check=True)
    report_env = os.environ.copy()
    report_env["CAR_REPORT_FIGURES_ONLY"] = "1"
    subprocess.run([sys.executable, str(OUT / "build_assets.py")], cwd=OUT.parents[1],
                   env=report_env, stdout=log, stderr=subprocess.STDOUT, check=True)
    subprocess.run([sys.executable, str(OUT / "build_slide_visuals.py")], cwd=OUT.parents[1],
                   stdout=log, stderr=subprocess.STDOUT, check=True)
for name in ["Group23_Baocao", "Group23_Slide"]:
    for pass_number in [1, 2]:
        with (OUT / (name + ".build.txt")).open("w", encoding="utf-8") as log:
            subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", name + ".tex"],
                           cwd=OUT, stdout=log, stderr=subprocess.STDOUT, check=True)
    print("Built", name + ".pdf", flush=True)
subprocess.run([sys.executable, str(OUT / "verify_documents.py")], cwd=OUT, check=True)
