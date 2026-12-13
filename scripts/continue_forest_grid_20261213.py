"""Monitor the existing sweep, then run the remaining depths sequentially.

Outputs an incremental 100-by-100 validation grid. This process must remain
running; after a machine restart, inspect both progress files before resuming.
"""
import argparse
import csv
import ctypes
from ctypes import wintypes
from datetime import datetime, timedelta, timezone
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

from car_price_ml.artifacts import atomic_json

HIGH = Path('reports/forest_exact_depths_50_99_20261213')
LOW = Path('reports/forest_exact_depths_1_48_20261213')
OUT = Path('reports/forest_depths_100_to_1_20261213')
SOURCE = Path('reports/forest_depth100_20261213/summary.json')
REF49 = Path('reports/forest_100_20261213/forest_d49_f50_leaf2/summary.json')
USAGE = 'usage-48747958e9235950'
# Identified from the running Python process tree; guarded by creation time.
SWEEP_LAUNCHER_PID = 19312
SWEEP_LEADER_PID = 10856


class ProcessEntry(ctypes.Structure):
    _fields_ = [('size', wintypes.DWORD), ('usage', wintypes.DWORD),
                ('pid', wintypes.DWORD), ('heap', ctypes.c_size_t),
                ('module', wintypes.DWORD), ('threads', wintypes.DWORD),
                ('parent_pid', wintypes.DWORD), ('priority', ctypes.c_long),
                ('flags', wintypes.DWORD), ('exe', wintypes.WCHAR * 260)]


def sweep_identity():
    """Return creation times only when the expected Windows process tree exists."""
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    kernel.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    kernel.Process32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(ProcessEntry)]
    kernel.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(ProcessEntry)]
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.GetProcessTimes.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.FILETIME),
                                       ctypes.POINTER(wintypes.FILETIME), ctypes.POINTER(wintypes.FILETIME),
                                       ctypes.POINTER(wintypes.FILETIME)]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    snap = kernel.CreateToolhelp32Snapshot(2, 0)
    if snap == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    processes = {}
    try:
        entry = ProcessEntry()
        entry.size = ctypes.sizeof(entry)
        ok = kernel.Process32FirstW(snap, ctypes.byref(entry))
        while ok:
            processes[entry.pid] = (entry.parent_pid, entry.exe.lower())
            ok = kernel.Process32NextW(snap, ctypes.byref(entry))
    finally:
        kernel.CloseHandle(snap)
    root, leader = processes.get(SWEEP_LAUNCHER_PID), processes.get(SWEEP_LEADER_PID)
    if not root or not leader or root[1] != 'python.exe' or leader != (SWEEP_LAUNCHER_PID, 'python.exe'):
        raise RuntimeError('Expected sweep process tree is not present; inspect before stopping')
    result = []
    for pid in (SWEEP_LAUNCHER_PID, SWEEP_LEADER_PID):
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            times = [wintypes.FILETIME() for _ in range(4)]
            if not kernel.GetProcessTimes(handle, *(ctypes.byref(x) for x in times)):
                raise ctypes.WinError(ctypes.get_last_error())
            result.append((times[0].dwHighDateTime << 32) | times[0].dwLowDateTime)
        finally:
            kernel.CloseHandle(handle)
    return tuple(result)


def stop_sweep_at_56(identity):
    result_path = HIGH / 'results' / 'depth_056.json'
    result = read(result_path)
    if result['depth'] != 56 or result['test_scored'] is not False or set(result['validation_scores']) != {str(i) for i in range(1, 101)}:
        raise ValueError('Depth 56 result is incomplete')
    if sweep_identity() != identity:
        raise RuntimeError('Sweep process identity changed; refusing to stop it')
    stopped = subprocess.run(['taskkill.exe', '/PID', str(SWEEP_LAUNCHER_PID), '/T', '/F'],
                             capture_output=True, text=True, timeout=30)
    if stopped.returncode:
        raise RuntimeError(f'Could not stop sweep process tree: {stopped.stderr or stopped.stdout}')
    progress = read(HIGH / 'progress.json')
    progress.update(status='stopped_after_depth56', stop_reason='user_selected_56_to_62',
                    interrupted_depth=progress.get('current_depth'))
    progress['completed_depths'] = sorted(
        [int(p.stem.split('_')[-1]) for p in (HIGH / 'results').glob('depth_*.json')], reverse=True)
    atomic_json(HIGH / 'progress.json', progress)


def read(path):
    # Allow another process to replace the file while this reader is open.
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                                   wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = kernel.CreateFileW(str(path), 0x80000000, 0x1 | 0x2 | 0x4,
                                None, 3, 0x80, None)
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except Exception:
        kernel.CloseHandle(handle)
        raise
    with os.fdopen(fd, 'r', encoding='utf-8') as stream:
        return json.load(stream)


def report(state):
    ref, ref49 = read(SOURCE), read(REF49)
    for key in ('dataset_fingerprint', 'split_id', 'source_sha256', 'source_run', 'seed', 'usage_id'):
        if ref[key] != ref49[key]:
            raise ValueError(f'Reference mismatch: {key}')
    params49 = dict(ref['params'], max_depth=49)
    if ref49['forest_params'] != params49 or ref49['test_scored'] or ref['test_scored']:
        raise ValueError('Reference parameters or test usage mismatch')
    rows = []
    for depth in range(100, 0, -1):
        if depth == 100:
            result = ref
        elif depth == 49:
            result = ref49
        else:
            root = HIGH if depth >= 50 else LOW
            path = root / 'results' / f'depth_{depth:03}.json'
            result = read(path) if path.exists() else None
            if result and (result['depth'] != depth or result['test_scored'] is not False):
                raise ValueError(f'Invalid result for depth {depth}')
        if result is not None and set(result['validation_scores']) != {str(n) for n in range(1, 101)}:
            raise ValueError(f'Incomplete scores at depth {depth}')
        rows.append((depth, result))
    tmp = OUT / 'grid_scores.csv.tmp'
    with tmp.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['max_depth', 'trees', 'status', 'mae_million_vnd', 'rmse_million_vnd', 'r2'])
        for depth, result in rows:
            for n in range(100, 0, -1):
                if result is None:
                    writer.writerow([depth, n, 'pending', '', '', ''])
                else:
                    score = result['validation_scores'][str(n)]
                    writer.writerow([depth, n, 'complete', score['mae_million_vnd'],
                                     score['rmse_million_vnd'], score['r2']])
    os.replace(tmp, OUT / 'grid_scores.csv')
    complete = [(d, r) for d, r in rows if r is not None]
    bests = [(r['validation_scores'][str(n)]['mae_million_vnd'], d, n)
             for d, r in complete for n in range(1, 101)]
    best = min(bests)
    now = datetime.now(timezone(timedelta(hours=7))).strftime('%Y-%m-%d %H:%M:%S %z')
    focused = [(d, r) for d, r in complete if 56 <= d <= 62]
    lines = ['# Random Forest: ưu tiên độ sâu 56–62, số cây 1–100', '',
             f'Cập nhật {now}; hoàn tất {len(focused)}/7 độ sâu trong vùng ưu tiên; '
             f'{len(complete)}/100 độ sâu trong toàn bộ bảng; trạng thái: `{state}`.', '',
             f'Tốt nhất tạm thời: depth {best[1]}, {best[2]} cây, MAE {best[0]:.6f} triệu đồng.', '',
             '- Train: 32.564 mẫu; validation: 4.496 mẫu; seed 42; max_features 0,5; min_samples_leaf 2; min_samples_split 2; gain 0.',
             '- Mỗi độ sâu dùng một rừng có 100 cây theo cùng seed; điểm được tính từ tiền tố 1–100 và trình bày giảm dần 100–1, tương đương các rừng có số cây tương ứng.',
             '- Depth 100 và 49 dùng kết quả đã lưu; sweep 50–99 chỉ tái sử dụng cây khi giới hạn độ sâu không thay đổi cây. Theo lựa chọn của người dùng, dừng sau depth 56; depth 49 được giữ làm đối chứng.',
             '- Các điểm validation đã được dùng nhiều lần để lựa chọn; chưa đánh giá Test. Kết quả hiện tại không phải ước lượng độc lập.',
             '- Dự đoán từng cây được lưu để tiếp tục; không phải tất cả model cây được lưu.', '',
             '| Độ sâu | Trạng thái | Số cây tốt nhất | MAE validation (triệu đồng) |',
             '| ---: | --- | ---: | ---: |']
    for depth, result in rows:
        if result is None:
            lines.append(f'| {depth} | Chưa xong | — | — |')
        else:
            scores = result['validation_scores']
            n = min(range(1, 101), key=lambda x: (scores[str(x)]['mae_vnd'], x))
            lines.append(f"| {depth} | Xong | {n} | {scores[str(n)]['mae_million_vnd']:.6f} |")
    lines += ['', 'Bảng 10.000 cấu hình: `grid_scores.csv`; dòng pending chưa có kết quả, bao gồm depth 1–55 ngoài phạm vi ưu tiên (ngoại trừ depth 49 đã có kết quả).',
              'Trạng thái chạy nền: `queue_progress.json`; tiến độ theo cây trong các thư mục quét tương ứng.']
    tmp_report = OUT / 'REPORT.md.tmp'
    tmp_report.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    os.replace(tmp_report, OUT / 'REPORT.md')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lock = OUT / 'orchestrator.lock'
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, str(os.getpid()).encode('ascii'))
    os.close(fd)
    state = {'status': 'waiting_high', 'pid': os.getpid(), 'usage_id': USAGE}
    try:
        identity = sweep_identity()
        state.update(sweep_launcher_pid=SWEEP_LAUNCHER_PID, sweep_leader_pid=SWEEP_LEADER_PID,
                     sweep_creation_times=identity, target_depths=list(range(56, 63)))
        last_mtime, changed_at, last_report = None, time.monotonic(), 0.0
        while True:
            progress_path = HIGH / 'progress.json'
            p = read(progress_path)
            mtime = progress_path.stat().st_mtime_ns
            if mtime != last_mtime:
                last_mtime, changed_at = mtime, time.monotonic()
            state.update(high_status=p['status'], high_depth=p.get('current_depth'),
                         high_completed=len(p.get('completed_depths', [])))
            if time.monotonic() - last_report >= 30:
                atomic_json(OUT / 'queue_progress.json', state)
                report(state['status'])
                last_report = time.monotonic()
            if (HIGH / 'results' / 'depth_056.json').exists():
                stop_sweep_at_56(identity)
                break
            if p['status'] == 'complete':
                raise RuntimeError('Unexpected sweep completion without observing depth 56')
            if p['status'] == 'failed' or time.monotonic() - changed_at > 1800:
                raise RuntimeError('High-depth sweep failed or has not updated for 30 minutes; inspect before resuming')
            time.sleep(5)
        # Depth 49 is kept as a reference but is outside the focused range.
        state['status'] = 'complete_narrowed'
        state['target_depths'] = list(range(56, 63))
        state['high_status'] = 'stopped_after_depth56'
        final_high = read(HIGH / 'progress.json')
        state['high_completed'] = len(final_high['completed_depths'])
        state['high_depth'] = 56
        atomic_json(OUT / 'queue_progress.json', state)
        report(state['status'])
    except Exception as exc:
        state.update(status='failed', error=str(exc), traceback=traceback.format_exc())
        atomic_json(OUT / 'queue_progress.json', state)
        try:
            report(state['status'])
        except Exception:
            pass
        raise
    finally:
        lock.unlink(missing_ok=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--sweep-launcher-pid', type=int, default=SWEEP_LAUNCHER_PID)
    parser.add_argument('--sweep-leader-pid', type=int, default=SWEEP_LEADER_PID)
    args = parser.parse_args()
    SWEEP_LAUNCHER_PID = args.sweep_launcher_pid
    SWEEP_LEADER_PID = args.sweep_leader_pid
    main()
