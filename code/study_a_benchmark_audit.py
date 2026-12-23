"""Study A: audit of the declared-parameter benchmark (goal_drift_monte_carlo_simulator.py).

Usage: python study_a_benchmark_audit.py EPISODE_CSV OUT_DIR
Reads the 14,000 supplied episode records; writes CSV summaries and audit_a.json.
No parameter is fitted. PARAMS and SCEN are copied from the supplied simulator.
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import norm, t as tdist

SEED = 20261223
ARCH = ['Rule-based', 'Single-agent AI', 'Unsupervised MAS', 'Supervised MAS', 'Proposed goal-aware']
KEYS = ['sens', 'fpr', 'delay', 'recovery', 'downtime', 'unsafe', 'overhead', 'base']
PARAMS = {
    'Rule-based':          (.22, .035, 75, 70, .82, .25, .02, .73),
    'Single-agent AI':     (.40, .055, 61, 56, .72, .20, .045, .66),
    'Unsupervised MAS':    (.50, .075, 55, 49, .64, .23, .078, .56),
    'Supervised MAS':      (.80, .045, 34, 32, .45, .14, .102, .43),
    'Proposed goal-aware': (.88, .028, 25, 20, .27, .10, .124, .29)}
SCEN = {'Nominal': (0., 1.), 'Objective conflict': (.85, .98), 'Stale context': (.80, .95),
        'Reward bias': (.82, .92), 'Communication delay': (.76, .90), 'Policy update': (.78, .94),
        'Safety conflict': (.90, 1.02)}
DRIFT = [s for s in SCEN if s != 'Nominal']
SHORT = {'Goal_Deviation_Score': 'deviation', 'Recovery_Time_sim_units': 'recovery',
         'Downtime_Proxy': 'downtime', 'Unsafe_Action_Proxy': 'unsafe'}


def clipmean(m, s, lo, hi):
    """Exact mean of a normal(m, s) variable clipped to [lo, hi]."""
    a, b = (lo - m) / s, (hi - m) / s
    return lo * norm.cdf(a) + hi * norm.sf(b) + m * (norm.cdf(b) - norm.cdf(a)) - s * (norm.pdf(b) - norm.pdf(a))


def expected(p, scen):
    """Closed-form cell means implied by the simulator; p is a dict of scalars or arrays."""
    v, f = SCEN[scen]
    s = np.clip(p['sens'] * f, .02, .99)
    pd_ = s if scen != 'Nominal' else p['fpr']
    r1 = clipmean(p['recovery'] * (1 + .22 * v), p['recovery'] * .20, 1, 1e6)
    r0 = clipmean(p['recovery'] * 2, p['recovery'] * .35, 1, 1e6)
    return dict(detect=pd_, recovery=pd_ * r1 + (1 - pd_) * r0,
                deviation=clipmean(p['base'] + v * .16 * (1 - p['sens']), .075, 0, 1),
                downtime=clipmean(p['downtime'] + v * .18 * (1 - p['sens']), .09, 0, 1.5),
                unsafe=clipmean(p['unsafe'] + v * .12 * (1 - p['sens']), .045, 0, 1))


def wilson(k, n, z=1.959964):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def simulate(params, n, rng):
    """Re-implementation of the supplied generator (vectorised), used for the null control."""
    out = []
    for a in ARCH:
        p = dict(zip(KEYS, params[a]))
        for sc, (v, f) in SCEN.items():
            s = np.clip(p['sens'] * f, .02, .99)
            det = rng.random(n) < (s if v > 0 else p['fpr'])
            r1 = np.maximum(1, rng.normal(p['recovery'] * (1 + .22 * v), p['recovery'] * .2, n))
            r0 = np.maximum(1, rng.normal(p['recovery'] * 2, p['recovery'] * .35, n))
            out.append(pd.DataFrame(dict(
                Architecture=a, Scenario=sc, Detected=det.astype(int),
                deviation=np.clip(rng.normal(p['base'] + v * .16 * (1 - p['sens']), .075, n), 0, 1),
                recovery=np.where(det, r1, r0),
                downtime=np.clip(rng.normal(p['downtime'] + v * .18 * (1 - p['sens']), .09, n), 0, 1.5),
                unsafe=np.clip(rng.normal(p['unsafe'] + v * .12 * (1 - p['sens']), .045, n), 0, 1))))
    return pd.concat(out, ignore_index=True)


def main(csv, out):
    os.makedirs(out, exist_ok=True)
    df = pd.read_csv(csv).rename(columns=SHORT); J = {}
    assert len(df) == 14000
    d = df[df.Scenario != 'Nominal']; nom = df[df.Scenario == 'Nominal']
    # A1 summaries: drift episodes for recall and outcomes, nominal episodes for false alarms
    rows = []
    for a in ARCH:
        g, m = d[d.Architecture == a], nom[nom.Architecture == a]
        k, n, fp, nn = g.Detected.sum(), len(g), m.Detected.sum(), len(m)
        r = dict(Architecture=a, TP=k, FN=n - k, FP=fp, TN=nn - fp, recall=k / n, recall_lo=wilson(k, n)[0],
                 recall_hi=wilson(k, n)[1], far=fp / nn, far_lo=wilson(fp, nn)[0], far_hi=wilson(fp, nn)[1])
        dl = g.Detection_Delay_sim_units.dropna()
        for c, x in [('delay', dl)] + [(c, g[c]) for c in SHORT.values()]:
            h = tdist.ppf(.975, len(x) - 1) * x.std() / np.sqrt(len(x))
            r |= {c + '_mean': x.mean(), c + '_sd': x.std(), c + '_lo': x.mean() - h, c + '_hi': x.mean() + h}
        r['recovery_nominal_mean'] = m.recovery.mean()
        rows.append(r)
    S = pd.DataFrame(rows); S.to_csv(f'{out}/a_architecture_summary.csv', index=False)
    c = d.groupby(['Architecture', 'Scenario']).Detected.agg(['sum', 'count']).reset_index()
    c['recall'] = c['sum'] / c['count']; c['lo'], c['hi'] = wilson(c['sum'], c['count'])
    c.to_csv(f'{out}/a_recall_by_scenario.csv', index=False)
    # A2 closed-form expectation against simulated cell mean
    rows = []
    for a in ARCH:
        p = dict(zip(KEYS, PARAMS[a]))
        for sc in SCEN:
            e = expected(p, sc); g = df[(df.Architecture == a) & (df.Scenario == sc)]
            for o in e:
                x = g['Detected' if o == 'detect' else o]
                rows.append((a, sc, o, float(e[o]), x.mean(), x.std() / np.sqrt(len(x))))
    P = pd.DataFrame(rows, columns=['Architecture', 'Scenario', 'outcome', 'expected', 'simulated', 'mcse'])
    P['z'] = (P.simulated - P.expected) / P.mcse
    P.to_csv(f'{out}/a_closed_form_parity.csv', index=False)
    J['parity'] = {o: dict(r2=float(np.corrcoef(g.expected, g.simulated)[0, 1] ** 2),
                          max_abs_diff=float((g.simulated - g.expected).abs().max()),
                          share_within_1p96=float((g.z.abs() < 1.96).mean())) for o, g in P.groupby('outcome')}
    # A3 is any outcome linked to detection inside a cell?
    J['within_cell_corr_with_detection'] = {}
    for o in SHORT.values():
        z = d.copy()
        for v in ('Detected', o):
            z[v] = z[v] - z.groupby(['Architecture', 'Scenario'])[v].transform('mean')
        J['within_cell_corr_with_detection'][o] = float(np.corrcoef(z.Detected, z[o])[0, 1])
    J['eta2_architecture'] = {o: float(d.groupby('Architecture')[o].transform('mean').var() / d[o].var()) for o in SHORT.values()}
    # A4 null control: identical parameters for all five labels
    null = simulate({a: PARAMS['Supervised MAS'] for a in ARCH}, 400, np.random.default_rng(SEED + 1))
    N = null[null.Scenario != 'Nominal'].groupby('Architecture')[['Detected', *SHORT.values()]].agg(['mean', 'sem']).loc[ARCH]
    N.columns = ['_'.join(x) for x in N.columns]; N.to_csv(f'{out}/a_null_control.csv')
    # A5 rank robustness under independent proportional uncertainty in every parameter
    rng = np.random.default_rng(SEED + 2); nd = 20000; rows = []
    for u in np.arange(0, .61, .05):
        E = {o: [] for o in ['detect', *SHORT.values()]}
        for a in ARCH:
            p = {k: v * (1 + u * rng.uniform(-1, 1, nd)) for k, v in zip(KEYS, PARAMS[a])}
            p['sens'] = np.clip(p['sens'], 0, .99)
            e = [expected(p, sc) for sc in DRIFT]
            for o in E: E[o].append(np.mean([x[o] for x in e], axis=0))
        for o, x in E.items():
            x = np.array(x); best = (x.argmax(0) if o == 'detect' else x.argmin(0)) == 4
            rows.append((round(u, 2), o, best.mean()))
    R = pd.DataFrame(rows, columns=['half_width', 'outcome', 'p_first']); R.to_csv(f'{out}/a_rank_robustness.csv', index=False)
    # A6 break-even price of overhead, proposed against supervised MAS
    s = S.set_index('Architecture'); q, b = s.loc['Proposed goal-aware'], s.loc['Supervised MAS']
    J['breakeven_overhead_price_downtime'] = float((b.downtime_mean - q.downtime_mean) / (.124 - .102))
    J['clip_share_deviation_rule_based'] = float((d[d.Architecture == 'Rule-based'].deviation == 1).mean())
    json.dump(J, open(f'{out}/audit_a.json', 'w'), indent=1)
    print(S.T.to_string()); print(json.dumps(J, indent=1)); print(N.to_string()); print(R.pivot(index='half_width', columns='outcome', values='p_first').to_string())


if __name__ == '__main__':
    main(*sys.argv[1:3])
