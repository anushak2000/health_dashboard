import pandas as pd

# These are the columns we expect to exist in every file
REQUIRED_COLUMNS = [
     "person_id", "date", "age",
    "weight_kg", "height_cm", "steps", "calories_intake",
    "water_liters", "protein_g", "sugar_g",
    "sleep_hours", "health_condition"
]

# These are the allowed values for health_condition
VALID_CONDITIONS = ["good", "average", "poor", "excellent"]


def validate(df):
    print("Starting validation...")
    print("Total rows to validate: " + str(len(df)))

    # Step 1: Check all required columns exist
    missing_columns = []
    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            missing_columns.append(col)

    if len(missing_columns) > 0:
        print("ERROR - Missing columns: " + str(missing_columns))
        return None, None

    # Step 2: Go through each row and check for problems
    valid_rows = []
    rejected_rows = []


    #used to iterate over the rows of a DataFrame, 
    # returning each row as a Series object along with its index and the row data
    for index, row in df.iterrows():
        reasons = []

        # Check 1: person_id must not be empty
        if str(row["person_id"]).strip() == "" or str(row["person_id"]) == "nan":
            reasons.append("person_id is not right: " + str(row["person_id"]))

        # Check 2: age must be a number between 0 and 120
        try:
            age = float(row["age"])
            if age < 0 or age > 120:
                reasons.append("age out of range: " + str(age))
        except:
            reasons.append("age is not a number: " + str(row["age"]))

        # Check 3: weight must be a number between 1 and 500
        try:
            weight = float(row["weight_kg"])
            if weight < 1 or weight > 500:
                reasons.append("weight out of range: " + str(weight))
        except:
            reasons.append("weight is not a number: " + str(row["weight_kg"]))

        # Check 4: sleep hours must be between 0 and 24
        try:
            sleep = float(row["sleep_hours"])
            if sleep < 0 or sleep > 24:
                reasons.append("sleep_hours out of range: " + str(sleep))
        except:
            reasons.append("sleep_hours is not a number: " + str(row["sleep_hours"]))

        # Check 5: health_condition must be a known value
        condition = str(row["health_condition"]).strip().lower()
        if condition not in VALID_CONDITIONS:
            reasons.append("unknown health_condition: " + str(row["health_condition"]))

        # If no problems found, row is valid
        if len(reasons) == 0:
            valid_rows.append(row)
        else:
            row["rejection_reason"] = " | ".join(reasons)
            rejected_rows.append(row)

    # Step 3: Build the two result dataframes
    valid_df = pd.DataFrame(valid_rows).reset_index(drop=True)
    rejected_df = pd.DataFrame(rejected_rows).reset_index(drop=True)

    print("Valid rows: " + str(len(valid_df)))
    print("Rejected rows: " + str(len(rejected_df)))

    return valid_df, rejected_df, {}


# Test it directly
if __name__ == "__main__":
    import sys
    sys.path.append("backend")
    from processors.data_reader import read_folder

    df = read_folder("data\\sample")
    valid_df, rejected_df = validate(df)

    print("\nFirst 3 valid rows:")
    print(valid_df.head(3))

    if len(rejected_df) > 0:
        print("\nRejected rows:")
        print(rejected_df[["person_id", "rejection_reason"]])
    else:
        print("\nNo rejected rows - all data is clean!")