# 🎓 EduAnalytics2026
### AI-Powered Student Performance Prediction & Academic Recommendation System

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Scikit--Learn-orange)
![Framework](https://img.shields.io/badge/Framework-Flask-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📌 Project Overview

EduAnalytics2026 is an intelligent academic analytics platform designed to predict student performance, identify academic risks, and generate personalized learning recommendations using Machine Learning.

The system analyzes student academic information and predicts expected scores, categorizes performance levels, evaluates academic risk, and provides useful recommendations to support better learning outcomes.

## 🎯 Objectives

- Predict students' academic performance using Machine Learning.
- Identify students who may be at academic risk.
- Categorize students based on predicted scores.
- Generate personalized academic recommendations.
- Provide an interactive and user-friendly dashboard.
- Generate downloadable academic performance reports.

## 🚀 Key Features

1. **Student Performance Prediction** – Predicts expected academic scores.
2. **Performance Classification** – Categorizes students into performance levels.
3. **Academic Risk Assessment** – Identifies potential academic difficulties.
4. **Smart Recommendations** – Provides personalized learning suggestions.
5. **Interactive Dashboard** – Displays student performance insights.
6. **PDF Report Generation** – Generates downloadable performance reports.
7. **Data Analysis** – Analyzes academic information for better insights.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | Web application framework |
| Pandas | Data processing |
| NumPy | Numerical operations |
| Scikit-learn | Machine Learning |
| HTML5 | Webpage structure |
| CSS3 | Webpage styling |
| JavaScript | Frontend interactions |
| ReportLab | PDF report generation |
| Joblib | Model serialization |

## 📂 Project Structure

```text
EduAnalytics2026/
│
├── app.py
├── train.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   └── student_data.csv
│
├── models/
│   └── student_model.pkl
│
├── utils/
│   ├── __init__.py
│   ├── predictor.py
│   ├── report_generator.py
│   └── recommendations.py
│
├── templates/
│   ├── index.html
│   ├── dashboard.html
│   └── result.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
└── docs/
    └── PROJECT_DOCUMENTATION.md
```

*Note: Update the structure to match your actual project files.*

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/buntyyadav-cyber/EduAnalytics2026.git
```

### Step 2: Open Project Folder

```bash
cd EduAnalytics2026
```

### Step 3: Create Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate Virtual Environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 6: Train the Machine Learning Model

```bash
python train.py
```

*Run this command if your project requires model training and the training script is available.*

### Step 7: Start the Flask Application

```bash
python app.py
```

### Step 8: Open in Browser

```text
http://127.0.0.1:5000/
```

## 📊 Sample Prediction Output

Example academic prediction:

| Parameter | Result |
|---|---|
| Predicted Score | 85.3 |
| Performance Category | Excellent |
| Academic Risk | Low |
| Total Recommendations | 9 |
| High Priority | 0 |
| Medium Priority | 0 |
| Low Priority | 9 |

## 🧠 Machine Learning Workflow

1. Collect student academic data.
2. Preprocess and clean the dataset.
3. Select relevant input features.
4. Train the Machine Learning model.
5. Evaluate model performance.
6. Predict student academic scores.
7. Assess academic risk.
8. Generate personalized recommendations.
9. Display results through the Flask dashboard.

## 🔮 Future Enhancements

- Advanced Machine Learning models.
- Student performance visualization.
- Attendance-based performance analysis.
- Personalized study schedules.
- Automated academic progress tracking.
- Student and teacher login systems.
- Advanced academic analytics dashboard.

## 👨‍💻 Developer

**Bunty Yadav**

GitHub: [@buntyyadav-cyber](https://github.com/buntyyadav-cyber)

Project: EduAnalytics2026

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

EduAnalytics2026 is an educational and analytical project. Its predictions and recommendations are intended to support academic planning and should not be treated as definitive judgments of a student's abilities or future performance.
