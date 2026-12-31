import json
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file
)

from config import Config, DATABASE_PATH, MODEL_PATH
from utils.predictor import get_predictor
from utils.recommendations import get_student_recommendations
from utils.report_generator import generate_student_report


# ==========================================
# FLASK APPLICATION CONFIGURATION
# ==========================================

app = Flask(__name__)

app.config["SECRET_KEY"] = Config.SECRET_KEY
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# MODEL INITIALIZATION
# ==========================================

predictor = None
model_error = None

try:
    predictor = get_predictor()
    print("EduPredict AI model loaded successfully.")

except Exception as error:
    model_error = str(error)
    print("Model is not ready:", model_error)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db_connection():

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

def initialize_database():

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS predictions (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            student_name TEXT NOT NULL,

            student_data TEXT NOT NULL,

            predicted_score REAL NOT NULL,

            performance_category TEXT NOT NULL,

            academic_risk TEXT NOT NULL,

            recommendations TEXT NOT NULL,

            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

    print("Database initialized successfully.")


initialize_database()


# ==========================================
# DATABASE HELPER FUNCTIONS
# ==========================================

def save_prediction(
    student_name,
    student_data,
    prediction,
    recommendations
):

    connection = get_db_connection()

    cursor = connection.execute(
        """
        INSERT INTO predictions (
            student_name,
            student_data,
            predicted_score,
            performance_category,
            academic_risk,
            recommendations,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            student_name,
            json.dumps(student_data),
            prediction["predicted_score"],
            prediction["performance_category"],
            prediction["academic_risk"],
            json.dumps(recommendations),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    )

    prediction_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return prediction_id


def get_prediction_by_id(prediction_id):

    connection = get_db_connection()

    record = connection.execute(
        "SELECT * FROM predictions WHERE id = ?",
        (prediction_id,)
    ).fetchone()

    connection.close()

    return record


def get_all_predictions():

    connection = get_db_connection()

    records = connection.execute(
        """
        SELECT *
        FROM predictions
        ORDER BY id DESC
        """
    ).fetchall()

    connection.close()

    return records


# ==========================================
# DASHBOARD ROUTE
# ==========================================

@app.route("/")
def index():

    connection = get_db_connection()

    total_predictions = connection.execute(
        "SELECT COUNT(*) FROM predictions"
    ).fetchone()[0]

    average_score = connection.execute(
        "SELECT AVG(predicted_score) FROM predictions"
    ).fetchone()[0]

    high_risk_count = connection.execute(
        """
        SELECT COUNT(*)
        FROM predictions
        WHERE academic_risk = 'High'
        """
    ).fetchone()[0]

    recent_predictions = connection.execute(
        """
        SELECT *
        FROM predictions
        ORDER BY id DESC
        LIMIT 5
        """
    ).fetchall()

    connection.close()

    dashboard_data = {
        "total_predictions": total_predictions,
        "average_score": round(average_score, 2)
        if average_score is not None else 0,
        "high_risk_count": high_risk_count,
        "model_ready": predictor is not None,
        "model_error": model_error,
        "recent_predictions": recent_predictions
    }

    return render_template(
        "index.html",
        dashboard=dashboard_data
    )


# ==========================================
# STUDENT PREDICTION ROUTE
# ==========================================

@app.route("/predict", methods=["GET", "POST"])
def predict():

    if request.method == "POST":

        if predictor is None:

            flash(
                "Prediction model is not available. "
                "Please train the model first.",
                "danger"
            )

            return redirect(url_for("predict"))

        try:

            student_name = request.form.get(
                "student_name", ""
            ).strip()

            if not student_name:
                raise ValueError("Student name is required.")

            student_data = {
                "study_hours": float(
                    request.form.get("study_hours", 0)
                ),

                "attendance": float(
                    request.form.get("attendance", 0)
                ),

                "previous_score": float(
                    request.form.get("previous_score", 0)
                ),

                "assignment_completion": float(
                    request.form.get("assignment_completion", 0)
                ),

                "sleep_hours": float(
                    request.form.get("sleep_hours", 0)
                ),

                "practice_tests": int(
                    request.form.get("practice_tests", 0)
                ),

                "internet_access": int(
                    request.form.get("internet_access", 0)
                ),

                "extracurricular": int(
                    request.form.get("extracurricular", 0)
                )
            }

            prediction = predictor.predict(student_data)

            recommendations = get_student_recommendations(
                student_data,
                prediction["predicted_score"]
            )

            prediction_id = save_prediction(
                student_name,
                student_data,
                prediction,
                recommendations
            )

            return redirect(
                url_for(
                    "result",
                    prediction_id=prediction_id
                )
            )

        except (ValueError, TypeError) as error:

            flash(str(error), "danger")

        except Exception as error:

            app.logger.exception("Prediction failed.")

            flash(
                f"Prediction failed: {str(error)}",
                "danger"
            )

    return render_template(
        "predict.html",
        model_ready=predictor is not None
    )


# ==========================================
# PREDICTION RESULT ROUTE
# ==========================================

@app.route("/result/<int:prediction_id>")
def result(prediction_id):

    record = get_prediction_by_id(prediction_id)

    if record is None:

        flash("Prediction record not found.", "danger")

        return redirect(url_for("history"))

    student_data = json.loads(record["student_data"])

    recommendations = json.loads(
        record["recommendations"]
    )

    prediction = {
        "predicted_score": record["predicted_score"],
        "performance_category": record["performance_category"],
        "academic_risk": record["academic_risk"],
        "model_name": Config.APP_NAME
    }

    return render_template(
        "result.html",
        record=record,
        student_data=student_data,
        prediction=prediction,
        recommendations=recommendations
    )


# ==========================================
# ANALYTICS ROUTE
# ==========================================

@app.route("/analytics")
def analytics():

    records = get_all_predictions()

    scores = [
        float(record["predicted_score"])
        for record in records
    ]

    category_counts = {
        "Excellent": 0,
        "Good": 0,
        "Average": 0,
        "Needs Improvement": 0
    }

    risk_counts = {
        "Low": 0,
        "Medium": 0,
        "High": 0
    }

    for record in records:

        category = record["performance_category"]
        risk = record["academic_risk"]

        if category in category_counts:
            category_counts[category] += 1

        if risk in risk_counts:
            risk_counts[risk] += 1

    analytics_data = {
        "total_predictions": len(records),

        "average_score": round(
            sum(scores) / len(scores), 2
        ) if scores else 0,

        "category_counts": category_counts,

        "risk_counts": risk_counts,

        "scores": scores
    }

    return render_template(
        "analytics.html",
        analytics=analytics_data
    )


# ==========================================
# PREDICTION HISTORY ROUTE
# ==========================================

@app.route("/history")
def history():

    records = get_all_predictions()

    return render_template(
        "history.html",
        predictions=records
    )


# ==========================================
# PDF REPORT ROUTE
# ==========================================

@app.route("/report/<int:prediction_id>")
def download_report(prediction_id):

    record = get_prediction_by_id(prediction_id)

    if record is None:

        flash("Prediction record not found.", "danger")

        return redirect(url_for("history"))

    try:

        student_data = json.loads(
            record["student_data"]
        )

        recommendations = json.loads(
            record["recommendations"]
        )

        prediction = {
            "predicted_score": record["predicted_score"],
            "performance_category": record["performance_category"],
            "academic_risk": record["academic_risk"],
            "model_name": "Random Forest Regression"
        }

        output_path = (
            REPORT_DIR /
            f"student_report_{prediction_id}.pdf"
        )

        generate_student_report(
            student_data,
            prediction,
            recommendations,
            str(output_path),
            record["student_name"]
        )

        return send_file(
            output_path,
            as_attachment=True,
            download_name=(
                f"EduPredict_Report_{prediction_id}.pdf"
            )
        )

    except Exception as error:

        app.logger.exception("PDF report generation failed.")

        flash(
            f"Unable to generate report: {str(error)}",
            "danger"
        )

        return redirect(
            url_for(
                "result",
                prediction_id=prediction_id
            )
        )


# ==========================================
# ABOUT ROUTE
# ==========================================

@app.route("/about")
def about():

    project_info = {
        "name": Config.APP_NAME,
        "version": Config.APP_VERSION,
        "description": Config.APP_DESCRIPTION,
        "algorithm": "Random Forest Regression",
        "model_ready": predictor is not None
    }

    return render_template(
        "about.html",
        project=project_info
    )


# ==========================================
# ERROR HANDLERS
# ==========================================

@app.errorhandler(404)
def page_not_found(error):

    return render_template(
        "404.html"
    ), 404


@app.errorhandler(500)
def internal_server_error(error):

    app.logger.exception("Internal server error.")

    return (
        "Something went wrong. Please try again.",
        500
    )


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":

    print("\n" + "=" * 50)
    print("          EDUPREDICT AI")
    print(" Student Performance Prediction System")
    print("=" * 50)

    print("Server: http://127.0.0.1:5000")

    if predictor is not None:
        print("Model Status: READY")
    else:
        print("Model Status: NOT READY")
        print("Run: python train_model.py")

    print("=" * 50)

    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )