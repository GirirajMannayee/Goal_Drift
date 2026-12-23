"""Draw Figures 1-8 and S1 (180 mm wide, >= 8 pt) from the CSV files in derived/.

Usage: python make_figures.py EPISODE_CSV DERIVED_DIR FIG_DIR
"""
import os, sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.ticker import AutoMinorLocator
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study_a_benchmark_audit as A, study_b_trace_monitor as B

W = 180 / 25.4
plt.rcParams.update({
    'font.family': ['Liberation Sans', 'Arial', 'DejaVu Sans'], 'font.size': 9, 'axes.labelsize': 9.5, 'xtick.labelsize': 8.5,
    'ytick.labelsize': 8.5, 'legend.fontsize': 8.5, 'axes.linewidth': 1.3, 'lines.linewidth': 2, 'lines.markersize': 5.5,
    'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True, 'xtick.major.width': 1.2,
    'ytick.major.width': 1.2, 'xtick.major.size': 4.5, 'ytick.major.size': 4.5, 'xtick.minor.size': 2.5, 'ytick.minor.size': 2.5,
    'xtick.minor.width': 1, 'ytick.minor.width': 1, 'legend.frameon': False, 'mathtext.fontset': 'custom', 'mathtext.rm': 'Liberation Sans',
    'mathtext.it': 'Liberation Sans:italic', 'mathtext.bf': 'Liberation Sans:bold', 'figure.constrained_layout.use': True, 'savefig.dpi': 400})
AC = dict(zip(A.ARCH, ['#4D4D4D', '#C98A00', '#7B4FA3', '#1F77B4', '#C8102E']))
AM = dict(zip(A.ARCH, 'sD^vo'))
AL = dict(zip(A.ARCH, ['Rule-\nbased', 'Single-\nagent', 'Unsup.\nMAS', 'Superv.\nMAS', 'Goal-\naware']))
MC = dict(zip(B.MON, ['#6B6B6B', '#6B6B6B', '#1F77B4', '#C8102E', '#C98A00', '#00796B']))
MS = dict(zip(B.MON, ['--', '-', '--', '-', '-', '-'])); MM = dict(zip(B.MON, 'sD^ov*'))
FIGS = {}


def letter(ax, s, dx=-.16, dy=1.03): ax.text(dx, dy, f'({s})', transform=ax.transAxes, fontweight='bold', fontsize=11, va='bottom', ha='left')


def minor(ax, x=True, y=True):
    if x: ax.xaxis.set_minor_locator(AutoMinorLocator(2))
    if y: ax.yaxis.set_minor_locator(AutoMinorLocator(2))


def fig1():
    f = plt.figure(figsize=(W, 5.75), constrained_layout=False); ax = f.add_axes([0, 0, 1, 1]); ax.set(xlim=(0, 100), ylim=(0, 82)); ax.axis('off')
    def box(x, y, w, h, s, fc='white', ec='#333333', ls='-', fs=8.5, bold=False, lw=1.5):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=1', fc=fc, ec=ec, ls=ls, lw=lw))
        ax.text(x + w / 2, y + h / 2, s, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal', linespacing=1.25)
    def arr(p, q, c='#333333', ls='-', cs='arc3'):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=12, lw=2, color=c, ls=ls, connectionstyle=cs, shrinkA=0, shrinkB=0))
    red, blue, grey = '#FBE3E6', '#E1EEF8', '#F2F2F2'
    ax.text(1, 79, '(A)', fontweight='bold', fontsize=11); ax.text(6, 79, 'Supervisory loop around the specialist agents', fontsize=9.5)
    box(2, 68, 19, 8.5, 'Plant goals and policy\n(human owner)', grey, ls='--')
    box(2, 55, 19, 8.5, 'Versioned goal\ncontract $G$', 'white', ls='--')
    x0 = 25
    ax.add_patch(FancyBboxPatch((x0, 53), 49, 24, boxstyle='round,pad=0,rounding_size=1.2', fc='#FFFDFD', ec='#C8102E', lw=2))
    ax.text(x0 + 24.5, 74.6, 'Goal Alignment and Drift Management Module', ha='center', va='center', fontsize=9, fontweight='bold', color='#A00D25')
    box(27, 64.5, 13, 7.5, 'Channel\ndeviations $d_i(t)$', red); box(43, 64.5, 13, 7.5, 'Composite and\nEWMA score', red); box(59, 64.5, 13, 7.5, 'Calibrated\nthreshold $h$', red)
    box(27, 54.7, 13, 6.8, 'Recovery\nverification', 'white', ls='--'); box(43, 54.7, 13, 6.8, 'Correction\nafter latency $L$', red); box(59, 54.7, 13, 6.8, 'Severity and\nescalation', 'white', ls='--')
    arr((40, 68.2), (43, 68.2)); arr((56, 68.2), (59, 68.2)); arr((65.5, 64.5), (65.5, 61.5)); arr((59, 58.1), (56, 58.1)); arr((43, 58.1), (40, 58.1))
    box(79, 64.5, 19, 8.5, 'Human approval of\nconsequential actions', grey, ls='--'); arr((74, 68.7), (79, 68.7))
    arr((11.5, 68), (11.5, 63.5)); arr((21, 59.2), (25, 59.2))
    names = ['Machine\nhealth', 'Fault\ndiagnosis', 'Failure\nprognosis', 'Maintenance\nplanning', 'Production\ncoordination', 'Spares and\nresources', 'Safety and\ncompliance']
    for i, n in enumerate(names): box(2 + i * 11.05, 41, 10, 7.5, n, blue, ls='--', fs=8)
    ax.text(2, 38.6, 'Specialist agents: proposals, actions, tool calls and messages', fontsize=8.5, va='center')
    arr((33.5, 48.5), (33.5, 53)); arr((49.5, 53), (49.5, 48.5)); ax.text(34.5, 50.7, 'observe', fontsize=8.5, va='center'); ax.text(50.5, 50.7, 'correct', fontsize=8.5, va='center')
    box(81, 41, 17, 7.5, 'Independent runtime\nassurance and PLC', grey, ls='--'); arr((78.3, 44.7), (81, 44.7)); arr((88.5, 64.5), (88.5, 48.5))
    ax.plot([2, 7], [35, 35], color='#333333', lw=1.5); ax.text(8, 35, 'computed in Study B', va='center', fontsize=8.5)
    ax.plot([31, 36], [35, 35], color='#333333', lw=1.5, ls='--'); ax.text(37, 35, 'specified, not simulated', va='center', fontsize=8.5)
    ax.plot([1, 99], [32, 32], color='#AAAAAA', lw=1)
    ax.text(1, 28.6, '(B)', fontweight='bold', fontsize=11); ax.text(6, 28.6, 'What enters each study and what comes out', fontsize=9.5)
    for y, t, bx in [(16.5, 'Study A', ['Declared for each\narchitecture: recall, delay,\noutcome levels', '14,000 episode\nrecords', 'Audit: closed form,\nnull control,\nrank robustness', 'Finding: ranking\nrestates the inputs']),
                    (3, 'Study B', ['Declared for all monitors:\nnoise, drift shape,\nfalse-alarm target', 'Identical traces scored\nby eight monitors', 'Tests: drift size, tuning,\nrandom patterns, noise,\ncalibration, correction', 'Finding: recall, delay\nand exposure are\ncomputed'])]:
        ax.text(1, y + 4.8, t, fontweight='bold', fontsize=9, va='center')
        for i, (s, x, w) in enumerate(zip(bx, [11, 35.5, 56.5, 81], [21.5, 18, 21.5, 17.5])):
            box(x, y, w, 9.8, s, grey if i == 0 else 'white', fs=8.3)
            if i: arr((x - 3, y + 4.9), (x, y + 4.9))
    return f


def fig2():
    rng = np.random.default_rng([B.SEED, 0]); cal = B.stats(np.clip(B.noise(rng, B.NCAL), 0, 1)); H = {m: np.quantile(s.max(0), .95) for m, s in cal.items()}
    rng.standard_normal(1); z = B.noise(np.random.default_rng([B.SEED, 99]), 6); tau = np.full(6, 80); sh = B.shift(tau, B.GREF)
    e = 0; d = np.clip(z + sh, 0, 1); S = B.stats(d); cs = sh.mean(-1); m3, m2 = B.MON[3], B.MON[2]
    k3 = np.argmax((S[m3][:, e] > H[m3]) & (np.arange(B.T) >= 80)); t = np.arange(B.T)
    f, ax = plt.subplots(3, 1, figsize=(W, 5.7), sharex=True, height_ratios=[1.15, 1, .8])
    for i, (n, c, ls) in enumerate(zip(['Objective', 'Priority', 'Constraint', 'Coordination'], ['#C8102E', '#1F77B4', '#8A8A8A', '#C98A00'], ['-', '-', '-', '-'])):
        ax[0].plot(t, d[:, e, i], color=c, lw=1.1, label=n)
    ax[0].set(ylabel='Channel deviation $d_i(t)$', ylim=(-.02, .5)); ax[0].legend(ncols=4, loc='upper left')
    ax[1].plot(t, S[m2][:, e], color='#1F77B4', lw=1, label='Composite $D(t)$'); ax[1].axhline(H[m2], color='#1F77B4', ls='--', lw=1.6, label='Threshold for $D(t)$')
    ax[1].plot(t, S[m3][:, e], color='#C8102E', lw=2.4, label='EWMA $S(t)$'); ax[1].axhline(H[m3], color='#C8102E', ls='--', lw=1.6, label='Threshold for $S(t)$')
    ax[1].plot(k3, S[m3][k3, e], 'o', ms=9, mfc='none', mec='k', mew=1.8); ax[1].annotate('EWMA alarm', (k3, S[m3][k3, e]), (k3 + 9, .03), arrowprops=dict(arrowstyle='-', lw=1.2, shrinkB=5), fontsize=8.5)
    ax[1].set(ylabel='Monitor statistic', ylim=(0, .37)); ax[1].legend(ncols=4, loc='upper left', columnspacing=1.2, handlelength=1.8)
    r = cs[:, e] * np.where(t > k3 + B.RESP, B.DECAY ** np.clip(t - k3 - B.RESP, 0, None), 1)
    ax[2].plot(t, cs[:, e], color='#6B6B6B', ls='--', label='Without correction'); ax[2].fill_between(t, 0, r, color='#C8102E', alpha=.18, lw=0); ax[2].plot(t, r, color='#C8102E', label='With correction after the alarm')
    ax[2].set(ylabel='Added deviation', xlabel='Decision step $t$', ylim=(0, .055), xlim=(0, 199)); ax[2].legend(loc='upper left')
    for a, s in zip(ax, 'ABC'):
        a.axvline(80, ymax=.8 if s in 'AB' else 1, color='k', lw=1.2, ls=':'); letter(a, s, -.1, .98); minor(a)
    ax[2].text(78, .006, 'drift onset', ha='right', fontsize=8.5)
    fig2.info = dict(alarm_step=int(k3), first_memoryless=int(np.argmax(S[m2][:, e] > H[m2])) if (S[m2][:, e] > H[m2]).any() else None, h_ewma=float(H[m3]), h_comp=float(H[m2]))
    return f


def fig3(df):
    d = df[df.Scenario != 'Nominal']; f, ax = plt.subplots(2, 2, figsize=(W, 5.5))
    for a, (c, l), s in zip(ax.flat, [('deviation', 'Goal-deviation score'), ('recovery', 'Recovery time (simulation units)'), ('downtime', 'Downtime proxy (normalized)'), ('unsafe', 'Unsafe-action proxy (normalized)')], 'ABCD'):
        for i, n in enumerate(A.ARCH):
            x = d.loc[d.Architecture == n, c].values
            v = a.violinplot(x, [i], widths=.86, showextrema=False)
            for b in v['bodies']: b.set(facecolor=AC[n], alpha=.3, edgecolor=AC[n], linewidth=1.2)
            a.boxplot(x, positions=[i], widths=.2, showfliers=False, patch_artist=True, boxprops=dict(fc='white', ec=AC[n], lw=1.5), medianprops=dict(color=AC[n], lw=2), whiskerprops=dict(color=AC[n], lw=1.3), capprops=dict(color=AC[n], lw=1.3))
            a.plot(i, x.mean(), 'D', ms=4.5, mfc=AC[n], mec='k', mew=.8)
        a.set(xticks=range(5), ylabel=l, xlim=(-.6, 4.6)); a.set_xticklabels([AL[n] for n in A.ARCH]); a.tick_params(axis='x', length=0); a.set_ylim(0, None); minor(a, x=False); letter(a, s)
    return f


def heat(ax, M, rows, cols, lab, f, cmap='YlGnBu', cb=True):
    im = ax.imshow(M, cmap=cmap, vmin=0, vmax=1, aspect='auto')
    for i in range(M.shape[0]):
        for j in range(M.shape[1]): ax.text(j, i, f'{M[i, j]:.2f}', ha='center', va='center', fontsize=9, color='white' if M[i, j] > .55 else 'black')
    ax.set_xticks(range(len(cols)), cols); ax.set_yticks(range(len(rows)), rows); ax.tick_params(length=0)
    ax.set_xticks(np.arange(.5, len(cols) - 1), minor=True); ax.set_yticks(np.arange(.5, len(rows) - 1), minor=True); ax.grid(which='minor', color='white', lw=1.6); ax.tick_params(which='minor', length=0)
    c = f.colorbar(im, ax=ax, pad=.02, aspect=22); c.set_label(lab); c.outline.set_linewidth(1.1)


def fig4(D):
    c = pd.read_csv(f'{D}/a_recall_by_scenario.csv').pivot(index='Architecture', columns='Scenario', values='recall').loc[A.ARCH, A.DRIFT]; S = pd.read_csv(f'{D}/a_architecture_summary.csv')
    f, ax = plt.subplots(1, 2, figsize=(W, 3.1), width_ratios=[2.25, 1])
    heat(ax[0], c.values, ['Rule-based', 'Single-agent', 'Unsup. MAS', 'Superv. MAS', 'Goal-aware'], ['Objective\nconflict', 'Stale\ncontext', 'Reward\nbias', 'Comm.\ndelay', 'Policy\nupdate', 'Safety\nconflict'], 'Detection recall', f)
    for i, r in S.iterrows():
        ax[1].errorbar(r.far, i, xerr=[[r.far - r.far_lo], [r.far_hi - r.far]], fmt=AM[r.Architecture], color=AC[r.Architecture], capsize=4, ms=7, elinewidth=2, capthick=1.6)
        ax[1].plot(A.PARAMS[r.Architecture][1], i + .27, '|', color='k', ms=9, mew=2)
    ax[1].plot([], [], '|', color='k', ms=9, mew=2, label='Declared input'); ax[1].set(ylim=(4.6, -.95), xlim=(0, .115), xlabel='False-alarm rate, nominal', yticks=range(5)); ax[1].set_yticklabels([]); ax[1].legend(loc='upper right', handletextpad=.2); minor(ax[1], y=False)
    letter(ax[0], 'A', -.2, 1.02); letter(ax[1], 'B', -.12, 1.02); return f


def fig5(df, D):
    f, ax = plt.subplots(2, 2, figsize=(W, 5.9)); a, b, c, d = ax.flat
    P = pd.read_csv(f'{D}/a_closed_form_parity.csv'); lab = dict(detect='Detection rate', deviation='Goal deviation', recovery='Recovery / 150', downtime='Downtime', unsafe='Unsafe action')
    a.plot([0, 1.02], [0, 1.02], color='#8A8A8A', lw=1.5, ls='--')
    for (o, l), m, col in zip(lab.items(), 'os^Dv', ['#C8102E', '#1F77B4', '#4D4D4D', '#C98A00', '#00796B']):
        q = P[P.outcome == o]; k = 150 if o == 'recovery' else 1; a.plot(q.expected / k, q.simulated / k, m, mfc='none', mec=col, mew=1.5, ms=5.5, label=l)
    a.set(xlabel='Closed-form expectation from inputs', ylabel='Simulated cell mean', xlim=(0, 1.02), ylim=(0, 1.02)); a.legend(loc='upper left', handletextpad=.2, labelspacing=.25); minor(a)
    S = pd.read_csv(f'{D}/a_architecture_summary.csv').set_index('Architecture'); N = pd.read_csv(f'{D}/a_null_control.csv').set_index('Architecture')
    b.plot(range(5), S.deviation_mean[A.ARCH], 'o-', color='#C8102E', label='Declared parameters'); b.errorbar(range(5), N.deviation_mean[A.ARCH], 1.96 * N.deviation_sem[A.ARCH], fmt='s--', color='#4D4D4D', capsize=4, label='Null control: equal parameters')
    b.set(xticks=range(5), ylabel='Mean goal deviation', ylim=(0, 1.12), xlim=(-.4, 4.4)); b.set_xticklabels([AL[n] for n in A.ARCH]); b.legend(loc='upper right'); minor(b, x=False)
    R = pd.read_csv(f'{D}/a_rank_robustness.csv')
    for o, m, col, ls in zip(['downtime', 'recovery', 'deviation', 'unsafe', 'detect'], 'D^sv' + 'o', ['#C98A00', '#4D4D4D', '#1F77B4', '#00796B', '#C8102E'], ['-', '-.', '-', '--', '-']):
        q = R[R.outcome == o]; c.plot(100 * q.half_width, q.p_first, m, ls=ls, color=col, ms=5, label=dict(detect='Recall', **{k: v for k, v in lab.items() if k not in ('detect', 'recovery')}, recovery='Recovery')[o])
    c.axhline(.2, color='#8A8A8A', lw=1.4, ls=':'); c.text(1, .215, 'chance (1 of 5)', fontsize=8.5, va='bottom'); c.set(xlabel='Independent parameter uncertainty (±%)', ylabel='P(goal-aware ranked first)', ylim=(0, 1.05), xlim=(-1, 61)); c.legend(loc='lower left', bbox_to_anchor=(0, .27), labelspacing=.2); minor(c)
    x = df[df.Scenario != 'Nominal']
    for i, n in enumerate(A.ARCH):
        for k, (det, mk) in enumerate([(1, 'o'), (0, 's')]):
            y = x[(x.Architecture == n) & (x.Detected == det)].deviation; d.errorbar(i + (k - .5) * .3, y.mean(), 1.96 * y.std() / len(y) ** .5, fmt=mk, color=AC[n], mfc=AC[n] if det else 'white', mew=1.8, ms=7, capsize=4)
    d.plot([], [], 'o', color='k', ms=7, label='Drift detected'); d.plot([], [], 's', mec='k', mfc='white', mew=1.8, ms=7, label='Drift missed')
    d.set(xticks=range(5), ylabel='Mean goal deviation', ylim=(0, 1.0), xlim=(-.5, 4.5)); d.set_xticklabels([AL[n] for n in A.ARCH]); d.legend(loc='lower left'); minor(d, x=False)
    for q, s in zip(ax.flat, 'ABCD'): letter(q, s)
    return f


def fig6(D):
    G = pd.read_csv(f'{D}/b_summary.csv'); G = G[(G.set == 'drift') & (G.scenario == 'all')]; Q = pd.read_csv(f'{D}/b_robustness_per_run.csv')
    f, ax = plt.subplots(2, 2, figsize=(W, 6.2)); hs = []
    for a, (m, l) in zip(ax.flat, [('recall', 'Recall within 100 steps'), ('delay', 'Mean delay, missed = 100 (steps)'), ('exposure', 'Residual exposure (fraction)')]):
        for n in B.MON:
            q = G[(G.metric == m) & (G.monitor == n)]; h = a.errorbar(q.gain, q['mean'], q.ci95_half, marker=MM[n], ls=MS[n], color=MC[n], mfc='white' if MS[n] == '--' else MC[n], mew=1.4, ms=8 if MM[n] == '*' else 5.5, label=n, capsize=2)
            if m == 'recall': hs.append(h)
        a.axvline(B.GREF, color='#8A8A8A', ls=':', lw=1.5); a.set(xlabel='Drift gain $g$', ylabel=l, xlim=(-.008, .308)); minor(a)
    ax[0, 0].set_ylim(0, 1.04); ax[0, 1].set_ylim(0, 104); ax[1, 0].set_ylim(0, 1.04)
    a = ax[1, 1]; q = Q[(Q.analysis == 'roc') & (Q.gain == B.GREF)].groupby(['monitor', 'x']).value.mean()
    for n in B.MON: a.plot(q[n].index, q[n].values, marker=MM[n], ls=MS[n], color=MC[n], mfc='white' if MS[n] == '--' else MC[n], mew=1.4, ms=8 if MM[n] == '*' else 5.5)
    a.plot(.028, .88 * np.mean([A.SCEN[s][1] for s in A.DRIFT]), 'P', ms=11, mfc='white', mec='k', mew=1.8); a.annotate('rate assumed\nin Study A', (.028, .8375), (.05, .72), arrowprops=dict(arrowstyle='-', lw=1.2, shrinkB=6), fontsize=8.5, va='center', ha='left')
    a.set_xscale('log'); a.set(xlabel='Episode false-alarm target', ylabel='Recall at $g$ = 0.10', ylim=(0, 1.04), xlim=(.0085, .6), xticks=[.01, .02, .05, .1, .2, .5]); a.set_xticklabels(['0.01', '0.02', '0.05', '0.1', '0.2', '0.5']); a.xaxis.set_minor_formatter(plt.NullFormatter()); minor(a, x=False)
    f.legend(hs, B.MON, loc='outside lower center', ncols=3, columnspacing=1.6)
    for q_, s in zip(ax.flat, 'ABCD'): letter(q_, s)
    return f


def fig7(D):
    G = pd.read_csv(f'{D}/b_summary.csv'); M = G[(G.set == 'drift') & (G.gain == B.GREF) & (G.metric == 'recall') & (G.scenario != 'all')].pivot(index='scenario', columns='monitor', values='mean').loc[list(B.SCEN), B.MON]
    f, ax = plt.subplots(figsize=(W, 3.3)); heat(ax, M.values, [f'{s}' for s in B.SCEN], ['Objective,\nmemoryless', 'Objective,\nEWMA', 'Composite,\nmemoryless', 'Composite,\nEWMA', 'Composite,\nCUSUM', 'Max. channel,\nEWMA'], 'Recall at $g$ = 0.10', f); return f


def fig8(D):
    Q = pd.read_csv(f'{D}/b_robustness_per_run.csv'); f, ax = plt.subplots(2, 2, figsize=(W, 5.9)); a, b, c, d = ax.flat
    ms = lambda q: q.groupby('x').value.apply(B.ci).apply(pd.Series)
    for g, col, m, ls in [(.05, '#6B6B6B', 's', '--'), (.10, '#C8102E', 'o', '-'), (.20, '#1F77B4', '^', '-.')]:
        q = ms(Q[(Q.analysis == 'lambda') & (Q.gain == g)]); a.errorbar(q.index, q[0], q[1], marker=m, ls=ls, color=col, capsize=2, label=f'$g$ = {g:.2f}')
    a.axvline(B.LAM, color='#8A8A8A', ls=':', lw=1.5); a.set(xlabel='EWMA constant λ', ylabel='Recall, composite EWMA', ylim=(0, 1.04), xlim=(0, 1.04)); a.legend(loc='upper right', bbox_to_anchor=(1, .82)); minor(a)
    for n in (B.MON[2], B.MON[3], B.MON[4]):
        q = ms(Q[(Q.analysis == 'phi_false_alarm') & (Q.monitor == n)]); b.errorbar(q.index, q[0], q[1], marker=MM[n], ls=MS[n], color=MC[n], mfc='white' if MS[n] == '--' else MC[n], mew=1.4, capsize=2, label=n.replace(' (GADMM)', ''))
    b.axhline(.05, color='#8A8A8A', ls=':', lw=1.5); b.text(.01, .075, 'target 0.05', fontsize=8.5); b.set(xlabel='True lag-1 autocorrelation φ (calibrated at 0.30)', ylabel='Realized false-alarm probability', ylim=(0, .8), xlim=(-.02, .78)); b.legend(loc='upper left'); minor(b)
    q = Q[Q.analysis == 'ncal_false_alarm'].groupby('x').value.quantile([.05, .25, .5, .75, .95]).unstack(); x = np.arange(len(q))
    c.fill_between(x, q[.05], q[.95], color='#C8102E', alpha=.15, lw=0, label='5th to 95th percentile'); c.fill_between(x, q[.25], q[.75], color='#C8102E', alpha=.35, lw=0, label='Interquartile range'); c.plot(x, q[.5], 'o-', color='#C8102E', label='Median')
    c.axhline(.05, color='#8A8A8A', ls=':', lw=1.5); c.set(xticks=x, xlabel='Nominal episodes used for calibration', ylabel='Realized false-alarm probability', ylim=(0, .23)); c.set_xticklabels([int(i) for i in q.index]); c.legend(loc='upper right'); minor(c, x=False)
    q = Q[Q.analysis == 'weights']; d.plot(q.x, q.value, 'o', mfc='none', mec='#1F77B4', mew=1.2, ms=5, label='Random policy weights')
    e = Q[(Q.analysis == 'lambda') & (Q.gain == .1) & (Q.x == .2)].value.mean(); d.plot(.25, e, 'D', color='#C8102E', mec='k', ms=8, label='Equal weights'); d.set(xlabel='Largest channel weight', ylabel='Recall, composite EWMA', ylim=(0, 1.04), xlim=(.2, 1.02)); d.legend(loc='upper right'); minor(d)
    for q_, s in zip(ax.flat, 'ABCD'): letter(q_, s)
    return f


def fig_general(D):
    C = pd.read_csv(f'{D}/c_per_run.csv'); f, ax = plt.subplots(2, 2, figsize=(W, 6.0)); a, b, c, d = ax.flat; K = ['Composite, memoryless', 'Composite, EWMA (GADMM)', 'Composite, CUSUM', 'Maximum channel, EWMA', 'Multivariate EWMA', 'Combined rule']
    x = np.linspace(.8, 4.2, 50); a.plot(x, x / np.sqrt(4 * (1 + 3 * B.RHO)), color='#1F77B4', label='Equation 10'); q = C[(C.analysis == 'ratio') & (C.monitor == 'simulated')]; g = q.assign(x=q.x.astype(float)).groupby('x').value.apply(B.ci).apply(pd.Series)
    a.errorbar(g.index, g[0], g[1], fmt='o', color='#C8102E', ms=7, capsize=3, label='Simulation'); a.axhline(1, color='#8A8A8A', ls=':', lw=1.5); a.text(.95, 1.03, 'averaging helps', fontsize=8.5, va='bottom'); a.text(.95, .97, 'averaging dilutes', fontsize=8.5, va='top')
    a.set(xlabel='Affected channels $m$ (of 4)', ylabel='Relative standardized shift $R$', xticks=[1, 2, 3, 4], xlim=(.8, 4.2), ylim=(0, 1.8)); a.legend(loc='lower right'); minor(a, x=False)
    q = C[C.analysis.str.startswith('random') & (C.metric == 'delay')]; q = q.assign(x=q.x.astype(float)).pivot_table(index=['run', 'analysis', 'x'], columns='monitor', values='value').reset_index()
    b.plot(q.x, q[K[1]] - q[K[3]], 'o', mfc='none', mec='#C8102E', mew=1.3, ms=5, label='Composite EWMA'); b.plot(q.x, q[K[5]] - q[K[3]], 's', mfc='none', mec='#1F77B4', mew=1.3, ms=4.5, label='Combined rule'); b.axhline(0, color='#333333', lw=1.3); b.axvline(2.53, color='#8A8A8A', ls=':', lw=1.5); b.text(2.58, 42, 'break-even\n2.53', fontsize=8.5, va='top')
    b.set(xlabel='Sum of loadings (largest = 1)', ylabel='Extra delay vs. max. channel (steps)', xlim=(.9, 3.6), ylim=(-12, 64)); b.legend(loc='upper right'); minor(b)
    fam = ['Gaussian', 'Heavy-tailed', 'Bursts']; cols = ['#6B6B6B', '#C8102E', '#C98A00', '#00796B', '#7B4FA3', '#1F77B4']
    for i, (k, col, m) in enumerate(zip(K, cols, '^ov*Ds')):
        g = C[(C.analysis == 'family') & (C.metric == 'false_alarm') & (C.monitor == k)].groupby('x').value.apply(B.ci).apply(pd.Series).loc[fam]
        c.errorbar(np.arange(3) + (i - 2.5) * .12, g[0], g[1], fmt=m, color=col, mfc='white' if i == 0 else col, mew=1.4, ms=8 if m == '*' else 6, capsize=2, label=['Memoryless', 'Composite EWMA', 'CUSUM', 'Max. channel', 'Multivariate', 'Combined'][i])
    c.axhline(.05, color='#8A8A8A', ls=':', lw=1.5); c.set(xticks=range(3), ylabel='Realized false-alarm probability', ylim=(0, .62), xlim=(-.5, 2.5), xlabel='Noise family'); c.set_xticklabels(fam); c.legend(loc='upper left', ncols=2, columnspacing=.8, handletextpad=.2, labelspacing=.25); minor(c, x=False)
    for k, col, m in ((K[1], '#C8102E', 'o'), (K[3], '#00796B', '*')):
        for me, ls in (('uncorrected', '--'), ('corrected', '-')):
            q = C[(C.analysis == 'correct') & (C.metric == me) & (C.monitor == k)]; g = q.assign(x=q.x.astype(float)).groupby('x').value.apply(B.ci).apply(pd.Series)
            d.errorbar(g.index, g[0], g[1], marker=m, ls=ls, color=col, mfc='white' if ls == '--' else col, mew=1.4, ms=8 if m == '*' else 5.5, capsize=2, label=('Composite EWMA' if k == K[1] else 'Max. channel') + ', ' + me)
    d.axhline(.05, color='#8A8A8A', ls=':', lw=1.5); d.set(xlabel='True lag-1 autocorrelation φ', ylabel='Realized false-alarm probability', ylim=(0, 1.0), xlim=(-.02, .78)); d.legend(loc='upper left'); minor(d)
    for q_, s in zip(ax.flat, 'ABCD'): letter(q_, s)
    return f


def main(csv, D, F):
    os.makedirs(F, exist_ok=True); df = pd.read_csv(csv).rename(columns=A.SHORT)
    for i, f in zip([1, 2, 3, 'S1', 4, 5, 6, 7, 8], [fig1(), fig2(), fig3(df), fig4(D), fig5(df, D), fig6(D), fig7(D), fig_general(D), fig8(D)]):
        p = f'{F}/Figure_{i}.png'; f.savefig(p); FIGS[i] = (f, p)
        Image.open(p).convert('RGB').save(p.replace('.png', '.tif'), compression='tiff_lzw', dpi=(400, 400))
    print(fig2.info)


if __name__ == '__main__':
    main(*sys.argv[1:4])
