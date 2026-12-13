"""Check the built progress report against local experiment artifacts.

Run from the repository root after xelatex and pdftotext.
"""

import hashlib
import json
from pathlib import Path


folder = Path(__file__).resolve().parent
root = folder.parents[1]
text = (folder / "extracted.txt").read_text(encoding="utf-8")
expected = [
    "Hoàng Văn Bình", "20235664", "Lê Quang Lợi", "20235767",
    "Ngô Thanh Thảo", "20235837", "Nguyễn Minh Tiệp", "20235845",
    "Nguyễn Thị Khánh Vân", "20235869",
]
assert all(value in text for value in expected), "Member information missing"
assert len([page for page in text.split("\f") if page.strip()]) == 3
source_url = "https://colab.research.google.com/drive/13R2ukwseLZwsLlc3v3GgwMae88LEeljs?usp=sharing"
assert source_url in "".join(text.split()), "Colab source link missing"
assert "github.com" not in text.lower(), "Old GitHub source link remains"
for value in ["268,265", "455,345", "0,7794", "264,199", "719", "436", "513", "1.023", "304"]:
    assert value in text, value
cv = json.loads((root / "experiments/cv_20261111T235751_fc76964f/metrics.json").read_text(encoding="utf-8"))
for name in ["global_median", "grouped_median", "linear_ridge_0p01",
             "forest_depth_10_leaf_1", "tree_depth_8_leaf_2"]:
    for field in ["mae_million_vnd", "rmse_million_vnd"]:
        value = cv[name]["pooled_oof"][field]
        formatted = f"{value:,.3f}".replace(",", "X").replace(".", ",").replace("X", ".")
        assert formatted in text, (name, field, formatted)
log = (folder / "Group23_ProgressReport.log").read_text(encoding="utf-8", errors="replace")
assert "Overfull" not in log and "Missing character" not in log
pdf = folder / "Group23_ProgressReport.pdf"
record = {
    "document": pdf.name, "pages": 3, "format": "A4", "group": 23,
    "members_verified": 5, "cv_metrics_verified": True,
    "source_url": source_url, "github_links_removed": True,
    "no_overfull_boxes_or_missing_glyphs": True,
    "sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
}
(folder / "verification.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
print(json.dumps(record, indent=2))
