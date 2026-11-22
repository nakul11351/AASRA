import joblib
import pandas as pd
import math

from pathlib import Path


MODEL_PATH = (
    Path(__file__).resolve().parents[2]
    / "ml"
    / "models"
    / "eta_model.joblib"
)


_model_data = None

_model_modified_time = None


def load_eta_model():

    global _model_data
    global _model_modified_time

    if not MODEL_PATH.exists():

        return None

    modified_time = MODEL_PATH.stat().st_mtime

    if (
        _model_data is None
        or modified_time != _model_modified_time
    ):

        _model_data = joblib.load(
            MODEL_PATH
        )

        _model_modified_time = modified_time

    return _model_data


def get_eta_model_status():

    model_data = load_eta_model()

    if model_data is None:

        return {
            "available": False,
            "selected": False,
        }

    return {

        "available": True,

        "selected": model_data.get(
            "use_model",
            False,
        ),

        "metrics": model_data.get(
            "metrics",
            {},
        ),

        "training_rows": model_data.get(
            "training_rows",
        ),

    }


def predict_eta(features: dict):

    model_data = load_eta_model()

    if model_data is None:
        return None

    # Use ML only if it beat OSRM on the test set.

    if not model_data.get("use_model", False):
        return None

    model = model_data["model"]

    feature_names = model_data["features"]

    input_data = pd.DataFrame(

        [
            {
                feature: features.get(feature)
                for feature in feature_names
            }
        ],

        columns=feature_names,

    )

    prediction = model.predict(
        input_data
    )[0]

    prediction = float(prediction)

    if not math.isfinite(prediction):
        return None

    if prediction <= 0:
        return None

    return round(
        prediction,
        2,
    )
