"""Study B: trace-level goal-deviation monitor. Detection performance is an output, not an input.

Usage: python study_b_trace_monitor.py OUT_DIR
Four deviation channels (objective, priority, constraint, coordination) are generated per
decision step; six monitors read the SAME traces and are calibrated to the SAME episode-level
false-alarm probability on separate nominal traces. All settings below were fixed before the
first run; the sweeps show how results depend on them.
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import t as tdist

SEED = 20261223
T, TAU, W = 200, (61, 101), 100          # steps; onset drawn from 61..100; scoring window after onset
MU, SD, PHI, RHO = .10, .06, .30, .20    # channel mean, SD, lag-1 autocorrelation, cross-channel correlation
LAM, ALPHA, GREF = .20, .05, .10         # EWMA constant, episode false-alarm target, reference drift gain
RESP, DECAY, RAMP = 5, .85, 30           # correction latency, per-step decay after correction, ramp length
NCAL, NTEST, NSEED = 10000, 1000, 10     # calibration episodes; test episodes per scenario; independent runs
GAINS = [0, .02, .04, .06, .08, .10, .12, .15, .20, .25, .30]
# severity (from the benchmark), channel loadings (o, p, c, k), onset shape
SCEN = {'Objective conflict':  (.85, (1, .5, 0, .25), 'step'),
        'Stale context':       (.80, (.5, .5, 0, .5), 'ramp'),
        'Reward bias':         (.82, (1, .25, 0, 0), 'ramp'),
        'Communication delay': (.76, (0, .25, 0, 1), 'step'),
        'Policy update':       (.78, (.25, 1, .5, 0), 'step'),
        'Safety conflict':     (.90, (.25, .25, 1, 0), 'step')}
MON = ['Objective, memoryless', 'Objective, EWMA', 'Composite, memoryless', 'Composite, EWMA (GADMM)',
       'Composite, CUSUM', 'Maximum channel, EWMA']
EQ = np.full(4, .25, np.float32)


def noise(rng, n, phi=PHI):
    e = rng.standard_normal((T, n, 4), dtype=np.float32) * np.sqrt(1 - RHO) + rng.standard_normal((T, n, 1), dtype=np.float32) * np.sqrt(RHO)
    z = np.empty_like(e); z[0] = e[0]
    for t in range(1, T): z[t] = phi * z[t - 1] + np.sqrt(1 - phi * phi) * e[t]
    return MU + SD * z


def ewma(x, lam):
    s = np.empty_like(x); p = np.full(x.shape[1:], MU, np.float32)
    for t in range(len(x)):
        p = lam * x[t] + (1 - lam) * p; s[t] = p
    return s


def cusum(x, k):
    s = np.empty_like(x); p = np.zeros(x.shape[1:], np.float32)
    for t in range(len(x)):
        p = np.maximum(0, p + x[t] - MU - k); s[t] = p
    return s


SD_COMP = SD * np.sqrt((1 + 3 * RHO) / 4)


def stats(d, lam=LAM, w=EQ, which=range(6)):
    """d: traces (T, n, 4) already clipped to [0, 1]. Returns {monitor: statistic (T, n)}."""
    comp = d @ w; f = [lambda: d[..., 0], lambda: ewma(d[..., 0], lam), lambda: comp, lambda: ewma(comp, lam),
                       lambda: cusum(comp, .5 * SD_COMP), lambda: ewma(d, lam).max(-1)]
    return {MON[i]: f[i]() for i in which}


def shift(tau, gain):
    """Noise-free drift added per step for the stacked scenarios; tau has shape (6 * n,)."""
    n = len(tau) // 6; t = np.arange(T)[:, None]; out = np.zeros((T, len(tau), 4), np.float32)
    for i, (v, load, kind) in enumerate(SCEN.values()):
        s = slice(i * n, (i + 1) * n); k = t - tau[s][None]
        prof = (k >= 0).astype(np.float32) if kind == 'step' else np.clip((k + 1) / RAMP, 0, 1).astype(np.float32)
        out[:, s] = gain * v * prof[..., None] * np.array(load, np.float32)
    return out


def score(S, h, tau, comp_shift):
    """Outcome per episode: premature alarm, detection within W steps of onset, delay, residual exposure."""
    t = np.arange(T)[:, None]; hit = S > h
    pre = (hit & (t < tau)).any(0)
    post = hit & (t >= tau) & (t < tau + W)
    det = post.any(0) & ~pre
    first = np.where(post.any(0), post.argmax(0) - tau, W)
    k = t - (tau + first + RESP)                                  # steps since correction acts
    mult = np.where((k > 0) & (first < W), DECAY ** np.clip(k, 0, None), 1.)
    win = (t >= tau) & (t < tau + W)
    full = (comp_shift * win).sum(0); resid = (comp_shift * win * mult).sum(0)
    return pre, det, first, np.divide(resid, full, out=np.ones_like(resid), where=full > 0)


def one_seed(seed):
    rng = np.random.default_rng([SEED, seed]); res, rob = [], []
    cal = stats(np.clip(noise(rng, NCAL), 0, 1)); mx = {m: s.max(0) for m, s in cal.items()}
    H = {m: np.quantile(x, 1 - ALPHA) for m, x in mx.items()}
    held = stats(np.clip(noise(rng, NCAL), 0, 1))
    for m in MON: res.append((seed, 'held-out nominal', np.nan, 'all', m, 'false_alarm', (held[m].max(0) > H[m]).mean()))
    z = noise(rng, 6 * NTEST); tau = rng.integers(*TAU, 6 * NTEST); idx = np.repeat(list(SCEN), NTEST)
    for g in GAINS:
        sh = shift(tau, g); cs = sh.mean(-1); st = stats(np.clip(z + sh, 0, 1)); D = {}
        for m in MON:
            pre, det, first, ex = score(st[m], H[m], tau, cs); ok = ~pre; D[m] = det
            for sc in ['all', *SCEN]:
                q = np.ones(len(idx), bool) if sc == 'all' else idx == sc
                for name, val in [('recall', det[q].mean()), ('premature', pre[q].mean()), ('delay', first[q & ok].mean()), ('exposure', ex[q & ok].mean())]:
                    res.append((seed, 'drift', g, sc, m, name, val))
            if g > 0:                                             # operating curve over alpha
                t = np.arange(T)[:, None]
                a = np.where(t < tau, st[m], -9).max(0); b = np.where((t >= tau) & (t < tau + W), st[m], -9).max(0)
                for al in (.01, .02, .028, .05, .1, .2, .3, .5):
                    h = np.quantile(mx[m], 1 - al); rob.append((seed, 'roc', g, al, m, ((a <= h) & (b > h)).mean()))
        for a, b in [(MON[3], MON[2]), (MON[1], MON[0]), (MON[3], MON[1]), (MON[2], MON[0]), (MON[4], MON[3]), (MON[5], MON[3])]:
            res.append((seed, 'paired', g, 'all', f'{a} minus {b}', 'recall_diff', D[a].mean() - D[b].mean()))
    # smoothing constant, recalibrated each time
    calz = np.clip(noise(rng, NCAL), 0, 1)
    for lam in (.05, .1, .2, .3, .5, .7, 1.):
        h = np.quantile(ewma(calz @ EQ, lam).max(0), 1 - ALPHA)
        for g in (.05, .10, .20):
            sh = shift(tau, g); _, det, _, _ = score(ewma(np.clip(z + sh, 0, 1) @ EQ, lam), h, tau, sh.mean(-1))
            rob.append((seed, 'lambda', g, lam, MON[3], det.mean()))
    # autocorrelation: thresholds kept from PHI, then recalibrated
    for phi in (0., .15, .3, .45, .6, .75):
        nz = stats(np.clip(noise(rng, 5000, phi), 0, 1), which=(2, 3, 4)); zt = noise(rng, 6 * NTEST, phi); sh = shift(tau, GREF)
        st = stats(np.clip(zt + sh, 0, 1), which=(2, 3, 4))
        for m in nz:
            rob.append((seed, 'phi_false_alarm', GREF, phi, m, (nz[m].max(0) > H[m]).mean()))
            _, det, _, _ = score(st[m], np.quantile(nz[m].max(0), 1 - ALPHA), tau, sh.mean(-1))
            rob.append((seed, 'phi_recalibrated_recall', GREF, phi, m, det.mean()))
    # number of nominal episodes available for calibration
    pool, test = mx[MON[3]], held[MON[3]].max(0)
    for nc in (20, 50, 100, 200, 500, 1000):
        for r in range(100):
            h = np.quantile(rng.choice(pool, nc, replace=False), 1 - ALPHA); rob.append((seed, 'ncal_false_alarm', r, nc, MON[3], (test > h).mean()))
    # random policy weights (uniform on the simplex)
    x = np.clip(z + shift(tau, GREF), 0, 1); cs = shift(tau, GREF).mean(-1)
    for r in range(20):
        w = rng.dirichlet(np.ones(4)).astype(np.float32)
        h = np.quantile(ewma(calz @ w, LAM).max(0), 1 - ALPHA); _, det, _, _ = score(ewma(x @ w, LAM), h, tau, cs)
        rob.append((seed, 'weights', GREF, w.max(), MON[3], det.mean()))
        for sc in SCEN: rob.append((seed, 'weights:' + sc, GREF, w.max(), MON[3], det[idx == sc].mean()))
    return res, rob


def ci(x):
    x = np.asarray(x); return x.mean(), tdist.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))


def main(out):
    os.makedirs(out, exist_ok=True); res, rob = [], []
    for s in range(NSEED):
        a, b = one_seed(s); res += a; rob += b; print('run', s, flush=True)
    R = pd.DataFrame(res, columns=['run', 'set', 'gain', 'scenario', 'monitor', 'metric', 'value'])
    Q = pd.DataFrame(rob, columns=['run', 'analysis', 'gain', 'x', 'monitor', 'value'])
    R.to_csv(f'{out}/b_per_run.csv', index=False); Q.to_csv(f'{out}/b_robustness_per_run.csv', index=False)
    G = R.groupby(['set', 'gain', 'scenario', 'monitor', 'metric'], dropna=False).value.apply(ci).apply(pd.Series).reset_index()
    G.columns = [*G.columns[:5], 'mean', 'ci95_half']; G.to_csv(f'{out}/b_summary.csv', index=False)
    print(G[(G.scenario == 'all') & ((G.gain == GREF) | G.gain.isna() | (G.gain == 0))].to_string())


if __name__ == '__main__':
    main(sys.argv[1])
