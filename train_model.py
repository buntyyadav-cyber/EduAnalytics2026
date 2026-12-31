import json
import logging

import joblib
import numpy as np
import pandas as pd

from datetime import datetime
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from config import (
    DATASET_PATH,
    MODEL_PATH,
    DATA_DIR,
    MODELS_DIR,
    FEATURES,
    TARGET_COLUMN,
    RANDOM_STATE,
    TEST_SIZE,
    N_ESTIMATORS,
    MAX_DEPTH,
    MIN_SAMPLES_SPLIT,
    MIN_SAMPLES_LEAF
)


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# ==========================================
# DATASET GENERATION
# ==========================================

def generate_dataset(number_of_records=3000):
    """
    Generate synthetic student performance data.

    This dataset is intended for educational
    demonstration and model development only.
    """

    logger.info("Generating synthetic student dataset...")

    rng = np.random.default_rng(RANDOM_STATE)

    study_hours = rng.uniform(0.5, 10, number_of_records)

    attendance = rng.uniform(40, 100, number_of_records)

    previous_score = rng.uniform(25, 100, number_of_records)

    assignment_completion = rng.uniform(
        30, 100, number_of_records
    )

    sleep_hours = rng.uniform(4, 10, number_of_records)

    practice_tests = rng.integers(
        0, 16, number_of_records
    )

    internet_access = rng.integers(
        0, 2, number_of_records
    )

    extracurricular = rng.integers(
        0, 2, number_of_records
    )

    # Generate examination scores using a
    # demonstration relationship between features.

    exam_score = (
        12
        + study_hours * 3.2
        + attendance * 0.16
        + previous_score * 0.18
        + assignment_completion * 0.12
        + sleep_hours * 1.1
        + practice_tests * 0.75
        + internet_access * 2
        - extracurricular * 1
        + rng.normal(0, 5, number_of_records)
    )

    exam_score = np.clip(exam_score, 0, 100)

    dataset = pd.DataFrame({
        "study_hours": study_hours.round(2),
        "attendance": attendance.round(2),
        "previous_score": previous_score.round(2),
        "assignment_completion": assignment_completion.round(2),
        "sleep_hours": sleep_hours.round(2),
        "practice_tests": practice_tests,
        "internet_access": internet_access,
        "extracurricular": extracurricular,
        "exam_score": exam_score.round(2)
    })

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    dataset.to_csv(DATASET_PATH, index=False)

    logger.info(
        "Dataset generated successfully: %s",
        DATASET_PATH
    )

    return dataset


# ==========================================
# LOAD DATASET
# ==========================================

def load_dataset():
    """
    Load the student performance dataset.
    Generate it if the CSV file does not exist.
    """

    if not DATASET_PATH.exists():

        logger.warning(
            "Dataset not found. Creating demonstration dataset."
        )

        return generate_dataset()

    logger.info("Loading dataset...")

    dataset = pd.read_csv(DATASET_PATH)

    required_columns = FEATURES + [TARGET_COLUMN]

    missing_columns = [
        column
        for column in required_columns
        if column not in dataset.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing dataset columns: {missing_columns}"
        )

    dataset = dataset[required_columns].copy()

    dataset = dataset.replace(
        [np.inf, -np.inf],
        np.nan
    )

    dataset = dataset.dropna()

    if len(dataset) < 20:
        raise ValueError(
            "Dataset must contain at least 20 valid records."
        )

    if not dataset[required_columns].apply(
        lambda column: pd.api.types.is_numeric_dtype(column)
    ).all():
        raise ValueError(
            "All model input columns must contain numeric data."
        )

    if not dataset[TARGET_COLUMN].between(0, 100).all():
        raise ValueError(
            "Exam scores must be between 0 and 100."
        )

    logger.info(
        "Dataset loaded successfully. Records: %s",
        len(dataset)
    )

    return dataset


# ==========================================
# MODEL TRAINING
# ==========================================

def train_model():
    """
    Train and evaluate Random Forest Regression.
    """

    logger.info("=" * 55)
    logger.info("EDUPREDICT AI - MODEL TRAINING")
    logger.info("=" * 55)

    dataset = load_dataset()

    X = dataset[FEATURES]

    y = dataset[TARGET_COLUMN]

    # Split dataset into training and testing sets.

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE
    )

    logger.info("Training records: %s", len(X_train))

    logger.info("Testing records: %s", len(X_test))

    # Initialize Random Forest Regressor.

    model = RandomForestRegressor(
        n_estimators=N_ESTIMATORS,
        max_depth=MAX_DEPTH,
        min_samples_split=MIN_SAMPLES_SPLIT,
        min_samples_leaf=MIN_SAMPLES_LEAF,
        random_state=RANDOM_STATE,
        n_jobs=-1
    )

    # Train the model.

    logger.info("Training Random Forest model...")

    model.fit(X_train, y_train)

    # Make predictions.

    predictions = model.predict(X_test)

    predictions = np.clip(predictions, 0, 100)

    # ======================================
    # MODEL EVALUATION
    # ======================================

    mae = mean_absolute_error(y_test, predictions)

    rmse = np.sqrt(
        mean_squared_error(y_test, predictions)
    )

    r2 = r2_score(y_test, predictions)

    metrics = {
        "mae": round(float(mae), 4),
        "rmse": round(float(rmse), 4),
        "r2_score": round(float(r2), 4),
        "training_records": int(len(X_train)),
        "testing_records": int(len(X_test)),
        "total_records": int(len(dataset))
    }

    logger.info("-" * 55)

    logger.info("MODEL EVALUATION RESULTS")

    logger.info("MAE: %.4f", mae)

    logger.info("RMSE: %.4f", rmse)

    logger.info("R2 Score: %.4f", r2)

    logger.info("-" * 55)

    # ======================================
    # FEATURE IMPORTANCE
    # ======================================

    feature_importance = {
        feature: round(float(importance), 6)
        for feature, importance in zip(
            FEATURES,
            model.feature_importances_
        )
    }

    feature_importance = dict(
        sorted(
            feature_importance.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )

    # ======================================
    # SAVE TRAINED MODEL
    # ======================================

    MODELS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    model_package = {
        "model": model,
        "features": FEATURES,
        "target": TARGET_COLUMN,
        "metrics": metrics,
        "feature_importance": feature_importance,
        "model_name": "Random Forest Regression",
        "trained_at": datetime.now().isoformat(),
        "dataset_type": "Synthetic educational demonstration"
    }

    joblib.dump(
        model_package,
        MODEL_PATH
    )

    logger.info("Model saved successfully: %s", MODEL_PATH)

    # ======================================
    # SAVE METRICS AS JSON
    # ======================================

    metrics_path = MODELS_DIR / "model_metrics.json"

    with open(
        metrics_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            {
                "metrics": metrics,
                "feature_importance": feature_importance,
                "model_name": "Random Forest Regression",
                "dataset_type": "Synthetic educational demonstration",
                "trained_at": model_package["trained_at"]
            },
            file,
            indent=4
        )

    logger.info("Metrics saved: %s", metrics_path)

    logger.info("=" * 55)

    logger.info("MODEL TRAINING COMPLETED SUCCESSFULLY")

    logger.info("=" * 55)

    return model_package


# ==========================================
# MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    try:

        trained_package = train_model()

        print("\n=========================================")
        print("       EDUPREDICT AI - TRAINING")
        print("=========================================")

        print("\nModel:", trained_package["model_name"])

        print(
            "Dataset records:",
            trained_package["metrics"]["total_records"]
        )

        print(
            "MAE:",
            trained_package["metrics"]["mae"]
        )

        print(
            "RMSE:",
            trained_package["metrics"]["rmse"]
        )

        print(
            "R2 Score:",
            trained_package["metrics"]["r2_score"]
        )

        print("\nModel saved at:")

        print(MODEL_PATH)

        print("\n=========================================")

    except Exception as error:

        logger.exception("Model training failed: %s", error)

        print("\nERROR:", error)