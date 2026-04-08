import pandas as pd


def calculate_kpis(processed_df):
    print("Calculating KPIs...")

    df = processed_df.copy()

    # ── Summary numbers ──────────────────────────────────────
    # These are the big headline numbers shown on the dashboard

    total_records = len(df)
    total_people  = df["person_id"].nunique()
    total_days    = df["date"].nunique()
    date_from     = df["date"].min()
    date_to       = df["date"].max()

    avg_calories  = round(df["calories_intake"].mean(), 2)
    avg_weight    = round(df["weight_kg"].mean(), 2)
    avg_steps     = int(df["steps"].mean())
    avg_sleep     = round(df["sleep_hours"].mean(), 2)
    avg_water     = round(df["water_liters"].mean(), 2)
    avg_bmi       = round(df["bmi"].mean(), 2)
    avg_sugar     = round(df["sugar_g"].mean(), 2)

    summary = {
        "total_records" : total_records,
        "total_people"  : total_people,
        "total_days"    : total_days,
        "date_from"     : str(date_from),
        "date_to"       : str(date_to),
        "avg_calories"  : avg_calories,
        "avg_weight_kg" : avg_weight,
        "avg_steps"     : avg_steps,
        "avg_sleep_hrs" : avg_sleep,
        "avg_water_L"   : avg_water,
        "avg_bmi"       : avg_bmi,
        "avg_sugar_g"   : avg_sugar,
    }

    # ── Distribution counts ───────────────────────────────────
    # How many people fall into each category

    bmi_counts       = df["bmi_category"].value_counts().to_dict()
    activity_counts  = df["activity_level"].value_counts().to_dict()
    condition_counts = df["health_condition"].value_counts().to_dict()

    distributions = {
        "bmi_category"    : bmi_counts,
        "activity_level"  : activity_counts,
        "health_condition": condition_counts,
    }

    # ── Flag counts ───────────────────────────────────────────
    # How many rows triggered each health concern flag

    flags = {
        "high_sugar"    : int(df["flag_high_sugar"].sum()),
        "low_water"     : int(df["flag_low_water"].sum()),
        "low_sleep"     : int(df["flag_low_sleep"].sum()),
        "low_steps"     : int(df["flag_low_steps"].sum()),
        "high_calories" : int(df["flag_high_calories"].sum()),
    }

    # ── Daily trends ──────────────────────────────────────────
    # Average numbers grouped by each date
    # This is what powers the line charts on the dashboard

    daily = df.groupby("date").agg(
        records      = ("person_id",       "count"),
        avg_calories = ("calories_intake", "mean"),
        avg_steps    = ("steps",           "mean"),
        avg_sleep    = ("sleep_hours",     "mean"),
        avg_water    = ("water_liters",    "mean"),
        avg_bmi      = ("bmi",            "mean"),
        avg_sugar    = ("sugar_g",         "mean"),
    ).reset_index()

    daily = daily.round(2)
    daily["date"] = daily["date"].astype(str)
    trends = daily.to_dict(orient="records")

    # ── Per person summary ────────────────────────────────────
    # One row per person with their averages
    # This powers the person-level table on the dashboard

    per_person = df.groupby(["person_id", "person_name"]).agg(
        avg_calories    = ("calories_intake", "mean"),
        avg_steps       = ("steps",           "mean"),
        avg_sleep       = ("sleep_hours",     "mean"),
        avg_bmi         = ("bmi",            "mean"),
        days_low_sleep  = ("flag_low_sleep",  "sum"),
        days_high_sugar = ("flag_high_sugar", "sum"),
    ).reset_index()

    per_person = per_person.round(2)
    by_person  = per_person.to_dict(orient="records")

    # ── Put it all together ───────────────────────────────────
    kpis = {
        "summary"      : summary,
        "distributions": distributions,
        "flags"        : flags,
        "trends"       : trends,
        "by_person"    : by_person,
    }

    print("KPIs calculated successfully!")
    return kpis


# Test it directly
if __name__ == "__main__":
    import sys
    sys.path.append("backend")
    from processors.data_reader      import read_folder
    from processors.data_validator   import validate
    from processors.data_transformer import transform

    df_raw       = read_folder("data\\sample")
    valid_df, _  = validate(df_raw)
    processed_df = transform(valid_df)
    kpis         = calculate_kpis(processed_df)

    print("\n── Summary KPIs ──────────────────────")
    for key, value in kpis["summary"].items():
        print("  " + key + ": " + str(value))

    print("\n── BMI Categories ────────────────────")
    for key, value in kpis["distributions"]["bmi_category"].items():
        print("  " + key + ": " + str(value))

    print("\n── Health Flags ──────────────────────")
    for key, value in kpis["flags"].items():
        print("  " + key + ": " + str(value))

    print("\n── Daily Trend (first 3 days) ────────")
    for row in kpis["trends"][:3]:
        print("  " + str(row))

    print("\n── Per Person (first 3 people) ───────")
    for row in kpis["by_person"][:3]:
        print("  " + str(row))