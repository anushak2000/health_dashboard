import os
import glob
import pandas as pd

def read_file(file_path):
    summary = {
        "source": file_path,
        "rows_read": 0,
        "columns": [],
        "errors": []
    }

    if not os.path.exists(file_path):
        summary["errors"].append("File not found: " + file_path)
        return None, summary

    df = pd.read_csv(file_path, dtype=str)

    summary["rows_read"] = len(df)
    summary["columns"] = list(df.columns)

    print("Read file: " + file_path)
    print("Rows: " + str(len(df)))

    return df, summary


def read_folder(folder_path, pattern="*.csv"):
    files = sorted(glob.glob(os.path.join(folder_path, pattern)))

    print("Found " + str(len(files)) + " files in folder")

    all_data = []

    for file_path in files:
        df, summary = read_file(file_path)
        if df is not None:
            all_data.append(df)

    combined = pd.concat(all_data, ignore_index=True)

    print("Total rows combined: " + str(len(combined)))

    return combined


# This runs when we execute the file directly
if __name__ == "__main__":
    folder = "data\\sample"
    result = read_folder(folder)
    print(result.head())