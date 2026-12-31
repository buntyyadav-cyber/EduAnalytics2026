import os
from pathlib import Path


# ==========================================
# EDUPREDICT AI - PROJECT CONFIGURATION
# ==========================================

# Main project directory
BASE_DIR = Path(__file__).resolve().parent


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

class Config:

    # Flask application settings
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "edupredict-ai-development-secret-key"
    )

    DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"

    HOST = "127.0.0.1"

    PORT = 5000

    # Application name
    APP_NAME = "EduPredict AI"

    APP_VERSION = "1.0.0"

    APP_DESCRIPTION = (
        "AI-Powered Student Performance Prediction "
        "and Academic Analytics System"
    )


# ==========================================
# DIRECTORY CONFIGURATION
# ==========================================

DATA_DIR = BASE_DIR / "data"

MODELS_DIR = BASE_DIR / "models"

DATABASE_DIR = BASE_DIR / "database"

TEMPLATES_DIR = BASE_DIR / "templates"

STATIC_DIR = BASE_DIR / "static"

CSS_DIR = STATIC_DIR / "css"

JS_DIR = STATIC_DIR / "js"

IMAGES_DIR = STATIC_DIR / "images"

UTILS_DIR = BASE_DIR / "utils"


# ==========================================
# DATASET CONFIGURATION
# ==========================================

DATASET_PATH = DATA_DIR / "student_performance.csv"

TARGET_COLUMN = "exam_score"


# ==========================================
# MACHINE LEARNING CONFIGURATION
# ==========================================

MODEL_PATH = MODELS_DIR / "student_performance_model.joblib"

MODEL_NAME = "Random Forest Regression"

RANDOM_STATE = 42

TEST_SIZE = 0.20

N_ESTIMATORS = 250

MAX_DEPTH = 15

MIN_SAMPLES_SPLIT = 2

MIN_SAMPLES_LEAF = 2


# ==========================================
# MODEL INPUT FEATURES
# ==========================================

FEATURES = [
    "study_hours",
    "attendance",
    "previous_score",
    "assignment_completion",
    "sleep_hours",
    "practice_tests",
    "internet_access",
    "extracurricular"
]


# ==========================================
# PREDICTION CONFIGURATION
# ==========================================

MIN_SCORE = 0

MAX_SCORE = 100

MIN_STUDY_HOURS = 0

MAX_STUDY_HOURS = 24

MIN_SLEEP_HOURS = 0

MAX_SLEEP_HOURS = 24


# ==========================================
# PERFORMANCE CATEGORIES
# ==========================================

def get_performance_category(score):

    if score >= 85:
        return "Excellent"

    elif score >= 70:
        return "Good"

    elif score >= 50:
        return "Average"

    else:
        return "Needs Improvement"


# ==========================================
# ACADEMIC RISK ASSESSMENT
# ==========================================

def get_academic_risk(score):

    if score >= 70:
        return "Low"

    elif score >= 50:
        return "Medium"

    else:
        return "High"


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DATABASE_PATH = DATABASE_DIR / "edupredict.db"

DATABASE_URI = f"sqlite:///{DATABASE_PATH.as_posix()}"


# ==========================================
# CREATE REQUIRED DIRECTORIES
# ==========================================

REQUIRED_DIRECTORIES = [
    DATA_DIR,
    MODELS_DIR,
    DATABASE_DIR,
    TEMPLATES_DIR,
    CSS_DIR,
    JS_DIR,
    IMAGES_DIR,
    UTILS_DIR
]


def create_project_directories():

    for directory in REQUIRED_DIRECTORIES:
        directory.mkdir(parents=True, exist_ok=True)


# ==========================================
# APPLICATION INFORMATION
# ==========================================

def get_project_info():

    return {
        "name": Config.APP_NAME,
        "version": Config.APP_VERSION,
        "description": Config.APP_DESCRIPTION,
        "algorithm": MODEL_NAME,
        "target": TARGET_COLUMN,
        "features": FEATURES,
        "model_path": str(MODEL_PATH),
        "database_path": str(DATABASE_PATH)
    }


# Create required directories automatically
create_project_directories()