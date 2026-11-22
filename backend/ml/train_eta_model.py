import argparse
import joblib
import numpy as np
import pandas as pd

from datetime import datetime, timezone
from pathlib import Path

from sklearn.model_selection import train_test_split

from sklearn.pipeline import Pipeline

from sklearn.impute import SimpleImputer

from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)


BASE_DIR = Path(__file__).resolve().parent

DEFAULT_DATA = (
    BASE_DIR / "data" / "eta_training_clean.csv"
)

DEFAULT_MODEL = (
    BASE_DIR / "models" / "eta_model.joblib"
)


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


def train_eta_model(data_path, model_path):

    data_path = Path(data_path)

    model_path = Path(model_path)

    if not data_path.exists():

        raise FileNotFoundError(
            f"Dataset not found: {data_path}"
        )

    df = pd.read_csv(data_path)

    required = FEATURES + [TARGET]

    missing = set(required) - set(df.columns)

    if missing:

        raise ValueError(
            f"Missing columns: {missing}"
        )

    df = df[required].copy()

    for column in required:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    df = df.replace(
        [np.inf, -np.inf],
        np.nan,
    )

    df = df.dropna(
        subset=[TARGET]
    )

    df = df[
        (df[TARGET] > 0)
        &
        (df["distance_km"] > 0)
        &
        (df["osrm_duration_min"] > 0)
    ]

    if len(df) < 30:

        raise ValueError(
            "At least 30 valid trips are required "
            "for this initial training run."
        )

    X = df[FEATURES]

    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(

        X,
        y,

        test_size=0.2,

        random_state=42,

    )

    model = Pipeline([

        (
            "imputer",

            SimpleImputer(
                strategy="median"
            ),
        ),

        (
            "regressor",

            RandomForestRegressor(

                n_estimators=300,

                max_depth=15,

                min_samples_leaf=2,

                random_state=42,

                n_jobs=-1,

            ),
        ),

    ])

    print("\nTraining Random Forest model...")

    model.fit(
        X_train,
        y_train,
    )

    predictions = model.predict(X_test)

    # ML model evaluation.

    model_mae = mean_absolute_error(
        y_test,
        predictions,
    )

    model_rmse = np.sqrt(
        mean_squared_error(
            y_test,
            predictions,
        )
    )

    model_r2 = r2_score(
        y_test,
        predictions,
    )

    # OSRM baseline evaluation.

    baseline_predictions = X_test[
        "osrm_duration_min"
    ]

    baseline_mae = mean_absolute_error(
        y_test,
        baseline_predictions,
    )

    use_model = model_mae < baseline_mae

    print("\nETA MODEL EVALUATION")

    print("--------------------------------")

    print("Dataset rows:", len(df))

    print("Training rows:", len(X_train))

    print("Testing rows:", len(X_test))

    print(f"Model MAE: {model_mae:.2f} minutes")

    print(f"Model RMSE: {model_rmse:.2f} minutes")

    print(f"Model R2: {model_r2:.3f}")

    print(f"OSRM Baseline MAE: {baseline_mae:.2f} minutes")

    print("--------------------------------")

    print(
        "Model selected:",
        use_model,
    )

    model_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    model_data = {

        "model": model,

        "features": FEATURES,

        "metrics": {

            "mae": float(model_mae),

            "rmse": float(model_rmse),

            "r2": float(model_r2),

            "osrm_baseline_mae": float(baseline_mae),

        },

        "use_model": bool(use_model),

        "training_rows": len(df),

        "trained_at": datetime.now(
            timezone.utc
        ).isoformat(),

    }

    joblib.dump(
        model_data,
        model_path,
    )

    print("\nMODEL SAVED SUCCESSFULLY")

    print(model_path)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--data",
        default=str(DEFAULT_DATA),
    )

    parser.add_argument(
        "--output",
        default=str(DEFAULT_MODEL),
    )

    args = parser.parse_args()

    train_eta_model(
        args.data,
        args.output,
    )
