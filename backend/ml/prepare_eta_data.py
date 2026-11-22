import pandas as pd
import numpy as np

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "eta_training.csv"

OUTPUT_FILE = BASE_DIR / "data" / "eta_training_clean.csv"


FEATURES = [
    "distance_km",
    "osrm_duration_min",
    "hour",
    "day_of_week",
    "temperature_c",
    "precipitation_mm",
    "wind_speed_kmh",
    "relative_humidity",
]

TARGET = "actual_duration_min"


def prepare_dataset():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = FEATURES + [TARGET]

    missing_columns = (
        set(required_columns) - set(df.columns)
    )

    if missing_columns:

        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    df = df[required_columns].copy()

    # Convert every column to numeric.

    for column in required_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Replace infinite values.

    df = df.replace(
        [np.inf, -np.inf],
        np.nan,
    )

    # Actual trip duration must exist.

    df = df.dropna(
        subset=[TARGET]
    )

    # Invalid durations and distances.

    df = df[
        (df[TARGET] > 0)
        &
        (df["distance_km"] > 0)
        &
        (df["osrm_duration_min"] > 0)
    ]

    # Validate hour and weekday.

    df = df[
        df["hour"].between(0, 23)
        &
        df["day_of_week"].between(0, 6)
    ]

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    print("\nDATASET CLEANING COMPLETED")

    print("Original output:", OUTPUT_FILE)

    print("Rows:", len(df))

    print("\nMissing values:")

    print(df.isnull().sum())

    print("\nStatistical summary:")

    print(df.describe())


if __name__ == "__main__":

    prepare_dataset()
