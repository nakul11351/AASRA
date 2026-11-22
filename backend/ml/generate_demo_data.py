import numpy as np
import pandas as pd

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

OUTPUT_FILE = BASE_DIR / "data" / "eta_training_demo.csv"


def generate_demo_dataset():

    rng = np.random.default_rng(42)

    rows = 1000

    distance = rng.uniform(
        1,
        20,
        rows,
    )

    average_speed = rng.uniform(
        20,
        35,
        rows,
    )

    osrm_duration = (
        distance / average_speed
    ) * 60

    hour = rng.integers(
        0,
        24,
        rows,
    )

    day_of_week = rng.integers(
        0,
        7,
        rows,
    )

    temperature = rng.uniform(
        18,
        42,
        rows,
    )

    precipitation = rng.exponential(
        0.5,
        rows,
    )

    wind_speed = rng.uniform(
        0,
        35,
        rows,
    )

    humidity = rng.uniform(
        20,
        100,
        rows,
    )

    # Simulated city congestion.

    congestion = np.where(
        ((hour >= 8) & (hour <= 11))
        |
        ((hour >= 17) & (hour <= 21)),
        1.30,
        1.05,
    )

    rain_factor = (
        1 + np.minimum(precipitation * 0.04, 0.35)
    )

    noise = rng.normal(
        0,
        1.5,
        rows,
    )

    actual_duration = (
        osrm_duration
        * congestion
        * rain_factor
        + noise
    )

    actual_duration = np.maximum(
        actual_duration,
        1,
    )

    df = pd.DataFrame({

        "distance_km": distance,

        "osrm_duration_min": osrm_duration,

        "hour": hour,

        "day_of_week": day_of_week,

        "temperature_c": temperature,

        "precipitation_mm": precipitation,

        "wind_speed_kmh": wind_speed,

        "relative_humidity": humidity,

        "actual_duration_min": actual_duration,

    })

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    print("Synthetic dataset created.")

    print("Rows:", len(df))

    print("Saved at:", OUTPUT_FILE)


if __name__ == "__main__":

    generate_demo_dataset()
