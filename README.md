# Altair: A mobile application for cellular network coverage assessment through mobile crowdsensing

Altair is an open-source Android application for collecting and mapping cellular radio measurements with commercial smartphones.

The application records Reference Signal Received Power (RSRP), Reference Signal Received Quality (RSRQ), and Received Signal Strength Indicator (RSSI), together with geographic coordinates, timestamps, network technology, operator and cell information, and device metadata.

The [src/](src/) directory contains the Android Studio project. The [data/](data/) directory contains individual smartphone and NEMO measurement records, the Python analysis script, and the tables and figure from a stationary outdoor LTE campaign in Arequipa, Peru.

## Main features

- Periodic collection of LTE and supported 5G NR radio measurements.
- Recording of RSRP, RSRQ, RSSI, and other radio parameters available on the device.
- GPS-based georeferencing of measurements.
- Local storage and CSV export.
- Optional upload to Firebase Firestore.
- Map-based visualization of collected measurements.
- Measurement history and basic statistics.

## Repository structure

```text
Altair/
├── .gitignore
├── README.md
├── LICENSE.txt
├── src/
│   ├── app/
│   ├── gradle/
│   ├── build.gradle.kts
│   ├── settings.gradle.kts
│   ├── gradle.properties
│   ├── gradlew
│   └── gradlew.bat
└── data/
    ├── README.md
    ├── altair_measurements.csv
    ├── nemo_measurements.csv
    ├── analyze.py
    ├── point_summary.csv
    ├── comparison_metrics.csv
    └── Fig4.png
```

## Requirements

- Android Studio
- Android SDK
- Gradle (wrapper included in `src/`)
- Google Play Services
- Android smartphone with cellular and location capabilities

The availability of individual radio parameters depends on the Android version, chipset, modem, and manufacturer implementation.

## Opening the Android project

Clone the repository and enter the Android project directory:

```bash
git clone https://github.com/jbejart/Altair.git
cd Altair/src
```

Open this directory in Android Studio and allow Gradle to synchronize the project dependencies. Connect a compatible Android smartphone and run the application from Android Studio.

On Windows, run the following commands from `src/` to list the Gradle tasks and generate a debug build:

```powershell
.\gradlew.bat tasks
.\gradlew.bat assembleDebug
```

Configure the local Android SDK through `ANDROID_HOME` or `src/local.properties`.

## Firebase configuration

To enable optional Firebase Firestore uploads, provide your own Firebase project configuration file at:

```text
src/app/google-services.json
```

This file is excluded from version control. Users can collect measurements without creating an Altair account.

## Measurement record format

The Android application code in `v1.1.0` uses a shared schema of 90 top-level fields for new LTE and 5G NR measurement records. The local CSV uses the same field names as the document prepared for Firestore. Unavailable or technology-specific values are empty in the CSV and represented as `null` in Firestore. The `neighbors` field is stored as JSON in the CSV and as an array of maps in Firestore.

When Altair migrates an existing local CSV to the shared header, it preserves the recorded values and leaves newly introduced fields empty. This migration applies only to local CSV files.

In the public campaign data, `altair_measurements.csv` contains 2,516 smartphone records and omits four user identity fields. `nemo_measurements.csv` contains 3,321 reference records and uses its own column layout. Both input files contain only records within the 18 scheduled two-minute measurement windows. Point-level averages and comparison metrics are provided separately in the output tables.

## Basic usage

1. Install and open Altair on a compatible Android smartphone.
2. Grant the requested location and phone permissions.
3. Start a measurement campaign.
4. Collect measurements at the selected locations or along a route.
5. Review the measurements on the map or in the measurement history.
6. Export the local CSV for external analysis.
7. Stop the measurement service when the campaign is complete.

## Stationary outdoor LTE campaign

Six Android smartphones running Altair and a Keysight Anite NEMO Invex reference system recorded LTE measurements at 18 stationary outdoor points (P01–P18) on the Universidad Nacional de San Agustín campus in Arequipa, Peru. The campaign illustrates how Altair operates in the field and provides an exploratory comparison of RSRP, RSRQ, and RSSI with the NEMO reference.

| File | Contents |
| --- | --- |
| [altair_measurements.csv](data/altair_measurements.csv) | 2,516 individual smartphone measurement records within the 18 scheduled two-minute windows, used as input to the analysis. |
| [nemo_measurements.csv](data/nemo_measurements.csv) | 3,321 individual NEMO reference records within the same measurement windows, in semicolon-delimited format. |
| [analyze.py](data/analyze.py) | Python script that assigns records to the scheduled two-minute visits and generates the tables and figure. |
| [point_summary.csv](data/point_summary.csv) | 108 rows, one per point and handset, with record counts, means, and sample standard deviations for Altair and NEMO. |
| [comparison_metrics.csv](data/comparison_metrics.csv) | 21 comparisons covering three indicators for each handset and for the six-handset average. Reports bias, MAE, RMSE, and Pearson correlation. |
| [Fig4.png](data/Fig4.png) | Point-by-point comparison of RSRP, RSRQ, and RSSI for NEMO, the six individual handsets, and their average. |

### Reproducing the tables and Figure 4

From the repository root, run:

```bash
cd data
python -m pip install pandas numpy matplotlib
python analyze.py
```

The script reads the two input CSVs and writes `point_summary.csv`, `comparison_metrics.csv`, and `Fig4.png` in the same directory, replacing existing copies of those outputs.

The [campaign README](data/README.md) documents the measurement windows, record counts, handset labels, metric definitions, and interpretation of the error bars in Figure 4.

## Scientific use

Altair supports academic, experimental, and exploratory studies of cellular network coverage using commercial Android smartphones. Measurements may vary across devices because of differences in antennas, chipsets, modems, firmware, Android versions, and manufacturer reporting mechanisms.

The comparison presented here covers stationary outdoor LTE measurements. Mobile drive tests and 5G NR performance were outside the scope of this campaign.

## Version

Repository version `v1.1.3` provides the stationary outdoor LTE campaign input files restricted to the 18 scheduled two-minute measurement windows: 2,516 Altair records and 3,321 NEMO records. It also includes the Python analysis script, the summary tables, Figure 4, and the accompanying documentation. The Android application code is from `v1.1.0`.

## Citation

For studies using the stationary LTE campaign data or reproducing Figure 4, cite Altair `v1.1.3` using its version-specific Zenodo DOI. See the [Altair v1.1.3 release notes](https://github.com/jbejart/Altair/releases/tag/v1.1.3) for citation details.

## License

Altair is distributed under the [MIT License](LICENSE.txt).

Copyright © 2026 Jairo Jorge Bejar Torreblanca, Alexandra Judith Benavente Vera, and Alberth Ronal Tamo Calla.

## Software authors and contributors

- Jairo Jorge Bejar Torreblanca
- Alexandra Judith Benavente Vera
- Alberth Ronal Tamo Calla

## Associated manuscript

**Altair: A mobile crowdsensing application for cellular network coverage assessment**

Manuscript for *SoftwareX* by:

- Jairo Jorge Bejar Torreblanca
- Alexandra Judith Benavente Vera
- Alberth Ronal Tamo Calla
- Alexander Beremiz Hilario Tacuri

## Contact

**Corresponding author**

Jairo Jorge Bejar Torreblanca  
Universidad Nacional de San Agustín de Arequipa  
Email: jbejart@unsa.edu.pe

**Additional authors**

- Alexandra Judith Benavente Vera — abenaventev@unsa.edu.pe
- Alberth Ronal Tamo Calla — atamo@unsa.edu.pe
- Alexander Beremiz Hilario Tacuri — ahilariot@unsa.edu.pe
