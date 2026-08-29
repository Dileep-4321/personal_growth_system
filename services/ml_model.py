import sqlite3
import os
import os

import pandas as pd
import joblib

from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import KFold, cross_val_score

from database.database import get_db_connection


# ==========================================
# PATHS
# ==========================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "services",
    "study_prediction_model.pkl"
)


# ==========================================
# FEATURES
# ==========================================

FEATURE_COLUMNS = [

    "sleep_hours",

    "exercise_minutes",

    "screen_time_hours",

    "mood",

    "energy"

]


TARGET_COLUMN = "study_hours"


# ==========================================
# LOAD DATA
# ==========================================

def load_ml_data():

    connection = get_db_connection()

    query = """
        SELECT
            sleep_hours,
            exercise_minutes,
            screen_time_hours,
            mood,
            energy,
            study_hours
        FROM daily_activities
        ORDER BY date ASC
    """

    try:

        dataframe = pd.read_sql_query(
            query,
            connection
        )

        return dataframe

    finally:

        connection.close()


# ==========================================
# PREPARE DATASET
# ==========================================

def prepare_ml_dataset():

    dataframe = load_ml_data()

    if dataframe.empty:

        return None, None

    dataframe = dataframe.dropna(
        subset=FEATURE_COLUMNS + [
            TARGET_COLUMN
        ]
    )

    if dataframe.empty:

        return None, None

    X = dataframe[
        FEATURE_COLUMNS
    ]

    y = dataframe[
        TARGET_COLUMN
    ]

    return X, y


# ==========================================
# CREATE MODELS
# ==========================================

def create_models():

    models = {

        "Linear Regression":
            LinearRegression(),

        "Ridge Regression":
            Ridge(
                alpha=1.0
            ),

        "Random Forest":
            RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                max_depth=4
            )

    }

    return models


# ==========================================
# MODEL COMPARISON
# ==========================================

def compare_models():

    X, y = prepare_ml_dataset()

    if X is None:

        return {

            "success": False,

            "message":
                "No valid data available."

        }


    if len(X) < 10:

        return {

            "success": False,

            "message":
                "At least 10 records are required.",

            "records": len(X)

        }


    # ======================================
    # CROSS VALIDATION
    # ======================================

    folds = min(
        5,
        len(X)
    )

    kfold = KFold(
        n_splits=folds,
        shuffle=True,
        random_state=42
    )

    models = create_models()

    results = {}


    # ======================================
    # TEST EACH MODEL
    # ======================================

    for name, model in models.items():

        # ----------------------------------
        # MAE
        # ----------------------------------

        mae_scores = cross_val_score(

            model,

            X,

            y,

            cv=kfold,

            scoring="neg_mean_absolute_error"

        )

        mae = -mae_scores.mean()


        # ----------------------------------
        # R2
        # ----------------------------------

        r2_scores = cross_val_score(

            model,

            X,

            y,

            cv=kfold,

            scoring="r2"

        )

        r2 = r2_scores.mean()


        results[name] = {

            "mae": round(
                float(mae),
                2
            ),

            "r2": round(
                float(r2),
                2
            )

        }


    # ======================================
    # FIND BEST MODEL
    # ======================================

    best_model_name = min(

        results,

        key=lambda name:
            results[name]["mae"]

    )


    best_model = models[
        best_model_name
    ]


    # ======================================
    # TRAIN BEST MODEL
    # ======================================

    best_model.fit(
        X,
        y
    )


    # ======================================
    # SAVE BEST MODEL
    # ======================================

    joblib.dump(
        best_model,
        MODEL_PATH
    )


    # ======================================
    # RETURN RESULTS
    # ======================================

    return {

        "success": True,

        "records": len(X),

        "folds": folds,

        "best_model":
            best_model_name,

        "results":
            results

    }


# ==========================================
# TRAIN MODEL
# ==========================================

def train_model():

    comparison = compare_models()

    if not comparison.get(
        "success",
        False
    ):

        return comparison


    best_model_name = comparison[
        "best_model"
    ]


    best_result = comparison[
        "results"
    ][
        best_model_name
    ]


    return {

        "success": True,

        "message":
            "Best ML model trained successfully.",

        "records":
            comparison["records"],

        "folds":
            comparison["folds"],

        "model":
            best_model_name,

        "mae":
            best_result["mae"],

        "r2":
            best_result["r2"],

        "all_models":
            comparison["results"]

    }


# ==========================================
# PREDICT STUDY HOURS
# ==========================================

def predict_study_hours(

    sleep_hours,

    exercise_minutes,

    screen_time_hours,

    mood,

    energy

):

    if not os.path.exists(
        MODEL_PATH
    ):

        return None


    try:

        model = joblib.load(
            MODEL_PATH
        )

    except Exception:

        return None


    input_data = pd.DataFrame(

        [[

            sleep_hours,

            exercise_minutes,

            screen_time_hours,

            mood,

            energy

        ]],

        columns=FEATURE_COLUMNS

    )


    try:

        prediction = model.predict(
            input_data
        )

    except Exception:

        return None


    predicted_hours = float(
        prediction[0]
    )


    # ======================================
    # REALISTIC RANGE
    # ======================================

    predicted_hours = max(
        0,
        predicted_hours
    )

    predicted_hours = min(
        24,
        predicted_hours
    )


    return round(
        predicted_hours,
        2
    )


# ==========================================
# LATEST ACTIVITY PREDICTION
# ==========================================

def predict_from_latest_activity(
    activities
):

    if not activities:

        return None


    latest = activities[-1]


    try:

        return predict_study_hours(

            float(
                latest["sleep_hours"]
            ),

            float(
                latest["exercise_minutes"]
            ),

            float(
                latest["screen_time_hours"]
            ),

            float(
                latest["mood"]
            ),

            float(
                latest["energy"]
            )

        )


    except (
        KeyError,
        TypeError,
        ValueError
    ):

        return None


# ==========================================
# MODEL PERFORMANCE
# ==========================================

def get_model_performance():

    comparison = compare_models()


    if not comparison.get(
        "success",
        False
    ):

        return {

            "trained": False,

            "records":
                comparison.get(
                    "records",
                    0
                ),

            "folds": 0,

            "mae": None,

            "r2": None,

            "model": None,

            "all_models": {}

        }


    best_model_name = comparison[
        "best_model"
    ]


    best_result = comparison[
        "results"
    ][
        best_model_name
    ]


    return {

        "trained": True,

        "records":
            comparison["records"],

        "folds":
            comparison["folds"],

        "mae":
            best_result["mae"],

        "r2":
            best_result["r2"],

        "model":
            best_model_name,

        "all_models":
            comparison["results"]

    }
