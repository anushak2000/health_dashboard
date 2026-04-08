import os
import json
import sys
import shutil

from fastapi import FastAPI, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware

sys.path.append("backend")

from processors.data_reader      import read_folder
from processors.data_validator   import validate
from processors.data_transformer import transform
from processors.kpi_calculator   import calculate_kpis

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_FOLDER = "data\\uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.get("/")
def home():
    return {"message": "Health Dashboard API is running!"}


@app.get("/process")
def process_sample_data(date_from: str = None, date_to: str = None):
    try:
        df_raw       = read_folder("data\\sample")
        valid_df, _  = validate(df_raw)
        processed_df = transform(valid_df)

        # Apply date filter if provided
        if date_from:
            processed_df = processed_df[processed_df["date"].astype(str) >= date_from]
        if date_to:
            processed_df = processed_df[processed_df["date"].astype(str) <= date_to]

        kpis = calculate_kpis(processed_df)

        return {"status": "success", "kpis": kpis}

    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get("/people")
def get_people():
    try:
        df_raw       = read_folder("data\\sample")
        valid_df, _  = validate(df_raw)
        processed_df = transform(valid_df)

        people = processed_df[["person_id", "person_name"]].drop_duplicates()
        people = people.sort_values("person_name")
        result = people.to_dict(orient="records")

        return {"status": "success", "people": result}

    except Exception as e:
        return {"status": "error", "message": str(e)}