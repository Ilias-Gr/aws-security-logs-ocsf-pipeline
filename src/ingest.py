import pandas as pd
import json
import zipfile
from pathlib import Path
from validate import validate_dataset, summarize_rejections


# Define the project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Define the location of the downloaded dataset
ZIP_PATH = PROJECT_ROOT / "data" / "raw" / "train_labeled_a.zip"


def inspect_zip_file(zip_path):
    """
    Display the files contained inside a ZIP archive.
    """

    with zipfile.ZipFile(zip_path, "r") as archive:
        print("Files inside the ZIP archive:")

        for filename in archive.namelist():
            print(filename)


if __name__ == "__main__":
    inspect_zip_file(ZIP_PATH)

def load_cloudtrail_records(zip_path):
    """
    Load AWS CloudTrail records from a ZIP archive.
 
    Parameters
    ----------
    zip_path : Path
        Location of the ZIP archive.
 
    Returns
    -------
    list
        List of CloudTrail event records.
    """

    with zipfile.ZipFile(zip_path, "r") as archive:

       with archive.open("train_labeled.json") as file:

        data = json.load(file)

    records = data["Records"]

    return records

def create_dataframe(records):
    """
    Convert CloudTrail JSON records into a pandas DataFrame.
    """

    df = pd.json_normalize(records)

    return df

def explore_cloudtrail_data(df):
    """
    Display basic information about the CloudTrail dataset.
    """

    print("\n---DATASET OVERVIEW ---")
    print(f"Total records: {len(df)}")
    print(f"Total columns: {len(df.columns)}")
    print("\n--- FIRST FIVE RECORDS ---")

    columns =[
        "eventTime",
        "eventSource",
        "eventName",
        "awsRegion",
        "sourceIPAddress",
    ]

    available_columns = [
        column for column in columns
        if column in df.columns
    ]

    print(df[available_columns].head())

    print("\n---TOP 10 AWS API OPERATIONS ---")

    if "eventName" in df.columns:

        print(df["eventName"].value_counts().head(10))

    print("\n--- TOP 10 AWS SERVICES ---")

    if "eventSource" in df.columns:
        print(df["eventSource"].value_counts().head(10))

    missing_values = df.isna().sum()

    print(
        missing_values[
            missing_values>0
        ].sort_values(ascending=False).head(15)
    )

if __name__== "__main__":

        print("Starting CloudTrail data ingestion...")

        records = load_cloudtrail_records(ZIP_PATH)

        print(f"Total input records: {len(records)}")

        valid_records, rejected_records = validate_dataset(records)

        print("\n--- DATA VALIDATION RESULTS ---")

        print(f"Accepted records: {len(valid_records)}")

        print(f"Rejected records: {len(rejected_records)}")

        print("\n--- REJECTION REASONS ---")

        rejection_summary = summarize_rejections(rejected_records)

        if rejection_summary:

            for reason, count in rejection_summary.items():
                print(f"{reason}: {count}")

        else:
            print("No records rejected.")

        print(f"Reconciliation check:"
              f"{len(valid_records) + len(rejected_records)}")

        df = create_dataframe(valid_records)

        explore_cloudtrail_data(df)

        print("\nCloudTrail ingestion and validation completed")