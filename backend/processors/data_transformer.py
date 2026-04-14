import pandas as pd

# These are our rules - the thresholds we use to flag unhealthy behaviour
THRESHOLDS = {
    "high_sugar_g": 100,       # more than 100g sugar = flagged
    "low_water_liters": 1.5,   # less than 1.5L water = flagged
    "low_sleep_hours": 6.0,    # less than 6 hours sleep = flagged
    "low_steps": 5000,         # less than 5000 steps = flagged
    "high_calories": 2500,     # more than 2500 calories = flagged
}


def transform(valid_df):
    print("Starting transformation...")
    print("Rows coming in: " + str(len(valid_df)))

    # Work on a copy so we don't change the original
    df = valid_df.copy()

    # Step 1: Convert columns to correct data types
    # errors="coerce" means if a value can't be converted to a number
    # it becomes NaN (empty) instead of crashing the whole program
    numeric_cols = [
        "age", "weight_kg", "height_cm", "steps",
        "calories_intake", "water_liters", "protein_g",
        "sugar_g", "sleep_hours"
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop rows where critical columns became NaN after conversion
    # This handles any bad values that slipped past the validator
    critical = ["weight_kg", "height_cm", "steps", "calories_intake", "sleep_hours"]
    before = len(df)
    df = df.dropna(subset=critical).reset_index(drop=True)
    after = len(df)
    if before != after:
        print(f"  Transformer dropped {before - after} rows with unclean numeric values")

    # Step 2: Clean up text columns
    # Remove extra spaces, make names look proper
    df["person_name"]      = df["person_name"].str.strip().str.title()
    df["health_condition"] = df["health_condition"].str.strip().str.title()

    # Step 3: Calculate BMI
    # BMI formula = weight in kg divided by height in meters squared
    # height_cm / 100 converts centimetres to metres

    
    df["bmi"] = df["weight_kg"] / ((df["height_cm"] / 100) ** 2)
    df["bmi"] = df["bmi"].round(2)

    # Step 4: Add BMI category based on WHO standards
    def get_bmi_category(bmi):
        if bmi < 18.5:
            return "Underweight"
        elif bmi < 25:
            return "Normal"
        elif bmi < 30:
            return "Overweight"
        else:
            return "Obese"

    df["bmi_category"] = df["bmi"].apply(get_bmi_category)

    # Step 5: Add flag columns (True or False)
    # These tell us which rows have health concerns
    df["flag_high_sugar"]    = df["sugar_g"]         > THRESHOLDS["high_sugar_g"]
    df["flag_low_water"]     = df["water_liters"]    < THRESHOLDS["low_water_liters"]
    df["flag_low_sleep"]     = df["sleep_hours"]     < THRESHOLDS["low_sleep_hours"]
    df["flag_low_steps"]     = df["steps"]           < THRESHOLDS["low_steps"]
    df["flag_high_calories"] = df["calories_intake"] > THRESHOLDS["high_calories"]

    # Step 6: Add activity level based on steps
    def get_activity_level(steps):
        if steps < 5000:
            return "Sedentary"
        elif steps < 10000:
            return "Lightly Active"
        elif steps < 15000:
            return "Active"
        else:
            return "Very Active"

    df["activity_level"] = df["steps"].apply(get_activity_level)

    print("Transformation done!")
    print("Columns now: " + str(list(df.columns)))

    return df


# Test it directly
if __name__ == "__main__":
    import sys
    sys.path.append("backend")
    from processors.data_reader    import read_folder
    from processors.data_validator import validate

    df_raw        = read_folder("data\\sample")
    valid_df, _ ,_  = validate(df_raw)
    processed_df  = transform(valid_df)

    print("\nSample of processed data:")
    print(processed_df[["person_name", "bmi", "bmi_category", "activity_level",
                         "flag_high_sugar", "flag_low_sleep"]].head(5))

    print("\nBMI category counts:")
    print(processed_df["bmi_category"].value_counts())

    print("\nActivity level counts:")
    print(processed_df["activity_level"].value_counts())