import os
import sys
import pandas as pd
from datetime import datetime

# ================= CONFIG =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_FOLDER = os.path.join(BASE_DIR, "input_csvs")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "output")

TODAY_STR = datetime.today().strftime("%Y-%m-%d")

OUTPUT_CSV = os.path.join(
    OUTPUT_FOLDER, f"MERGED_SORTED_{TODAY_STR}.csv"
)
OUTPUT_REPORT = os.path.join(
    OUTPUT_FOLDER, f"SUMMARY_REPORT_{TODAY_STR}.txt"
)

SNO_COL = "S.No."
DATE_COL = "Dr Work Date"

# ================= ENSURE FOLDERS =================
os.makedirs(INPUT_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ================= READ CSV FILES =================
dfs = []
header_columns = None

for file in sorted(os.listdir(INPUT_FOLDER)):
    if not file.lower().endswith(".csv"):
        continue

    path = os.path.join(INPUT_FOLDER, file)

    try:
        df = pd.read_csv(
            path,
            dtype=str,
            encoding="utf-8",
            on_bad_lines="skip"
        )

        if df.empty:
            print("Skipped empty file:", file)
            continue

        if header_columns is None:
            header_columns = list(df.columns)
            print("Using headers from:", file)

        # Enforce same structure
        df = df.reindex(columns=header_columns)

        dfs.append(df)
        print("Loaded:", file)

    except Exception as e:
        print("Skipped:", file, "| Error:", e)

if not dfs:
    print("No valid CSV files found.")
    sys.exit(0)

# ================= MERGE =================
merged = pd.concat(dfs, ignore_index=True)

# ================= SORT BY S.No. =================
merged[SNO_COL] = pd.to_numeric(
    merged[SNO_COL], errors="coerce"
)

merged = merged.dropna(subset=[SNO_COL])
merged[SNO_COL] = merged[SNO_COL].astype(int)
merged = merged.sort_values(by=SNO_COL)

# ================= REMOVE DUPLICATES =================
merged.drop_duplicates(inplace=True)

# ================= DATE HANDLING =================
merged[DATE_COL] = pd.to_datetime(
    merged[DATE_COL],
    errors="coerce",
    dayfirst=True
)

valid_dates = merged.dropna(subset=[DATE_COL])

# ================= SUMMARY METRICS =================
min_date = valid_dates[DATE_COL].min()
max_date = valid_dates[DATE_COL].max()

date_wise_count = (
    valid_dates
    .groupby(valid_dates[DATE_COL].dt.date)
    .size()
    .sort_index()
)

# ================= WRITE CSV =================
merged.to_csv(
    OUTPUT_CSV,
    index=False,
    encoding="utf-8-sig"
)

# ================= WRITE TEXT REPORT =================
with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
    f.write("DAILY CSV MERGE SUMMARY REPORT\n")
    f.write("=" * 40 + "\n\n")

    f.write(f"Total Rows       : {len(merged)}\n")
    f.write(f"Min Health Date  : {min_date.date() if pd.notna(min_date) else 'N/A'}\n")
    f.write(f"Max Health Date  : {max_date.date() if pd.notna(max_date) else 'N/A'}\n\n")

    f.write("Date-wise Row Count:\n")
    f.write("-" * 30 + "\n")

    for d, cnt in date_wise_count.items():
        f.write(f"{d} : {cnt}\n")

print("===================================")
print("MERGE COMPLETED SUCCESSFULLY")
print("Output CSV   :", OUTPUT_CSV)
print("Summary File :", OUTPUT_REPORT)
print("===================================")
