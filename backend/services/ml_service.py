from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    IsolationForest,
    RandomForestRegressor,
)
from sklearn.metrics import (
    mean_absolute_error,
    r2_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from backend.database.models import Property


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_DIR = BASE_DIR / "data" / "ml_models"

MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

MODEL_FILE = (
    MODEL_DIR / "rentwise_models.joblib"
)


# ============================================================
# FEATURES
# ============================================================

NUMERIC_FEATURES = [
    "area_sqft",
    "bedrooms",
    "bathrooms",
    "balconies",
    "area_rate",
]

CATEGORICAL_FEATURES = [
    "property_type",
    "city",
    "furnished",
]

FEATURES = (
    NUMERIC_FEATURES
    + CATEGORICAL_FEATURES
)


# ============================================================
# GLOBAL CACHE
# ============================================================

_fair_rent_model = None

_anomaly_model = None

_model_metrics = {}

_loaded_training_count = None


# ============================================================
# BASIC SAFE CONVERTERS
# ============================================================

def safe_float(
    value,
    default=0.0,
):

    try:
        return float(value)
    except Exception:
        return default


def safe_int(
    value,
    default=0,
):

    try:
        return int(value)
    except Exception:
        return default


def safe_bool(
    value,
    default=False,
):

    try:
        return bool(value)
    except Exception:
        return default


# ============================================================
# LOAD TRAINING DATA
# ============================================================

def load_training_data(
    db,
):

    properties = (
        db.query(Property)
        .filter(
            Property.rent > 0,
            Property.area_sqft > 0,
        )
        .all()
    )

    rows = []

    for prop in properties:

        rows.append(
            {
                "area_sqft":
                    safe_float(
                        prop.area_sqft
                    ),

                "bedrooms":
                    safe_int(
                        prop.bedrooms,
                        1,
                    ),

                "bathrooms":
                    safe_int(
                        prop.bathrooms,
                        1,
                    ),

                "balconies":
                    safe_int(
                        prop.balconies,
                        0,
                    ),

                "area_rate":
                    safe_float(
                        prop.area_rate
                    ),

                "property_type":
                    str(
                        prop.property_type
                        or "Apartment"
                    ),

                "city":
                    str(
                        prop.city
                        or "Unknown"
                    ),

                "furnished":
                    (
                        "Furnished"
                        if safe_bool(
                            prop.furnished
                        )
                        else "Unfurnished"
                    ),

                "rent":
                    safe_float(
                        prop.rent
                    ),
            }
        )

    return pd.DataFrame(rows)


# ============================================================
# LOAD SAVED MODEL
# ============================================================

def load_saved_model(
    training_count: int,
) -> bool:

    global _fair_rent_model
    global _anomaly_model
    global _model_metrics
    global _loaded_training_count

    if not MODEL_FILE.exists():
        return False

    try:

        artifact = joblib.load(
            MODEL_FILE
        )

        saved_count = int(
            artifact.get(
                "training_count",
                -1,
            )
        )

        if saved_count != training_count:

            return False

        _fair_rent_model = (
            artifact.get(
                "fair_rent_model"
            )
        )

        _anomaly_model = (
            artifact.get(
                "anomaly_model"
            )
        )

        _model_metrics = (
            artifact.get(
                "metrics",
                {},
            )
        )

        _loaded_training_count = (
            training_count
        )

        if (
            _fair_rent_model is None
            or _anomaly_model is None
        ):

            return False

        return True

    except Exception as exc:

        print(
            "[RentWise ML] "
            f"Could not load saved model: {exc}"
        )

        return False


# ============================================================
# SAVE MODEL
# ============================================================

def save_model(
    training_count: int,
):

    artifact = {
        "training_count":
            int(training_count),

        "fair_rent_model":
            _fair_rent_model,

        "anomaly_model":
            _anomaly_model,

        "metrics":
            _model_metrics,
    }

    try:

        joblib.dump(
            artifact,
            MODEL_FILE,
            compress=3,
        )

        print(
            "[RentWise ML] Model saved:"
        )

        print(
            MODEL_FILE
        )

    except Exception as exc:

        print(
            "[RentWise ML] "
            f"Could not save model: {exc}"
        )


# ============================================================
# TRAIN MODEL
# ============================================================

def train_model(
    db,
):

    global _fair_rent_model
    global _anomaly_model
    global _model_metrics
    global _loaded_training_count

    print(
        "[RentWise ML] Training model..."
    )

    df = load_training_data(
        db
    )

    training_count = len(df)

    if training_count < 50:

        raise ValueError(
            "At least 50 valid properties "
            "are required for ML training."
        )

    # ========================================================
    # SAMPLE FOR SPEED
    # ========================================================

    # We do NOT need every row to build the model.
    max_training_rows = 5000

    if len(df) > max_training_rows:

        df = df.sample(
            n=max_training_rows,
            random_state=42,
        ).reset_index(
            drop=True
        )

    # ========================================================
    # FEATURES
    # ========================================================

    X = df[
        FEATURES
    ]

    y = df[
        "rent"
    ]

    X_train, X_test, y_train, y_test = (
        train_test_split(
            X,
            y,
            test_size=0.20,
            random_state=42,
        )
    )

    # ========================================================
    # PREPROCESSOR
    # ========================================================

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                "passthrough",
                NUMERIC_FEATURES,
            ),
            (
                "categorical",
                OneHotEncoder(
                    handle_unknown="ignore"
                ),
                CATEGORICAL_FEATURES,
            ),
        ]
    )

    # ========================================================
    # FAST RANDOM FOREST
    # ========================================================

    model = Pipeline(
        steps=[
            (
                "preprocessor",
                preprocessor,
            ),
            (
                "regressor",
                RandomForestRegressor(
                    n_estimators=50,
                    random_state=42,
                    min_samples_leaf=2,
                    n_jobs=-1,
                ),
            ),
        ]
    )

    # ========================================================
    # TRAIN
    # ========================================================

    model.fit(
        X_train,
        y_train,
    )

    predictions = model.predict(
        X_test
    )

    # ========================================================
    # METRICS
    # ========================================================

    mae = float(
        mean_absolute_error(
            y_test,
            predictions,
        )
    )

    r2 = float(
        r2_score(
            y_test,
            predictions,
        )
    )

    # ========================================================
    # ANOMALY MODEL
    # ========================================================

    anomaly_data = df[
        [
            "area_sqft",
            "bedrooms",
            "bathrooms",
            "rent",
        ]
    ].copy()

    anomaly_model = IsolationForest(
        n_estimators=50,
        contamination=0.05,
        random_state=42,
        n_jobs=-1,
    )

    anomaly_model.fit(
        anomaly_data
    )

    # ========================================================
    # SAVE TO GLOBAL CACHE
    # ========================================================

    _fair_rent_model = model

    _anomaly_model = (
        anomaly_model
    )

    _model_metrics = {
        "training_rows":
            int(len(X_train)),

        "test_rows":
            int(len(X_test)),

        "mae":
            round(
                mae,
                2,
            ),

        "r2":
            round(
                r2,
                4,
            ),
    }

    _loaded_training_count = (
        training_count
    )

    # ========================================================
    # PERSIST MODEL
    # ========================================================

    save_model(
        training_count
    )

    print(
        "[RentWise ML] Training complete."
    )


# ============================================================
# ENSURE MODEL
# ============================================================

def ensure_model(
    db,
):

    global _fair_rent_model
    global _anomaly_model
    global _loaded_training_count

    # --------------------------------------------------------
    # Number of valid training records
    # --------------------------------------------------------

    training_count = (
        db.query(Property)
        .filter(
            Property.rent > 0,
            Property.area_sqft > 0,
        )
        .count()
    )

    # --------------------------------------------------------
    # Already in memory
    # --------------------------------------------------------

    if (
        _fair_rent_model is not None
        and _anomaly_model is not None
        and _loaded_training_count
        == training_count
    ):

        return

    # --------------------------------------------------------
    # Try disk cache
    # --------------------------------------------------------

    if load_saved_model(
        training_count
    ):

        print(
            "[RentWise ML] "
            "Loaded cached model."
        )

        return

    # --------------------------------------------------------
    # Train only when necessary
    # --------------------------------------------------------

    train_model(
        db
    )


# ============================================================
# BUILD INPUT
# ============================================================

def build_input(
    data,
):

    return pd.DataFrame(
        [
            {
                "area_sqft":
                    safe_float(
                        data.get(
                            "area_sqft",
                            0,
                        )
                    ),

                "bedrooms":
                    safe_int(
                        data.get(
                            "bedrooms",
                            1,
                        ),
                        1,
                    ),

                "bathrooms":
                    safe_int(
                        data.get(
                            "bathrooms",
                            1,
                        ),
                        1,
                    ),

                "balconies":
                    safe_int(
                        data.get(
                            "balconies",
                            0,
                        )
                    ),

                "area_rate":
                    safe_float(
                        data.get(
                            "area_rate",
                            0,
                        )
                    ),

                "property_type":
                    str(
                        data.get(
                            "property_type",
                            "Apartment",
                        )
                    ),

                "city":
                    str(
                        data.get(
                            "city",
                            "Unknown",
                        )
                    ),

                "furnished":
                    (
                        "Furnished"
                        if safe_bool(
                            data.get(
                                "furnished",
                                False,
                            )
                        )
                        else "Unfurnished"
                    ),
            }
        ]
    )


# ============================================================
# FAIR RENT
# ============================================================

def predict_fair_rent(
    db,
    data,
):

    ensure_model(
        db
    )

    frame = build_input(
        data
    )

    prediction = (
        _fair_rent_model
        .predict(
            frame
        )[0]
    )

    return float(
        round(
            max(
                float(prediction),
                1000.0,
            ),
            2,
        )
    )


# ============================================================
# BATCH PREDICTION
# ============================================================

def predict_batch(
    db,
    rows: list[dict],
) -> list[dict]:

    if not rows:
        return []

    ensure_model(
        db
    )

    frame = pd.DataFrame(
        rows
    ).copy()

    # ========================================================
    # FEATURE FRAME
    # ========================================================

    prediction_frame = pd.DataFrame(
        {
            "area_sqft":
                pd.to_numeric(
                    frame["area_sqft"],
                    errors="coerce",
                )
                .fillna(0)
                .astype(float),

            "bedrooms":
                pd.to_numeric(
                    frame["bedrooms"],
                    errors="coerce",
                )
                .fillna(1)
                .astype(int),

            "bathrooms":
                pd.to_numeric(
                    frame["bathrooms"],
                    errors="coerce",
                )
                .fillna(1)
                .astype(int),

            "balconies":
                pd.to_numeric(
                    frame["balconies"],
                    errors="coerce",
                )
                .fillna(0)
                .astype(int),

            "area_rate":
                pd.to_numeric(
                    frame["area_rate"],
                    errors="coerce",
                )
                .fillna(0)
                .astype(float),

            "property_type":
                frame["property_type"]
                .fillna("Apartment")
                .astype(str),

            "city":
                frame["city"]
                .fillna("Unknown")
                .astype(str),

            "furnished":
                frame["furnished"]
                .map(
                    lambda value:
                    (
                        "Furnished"
                        if safe_bool(value)
                        else "Unfurnished"
                    )
                ),
        }
    )

    # ========================================================
    # FAIR RENT PREDICTION
    # ========================================================

    fair_rents = (
        _fair_rent_model
        .predict(
            prediction_frame
        )
    )

    # ========================================================
    # ANOMALY
    # ========================================================

    anomaly_frame = pd.DataFrame(
        {
            "area_sqft":
                pd.to_numeric(
                    frame["area_sqft"],
                    errors="coerce",
                )
                .fillna(0)
                .astype(float),

            "bedrooms":
                pd.to_numeric(
                    frame["bedrooms"],
                    errors="coerce",
                )
                .fillna(1)
                .astype(int),

            "bathrooms":
                pd.to_numeric(
                    frame["bathrooms"],
                    errors="coerce",
                )
                .fillna(1)
                .astype(int),

            "rent":
                pd.to_numeric(
                    frame["rent"],
                    errors="coerce",
                )
                .fillna(0)
                .astype(float),
        }
    )

    anomaly_predictions = (
        _anomaly_model
        .predict(
            anomaly_frame
        )
    )

    results = []

    # ========================================================
    # RESULT BUILD
    # ========================================================

    for index in range(
        len(frame)
    ):

        fair_rent = float(
            max(
                float(
                    fair_rents[index]
                ),
                1000.0,
            )
        )

        actual_rent = float(
            frame.iloc[index][
                "rent"
            ]
        )

        if fair_rent > 0:

            difference = float(
                (
                    (
                        actual_rent
                        - fair_rent
                    )
                    / fair_rent
                )
                * 100
            )

        else:

            difference = 0.0

        anomaly = bool(
            anomaly_predictions[index]
            == -1
        )

        if difference > 20:

            status = (
                "OVERPRICED"
            )

        elif difference < -20:

            status = (
                "POTENTIAL GOOD DEAL"
            )

        elif anomaly:

            status = (
                "MARKET OUTLIER"
            )

        else:

            status = (
                "WITHIN EXPECTED RANGE"
            )

        results.append(
            {
                "predicted_fair_rent":
                    float(
                        round(
                            fair_rent,
                            2,
                        )
                    ),

                "difference_percent":
                    float(
                        round(
                            difference,
                            2,
                        )
                    ),

                "status":
                    str(
                        status
                    ),

                "anomaly_flag":
                    bool(
                        anomaly
                    ),
            }
        )

    return results


# ============================================================
# SINGLE DEAL
# ============================================================

def predict_deal(
    db,
    data,
):

    results = predict_batch(
        db,
        [data],
    )

    if results:
        return results[0]

    return {
        "predicted_fair_rent":
            0.0,

        "difference_percent":
            0.0,

        "status":
            "UNKNOWN",

        "anomaly_flag":
            False,
    }


# ============================================================
# MODEL SUMMARY
# ============================================================

def model_summary(
    db,
):

    ensure_model(
        db
    )

    return {
        "model":
            "Random Forest + Isolation Forest",

        "features":
            list(
                FEATURES
            ),

        "training_rows":
            int(
                _model_metrics.get(
                    "training_rows",
                    0,
                )
            ),

        "test_rows":
            int(
                _model_metrics.get(
                    "test_rows",
                    0,
                )
            ),

        "mae":
            float(
                _model_metrics.get(
                    "mae",
                    0.0,
                )
            ),

        "r2":
            float(
                _model_metrics.get(
                    "r2",
                    0.0,
                )
            ),

        "model_cache":
            str(
                MODEL_FILE
            ),
    }


# ============================================================
# CLEAR MODEL CACHE
# ============================================================

def clear_model_cache():

    global _fair_rent_model
    global _anomaly_model
    global _model_metrics
    global _loaded_training_count

    _fair_rent_model = None

    _anomaly_model = None

    _model_metrics = {}

    _loaded_training_count = None

    if MODEL_FILE.exists():

        try:

            MODEL_FILE.unlink()

        except Exception:
            pass