import argparse
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

FEATURES = [
    "distance_km",
    "osrm_duration_min",
    "hour",
    "day_of_week",
    "temperature_c",
    "precipitation_mm",
    "wind_speed_kmh",
    "relative_humidity",
    "actual_duration_min",
]


def perform_eda(data_path):

    data_path = Path(data_path)

    if not data_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {data_path}"
        )

    df = pd.read_csv(data_path)

    missing = set(FEATURES) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    if df.empty:
        print("Dataset is empty. Add trip records first.")
        return

    # Convert columns to numeric.
    for column in FEATURES:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.replace(
        [float("inf"), float("-inf")],
        float("nan")
    )

    df = df.dropna(
        subset=["actual_duration_min"]
    )

    if df.empty:
        print("No valid trip records available.")
        return

    output_dir = data_path.parent

    print("\nDATASET INFORMATION")
    print(df.info())

    print("\nDATASET SHAPE")
    print(df.shape)

    print("\nMISSING VALUES")
    print(df.isnull().sum())

    print("\nSTATISTICAL SUMMARY")
    print(df.describe())

    print("\nCORRELATION MATRIX")
    print(df.corr(numeric_only=True))

    # Distribution graphs.
    numeric_df = df.select_dtypes(
        include="number"
    )

    numeric_df.hist(figsize=(14, 10))

    plt.tight_layout()

    plt.savefig(
        output_dir / "eta_distributions.png"
    )

    plt.close()

    # OSRM versus actual ETA.
    plt.figure(figsize=(8, 5))

    plt.scatter(
        df["osrm_duration_min"],
        df["actual_duration_min"]
    )

    plt.xlabel("OSRM Estimated Duration")
    plt.ylabel("Actual Duration")
    plt.title("OSRM ETA vs Actual Trip Duration")

    plt.savefig(
        output_dir / "eta_comparison.png"
    )

    plt.close()

    # Distance versus actual ETA.
    plt.figure(figsize=(8, 5))

    plt.scatter(
        df["distance_km"],
        df["actual_duration_min"]
    )

    plt.xlabel("Distance (km)")
    plt.ylabel("Actual Duration (minutes)")
    plt.title("Distance vs Actual Ambulance Duration")

    plt.savefig(
        output_dir / "distance_vs_eta.png"
    )

    plt.close()

    print("\nEDA COMPLETED")
    print(f"Graphs saved in: {output_dir}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--data",
        default=str(
            BASE_DIR / "data" / "eta_training_clean.csv"
        )
    )

    args = parser.parse_args()

    perform_eda(args.data)
