"""Summarize completed independently fitted depth sweeps, including pending rows."""
import csv
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

ROOT = Path('reports/forest_exact_depths_50_99_20261213')


def main():
    progress = json.loads((ROOT / 'progress.json').read_text(encoding='utf-8'))
    rows = []
    for depth in range(50, 100):
        path = ROOT / 'results' / f'depth_{depth:03}.json'
        if not path.is_file():
            rows.append((depth, None))
            continue
        result = json.loads(path.read_text(encoding='utf-8'))
        if result['depth'] != depth or result.get('test_scored') is not False:
            raise ValueError(f'Invalid depth result {depth}')
        rows.append((depth, result))
    with (ROOT / 'depth_summary.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['max_depth', 'status', 'best_trees', 'best_mae_million_vnd',
                         'mae_74_million_vnd', 'mae_98_million_vnd', 'reused_trees', 'fitted_trees'])
        for depth, result in rows:
            if result is None:
                writer.writerow([depth, 'pending', '', '', '', '', '', ''])
            else:
                scores, best = result['validation_scores'], result['best_trees']
                writer.writerow([depth, 'complete', best, scores[str(best)]['mae_million_vnd'],
                                 scores['74']['mae_million_vnd'], scores['98']['mae_million_vnd'],
                                 result['reused_trees'], result['fitted_trees']])
    completed = [(depth, result) for depth, result in rows if result is not None]
    timestamp = datetime.now(timezone(timedelta(hours=7))).strftime('%Y-%m-%d %H:%M:%S %z')
    lines = ['# Quét Random Forest với max_depth 50–99, bước 1', '',
             f'Bảng cập nhật lúc {timestamp}; {len(completed)}/50 độ sâu đã hoàn tất.', '',
             '- Train 32.564 mẫu, Validation 4.496 mẫu; seed 42, max_features 0,5, min_samples_leaf 2, gain 0.',
             '- Mỗi độ sâu đánh giá các tiền tố 1–100 cây. Chưa chấm Test.',
             '- Cây nguồn thực tế chưa chạm max_depth mới được dùng lại chính xác; các cây còn lại được fit theo đúng max_depth. Depth 80 dùng kết quả fit đã lưu.',
             '- Dự đoán của các cây mới được lưu để tiếp tục, không lưu mọi model cây; model tốt nhất cần fit và lưu riêng.',
             '- Validation đã được sử dụng nhiều lần; điểm thấp nhất sau chọn tham số không phải ước lượng độc lập.', '',
             '| Max depth | Trạng thái | Số cây tốt nhất | MAE tốt nhất (triệu) | MAE 74 cây | MAE 98 cây | Cây dùng lại | Cây fit mới |',
             '| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for depth, result in rows:
        if result is None:
            lines.append(f'| {depth} | Chưa hoàn tất | — | — | — | — | — | — |')
            continue
        scores, best = result['validation_scores'], result['best_trees']
        a, b, c = (scores[str(best)]['mae_million_vnd'], scores['74']['mae_million_vnd'],
                   scores['98']['mae_million_vnd'])
        lines.append(f"| {depth} | Xong | {best} | {a:.6f} | {b:.6f} | {c:.6f} | "
                     f"{result['reused_trees']} | {result['fitted_trees']} |")
    lines += ['', f"Trạng thái tiến trình tại lúc xuất: `{progress['status']}`; "
              f"depth đang chạy: `{progress.get('current_depth', 'không có')}`.", '',
              'Sau khi có kết quả mới, cập nhật bảng bằng:', '',
              '```powershell', "& '.\\.venv\\Scripts\\python.exe' -m scripts.report_forest_exact_depths_20261213", '```',
              '', 'Nếu phiên quét bị ngắt, dùng `--resume` cho lệnh sweep; không chạy hai phiên quét cùng lúc.']
    (ROOT / 'REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'Updated report: {len(completed)}/50 depths complete')


if __name__ == '__main__':
    main()
