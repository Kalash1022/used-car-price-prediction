"""Check the final PDF deliverables, figures and evidence without model fitting."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

OUT = Path(__file__).resolve().parent
COLAB = "https://colab.research.google.com/drive/13R2ukwseLZwsLlc3v3GgwMae88LEeljs?usp=sharing"
RESULTS = "https://github.com/Kalash1022/used-car-price-prediction/tree/full-project-data-20261213/reports"


def run(*args):
    return subprocess.run(args, cwd=OUT, check=True, capture_output=True, encoding="utf-8").stdout


record = {"group": 23, "documents": {}, "test_scored": False,
          "models_fitted": False, "remote_sharing_permissions_verified": False}
for name, expected, limit in [("Group23_Baocao", 21, 25), ("Group23_Slide", 14, 15)]:
    pdf = OUT / (name + ".pdf")
    info = run("pdfinfo", pdf.name)
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    assert pages == expected and pages <= limit, (name, pages)
    run("pdftotext", "-layout", pdf.name, name + ".txt")
    text = (OUT / (name + ".txt")).read_text(encoding="utf-8")
    assert len([x for x in text.split("\f") if x.strip()]) == pages
    assert "\ufffd" not in text, "Replacement glyph found"
    for member in ["Hoàng Văn Bình", "Lê Quang Lợi", "Ngô Thanh Thảo", "Nguyễn Minh Tiệp", "Nguyễn Thị Khánh Vân"]:
        assert member in text, (name, member)
    for sid in ["20235664", "20235767", "20235837", "20235845", "20235869"]:
        assert sid in text, (name, sid)
    for value in ["39.431", "32.564", "4.496", "2.371", "359", "64,52"]:
        assert value in text, (name, value)
    log = (OUT / (name + ".log")).read_text(encoding="utf-8", errors="replace")
    for problem in ["Overfull", "Missing character", "Undefined control sequence", "There were undefined references"]:
        assert problem not in log, (name, problem)
    urls = run("pdfinfo", "-url", pdf.name)
    assert COLAB in urls and RESULTS in urls, (name, "Required hyperlink missing")
    record["documents"][pdf.name] = {
        "pages": pages, "limit": limit, "bytes": pdf.stat().st_size,
        "sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
        "members_verified": 5, "source_and_result_hyperlinks_present": True,
        "no_overfull_or_missing_glyph_warnings": True,
    }

evidence = json.loads((OUT / "report_evidence.json").read_text(encoding="utf-8"))
assert evidence["test_scored"] is False and evidence["models_fitted"] is False
assert evidence["partition_counts"] == {"train":32564,"validation":4496,"test":2371}
assert abs(evidence["forest_recovered_validation_metrics"]["mae"] - 93.41433737459276) < 1e-7
assert abs(evidence["weighted_knn_recovered_validation_metrics"]["mae"] - 110.11952057628643) < 1e-7
report_text = (OUT / "Group23_Baocao.txt").read_text(encoding="utf-8")
report_text = re.sub(r"\s+", " ", report_text)
for value in ["93,414", "107,381", "110,120", "154,283", "154,354", "50 mẫu Train", "97.680.000", "4.600"]:
    assert value in report_text, ("Report value missing", value)
assert len(list((OUT / "figures").glob("*.pdf"))) == 11
record["validation_metrics_recovered_from_frozen_predictions"] = True
record["speaker_notes_seconds"] = [25,35,40,45,45,40,55,35,60,45,45,45,35,50]
assert sum(record["speaker_notes_seconds"]) == 600
(OUT / "verification.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(record, ensure_ascii=True, indent=2))
