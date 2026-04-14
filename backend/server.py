import json
import sys
import os
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

sys.path.append("backend")

from processors.data_reader      import read_folder
from processors.data_validator   import validate
from processors.data_transformer import transform
from processors.kpi_calculator   import calculate_kpis

DATA_FOLDER    = "data\\sample"
OUTPUT_FOLDER  = "backend\\outputs"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ── Cache holds all processed data ───────────────────────
cache = {
    "processed_df" : None,
    "min_date"     : None,
    "max_date"     : None,
    "all_people"   : [],
    "rejected_count": 0,
    "last_modified": 0,
}


def load_data():
    """Read, validate and process all files. Save rejected rows per file."""
    print("Loading data from files...")

    import glob
    import pandas as pd

    files = sorted(glob.glob(os.path.join(DATA_FOLDER, "health_data_*.csv")))
    print(f"Found {len(files)} files")

    all_valid    = []
    total_rejected = 0

    for file_path in files:
        filename = os.path.basename(file_path)

        # Read single file
        df_raw = pd.read_csv(file_path, dtype=str)
        print(f"  Read {filename} — {len(df_raw)} rows")

        # Validate
        valid_df, rejected_df, _ = validate(df_raw)

        # Save rejected rows to outputs folder if any
        if len(rejected_df) > 0:
            rejected_name    = "rejected_" + filename
            rejected_path    = os.path.join(OUTPUT_FOLDER, rejected_name)
            rejected_df.to_csv(rejected_path, index=False)
            total_rejected  += len(rejected_df)
            print(f"  ⚠️  {len(rejected_df)} rejected rows saved → {rejected_name}")

        # Only keep valid rows
        if len(valid_df) > 0:
            all_valid.append(valid_df)

    # If no valid data at all
    if not all_valid:
        print("No valid data found!")
        return

    combined     = pd.concat(all_valid, ignore_index=True)
    processed_df = transform(combined)

    cache["processed_df"]  = processed_df
    cache["min_date"]      = str(processed_df["date"].min())
    cache["max_date"]      = str(processed_df["date"].max())
    cache["rejected_count"]= total_rejected
    cache["all_people"]    = (
        processed_df[["person_id", "person_name"]]
        .drop_duplicates()
        .sort_values("person_name")
        .to_dict(orient="records")
    )

    print(f"✅ Ready! {len(processed_df)} valid records loaded.")
    print(f"❌ {total_rejected} rows rejected across all files.")
    print(f"📅 Date range: {cache['min_date']} to {cache['max_date']}")


def get_folder_modified_time():
    """Check last modified time of all CSV files."""
    latest = 0
    try:
        for filename in os.listdir(DATA_FOLDER):
            if filename.endswith(".csv"):
                filepath = os.path.join(DATA_FOLDER, filename)
                modified = os.path.getmtime(filepath)
                if modified > latest:
                    latest = modified
    except:
        pass
    return latest


def watch_folder():
    """Background thread — checks every 5 seconds for new or changed files."""
    print("File watcher started — checking every 5 seconds")
    while True:
        time.sleep(5)
        try:
            current = get_folder_modified_time()
            if current > cache["last_modified"]:
                print("Changes detected — reloading...")
                cache["last_modified"] = current
                load_data()
        except Exception as e:
            print("Watcher error: " + str(e))


# ── Load data once at startup ─────────────────────────────
load_data()
cache["last_modified"] = get_folder_modified_time()

# ── Start background file watcher ─────────────────────────
watcher = threading.Thread(target=watch_folder, daemon=True)
watcher.start()


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed    = urlparse(self.path)
        path      = parsed.path
        params    = parse_qs(parsed.query)

        date_from = params.get("date_from", [None])[0]
        date_to   = params.get("date_to",   [None])[0]

        if path == "/":
            self.send_json({"message": "Server is running!"})

        elif path == "/process":
            if cache["processed_df"] is None:
                self.send_json({"status": "error", "message": "No data loaded"})
                return

            df = cache["processed_df"].copy()

            if date_from:
                df = df[df["date"].astype(str) >= date_from]
            if date_to:
                df = df[df["date"].astype(str) <= date_to]

            if len(df) == 0:
                self.send_json({
                    "status": "success",
                    "kpis"  : {"summary": {"total_records": 0}}
                })
                return

            kpis = calculate_kpis(df)

            # Add rejected count to summary so frontend can show it
            kpis["summary"]["total_rejected"] = cache["rejected_count"]

            self.send_json({"status": "success", "kpis": kpis})

        elif path == "/people":
            self.send_json({
                "status": "success",
                "people": cache["all_people"]
            })

        elif path == "/daterange":
            self.send_json({
                "status"  : "success",
                "min_date": cache["min_date"],
                "max_date": cache["max_date"]
            })

        elif path == "/reload":
            print("Manual reload triggered...")
            load_data()
            cache["last_modified"] = get_folder_modified_time()
            self.send_json({
                "status"  : "success",
                "message" : f"Reloaded {len(cache['processed_df'])} valid records",
                "rejected": cache["rejected_count"],
                "min_date": cache["min_date"],
                "max_date": cache["max_date"]
            })

        else:
            self.send_json({"error": "Route not found"}, status=404)

    def send_json(self, data, status=200):
        body = json.dumps(data, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"  {args[0]} {args[1]}")


if __name__ == "__main__":
    PORT = 8000
    server = HTTPServer(("localhost", PORT), Handler)
    print(f"Server running at http://localhost:{PORT}")
    print("Press Ctrl+C to stop")
    server.serve_forever()