"""Consistency checks on the supplementary sheet that need no generator output beyond the
draws replay.py already uses (np.random.seed(42); np.random.normal(0.89, 0.05, n)).
Run: python checks.py   (numpy only; reads the two CSV transcriptions in this folder)
"""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'PMC13289560-segmentation-dice-values.csv', encoding='utf-8')))
pid = [r['患者编号'] for r in rows]
d, A, B, I = (np.array([float(r[k]) for r in rows]) for k in
              ['医师A-医师B DICE值', '医师A勾画体积(cm³)', '医师B勾画体积(cm³)', '交集体积(cm³)'])
n = len(d)
summ = {}
b123 = None
for r in csv.DictReader(open(HERE / 'summary_sheet.csv', encoding='utf-8')):
    if r['sheet'] == '完整数据':
        b123 = r['col1']      # cached value of the formula in cell B123 of sheet 完整数据
    else:
        summ[(r['sheet'], r['col1'])] = r['col2']
sheet_stat = {k: v for (s, k), v in summ.items() if s == '统计摘要'}

np.random.seed(42)
draws = np.random.normal(0.89, 0.05, 133)
r4 = np.round(draws, 4)
NOT = [i for i in range(n) if abs(d[i] - draws[i]) > 5e-5 + 1e-12]
sd = lambda x: float(np.std(x, ddof=1))

print('1. The paper\'s own DSC statistic versus the 121 rows')
print(f'   rows: {n}; mean {d.mean():.4f}, SD {sd(d):.4f} (paper text: "0.88 ± 0.05"; sheet formula cell B123 cached value: '
      f'{b123})')
print(f'   paper: 121 patients = 85 training + 36 testing = {85 + 36}')

print('2. The summary sheet (统计摘要) versus the 121 rows')
print(f'   patient count: summary sheet {sheet_stat["总患者数量"]}, rows in sheet {n}')
cmp = [('DICE值平均值', d.mean(), 4), ('DICE值标准差', sd(d), 4), ('DICE值最小值', d.min(), 4), ('DICE值最大值', d.max(), 4),
       ('DICE值中位数', float(np.median(d)), 4),
       ('医师A体积平均值(cm³)', A.mean(), 3), ('医师A体积标准差(cm³)', sd(A), 3), ('医师A体积最小值(cm³)', A.min(), 3), ('医师A体积最大值(cm³)', A.max(), 3),
       ('医师B体积平均值(cm³)', B.mean(), 3), ('医师B体积标准差(cm³)', sd(B), 3), ('医师B体积最小值(cm³)', B.min(), 3), ('医师B体积最大值(cm³)', B.max(), 3),
       ('交集体积平均值(cm³)', I.mean(), 3), ('交集体积标准差(cm³)', sd(I), 3), ('交集体积最小值(cm³)', I.min(), 3), ('交集体积最大值(cm³)', I.max(), 3)]
same = 0
for name, val, dec in cmp:
    s = float(sheet_stat[name])
    eq = f'{val:.{dec}f}' == f'{s:.{dec}f}'
    same += eq
    print(f'   {name}: summary {sheet_stat[name]}, recomputed from the 121 rows {val:.{dec}f}  {"equal" if eq else "differs"}')
print(f'   {same} of {len(cmp)} summary statistics equal the value recomputed from the 121 rows')
cuts = [(0.95, 9, '优秀一致性 (0.95-1.00)'), (0.90, .95, '良好一致性 (0.90-0.95)'), (0.85, .90, '中等一致性 (0.85-0.90)'),
        (0.80, .85, '一般一致性 (0.80-0.85)'), (0, .80, '较低一致性 (<0.80)')]
tot = 0
for lo, hi, name in cuts:
    c = int(((d >= lo) & (d < hi)).sum())
    tot += c
    print(f'   grade {name}: DICE值分级 table {[v for (s, k), v in summ.items() if s == "DICE值分级" and k == name][0]}, rows in 完整数据 {c}')
print(f'   grade counts in the sheet sum to {tot}; the summary grades sum to {11 + 36 + 54 + 24 + 8}')

print('3. The summary sheet maximum')
print(f'   summary DICE值最大值 {sheet_stat["DICE值最大值"]}; largest value among the 121 rows {d.max():.4f}')
j = 121 + int(np.argmax(r4[121:133]))
print(f'   largest of draws 121-132 (stream positions after the 121 rows): {r4[j]:.4f} at position {j} (0-based); '
      f'equal to the summary maximum: {f"{r4[j]:.4f}" == sheet_stat["DICE值最大值"]}')
y = np.concatenate([d, r4[121:]])
print(f'   121 published rows + draws 121-132: n={len(y)}, mean {y.mean():.4f}, SD {sd(y):.4f}, median {np.median(y):.4f}, '
      f'min {y.min():.4f}, max {y.max():.4f} (summary sheet: 0.8808, 0.0519, 0.8819, 0.6791, 0.9995; not an exact match except min and max)')

print('4. Dice versus the volume columns')
rd = np.round(2 * I / (A + B), 4)
print(f'   round(2*I/(A+B), 4) equals the published Dice in {int((rd == d).sum())} of {n} rows; '
      f'max |2I/(A+B) - Dice| = {np.abs(2 * I / (A + B) - d).max():.1e}')
print(f'   I <= min(A, B) in {int((I <= np.minimum(A, B)).sum())} of {n} rows')

print('5. Rows whose published Dice differs from the draw')
order = np.argsort(d)
ratio = B / A
z = (ratio - ratio.mean()) / sd(ratio)
for i in NOT:
    print(f'   {pid[i]} (sheet row {rows[i]["sheet_row"]}): published {d[i]}, draw {draws[i]:.4f}'
          f'; rank {int(np.where(order == i)[0][0]) + 1} from the lowest of {n}; B/A = {ratio[i]:.3f} (z = {z[i]:.1f})')
print(f'   the two lowest Dice values in the sheet belong to: {[pid[i] for i in order[:2]]}')
print(f'   draws above 1.0 among the first 133: {int((draws > 1).sum())} (a Dice coefficient cannot exceed 1)')
print(f'   largest B/A ratios: {[(pid[i], round(float(ratio[i]), 3)) for i in np.argsort(ratio)[::-1][:3]]}')
print(f'   {n - len(NOT)} of {n} rows equal the rounded draw; the other {len(NOT)} are listed above')

print('6. Volume columns (not reproduced by any generator; see screen/)')
print(f'   volume A: min {A.min()}, max {A.max()}, B/A: mean {ratio.mean():.4f}, SD {sd(ratio):.4f} (without the two rows above: '
      f'{np.delete(ratio, NOT).mean():.4f}, {sd(np.delete(ratio, NOT)):.4f}); corr(A, B) = {np.corrcoef(A, B)[0, 1]:.3f}')
print(f'   values are printed to 3 decimals in all three volume columns: '
      f'{all(len(r[k].split(".")[-1]) <= 3 for r in rows for k in ["医师A勾画体积(cm³)", "医师B勾画体积(cm³)", "交集体积(cm³)"])}')
print(f'   consecutive duplicate Dice values: {[(pid[i], pid[i + 1], d[i]) for i in range(n - 1) if d[i] == d[i + 1]]}')
