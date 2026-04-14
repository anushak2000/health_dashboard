import pandas as pd


def calculate_kpis(processed_df):
    print("Calculating KPIs...")

    df = processed_df.copy()

    summary = {
        # Basics
        "total_records" : int(len(df)),
        "total_people"  : int(df["person_id"].nunique()),
        "total_days"    : int(df["date"].nunique()),
        "date_from"     : str(df["date"].min()),
        "date_to"       : str(df["date"].max()),

        # Averages
        "avg_calories"  : round(df["calories_intake"].mean(), 2),
        "avg_weight_kg" : round(df["weight_kg"].mean(), 2),
        "avg_steps"     : int(df["steps"].mean()),
        "avg_sleep_hrs" : round(df["sleep_hours"].mean(), 2),
        "avg_water_L"   : round(df["water_liters"].mean(), 2),
        "avg_bmi"       : round(df["bmi"].mean(), 2),
        "avg_sugar_g"   : round(df["sugar_g"].mean(), 2),

        # Min values
        "min_steps"     : int(df["steps"].min()),
        "min_sleep"     : round(df["sleep_hours"].min(), 2),
        "min_calories"  : int(df["calories_intake"].min()),
        "min_bmi"       : round(df["bmi"].min(), 2),
        "min_water"     : round(df["water_liters"].min(), 2),
        "min_sugar"     : round(df["sugar_g"].min(), 2),
        "min_weight"    : round(df["weight_kg"].min(), 2),

        # Max values
        "max_steps"     : int(df["steps"].max()),
        "max_sleep"     : round(df["sleep_hours"].max(), 2),
        "max_calories"  : int(df["calories_intake"].max()),
        "max_bmi"       : round(df["bmi"].max(), 2),
        "max_water"     : round(df["water_liters"].max(), 2),
        "max_sugar"     : round(df["sugar_g"].max(), 2),
        "max_weight"    : round(df["weight_kg"].max(), 2),
    }

    distributions = {
        "bmi_category"    : df["bmi_category"].value_counts().to_dict(),
        "activity_level"  : df["activity_level"].value_counts().to_dict(),
        "health_condition": df["health_condition"].value_counts().to_dict(),
    }

    flags = {
        "high_sugar"    : int(df["flag_high_sugar"].sum()),
        "low_water"     : int(df["flag_low_water"].sum()),
        "low_sleep"     : int(df["flag_low_sleep"].sum()),
        "low_steps"     : int(df["flag_low_steps"].sum()),
        "high_calories" : int(df["flag_high_calories"].sum()),
    }

    daily = df.groupby("date").agg(
        records      = ("person_id",       "count"),
        avg_calories = ("calories_intake", "mean"),
        avg_steps    = ("steps",           "mean"),
        avg_sleep    = ("sleep_hours",     "mean"),
        avg_water    = ("water_liters",    "mean"),
        avg_bmi      = ("bmi",            "mean"),
        avg_sugar    = ("sugar_g",         "mean"),
    ).reset_index().round(2)

    daily["date"] = daily["date"].astype(str)
    trends = daily.to_dict(orient="records")

    per_person = df.groupby(["person_id", "person_name"]).agg(
        records         = ("date",            "count"),
        avg_calories    = ("calories_intake", "mean"),
        avg_steps       = ("steps",           "mean"),
        avg_sleep       = ("sleep_hours",     "mean"),
        avg_bmi         = ("bmi",            "mean"),
        days_low_sleep  = ("flag_low_sleep",  "sum"),
        days_high_sugar = ("flag_high_sugar", "sum"),
    ).reset_index().round(2)

    by_person = per_person.to_dict(orient="records")

    kpis = {
        "summary"      : summary,
        "distributions": distributions,
        "flags"        : flags,
        "trends"       : trends,
        "by_person"    : by_person,
    }

    print("KPIs calculated successfully!")
    return kpis