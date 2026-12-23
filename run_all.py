"""Reproduce every table and figure, then compare the new tables with the committed ones.

python run_all.py            full run (about 5 minutes), output in reproduced/
python run_all.py --figures  redraw the figures from the committed tables only
"""
import subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parent
DATA, TAB, OUT = ROOT / 'data/goal_drift_episode_data.csv', ROOT / 'results/tables', ROOT / 'reproduced'


def run(*args):
    print('>', *args, flush=True); subprocess.run([sys.executable, *map(str, args)], cwd=ROOT, check=True)


def compare(tol=1e-9):
    bad = 0
    for f in sorted(TAB.glob('*.csv')):
        a, b = pd.read_csv(f), pd.read_csv(OUT / 'tables' / f.name); n = a.select_dtypes('number').columns
        d = np.nanmax(np.abs(a[n].to_numpy(float) - b[n].to_numpy(float))) if a.shape == b.shape else np.inf
        bad += d > tol; print(f'{f.name:34s} largest difference {d:.2e}  {"OK" if d <= tol else "DIFFERENT"}')
    return bad


if __name__ == '__main__':
    if '--figures' in sys.argv:
        run('src/make_figures.py', DATA, TAB, OUT / 'figures'); sys.exit()
    run('src/study_a_benchmark_audit.py', DATA, OUT / 'tables')
    run('src/study_b_trace_monitor.py', OUT / 'tables')
    run('src/study_c_generality.py', OUT / 'tables')
    run('src/make_figures.py', DATA, OUT / 'tables', OUT / 'figures')
    run('src/build_workbook.py', OUT / 'tables', OUT / 'goal_drift_results.xlsx')
    sys.exit(1 if compare() else 0)
