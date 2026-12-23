"""Build the Excel workbook of data, live summary formulas, results and native charts.

Usage: python build_workbook.py TABLES_DIR OUT.xlsx
Blue cells are inputs, black cells are formulas or program output. Excel calculates the
formulas when the file is opened.
"""
import sys
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import ScatterChart, BarChart, Reference, Series
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
sys.path.insert(0, str(Path(__file__).resolve().parent))
import study_a_benchmark_audit as A, study_b_trace_monitor as B
from study_c_generality import KIND

DATA = Path(__file__).resolve().parents[1] / 'data/goal_drift_episode_data.csv'
F = 'Arial'; HEAD = PatternFill('solid', fgColor='1F3864'); THIN = Side(style='thin', color='BFBFBF')
COL = ['7F7F7F', '404040', '1F77B4', 'C8102E', 'C98A00', '00796B']


def title(ws, t, note=''):
    ws['A1'] = t; ws['A1'].font = Font(name=F, size=14, bold=True); ws['A2'] = note; ws['A2'].font = Font(name=F, size=9, italic=True, color='595959'); ws.sheet_view.showGridLines = False


def grid(ws, r, head, rows, fmt=None, blue=(), c0=1):
    """Write a header row and body; returns the first and last body row."""
    rows = list(rows)
    for j, h in enumerate(head):
        c = ws.cell(r, c0 + j, h); c.font = Font(name=F, size=10, bold=True, color='FFFFFF'); c.fill = HEAD; c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row):
            c = ws.cell(r + i, c0 + j, None if isinstance(v, float) and v != v else v); c.font = Font(name=F, size=10, color='0000FF' if j in blue else '000000'); c.border = Border(bottom=THIN)
            if fmt and j in fmt and not isinstance(v, str) or (fmt and j in fmt and str(v).startswith('=')): c.number_format = fmt[j]
    return r + 1, r + len(rows)


def widths(ws, w):
    for i, x in enumerate(w, 1): ws.column_dimensions[L(i)].width = x


def style(ch, t, x, y, w=17, h=9.5):
    ch.title, ch.x_axis.title, ch.y_axis.title, ch.width, ch.height = t, x, y, w, h; ch.roundedCorners = False; ch.legend.position = 'b'; ch.legend.overlay = False
    for o in (ch.title, ch.x_axis.title, ch.y_axis.title): o.overlay = False
    ch.x_axis.delete = ch.y_axis.delete = False; return ch


def scatter(ws, src, anchor, t, x, y, r1, r2, xc, cols, colors=COL, ymax=None, xmax=None):
    ch = ScatterChart(); ch.style = 2; ch.scatterStyle = 'lineMarker'
    for k, c in enumerate(cols):
        s = Series(Reference(src, min_col=c, min_row=r1, max_row=r2), Reference(src, min_col=xc, min_row=r1, max_row=r2), title=str(src.cell(r1 - 1, c).value)); s.smooth = False
        s.graphicalProperties.line.solidFill = colors[k]; s.graphicalProperties.line.width = 22000; s.marker.symbol = ['square', 'diamond', 'triangle', 'circle', 'dash', 'star'][k % 6]; s.marker.size = 7; s.marker.graphicalProperties.solidFill = colors[k]; s.marker.graphicalProperties.line.solidFill = colors[k]; ch.series.append(s)
    style(ch, t, x, y); ch.y_axis.scaling.min = 0; ch.x_axis.scaling.min = 0
    if ymax: ch.y_axis.scaling.max = ymax
    if xmax: ch.x_axis.scaling.max = xmax
    ch.y_axis.number_format = '0.0' if (ymax or 2) <= 2 else '0'; ch.x_axis.number_format = '0.00'; ws.add_chart(ch, anchor)


def main(tab, out):
    T = Path(tab); wb = Workbook(); df = pd.read_csv(DATA); rd = lambda n: pd.read_csv(T / f'{n}.csv')
    info = wb.active; info.title = 'README'; title(info, 'Goal-drift monitoring: data and results workbook', 'All data are synthetic. Nothing here was measured in a plant or produced by a running agent.')
    sheets = [('Parameters_A', 'Declared inputs of the five architectures (Study A)'), ('Scenarios', 'Severity, multiplier, channel loadings, onset shape'), ('Episode_Data', '14,000 benchmark episodes'),
              ('A_Summary', 'Recall, false alarms and outcomes; live formulas on Episode_Data'), ('A_Recall_Scenario', 'Recall by architecture and scenario; live formulas'), ('A_Audit', 'Closed-form comparison, null control, rank robustness'),
              ('B_Monitors', 'Study B, part 1: recall, delay and exposure by drift gain'), ('B_Sensitivity', 'Smoothing constant, autocorrelation, calibration size'), ('C_Generality', 'Study B, part 2: tuned rules, noise families, threshold correction'),
              ('Calculator', 'Channel-averaging break-even and threshold correction for your own values'), ('Charts', 'Native Excel charts of the main results'), ('Dictionary', 'Meaning and unit of each data column')]
    a, b = grid(info, 4, ['Sheet', 'Content'], sheets); widths(info, [24, 78])
    for r in range(a, b + 1): info.cell(r, 1).hyperlink = f"#'{info.cell(r, 1).value}'!A1"; info.cell(r, 1).font = Font(name=F, size=10, underline='single', color='0563C1')
    for i, t in enumerate(['Color code: blue = input value; black = formula or program output.', 'Simulation seed: 20261223.', 'Intervals: Wilson for proportions in Study A; 95% t interval over ten independent runs in Study B.', 'Study A ranks the architectures by construction: performance levels are inputs. It is not evidence that one architecture outperforms another.']): info.cell(b + 2 + i, 1, t).font = Font(name=F, size=10)

    ws = wb.create_sheet('Parameters_A'); title(ws, 'Declared architecture parameters (Study A)', 'Analyst assumptions copied from src/goal_drift_monte_carlo_simulator.py; not fitted to plant data.')
    grid(ws, 4, ['Architecture', 'Sensitivity', 'False-alarm probability', 'Detection delay (sim. units)', 'Recovery scale (sim. units)', 'Downtime baseline', 'Unsafe-action baseline', 'Overhead', 'Deviation baseline'], [[k, *v] for k, v in A.PARAMS.items()], blue=range(1, 9)); widths(ws, [24] + [15] * 8)
    ws = wb.create_sheet('Scenarios'); title(ws, 'Scenario settings', 'Severity and multiplier belong to Study A; loadings and onset were added for Study B.')
    grid(ws, 4, ['Scenario', 'Severity', 'Sensitivity multiplier', 'Objective loading', 'Priority loading', 'Constraint loading', 'Coordination loading', 'Onset'], [[s, *v, *(B.SCEN[s][1] if s in B.SCEN else (0,) * 4), B.SCEN[s][2] if s in B.SCEN else 'none'] for s, v in A.SCEN.items()], blue=range(1, 8)); widths(ws, [24] + [14] * 7)

    ed = wb.create_sheet('Episode_Data'); grid(ed, 1, list(df.columns), df.itertuples(index=False), fmt={5: '0.0000', 6: '0.00', 7: '0.00', 8: '0.0000', 9: '0.0000', 10: '0.000'}); ed.freeze_panes = 'A2'; ed.auto_filter.ref = f'A1:{L(len(df.columns))}{len(df) + 1}'; widths(ed, [22, 22, 11, 11, 10] + [16] * 8)
    n = len(df) + 1; col = {c: L(i) for i, c in enumerate(df.columns, 1)}; R = lambda c: f'Episode_Data!${col[c]}$2:${col[c]}${n}'
    first = {k: g.index[0] + 2 for k, g in df[df.True_Drift == 1].groupby('Architecture')}; last = {k: g.index[-1] + 2 for k, g in df[df.True_Drift == 1].groupby('Architecture')}
    assert all(last[k] - first[k] + 1 == 2400 for k in first)             # drift rows of each architecture are contiguous
    ws = wb.create_sheet('A_Summary'); title(ws, 'Benchmark output by architecture (Study A)', 'Live formulas. Recall and outcomes use 2,400 drift episodes; false-alarm rates use 400 nominal episodes.')
    rows = []
    for i, k in enumerate(A.ARCH):
        r = 5 + i; cnt = lambda d, t: f'COUNTIFS({R("Architecture")},$A{r},{R("True_Drift")},{t},{R("Detected")},{d})'
        wil = lambda p, m, s: f'=({p}+1.96^2/(2*{m}){s}1.96*SQRT({p}*(1-{p})/{m}+1.96^2/(4*{m}^2)))/(1+1.96^2/{m})'
        row = [k, '=' + cnt(1, 1), '=' + cnt(0, 1), '=' + cnt(1, 0), '=' + cnt(0, 0), f'=B{r}/(B{r}+C{r})', wil(f'F{r}', f'(B{r}+C{r})', '-'), wil(f'F{r}', f'(B{r}+C{r})', '+'), f'=D{r}/(D{r}+E{r})', wil(f'I{r}', f'(D{r}+E{r})', '-'), wil(f'I{r}', f'(D{r}+E{r})', '+')]
        for c in ('Detection_Delay_sim_units', *A.SHORT):
            rg = f'Episode_Data!{col[c]}{first[k]}:{col[c]}{last[k]}'; row += [f'=AVERAGE({rg})', f'=STDEV({rg})']
        rows.append(row)
    hd = ['Architecture', 'Detected drift (TP)', 'Missed drift (FN)', 'False alarms (FP)', 'Correct silence (TN)', 'Recall', 'Recall 95% low', 'Recall 95% high', 'False-alarm rate', 'FAR 95% low', 'FAR 95% high'] + [f'{x} {y}' for x in ('Delay', 'Goal deviation', 'Recovery time', 'Downtime proxy', 'Unsafe-action proxy') for y in ('mean', 'SD')]
    grid(ws, 4, hd, rows, fmt={**{j: '#,##0' for j in range(1, 5)}, **{j: '0.000' for j in range(5, 21)}, 11: '0.0', 12: '0.0', 15: '0.0', 16: '0.0'}); widths(ws, [24] + [12] * 20); ws.freeze_panes = 'B5'; sa = ws
    ws = wb.create_sheet('A_Recall_Scenario'); title(ws, 'Recall by architecture and scenario (Study A)', 'Live formulas; 400 episodes per cell. The nominal column is the false-alarm rate.')
    grid(ws, 4, ['Architecture', *A.SCEN], [[k] + [f'=AVERAGEIFS({R("Detected")},{R("Architecture")},$A{5 + i},{R("Scenario")},{L(2 + j)}$4)' for j in range(7)] for i, k in enumerate(A.ARCH)], fmt={j: '0.000' for j in range(1, 8)}); widths(ws, [24] + [15] * 7)

    ws = wb.create_sheet('A_Audit'); title(ws, 'Audit of the declared-parameter benchmark (Study A)', 'Left: null control with equal parameters. Middle: probability that the goal-aware class ranks first. Right: closed-form expectation against simulation.')
    nc = rd('a_null_control'); grid(ws, 4, ['Architecture label', 'Recall', 'Goal deviation', 'Recovery time', 'Downtime proxy', 'Unsafe-action proxy'], nc[['Architecture'] + [c for c in nc if c.endswith('_mean')]].values.tolist(), fmt={j: '0.000' for j in range(1, 6)})
    rk = rd('a_rank_robustness').pivot(index='half_width', columns='outcome', values='p_first')[['detect', 'deviation', 'recovery', 'downtime', 'unsafe']]; k1, k2 = grid(ws, 4, ['Parameter uncertainty (+/-)', 'Recall', 'Goal deviation', 'Recovery', 'Downtime', 'Unsafe action'], rk.reset_index().values.tolist(), fmt={0: '0%', **{j: '0.000' for j in range(1, 6)}}, c0=8)
    pr = rd('a_closed_form_parity'); p1, p2 = grid(ws, 4, ['Architecture', 'Scenario', 'Outcome', 'Expected', 'Simulated', 'Monte Carlo SE', 'Difference / SE'], [[*x[:6], f'=(S{5 + i}-R{5 + i})/T{5 + i}'] for i, x in enumerate(pr.values.tolist())], fmt={3: '0.0000', 4: '0.0000', 5: '0.0000', 6: '0.00'}, c0=15); widths(ws, [24] + [13] * 5 + [3] + [13] * 6 + [3, 22, 22] + [13] * 5); au = ws

    g = rd('b_summary'); g = g[(g.set == 'drift') & (g.scenario == 'all')]; ws = wb.create_sheet('B_Monitors'); title(ws, 'Monitor performance by drift gain (Study B, part 1)', 'Mean and 95% half-width over ten runs. False-alarm target 0.05 per episode. A missed drift counts as a delay of 100 steps.'); r = 4; pos = {}
    for me, nm in (('recall', 'Recall within 100 steps'), ('delay', 'Mean delay (steps)'), ('exposure', 'Residual exposure (fraction)')):
        ws.cell(r, 1, nm).font = Font(name=F, size=11, bold=True); m, h = (g[g.metric == me].pivot(index='gain', columns='monitor', values=v)[B.MON] for v in ('mean', 'ci95_half'))
        q = '0.0' if me == 'delay' else '0.000'; pos[me] = grid(ws, r + 1, ['Drift gain g', *B.MON, *[x + ' (+/-)' for x in B.MON]], [[i, *m.loc[i], *h.loc[i]] for i in m.index], fmt={0: '0.00', **{j: q for j in range(1, 13)}}); r = pos[me][1] + 3
    s = rd('b_summary'); s = s[(s.set == 'drift') & (s.gain == .1) & (s.metric == 'recall') & (s.scenario != 'all')].pivot(index='scenario', columns='monitor', values='mean').loc[list(B.SCEN), B.MON]
    ws.cell(r, 1, 'Recall by scenario at g = 0.10').font = Font(name=F, size=11, bold=True); grid(ws, r + 1, ['Scenario', *B.MON], s.reset_index().values.tolist(), fmt={j: '0.000' for j in range(1, 7)}); widths(ws, [24] + [16] * 12); ws.freeze_panes = 'B4'; bm = ws

    q = rd('b_robustness_per_run'); ws = wb.create_sheet('B_Sensitivity'); title(ws, 'Sensitivity of the monitors (Study B, part 1)', 'Means over ten runs; calibration table shows percentiles over 1,000 resamples.')
    lam = q[q.analysis == 'lambda'].pivot_table(index='x', columns='gain', values='value'); grid(ws, 4, ['EWMA constant', 'Recall, g = 0.05', 'Recall, g = 0.10', 'Recall, g = 0.20'], lam.reset_index().values.tolist(), fmt={0: '0.00', 1: '0.000', 2: '0.000', 3: '0.000'})
    ph = q[q.analysis == 'phi_false_alarm'].pivot_table(index='x', columns='monitor', values='value')[[B.MON[2], B.MON[3], B.MON[4]]]; h1, h2 = grid(ws, 4, ['True autocorrelation (calibrated at 0.30)', *ph.columns], ph.reset_index().values.tolist(), fmt={0: '0.00', 1: '0.000', 2: '0.000', 3: '0.000'}, c0=6)
    ca = q[q.analysis == 'ncal_false_alarm'].groupby('x').value.quantile([.05, .5, .95]).unstack(); grid(ws, 4, ['Nominal episodes for calibration', 'False alarm, 5th percentile', 'Median', '95th percentile'], ca.reset_index().values.tolist(), fmt={0: '#,##0', 1: '0.000', 2: '0.000', 3: '0.000'}, c0=11); widths(ws, [17] * 4 + [3] + [18] * 4 + [3] + [17] * 4); bs = ws

    c = rd('c_summary'); ws = wb.create_sheet('C_Generality'); title(ws, 'Generality of the monitor ranking (Study B, part 2)', 'Means over ten new runs. Designed after the results of part 1 were known.'); r = 4; cp = {}
    for an, me, nm, xl in (('default', 'recall', 'Recall, default constants', 'Drift gain g'), ('tuned', 'recall', 'Recall, tuned constants', 'Drift gain g'), ('default', 'delay', 'Mean delay, default constants (steps)', 'Drift gain g'), ('tuned', 'delay', 'Mean delay, tuned constants (steps)', 'Drift gain g'), ('affected', 'delay', 'Mean delay by number of affected channels (steps)', 'Affected channels'), ('family', 'false_alarm', 'False-alarm probability with Gaussian thresholds', 'Noise family'), ('family', 'recall', 'Recall after recalibration', 'Noise family')):
        m = c[(c.analysis == an) & (c.metric == me)].pivot(index='x', columns='monitor', values='mean'); ks = [k for k in KIND if k in m]; m = m[ks]; num = an != 'family'; m.index = m.index.astype(float) if num else m.index; m = m.sort_index() if num else m.loc[['Gaussian', 'Heavy-tailed', 'Bursts']]
        ws.cell(r, 1, nm).font = Font(name=F, size=11, bold=True); f = '0.0' if me == 'delay' else '0.000'; cp[an, me] = grid(ws, r + 1, [xl, *ks], m.reset_index().values.tolist(), fmt={0: '0' if an == 'affected' else '0.00', **{j: f for j in range(1, 7)}}); r = cp[an, me][1] + 3
    m = c[c.analysis == 'correct'].assign(x=lambda v: v.x.astype(float)).pivot(index='x', columns=['monitor', 'metric'], values='mean'); ks = [(k, v) for k in (KIND[1], KIND[3]) for v in ('uncorrected', 'corrected', 'recall_corrected')]
    ws.cell(r, 1, 'Threshold correction for autocorrelation (Equation 9)').font = Font(name=F, size=11, bold=True); cp['fix'] = grid(ws, r + 1, ['True autocorrelation', *[f'{a.replace(" (GADMM)", "")}: {dict(uncorrected="false alarm, uncorrected", corrected="false alarm, corrected", recall_corrected="recall, corrected")[b]}' for a, b in ks]], [[i, *[m.loc[i, k] for k in ks]] for i in m.index], fmt={0: '0.00', **{j: '0.000' for j in range(1, 7)}}); widths(ws, [24] + [19] * 6); cg = ws

    ws = wb.create_sheet('Calculator'); title(ws, 'Design calculator', 'Change the blue cells. Assumes equal channel weights, equal shifts and first-order autoregressive noise.')
    def line(r, t, v, inp=False, f='0.000', note=''):
        ws.cell(r, 1, t).font = Font(name=F, size=10); x = ws.cell(r, 2, v); x.font = Font(name=F, size=10, color='0000FF' if inp else '000000', bold=not inp); x.number_format = f; ws.cell(r, 3, note).font = Font(name=F, size=9, italic=True, color='595959')
        if inp: x.fill = PatternFill('solid', fgColor='FFF9DB')
    for r, t in ((4, 'A. Does averaging channels help? (Equation 10)'), (12, 'B. Corrected threshold under a new autocorrelation (Equation 9)')): ws.cell(r, 1, t).font = Font(name=F, size=11, bold=True)
    line(5, 'Number of channels, n', 4, True, '0'); line(6, 'Cross-channel correlation, rho', .2, True, '0.00'); line(7, 'Channels expected to shift, m', 1, True, '0')
    line(8, 'Relative standardized shift, R', '=B7/SQRT(B5*(1+(B5-1)*B6))', note='Above 1: averaging helps. Below 1: averaging dilutes the drift.'); line(9, 'Break-even number of channels', '=SQRT(B5*(1+(B5-1)*B6))', f='0.00'); line(10, 'Reading', '=IF(B8>1,"Averaging helps","Monitor channels separately")')
    line(13, 'EWMA constant, lambda', .2, True, '0.00'); line(14, 'Autocorrelation at calibration', .3, True, '0.00'); line(15, 'Autocorrelation in new regime', .6, True, '0.00'); line(16, 'Nominal mean of the statistic', .1, True, '0.0000', 'Example value'); line(17, 'Calibrated threshold, h', .154, True, '0.0000', 'Example value')
    line(18, 'Variance factor at calibration', '=(1+B14*(1-B13))/(1-B14*(1-B13))'); line(19, 'Variance factor in new regime', '=(1+B15*(1-B13))/(1-B15*(1-B13))'); line(20, 'Corrected threshold', '=B16+(B17-B16)*SQRT(B19/B18)', f='0.0000', note='Does not correct for heavy-tailed or bursty noise.'); widths(ws, [44, 30, 62])

    ws = wb.create_sheet('Charts'); title(ws, 'Main results as Excel charts', 'Charts read the result sheets. Publication figures are in results/figures.')
    scatter(ws, bm, 'A4', 'Recall by drift gain', 'Drift gain g', 'Recall', *pos['recall'], 1, range(2, 8), ymax=1, xmax=.3); scatter(ws, bm, 'K4', 'Mean delay by drift gain', 'Drift gain g', 'Steps', *pos['delay'], 1, range(2, 8), ymax=100, xmax=.3)
    scatter(ws, cg, 'A25', 'Recall with tuned constants', 'Drift gain g', 'Recall', *cp['tuned', 'recall'], 1, range(2, 7), ['C8102E', 'C98A00', '00796B', '7B4FA3', '1F77B4'], ymax=1); scatter(ws, cg, 'K25', 'False alarms before and after correction', 'True autocorrelation', 'False-alarm probability', *cp['fix'], 1, (2, 3, 5, 6), ['C8102E', 'E88A98', '00796B', '7FC4BB'], ymax=1)
    scatter(ws, au, 'A46', 'Goal-aware ranked first under uncertainty', 'Parameter uncertainty (fraction)', 'Probability', k1, k2, 8, range(9, 14), ymax=1)
    ch = BarChart(); ch.type = 'col'; ch.style = 2
    for k, (j, t) in enumerate(((13, 'Declared parameters'), (3, 'Null control: equal parameters'))):
        src = sa if k == 0 else au; col_ = 14 if k == 0 else 3; x = Series(Reference(src, min_col=col_, min_row=5, max_row=9), title=t); x.graphicalProperties.solidFill = ('C8102E', '7F7F7F')[k]; ch.series.append(x)
    ch.set_categories(Reference(sa, min_col=1, min_row=5, max_row=9)); style(ch, 'Goal deviation: declared against equal parameters', 'Architecture', 'Mean goal deviation'); ch.y_axis.scaling.min = 0; ch.y_axis.number_format = '0.0'; ws.add_chart(ch, 'K46')

    ws = wb.create_sheet('Dictionary'); title(ws, 'Columns of Episode_Data', 'Same columns as data/goal_drift_episode_data.csv.')
    grid(ws, 4, ['Column', 'Meaning', 'Type', 'Unit or range'], DICT); widths(ws, [30, 78, 12, 26])
    for w in wb: w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(out)


DICT = [['Architecture', 'Architecture class assigned to the episode', 'text', '5 classes'], ['Scenario', 'Operating condition; Nominal has no drift', 'text', '7 scenarios'], ['Replicate', 'Episode number within an architecture and scenario', 'integer', '1 to 400'],
        ['True_Drift', '1 if the scenario contains drift, 0 if nominal', 'integer', '0 or 1'], ['Detected', '1 if the simulated supervisor raised an alarm', 'integer', '0 or 1'], ['Goal_Deviation_Score', 'Simulated goal deviation; lower means closer to the goal', 'decimal', '0 to 1, dimensionless'],
        ['Detection_Delay_sim_units', 'Delay to the alarm; empty when no alarm was raised', 'decimal', 'simulation units'], ['Recovery_Time_sim_units', 'Recovery time. Also filled for nominal episodes, where it has no meaning; use drift episodes only', 'decimal', 'simulation units'],
        ['Downtime_Proxy', 'Normalized downtime indicator; not hours of lost production', 'decimal', '0 to 1.5, dimensionless'], ['Unsafe_Action_Proxy', 'Normalized unsafe-action indicator; not an incident count', 'decimal', '0 to 1, dimensionless'], ['Supervisory_Overhead', 'Declared overhead of the architecture; constant within a class', 'decimal', 'fraction'],
        ['False_Alarm', '1 if Detected = 1 and True_Drift = 0', 'integer', '0 or 1'], ['Missed_Drift', '1 if Detected = 0 and True_Drift = 1', 'integer', '0 or 1']]

if __name__ == '__main__':
    main(*sys.argv[1:3])
