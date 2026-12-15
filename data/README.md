# Altair and NEMO measurements at 18 stationary LTE points

Six Android smartphones running Altair and a Keysight Anite NEMO Invex reference system recorded LTE measurements at 18 outdoor points (P01–P18) on the Universidad Nacional de San Agustín campus in Arequipa, Peru. This directory contains the individual records used for the analysis, the Python script, and the tables and figure reported for this stationary campaign.

The input CSV files contain only records within the 18 scheduled two-minute measurement windows: 2,516 Altair records and 3,321 NEMO records. Records outside these windows are not included.

## Files

| File | Contents |
| --- | --- |
| [altair_measurements.csv](altair_measurements.csv) | Input. One row per smartphone record within the measurement windows. The public copy omits the four user identity fields. |
| [nemo_measurements.csv](nemo_measurements.csv) | Input. One row per reference record within the measurement windows, with local time, three radio indicators and coordinates. Semicolon-delimited. |
| [analyze.py](analyze.py) | Assigns observations to the static points and regenerates the three outputs below. |
| [point_summary.csv](point_summary.csv) | 108 paired summaries: one row for each combination of 18 points and six handsets. |
| [comparison_metrics.csv](comparison_metrics.csv) | 21 comparisons: three indicators for each handset and for the six-handset average. |
| [Fig4.png](Fig4.png) | Comparison of RSRP, RSRQ and RSSI at P01–P18, exported at 600 dpi. |

## Reproduce the results

Open a terminal in this directory and run:

```bash
python -m pip install pandas numpy matplotlib
python analyze.py
```

The script reads the two input CSVs from its own directory and writes the three output files there, replacing existing outputs. Tested with Python 3.12.16, pandas 2.2.3, NumPy 2.3.5 and Matplotlib 3.10.8.

## How records are assigned to points

The input records carry timestamps. The script converts Altair's Unix timestamps (`timestampMs`, milliseconds UTC) to Peru local time (UTC−05:00) and reads NEMO's `Time` as local time. For each static point it selects readings from the scheduled two-minute visit, including its start and excluding its end. The 18 start times appear in point order in `STARTS` in the script. Altair readings must be labeled LTE; both systems must have numerical values for all three indicators. Each system is averaged separately at each point.

The provided CSVs have already been restricted to these windows. The script uses the timestamps to assign each record to its corresponding point.

| Source | Records in provided CSV | Records used at P01–P18 | Readings per point |
| --- | ---: | ---: | --- |
| Altair | 2,516 | 2,516 | 20–24 per handset |
| NEMO | 3,321 | 3,321 | 141–230 reference readings |

## Reading the tables

In `point_summary.csv`, select a `point` and `handset` to compare their Altair and NEMO means side by side. Handset labels A1–A4, B1 and C1 correspond to the legend labels “Brand A model 1” through “Brand C model 1”; the script maps them from `deviceModel`. The same NEMO reference is repeated for each handset at a given point. To total `nemo_count` across points, count it once per point.

| Column or suffix | Meaning |
| --- | --- |
| `altair_count`, `nemo_count` | Number of complete records contributing to the corresponding means. |
| `*_mean` in the point table | Arithmetic mean of the readings at that point. RSRP and RSSI are in dBm; RSRQ is in dB. |
| `*_sample_sd` | Sample standard deviation of those readings (denominator n−1). |
| `paired_points` in the metrics table | Number of paired Altair and NEMO point means used for the comparison (18). |
| `altair_mean`, `nemo_mean`, `mean_unit` | Means across the 18 points and their unit. Each point has equal weight. |
| `bias_db`, `mae_db`, `rmse_db` | Mean signed difference (Altair minus NEMO), mean absolute difference, and root mean squared difference, in dB. |
| `pearson_r` | Pearson correlation between the 18 Altair point means and their corresponding NEMO means. |

For `six_handset_average`, the script averages the six handset means with equal weight at each point before computing the following metrics across the 18 points.

| Indicator | Bias (dB) | MAE (dB) | RMSE (dB) | Pearson r |
| --- | ---: | ---: | ---: | ---: |
| RSRP | −5.043 | 5.043 | 5.486 | 0.623 |
| RSRQ | −1.709 | 1.832 | 1.959 | 0.618 |
| RSSI | −2.500 | 2.678 | 3.280 | 0.331 |

## Reading the figure

![LTE point means and sample standard deviations for NEMO, six individual smartphones and their average](Fig4.png)

Each marker represents a static measurement point. For NEMO and each individual handset, the bars show one sample standard deviation of readings at that point. For the red Altair average, they show one sample standard deviation **across the six handset means**. The comparison describes the stationary outdoor LTE campaign; mobile drive tests and 5G NR performance were outside its scope.

## License

See the Altair project's [license](../LICENSE.txt) in the repository root.
