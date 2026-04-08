import os
import json
import pandas as pd
import sys

sys.path.append("backend")

from processors.data_reader      import read_folder
from processors.data_validator   import validate
from processors.data_transformer import transform
from processors.kpi_calculator   import calculate_kpis

# Where to read data from and where to save results
INPUT_FOLDER  = "data\\sample"
OUTPUT_FOLDER = "backend\\outputs"


def run_pipeline():
    print("=" * 50)
    print("  HEALTH DATA PIPELINE STARTING")
    print("=" * 50)

    # ── Step 1: Read all CSV files ────────────────────────
    print("\n[1/4] Reading files...")
    df_raw = read_folder(INPUT_FOLDER)

    # ── Step 2: Validate the data ─────────────────────────
    print("\n[2/4] Validating data...")
    valid_df, rejected_df = validate(df_raw)

    if valid_df is None:
        print("Pipeline stopped - validation failed")
        return

    # ── Step 3: Transform the data ────────────────────────
    print("\n[3/4] Transforming data...")
    processed_df = transform(valid_df)

    # ── Step 4: Calculate KPIs ────────────────────────────
    print("\n[4/4] Calculating KPIs...")
    kpis = calculate_kpis(processed_df)

    # ── Save outputs ──────────────────────────────────────
    print("\nSaving output files...")

    # Save processed data as CSV
    processed_path = os.path.join(OUTPUT_FOLDER, "processed_data.csv")
    processed_df.to_csv(processed_path, index=False)
    print("Saved: " + processed_path)

    # Save rejected rows as CSV (only if there are any)
    if len(rejected_df) > 0:
        rejected_path = os.path.join(OUTPUT_FOLDER, "rejected_rows.csv")
        rejected_df.to_csv(rejected_path, index=False)
        print("Saved: " + rejected_path)
    else:
        print("No rejected rows to save")

    # Save KPIs as JSON file
    kpis_path = os.path.join(OUTPUT_FOLDER, "kpis.json")
    with open(kpis_path, "w") as f:
        json.dump(kpis, f, indent=2)
    print("Saved: " + kpis_path)

    # ── Print final summary ───────────────────────────────
    print("\n" + "=" * 50)
    print("  PIPELINE COMPLETE")
    print("=" * 50)
    print("  Total records  : " + str(kpis["summary"]["total_records"]))
    print("  Total people   : " + str(kpis["summary"]["total_people"]))
    print("  Date range     : " + kpis["summary"]["date_from"] + " to " + kpis["summary"]["date_to"])
    print("  Avg BMI        : " + str(kpis["summary"]["avg_bmi"]))
    print("  Avg steps/day  : " + str(kpis["summary"]["avg_steps"]))
    print("  Avg sleep/night: " + str(kpis["summary"]["avg_sleep_hrs"]) + " hrs")
    print("  Low sleep days : " + str(kpis["flags"]["low_sleep"]))
    print("  High sugar days: " + str(kpis["flags"]["high_sugar"]))
    print("=" * 50)


# Run the pipeline
if __name__ == "__main__":
    run_pipeline()