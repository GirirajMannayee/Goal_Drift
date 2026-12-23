"""Fast checks (under one minute). Run from the repository root: python -m pytest -q"""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd, pytest
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'src'))
import study_a_benchmark_audit as A, study_b_trace_monitor as B, study_c_generality as C

DATA = ROOT / 'data/goal_drift_episode_data.csv'


def test_generator_reproduces_episode_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    exec(compile((ROOT / 'src/goal_drift_monte_carlo_simulator.py').read_text(), 'sim', 'exec'), {})
    new, old = pd.read_csv(tmp_path / 'episode_level_simulation_data.csv'), pd.read_csv(DATA)
    n = new.select_dtypes('number').columns
    assert len(old) == 14000 and (new.Architecture == old.Architecture).all()
    assert np.allclose(new[n], old[n], atol=1e-9, equal_nan=True)


def test_cell_means_match_closed_form():
    p = pd.read_csv(ROOT / 'results/tables/a_closed_form_parity.csv')
    assert (p.z.abs() < 4).all() and (p.z.abs() < 1.96).mean() > .9


def _loop(d, tau, scen, kind, h):
    """Step-by-step reference implementation of the monitors and the scoring."""
    v, load, shape = scen; ew = [.1] * 4; ec = eo = .1; cu = 0.; alarm = None
    for t in range(B.T):
        x = [float(q) for q in d[t]]; c = sum(x) / 4; ew = [.2 * a + .8 * b for a, b in zip(x, ew)]
        ec = .2 * c + .8 * ec; cu = max(0., cu + c - .1 - .5 * .06 * (1.6 / 4) ** .5)
        s = dict(zip(B.MON, (x[0], ew[0], c, ec, cu, max(ew))))[kind]
        if s > h and alarm is None: alarm = t
    pre = alarm is not None and alarm < tau; det = alarm is not None and not pre and alarm < tau + B.W; full = res = 0.
    for t in range(tau, tau + B.W):
        a = .1 * v * (1 if shape == 'step' else min(1, (t - tau + 1) / 30)) * sum(load) / 4; full += a
        res += a * (.85 ** (t - alarm - 5) if det and t - alarm > 5 else 1)
    return pre, det, (alarm - tau) if det else B.W, res / full


@pytest.fixture(scope='module')
def traces():
    rng = np.random.default_rng(5); n = 10; z = B.noise(rng, 6 * n); tau = rng.integers(*B.TAU, 6 * n); sh = B.shift(tau, .1)
    return n, tau, sh, np.clip(z + sh, 0, 1)


H = dict(zip(B.MON, (.30, .17, .24, .135, .20, .19)))


@pytest.mark.parametrize('kind', B.MON)
def test_vectorised_scoring_matches_loop(traces, kind):
    n, tau, sh, d = traces; pre, det, first, ex = B.score(B.stats(d)[kind], H[kind], tau, sh.mean(-1)); S = list(B.SCEN.values())
    for e in range(6 * n):
        p, q, f, r = _loop(d[:, e], int(tau[e]), S[e // n], kind, H[kind]); assert p == pre[e]
        if not p: assert q == det[e] and f == first[e] and abs(r - ex[e]) < 1e-3


def test_loop_check_can_fail(traces):
    """The comparison above must notice a wrong smoothing constant."""
    n, tau, sh, d = traces; k = B.MON[3]
    a, b = (B.score(B.stats(d, lam=l)[k], H[k], tau, sh.mean(-1))[1] for l in (.2, .3)); assert (a != b).any()


def test_false_alarm_calibration():
    rng = np.random.default_rng(11); cal, held = (np.clip(B.noise(rng, 4000), 0, 1) for _ in range(2))
    for k in C.KIND:
        m = C.Monitor(k, C.DEF[k]).fit(cal); assert .03 < (m.raw(held).max(0) > m.h).mean() < .07, k


def test_dilution_formula():
    c = pd.read_csv(ROOT / 'results/tables/c_per_run.csv'); r = c[c.analysis == 'ratio'].assign(x=lambda q: q.x.astype(float)).groupby(['x', 'monitor']).value.mean().unstack()
    assert (r.simulated - r.theory).abs().max() < .01
