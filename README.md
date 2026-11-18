# Reproducing data in "Prediction of tumor regression grading in rectal cancer neoadjuvant chemoradiotherapy: a habitat radiomics analysis of imaging biomarker" with a random number generator

**Summary**

- In the paper's Supplementary Material 2, the column of inter-reader Dice values (医师A-医师B DICE值, sheet 完整数据, cells B2:B122) equals the output of `np.random.seed(42); np.random.normal(0.89, 0.05, n)`, rounded to four decimals, in 119 of its 121 rows.
- The two other rows (P003, P114) hold the two lowest Dice values in the sheet; their draws would have been 0.9224 and 1.0132. A Dice coefficient cannot exceed 1.
- The paper reports "The Dice similarity coefficient (DSC) of 0.88 ± 0.05" and points readers to this file: "Detailed DSC results are presented in Supplementary Materials 2". It does not say the values were simulated.
- The summary sheet of the same file gives a maximum Dice of 0.9995 and a patient count of 133. The sheet lists 121 patients with a maximum of 0.9843. The value 0.9995 equals the draw at stream position 125, just past the 121 listed rows.
- The three volume columns (physician A, physician B, intersection) were not reproduced by any generator in the screen. They are consistent with the Dice column: the Dice recomputed from them rounds to the published value in 121 of 121 rows.

## Paper

Xue Sha, Xue Dou, Luping Ma, Qingtao Qiu, Zhenkai Li, Tengxiang Li, Yongbin Cui, Huazhong Shu, Yong Yin. "Prediction of tumor regression grading in rectal cancer neoadjuvant chemoradiotherapy: a habitat radiomics analysis of imaging biomarker". *BMC Medical Imaging* 26, article 308 (2026). DOI: [10.1186/s12880-026-02397-x](https://doi.org/10.1186/s12880-026-02397-x). Europe PMC: [PMC13289560](https://europepmc.org/article/PMC/PMC13289560).

## Dataset

The values are in Supplementary Material 2 (`12880_2026_2397_MOESM2_ESM.xlsx`, SHA-256 `47a9510ea621d20a50b0d37b679970beceff2748ff8df1277b16412cb0a34441`), which has three sheets:

- **完整数据** ("complete data"): one row per patient, 121 rows (P001-P121). Columns: 患者编号 (patient ID), 医师A-医师B DICE值 (Dice, physician A vs B), 医师A勾画体积(cm³) and 医师B勾画体积(cm³) (volume delineated by each physician), 交集体积(cm³) (intersection volume). Cell B123 holds a formula whose cached value is `0.8823±0.0498`.
- **统计摘要** ("statistical summary"): count, mean, SD, minimum, maximum and median of each column.
- **DICE值分级** ("Dice grades"): number and share of patients per agreement grade.

What the paper says about them (Methods, "ROI segmentation"): "Three-dimensional (3D) ROIs covering the entire visible primary tumor lesion were manually delineated slice by slice by two experienced abdominal radiologists (8 and 10 years, respectively) using MIM Maestro software". Then: "The Dice similarity coefficient (DSC) of 0.88 ± 0.05 confirmed high nterobserver consistency and reliability of the segmentation results. Detailed DSC results are presented in Supplementary Materials 2." Results, "Baseline patient characteristics": "A total of 121 eligible rectal cancer patients were finally included in this study". Data availability: "The datasets are available from the corresponding author upon reasonablerequest." The words "simulat" and "seed" do not occur in the article; "synthetic" occurs only in "Synthetic Minority Over-sampling Technique" and a reference title. The transcribed sheets are in `PMC13289560-segmentation-dice-values.csv` and `summary_sheet.csv`.

## Finding

The recipe, in the language the paper names (Python 3.7.12, Methods, "Statistical analysis"):

```python
import numpy as np
np.random.seed(42)
dice = np.round(np.random.normal(0.89, 0.05, 133), 4)   # dice[0:121] = column B, rows 2-122
```

- The draws are one consecutive block, stream positions 0-120, in the order of the rows. Calling `np.random.normal(0.89, 0.05)` once per row, or `0.89 + 0.05 * np.random.randn(121)`, gives the same numbers.
- Mean 0.89 and SD 0.05 are the parameters that fit; the paper's "0.88 ± 0.05" is the rounded mean and SD of the 121 rows (0.8823 ± 0.0498).
- 119 of 121 cells equal the draw rounded to four decimals. The number of draws made by the original program is not known: 133 is taken from the summary sheet's patient count.
- Two cells do not match (P003, P114); see "Not explained".
- The paper does not say the Dice values were simulated.

Replay (prints `119 of 119 claimed Dice values reproduced (121 rows; 2 rows not reproduced and listed in the README).`):

```
python replay.py
```

## Published vs generated values

Built from `compare.csv`; the first seven rows and the last ten of the 121 are shown, and `compare.csv` has the rest.

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">患者编号 (patient ID)</th><th colspan="2">医师A-医师B DICE值 (Dice, physician A vs B)</th></tr>
<tr><th>published</th><th>generated, rounded to 4 decimals</th></tr>
<tr><td>2</td><td>P001</td><td>0.9148</td><td>0.9148</td></tr>
<tr><td>3</td><td>P002</td><td>0.8831</td><td>0.8831</td></tr>
<tr><td>4</td><td>P003</td><td>0.6791</td><td>0.9224 (differs)</td></tr>
<tr><td>5</td><td>P004</td><td>0.9662</td><td>0.9662</td></tr>
<tr><td>6</td><td>P005</td><td>0.8783</td><td>0.8783</td></tr>
<tr><td>7</td><td>P006</td><td>0.8783</td><td>0.8783</td></tr>
<tr><td>8</td><td>P007</td><td>0.969</td><td>0.9690</td></tr>
<tr><td>113</td><td>P112</td><td>0.8887</td><td>0.8887</td></tr>
<tr><td>114</td><td>P113</td><td>0.893</td><td>0.8930</td></tr>
<tr><td>115</td><td>P114</td><td>0.7562</td><td>1.0132 (differs)</td></tr>
<tr><td>116</td><td>P115</td><td>0.8804</td><td>0.8804</td></tr>
<tr><td>117</td><td>P116</td><td>0.9051</td><td>0.9051</td></tr>
<tr><td>118</td><td>P117</td><td>0.8883</td><td>0.8883</td></tr>
<tr><td>119</td><td>P118</td><td>0.8316</td><td>0.8316</td></tr>
<tr><td>120</td><td>P119</td><td>0.9471</td><td>0.9471</td></tr>
<tr><td>121</td><td>P120</td><td>0.9276</td><td>0.9276</td></tr>
<tr><td>122</td><td>P121</td><td>0.9296</td><td>0.9296</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The paper's statistic matches the 121 rows.** Mean 0.8823 and SD 0.0498, as in the sheet formula's cached value and the text's "0.88 ± 0.05". The paper's cohort is 121 patients (85 training + 36 testing).
2. **The summary sheet describes 133 patients.** "总患者数量" is 133, but the sheet lists 121. Of 17 summary statistics, 6 equal the value recomputed from the 121 rows (the minima of all four columns and the maxima of the two volumes A and B); the Dice mean (0.8808 vs 0.8823), SD (0.0519 vs 0.0498), maximum (0.9995 vs 0.9843) and median differ. The grade counts (11, 36, 54, 24, 8) sum to 133; the 121 rows give 9, 35, 51, 19, 7.
3. **The summary maximum equals a draw outside the sheet.** The largest of draws 121-132 is 0.9995, at stream position 125. The 121 listed rows plus draws 121-132 give mean 0.8820, SD 0.0502 and median 0.8831, which does not equal the summary's values; the summary matches only the minimum and maximum.
4. **Dice and volumes agree.** `round(2*I/(A+B), 4)` equals the published Dice in 121 of 121 rows (largest difference 2.1e-05), and the intersection never exceeds the smaller volume.
5. **The two non-matching rows are the extremes of the sheet.** P003 (published 0.6791, draw 0.9224) and P114 (published 0.7562, draw 1.0132) are the two lowest Dice values among 121. They also have the two largest B/A volume ratios (1.179 and 1.147; z = 3.5 and 2.8).
6. **Volume columns.** B/A has mean 0.9993 and SD 0.0520 (0.9966 and 0.0478 without P003 and P114); A and B correlate at 0.992. All three columns are printed to three decimals.

## Not explained

- **P003 and P114** (sheet rows 4 and 115): published values differ from the draws by -0.2433 and -0.2570. The values are consistent with their volumes. A possible explanation is that these two cells were set by hand; this is not established.
- **Volume columns (C-E).** A screen of the three volumes and five derived columns (three ratios, a difference, a mean) against every indexed generator and seed found no match (`screen/volume_columns_screen.json`, 129 sequences, no hits). They could still derive from draws in a way the screen cannot see.
- **The summary sheet** (patient count 133, grade counts, means, SDs) does not equal the 121 rows, and it was not reproduced either.
- **The number of draws** (121, 133 or other) is unknown.

## Open checks

- Whether the 12 unlisted patients exist anywhere (the paper has 121).
- Whether an earlier version of this table (thesis, preprint) exists: none was searched for beyond the article itself.
- Whether the data in the sheet are the actual inter-reader Dice values; only the authors can say.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- Generator: legacy NumPy `RandomState` (Mersenne Twister), `normal`, first draw at stream position 0 (the screen's name is `numpy_legacy:normal:even`). Values are `0.89 + 0.05 * z`, where `z` is the standard normal draw.
- The screen's own kit matched B2:B114 as one block and set B4 (P003) aside. Cells B115-B122 were checked by extending the same stream: B116-B122 match, and B115 (P114) is the second non-matching cell.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 12880_2026_2397_MOESM2_ESM.xlsx [完整数据], column '医师A-医师B DICE值' | `np.random.seed(42)`, then `np.random.normal(0.89, 0.05, 113)` | — | 0–112 | 112 of 112 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `PMC13289560-segmentation-dice-values.csv` | transcription of sheet 完整数据 (rows 2-122), with the sheet's column names |
| `summary_sheet.csv` | transcription of sheets 统计摘要 and DICE值分级, and the cached value of cell B123 |
| `replay.py` | regenerates the Dice column with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated (exact) and diff for each row |
| `checks.py` | the supporting observations above |
| `screen/` | input and saved output of the `rngdetect screen` run on the volume columns |
| `requirements.txt`, `.gitignore` | dependencies; `sources/` (the downloaded spreadsheet) is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This work was supported by the Youth Foundation of the National Natural Science Foundation of China (grant No. 12305394), Natural Science Foundation of China (grant No. 12275162), Taishan Scholars Project of Shandong Province (grant No. ts201712098) and the Youth Fund of Shandong First Medical University (grant No. 342613)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
