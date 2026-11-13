"""Regenerate the Dice values in the supplementary sheet with plain NumPy and compare them.

Recipe: np.random.seed(42); np.random.normal(0.89, 0.05, n)  -> the first 121 draws, rounded to
four decimals, are the "医师A-医师B DICE值" column of sheet 完整数据 (rows 2-122), except for the two
patients listed in NOT_REPRODUCED, whose published values differ from the draws.

Writes compare.csv (published, generated, diff). Exits non-zero unless every cell outside
NOT_REPRODUCED equals the rounded draw, and both NOT_REPRODUCED cells really differ.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NOT_REPRODUCED = {'P003', 'P114'}   # published value differs from the draw (see README, Not explained)
DECIMALS = 4
TOL = 0.5 * 10 ** -DECIMALS + 1e-12   # half the printed rounding step

rows = list(csv.DictReader(open(HERE / 'PMC13289560-segmentation-dice-values.csv', encoding='utf-8')))
n = len(rows)                                   # 121 patients
np.random.seed(42)
draws = np.random.normal(0.89, 0.05, n)         # one call; the prefix is the same for any larger n

out, ok, claimed, bad = [], 0, 0, []
for row, g in zip(rows, draws):
    pid, pub = row['患者编号'], float(row['医师A-医师B DICE值'])
    match = abs(pub - g) <= TOL
    d = pub - g
    out.append({'sheet_row': row['sheet_row'], '患者编号': pid, 'published': row['医师A-医师B DICE值'],
                'generated': repr(float(g)), 'diff': '0' if d == 0 else f'{d:.2e}'})
    if pid in NOT_REPRODUCED:
        if match:
            bad.append(f'{pid}: expected to differ from the draw but matches')
        continue
    claimed += 1
    ok += match
    if not match:
        bad.append(f'{pid} (sheet row {row["sheet_row"]}): published {pub}, generated {g!r}')

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for pid in sorted(NOT_REPRODUCED):
    r = next(o for o in out if o['患者编号'] == pid)
    print(f'not reproduced (listed in README): {pid}, published {r["published"]}, generated {float(r["generated"]):.4f}')
for b in bad:
    print('MISMATCH:', b)
print(f'{ok} of {claimed} claimed Dice values reproduced ({n} rows; {len(NOT_REPRODUCED)} rows not reproduced and listed in the README).')
sys.exit(0 if not bad and ok == claimed else 1)
