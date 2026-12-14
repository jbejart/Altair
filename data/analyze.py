"""Reproduce the stationary LTE comparison (P01-P18).
Place this file next to altair_measurements.csv and nemo_measurements.csv.
Install: python -m pip install pandas numpy matplotlib
Run: python analyze.py
Outputs in the same folder: point_summary.csv, comparison_metrics.csv, Fig4.png.
"""
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

FOLDER = Path(__file__).resolve().parent
# The input records have no P01–P18 labels. The field schedule assigns
# readings to each static point; the exported summary is indexed by point and handset.
STARTS = ("13:21", "13:24", "13:27", "13:30", "13:33", "13:48", "13:51",
          "13:54", "13:57", "14:53", "14:56", "14:59", "15:02", "15:05",
          "15:12", "15:15", "15:18", "15:22")
MODELS = {"220333QL": "A1", "2311DRK48G": "A2", "23028RA60L": "A3",
          "23049PCD8G": "A4", "ELI-NX9": "B1", "SM-A525M": "C1"}
ALTAIR = {"rsrpDbm": "rsrp_dbm", "rsrqDb": "rsrq_db", "rssiDbm": "rssi_dbm"}
NEMO = {"RSRP (pcell)": "rsrp_dbm", "RSRQ (pcell)": "rsrq_db",
        "E-UTRAN carrier RSSI (pcell)": "rssi_dbm"}
KPIS = list(ALTAIR.values())
STYLES = [("C1", "s-.", "#2ca02c"), ("A4", "d-.", "#ff7f0e"),
          ("A3", "^-.", "#9467bd"), ("B1", "P-.", "#8c564b"),
          ("A1", "v-.", "#17becf"), ("A2", "<-.", "#e377c2")]


def input_path(stem):
    path = FOLDER / (stem + ".csv")
    if path.is_file():
        return path
    copies = [p for p in FOLDER.glob(stem + "*.csv")
              if re.fullmatch(re.escape(stem) + r"\s*\(\d+\)\.csv", p.name)]
    if len(copies) == 1:
        return copies[0]
    raise SystemExit(f"Place one input named {path.name} in {FOLDER}.")


def load_measurements():
    a = pd.read_csv(input_path("altair_measurements"), usecols=[
        "timestampMs", "networkType", "deviceModel", *ALTAIR]).rename(columns=ALTAIR)
    n = pd.read_csv(input_path("nemo_measurements"), sep=None, engine="python",
                    usecols=["Time", *NEMO]).rename(columns=NEMO)
    # Peru local time is UTC-05:00 throughout this single-session dataset.
    local = pd.to_datetime(a.timestampMs, unit="ms", utc=True).dt.tz_localize(None) - pd.Timedelta(hours=5)
    if local.isna().any() or local.dt.normalize().nunique() != 1:
        raise ValueError("Expected valid Altair timestamps from one local calendar date.")
    a["time"] = local - local.dt.normalize()
    n["time"] = pd.to_timedelta(n.Time, errors="raise")
    a["handset"] = a.deviceModel.astype(str).str.strip().map(MODELS)
    if a.handset.isna().any():
        raise ValueError("Unrecognized deviceModel; check the MODELS mapping.")
    print(f"Session records: Altair {len(a)}, NEMO {len(n)}")
    for df in (a, n):
        df[KPIS] = df[KPIS].apply(pd.to_numeric, errors="coerce").replace([np.inf, -np.inf], np.nan)
    return (a[a.networkType.eq("4G LTE")].dropna(subset=KPIS),
            n.dropna(subset=KPIS))


def stats(frame, source):
    summary = {f"{source}_count": len(frame)}
    for k in KPIS:
        summary[f"{source}_{k}_mean"] = frame[k].mean()
        summary[f"{source}_{k}_sample_sd"] = frame[k].std(ddof=1)
    return summary


def point_summary(altair, nemo):
    rows = []
    for number, start in enumerate(STARTS, 1):
        low = pd.Timedelta(start + ":00")
        high = low + pd.Timedelta(minutes=2)
        point = f"P{number:02d}"
        a = altair[altair.time.between(low, high, inclusive="left")]
        n = nemo[nemo.time.between(low, high, inclusive="left")]
        if n.empty or set(a.handset) != set(MODELS.values()):
            raise ValueError(f"{point}: missing reference or handset readings.")
        ref = stats(n, "nemo")
        for handset, g in a.groupby("handset", sort=True):
            rows.append(dict(point=point, handset=handset,
                             **stats(g, "altair"), **ref))
    table = pd.DataFrame(rows)
    first = ["point", "handset", "altair_count", "nemo_count"]
    return table[first + [c for c in table if c not in first]]


def comparison_metrics(points):
    # Average the six handset means equally within each point before comparison.
    groups = list(points.groupby("handset"))
    groups.append(("six_handset_average", points.groupby("point").mean(numeric_only=True)))
    rows = []
    for handset, group in groups:
        for k in KPIS:
            a, n = group[f"altair_{k}_mean"], group[f"nemo_{k}_mean"]
            error = a - n
            rows.append(dict(handset=handset, indicator=k.split("_")[0].upper(),
                             mean_unit="dB" if k == "rsrq_db" else "dBm", paired_points=len(error),
                             altair_mean=a.mean(), nemo_mean=n.mean(), bias_db=error.mean(),
                             mae_db=error.abs().mean(), rmse_db=np.sqrt((error**2).mean()),
                             pearson_r=a.corr(n)))
    return pd.DataFrame(rows)


def save_figure(points):
    plt.rcParams.update({"font.size": 12})
    fig, axes = plt.subplots(3, 1, figsize=(14, 10.5), sharex=True)
    x = np.arange(len(STARTS))
    ref = points.drop_duplicates("point").set_index("point").sort_index()
    limits = [(-124, -86), (-22, -12), (-85, -48)]
    for i, (ax, k) in enumerate(zip(axes, KPIS)):
        metric, unit = k.split("_")
        alt = points.pivot(index="point", columns="handset", values=f"altair_{k}_mean")
        sd = points.pivot(index="point", columns="handset", values=f"altair_{k}_sample_sd")
        ax.errorbar(x, ref[f"nemo_{k}_mean"], yerr=ref[f"nemo_{k}_sample_sd"],
                    fmt="-o", color="#1f77b4", linewidth=2.2, markersize=6, capsize=4,
                    label="NEMO", zorder=10)
        # The aggregate bars show dispersion BETWEEN handset means.
        ax.errorbar(x, alt.mean(axis=1), yerr=alt.std(axis=1, ddof=1), fmt="P-",
                    color="#d62728", linewidth=2.2, markersize=6.5, capsize=4,
                    label="Altair (6-device average)", zorder=9)
        for handset, fmt, color in STYLES:
            ax.errorbar(x, alt[handset], yerr=sd[handset], fmt=fmt, color=color,
                        linewidth=1.7, markersize=4.5, capsize=3, alpha=.70, zorder=4,
                        label=f"Brand {handset[0]} model {handset[1]}")
        ax.set(ylabel=f"{metric.upper()} ({'dBm' if unit == 'dbm' else 'dB'})",
               ylim=limits[i], title=f"({'abc'[i]}) {metric.upper()} comparison between NEMO and Altair-enabled smartphones")
        ax.grid(True, alpha=.3)
    axes[-1].set_xticks(x, [f"P{i+1}" for i in x])
    axes[-1].set_xlabel("Outdoor stationary measurement points (P1–P18)")
    axes[-1].legend(loc="lower right", ncol=4, facecolor="white", edgecolor="gray",
                    framealpha=.95, columnspacing=1.1, handletextpad=.5)
    fig.tight_layout()
    fig.savefig(FOLDER / "Fig4.png", dpi=600, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    points = point_summary(*load_measurements())
    metrics = comparison_metrics(points)
    points.to_csv(FOLDER / "point_summary.csv", index=False, float_format="%.12f")
    metrics.to_csv(FOLDER / "comparison_metrics.csv", index=False, float_format="%.12f")
    save_figure(points)
    counts = points.drop_duplicates("point").nemo_count.sum()
    print(f"At the 18 static points: Altair {points.altair_count.sum()}, NEMO {counts}")
    print(metrics[metrics.handset == "six_handset_average"].round(3).to_string(index=False))
    print(f"Saved point_summary.csv, comparison_metrics.csv and Fig4.png in {FOLDER}")


if __name__ == "__main__":
    main()