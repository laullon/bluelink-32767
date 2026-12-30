# Bluelink reports 32,767 Wh of motor energy on eight long trips

[Español](README.md) · **English**

## TL;DR

- On **8 out of 8 long trips** in one IONIQ 5, Bluelink reported exactly **32,767 Wh of motor energy**. This is the maximum signed 16-bit integer. Hyundai would need to confirm whether a cap exists and where it applies.
- Over 286.4 km, the history implies **8.19 km/kWh**. The battery level change suggests **about 4.5 km/kWh**.
- Run `python3 check.py` to reproduce the finding without an account. To compare your trips without giving the script your password, [download the app’s Excel export](#excel). Checking the exact motor value requires the Driving Insight breakdown via `--date` or `--json`.

On one Hyundai IONIQ 5 Long Range with an 84 kWh battery, a single 168 kW rear motor (228 PS) and Bluelink Lite in Spain, all eight trips between 230 and 289.2 km show **the exact same `motorConsumption` value**. Total energy varies. On a 286.4 km trip, the reported total implies 8.19 km/kWh, while the battery level change suggests about 4.5 km/kWh.

## Reproduce the finding

Use Python 3.9 or later. Once downloaded, the sample runs offline without an account or third-party packages.

```sh
git clone https://github.com/laullon/bluelink-32767.git
cd bluelink-32767
python3 check.py
```

The script marks each exact match with an asterisk and prints this summary.

```text
* motorConsumption = 32767 Wh
  > 200 km   8/8
 <= 200 km   0/13
     Total   8/21
delta != 0   0/21
```

The 200 km cutoff simply separates the two groups in this sample. The other 13 records range from 0 to 14.6 km, including four zero-distance records. The gap between the groups makes it impossible to pinpoint when the pattern starts.

## Anonymized history

[The sample](sample.json) contains all 21 Driving Insight records from four selected days for one car. It retains six energy fields in Wh and distance rounded to 0.1 km. Rows are sorted by distance, with dates, routes and identifiers removed. Here are the eight longest trips.

| km | Motor (Wh) | Other loads (Wh) | Total (Wh) | Regeneration (Wh) |
|---:|---:|---:|---:|---:|
| 230.0 | 32767 | 1666 | 34433 | 8018 |
| 230.6 | 32767 | 535 | 33302 | 5835 |
| 245.1 | 32767 | 970 | 33737 | 5627 |
| 246.5 | 32767 | 1042 | 33809 | 5866 |
| 246.9 | 32767 | 2076 | 34843 | 9967 |
| 247.6 | 32767 | 2672 | 35439 | 7517 |
| 286.4 | 32767 | 2218 | 34985 | 3160 |
| 289.2 | 32767 | 1264 | 34031 | 8077 |

In all 21 records, `delta` is zero. It measures the difference between `totalPowerConsumption` and the sum of `motorConsumption`, `climateConsumption`, `electricDeviceConsumption` and `batteryManageConsumption`. Regeneration (`regenPower`) is shown separately. The components add up even when the motor value appears capped.

We compared the history with the Excel export. The total and regeneration fields match on all 21 records after conversion from Wh to kWh and rounding to two decimal places. The repeated 32767 is already present in the history before that conversion. The original workbook remains private.

## Independent battery check

For the 286.4 km trip, the breakdown is `32767 + 1455 + 690 + 73 = 34985 Wh`. Battery level fell from approximately 91–92% to 12% without charging during the trip. Assuming 80 kWh usable and a linear relationship between charge percentage and energy, the 79–80 percentage point drop implies `80 × (0.79–0.80) = 63.2–64.0 kWh`.

| Source | Energy | km/kWh | kWh/100 km |
|---|---:|---:|---:|
| Reported total | 34.985 kWh | 8.19 | 12.22 |
| Battery estimate | 63.2–64.0 kWh | 4.48–4.53 | 22.07–22.35 |

The reported total is about 45% below this estimate. The driver recalled the percentages and usable capacity is an assumption. This calculation is a rough cross-check. The detection of 32767 is independent of these assumptions.

## What Hyundai could verify

32767 is the maximum value of a signed 16-bit integer (`2¹⁵ − 1`). The pattern is consistent with saturation. The sample alone cannot establish the data type or distinguish between vehicle, transmission and service issues. It also cannot recover any missing Wh.

We ask Hyundai to compare the original counter with the history before and after motor energy exceeds 32,767 Wh within a single trip, confirm the units and treatment of regeneration, and check whether historical totals can be recalculated. A motor value above 32767 on another vehicle or software version would help establish the scope.

## Privacy and credentials

- **Offline.** When you use the included sample, `--xlsx` or `--json`, the script asks for no credentials and sends no data anywhere.
- **With Bluelink (`--date`).** The script prompts you in the terminal for your Bluelink username (email address) and password. Your password stays hidden as you type. The client sends your credentials to Hyundai to sign in, then retrieves your vehicles and trip history for the selected date.
- **Your results stay on your computer.** The script displays the analysis in the terminal. It does not save your username, password, session tokens or Hyundai responses to disk. It does not send credentials, vehicle data or results to the project author, GitHub or any other third party.

<a id="excel"></a>

## Download and analyze the app’s Excel export

1. Open myHyundai (Bluelink), sign in and select your vehicle. Look for **My Trips** or **Driving Insights**. If the history is missing, see [Hyundai’s FAQ in Spanish](https://notice.hyundai.com/cci_hyundai_eu/faq/683?country=ES&lang=es).
2. Choose a period that includes a long trip. Look for an option to download or export the trip history to Excel if your version offers it. Save the `.xlsx` file on your computer. For this example, name it `driving.xlsx` and put it in Downloads.
3. Pick one row and compare it with the dashboard reading for that same trip. Keep legs separated by a charging stop distinct.

### Without Python

Divide `Distance(km)` by `Energy Usage (kWh)`. If distance is in E, energy in G and the first data row is 7, use `=E7/G7` for km/kWh or `=100*G7/E7` for kWh/100 km. Apply these formulas only to rows with positive numeric distance and consumption. Keep `Recuperation (kWh)` separate to reproduce the reported total.

**Example.** The app exported 286 km and 34.99 kWh, giving **8.17 km/kWh**. Rounding in Excel explains the difference from 8.19, but cannot account for the gap to the battery estimate of 4.5 km/kWh.

### With the script, without a password

From the repository directory on macOS or Linux, install the Excel reader once and run the analysis.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install "openpyxl>=3.1,<4"
.venv/bin/python check.py --xlsx "$HOME/Downloads/driving.xlsx"
```

The reader opens the active sheet in read-only mode and lists trips from longest to shortest with their Excel row numbers. The summary shows how many trips exceed 200 km and the range of reported energy totals for those trips. A dash means exact distance is unavailable or distance or consumption is nonpositive. The reader has been tested with an English export and example Spanish headers. If it cannot recognize your format, check the three column names and units.

**Excel limitation.** The export tested here lacks `motorConsumption`. It can reveal a discrepancy with the dashboard but cannot establish whether motor energy was capped at 32,767 Wh. Keep your workbook off GitHub as it may contain dates, times and personal tags.

## Check motor energy with Driving Insight

**Local file.** Run `python3 check.py --json /path/to/data.json`. Use the [sample.json](sample.json) format or a response with `data.content`. Each record requires `drvDist` in km and all six integer Wh fields under `evEnergyUsage`. Signed values are supported. The script preserves values above 32767. The Excel export lacks the breakdown required for this test.

**Optional Hyundai Europe lookup.** Requires Python 3.13 or later and the [community client](https://github.com/Hyundai-Kia-Connect/hyundai_kia_connect_api). Review the code before using your account. On macOS or Linux, replace `YYYY-MM-DD` with the date of a trip already in your history.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python check.py --date YYYY-MM-DD
```

If several vehicles are listed, select the corresponding number. The script skips push registration and sends no vehicle commands. Access depends on the account and on internal interfaces that can change. A failed lookup or an empty day leaves the test inconclusive.

**Tests.** Run `python3 -m unittest -v`. In Excel mode, 0 means the file was read successfully. With motor data, the analyzer exits with 0 when all sums match, 1 for a mismatch and 2 for missing data or read errors. The asterisk flags an exact match with 32767 regardless of exit status.

When reporting results, share only counts, model and reviewed energy values. Keep raw JSON, account screenshots, number plates, VINs, locations and credentials private.
