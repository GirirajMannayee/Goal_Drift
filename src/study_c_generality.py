"""Study B, part 2: how general is the monitor ranking?

Usage: python study_c_generality.py OUT_DIR
Uses the trace model of study_b_trace_monitor.py with fresh random streams. Adds a multivariate
EWMA and a combined rule, tunes every monitor on separate traces, randomises the channel
loadings, changes the noise family, and tests an analytic threshold correction.
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study_b_trace_monitor as B
from study_b_trace_monitor import T, W, MU, SD, PHI, RHO, LAM, ALPHA, GREF, SD_COMP, EQ, ewma, cusum, noise, shift, score, ci

KIND = ['Composite, memoryless', 'Composite, EWMA (GADMM)', 'Composite, CUSUM', 'Maximum channel, EWMA', 'Multivariate EWMA', 'Combined rule']
NC, NT, NSEED = 8000, 1000, 10
SHIFT = .08                                     # per-channel shift used for the dilution and random-loading tests


class Monitor:
    """One rule with its smoothing/reference constant; calibrated on nominal traces."""
    def __init__(s, kind, par): s.kind, s.par = kind, par
    def raw(s, d):
        if s.kind == KIND[0]: return d @ EQ
        if s.kind == KIND[1]: return ewma(d @ EQ, s.par)
        if s.kind == KIND[2]: return cusum(d @ EQ, s.par * SD_COMP)
        if s.kind == KIND[3]: return ewma(d, s.par).max(-1)
        if s.kind == KIND[4]:
            z = ewma(d, s.par) - s.m; return np.einsum('tni,ij,tnj->tn', z, s.P, z)
        return np.maximum(s.a.raw(d) / s.ha, s.b.raw(d) / s.hb)
    def fit(s, cal, alpha=ALPHA):
        if s.kind == KIND[4]:
            e = ewma(cal, s.par)[50:].reshape(-1, 4); s.m = e.mean(0).astype(np.float32); s.P = np.linalg.inv(np.cov(e.T)).astype(np.float32)
        if s.kind == KIND[5]:                   # alarm if either component exceeds; common level found by bisection
            s.a, s.b = Monitor(KIND[3], s.par[0]), Monitor(KIND[2], s.par[1])
            A, C = s.a.raw(cal).max(0), s.b.raw(cal).max(0); lo, hi = alpha / 2, alpha
            for _ in range(30):
                q = (lo + hi) / 2; s.ha, s.hb = np.quantile(A, 1 - q), np.quantile(C, 1 - q)
                lo, hi = (lo, q) if ((A > s.ha) | (C > s.hb)).mean() > alpha else (q, hi)
            s.h = 1.; return s
        s.h = np.quantile(s.raw(cal).max(0), 1 - alpha); return s


DEF = {KIND[0]: None, KIND[1]: LAM, KIND[2]: .5, KIND[3]: LAM, KIND[4]: LAM, KIND[5]: (LAM, .5)}
GRID = {KIND[1]: (.03, .05, .1, .2, .3), KIND[2]: (.125, .25, .5, .75, 1.), KIND[3]: (.03, .05, .1, .2, .3), KIND[4]: (.03, .05, .1, .2, .3)}


def heavy(rng, n, fam):
    """Noise with the same mean, SD and autocorrelation but a different family."""
    if fam == 'Gaussian': return noise(rng, n)
    if fam == 'Heavy-tailed':                   # Student t, 5 df, scaled to unit variance
        e = (rng.standard_t(5, (T, n, 4)) * np.sqrt(3 / 5) * np.sqrt(1 - RHO) + rng.standard_t(5, (T, n, 1)) * np.sqrt(3 / 5) * np.sqrt(RHO)).astype(np.float32)
        z = np.empty_like(e); z[0] = e[0]
        for t in range(1, T): z[t] = PHI * z[t - 1] + np.sqrt(1 - PHI ** 2) * e[t]
        return MU + SD * z
    z = (noise(rng, n) - MU) / SD               # bursts: SD doubled in 10% of 20-step blocks, unit variance overall
    b = np.repeat(rng.random((T // 20, n)) < .10, 20, 0); s = np.where(b, 2., 1.) / np.sqrt(.9 + .1 * 4)
    return MU + SD * z * s[..., None].astype(np.float32)


def const(tau, load):
    """Step shift with an arbitrary per-channel size."""
    return (np.arange(T)[:, None] >= tau)[..., None].astype(np.float32) * np.asarray(load, np.float32)


def vr(phi, lam): return (1 + phi * (1 - lam)) / (1 - phi * (1 - lam))


def one(seed):
    rng = np.random.default_rng([B.SEED, 7000 + seed]); R = []; clip = lambda x: np.clip(x, 0, 1)
    cal, held = clip(noise(rng, NC)), clip(noise(rng, NC)); M = {k: Monitor(k, DEF[k]).fit(cal) for k in KIND}
    idx = np.repeat(list(B.SCEN), NT); z = noise(rng, 6 * NT); tau = rng.integers(*B.TAU, 6 * NT)
    add = lambda *a: R.append((seed, *a))
    def evalu(name, mons, z_, tau_, sh, x, scen=None):
        d = clip(z_ + sh); cs = sh.mean(-1)
        for k, m in mons.items():
            pre, det, first, ex = score(m.raw(d), m.h, tau_, cs); ok = ~pre
            add(name, x, k, 'recall', det.mean()); add(name, x, k, 'delay', first[ok].mean()); add(name, x, k, 'exposure', ex[ok].mean())
            if scen is not None:
                for s in B.SCEN: add(name + ':' + s, x, k, 'recall', det[scen == s].mean())
    for k, m in M.items(): add('default', 0, k, 'false_alarm', (m.raw(held).max(0) > m.h).mean())
    for g in (.04, .06, .08, .10, .15, .20): evalu('default', M, z, tau, shift(tau, g), g, idx if g == GREF else None)
    # tuning on separate traces at g = 0.06, testing on the traces above
    zt = noise(rng, 6 * 500); tt = rng.integers(*B.TAU, 6 * 500); sh = shift(tt, .06); dt = clip(zt + sh); cs = sh.mean(-1); Z = {}
    for k, grid in GRID.items():
        best = max((score((m := Monitor(k, p).fit(cal)).raw(dt), m.h, tt, cs)[1].mean(), -i, m) for i, p in enumerate(grid))[2]
        Z[k] = best; add('tuned_value', 0, k, 'parameter', best.par)
    Z[KIND[5]] = Monitor(KIND[5], (Z[KIND[3]].par, Z[KIND[2]].par)).fit(cal)
    for k, m in Z.items(): add('tuned', 0, k, 'false_alarm', (m.raw(held).max(0) > m.h).mean())
    for g in (.04, .06, .08, .10): evalu('tuned', Z, z, tau, shift(tau, g), g)
    # dilution: the same shift in m = 1..4 channels, and the standardised shift predicted by theory
    z1, t1 = z[:, :2 * NT], tau[:2 * NT]; s1, sc = ewma(cal[..., 0], LAM)[50:].std(), ewma(cal @ EQ, LAM)[50:].std()
    for m in range(1, 5):
        load = [SHIFT] * m + [0] * (4 - m); evalu('affected', M, z1, t1, const(t1, load), m)
        add('ratio', m, 'simulated', 'R', (SHIFT * m / 4 / sc) / (SHIFT / s1)); add('ratio', m, 'theory', 'R', m / np.sqrt(4 * (1 + 3 * RHO)))
    # random loadings scaled to a maximum of 1
    for r in range(20):
        l = rng.random(4) * (rng.random(4) < .6)
        while l.max() == 0: l = rng.random(4) * (rng.random(4) < .6)
        l = l / l.max(); evalu(f'random{r}', M, z[:, :NT], tau[:NT], const(tau[:NT], SHIFT * l), l.sum())
    # noise family: thresholds kept from Gaussian traces, then recalibrated
    for fam in ('Gaussian', 'Heavy-tailed', 'Bursts'):
        n0 = clip(heavy(rng, 5000, fam)); zf = heavy(rng, 6 * NT, fam); Mf = {k: Monitor(k, DEF[k]).fit(n0) for k in KIND}
        for k, m in M.items(): add('family', fam, k, 'false_alarm', (m.raw(n0).max(0) > m.h).mean())
        d = clip(zf + shift(tau, GREF)); cs = shift(tau, GREF).mean(-1)
        for k, m in Mf.items(): add('family', fam, k, 'recall', score(m.raw(d), m.h, tau, cs)[1].mean())
    # threshold correction from the autocorrelation of 20 nominal episodes of the new regime
    m0 = {KIND[1]: (cal @ EQ).mean(), KIND[3]: cal.mean()}
    for phi in (0., .15, .3, .45, .6, .75):
        n0 = clip(noise(rng, 5000, phi)); pilot = clip(noise(rng, 20, phi)); y = pilot - pilot.mean((0, 1)); ph = (y[1:] * y[:-1]).sum() / (y[:-1] ** 2).sum()
        sh = shift(tau, GREF); d = clip(noise(rng, 6 * NT, phi) + sh)
        for k in m0:
            h2 = m0[k] + (M[k].h - m0[k]) * np.sqrt(vr(ph, LAM) / vr(PHI, LAM)); s = M[k].raw(n0).max(0)
            add('correct', phi, k, 'uncorrected', (s > M[k].h).mean()); add('correct', phi, k, 'corrected', (s > h2).mean())
            add('correct', phi, k, 'recall_corrected', score(M[k].raw(d), h2, tau, sh.mean(-1))[1].mean())
    return R


def main(out):
    os.makedirs(out, exist_ok=True); R = []
    for s in range(NSEED): R += one(s); print('run', s, flush=True)
    d = pd.DataFrame(R, columns=['run', 'analysis', 'x', 'monitor', 'metric', 'value']); d.to_csv(f'{out}/c_per_run.csv', index=False)
    q = d[~d.analysis.str.startswith('random')]; g = q.groupby(['analysis', 'x', 'monitor', 'metric']).value.apply(ci).apply(pd.Series).reset_index()
    g.columns = [*g.columns[:4], 'mean', 'ci95_half']; g.to_csv(f'{out}/c_summary.csv', index=False)


if __name__ == '__main__':
    main(sys.argv[1])
