# AI Fraud Detection System

## Repository

[https://github.com/calvinoke/fraud_backend.git](https://github.com/calvinoke/fraud_backend.git)

This project is an AI-powered Fraud Detection platform built with **FastAPI, Machine Learning, and React**. It allows users to register, authenticate, submit transactions, and receive fraud predictions using trained ML models.

---

# 1. Clone the Repository

```bash
git clone https://github.com/calvinoke/fraud_backend.git
cd fraud_backend
```

---

# 2. Create Python Virtual Environment

```bash
python -m venv frauded
```

Activate the environment.

### Windows

```bash
frauded\Scripts\activate
```

### Linux / Mac

```bash
source frauded/bin/activate
```

---

# 3. Install Dependencies

```bash
pip install -r requirements.txt
```

If requirements file is missing install manually:

```bash
pip install fastapi uvicorn pandas numpy scikit-learn xgboost imbalanced-learn sqlalchemy psycopg2-binary python-jose passlib[bcrypt] python-multipart joblib
```

---

# 4. Project Structure

```
fraud_backend
│
├── app
│   ├── core
│   │   ├── config.py
│   │   └── security.py
│   │
│   ├── database
│   │   ├── db.py
│   │   └── models.py
│   │
│   ├── routers
│   │   ├── auth_routes.py
│   │   ├── prediction_routes.py
│   │   ├── stats_routes.py
│   │   └── websocket_routes.py
│   │
│   ├── services
│   │   └── websocket_manager.py
│   │
│   └── main.py
│
├── data
│   └── creditcard.csv
│
├── models
│   ├── fraud_model.pkl
│   ├── scaler.pkl
│   ├── features.pkl
│   ├── isolation_model.pkl
│   └── threshold.pkl
│
├── training
│   └── train_model.py
│
└── README.md
```

---

# 5. Train the Machine Learning Model (Optional)

If models are not present in the **models/** folder you must train them.

```bash
cd training
python train_model.py
```

This will generate:

* fraud_model.pkl
* scaler.pkl
* features.pkl
* isolation_model.pkl
* threshold.pkl

---

# 6. Run the FastAPI Server

From the project root:

```bash
uvicorn app.main:app --reload --port 8000
```

Server will start at:

```
http://localhost:8000
```

Interactive API docs:

```
http://localhost:8000/docs
```

---

# 7. API Authentication Flow

### Register

POST `/register`

```json
{
  "username": "testuser",
  "password": "password123"
}
```

### Login

POST `/login`

```json
{
  "username": "testuser",
  "password": "password123"
}
```

Response:

```json
{
  "access_token": "JWT_TOKEN",
  "token_type": "bearer"
}
```

Use this token in requests:

```
Authorization: Bearer JWT_TOKEN
```

---

# 8. Prediction Endpoints

## Single Transaction

POST `/predict`

Body:

```
[100.5, 14, 0, 0, 85, 5, 32, 1, 0, 0]
```

Response:

```json
{
  "label": "Legitimate",
  "fraud_probability": 0.02,
  "risk": "LOW"
}
```

---

## Batch Prediction

POST `/predict-batch`

Upload CSV file containing transaction features.

Response:

```json
{
  "total_transactions": 10,
  "results": []
}
```

---

# 9. Statistics Endpoints

### Fraud Statistics

GET `/stats`

### Recent Predictions

GET `/recent`

---

# 10. WebSocket Real-Time Alerts

Connect to:

```
ws://localhost:8000/ws/{token}
```

The server will push fraud alerts in real time.

---

# 11. Frontend

The frontend (React) communicates with the API using Axios and JWT authentication.

Typical base URL:

```
http://localhost:8000
```

---

# 12. Technology Stack

Backend

* FastAPI
* Python
* SQLAlchemy
* PostgreSQL
* JWT Authentication

Machine Learning

* Scikit-Learn
* XGBoost
* Isolation Forest
* SMOTE

Frontend

* React
* Axios

---

# 13. Future Improvements

* Kafka streaming for real-time fraud detection
* Redis caching
* Grafana fraud monitoring dashboards
* Kubernetes deployment

---

# 14. System Architecture

The AI Fraud Detection system follows a modern **ML + API + Dashboard architecture**.

```
                +----------------------+
                |   React Dashboard    |
                |  (Fraud Monitoring)  |
                +----------+-----------+
                           |
                           | REST API (Axios)
                           |
+--------------------------v---------------------------+
|                     FastAPI Backend                  |
|------------------------------------------------------|
| Authentication (JWT)                                 |
| Fraud Prediction API                                 |
| Batch CSV Detection                                  |
| Statistics API                                       |
| WebSocket Real‑Time Alerts                           |
+--------------------------+---------------------------+
                           |
                           |
                +----------v-----------+
                |  Machine Learning    |
                |----------------------|
                | XGBoost Classifier   |
                | Isolation Forest     |
                | SMOTE Balancing      |
                | Feature Scaling      |
                +----------+-----------+
                           |
                           |
                +----------v-----------+
                |    PostgreSQL DB     |
                |----------------------|
                | Users                |
                | Prediction Logs      |
                | Fraud Statistics     |
                +----------------------+
```

---

# 15. Fraud Detection Pipeline

The Machine Learning pipeline used in this system follows these stages:

1. **Dataset Loading**

   * Credit Card Fraud dataset

2. **Data Preprocessing**

   * Remove missing values
   * Feature normalization
   * Train/Test split

3. **Handling Class Imbalance**

   * SMOTE (Synthetic Minority Oversampling Technique)

4. **Model Training**

   * XGBoost classifier for fraud classification

5. **Anomaly Detection**

   * Isolation Forest detects unusual transactions

6. **Model Export**

Saved models:

* `fraud_model.pkl`
* `scaler.pkl`
* `features.pkl`
* `isolation_model.pkl`
* `threshold.pkl`

These models are loaded by the FastAPI backend during prediction.

---

# 16. Example API Workflow

Typical flow when a user interacts with the system:

1. User registers an account
2. User logs in and receives a JWT token
3. Token is stored in frontend
4. User submits transaction
5. FastAPI loads trained model
6. Model predicts fraud probability
7. Result returned to dashboard
8. Fraud alerts sent via WebSocket

---

# 17. Postman Testing

To test APIs quickly you can use **Postman**.

Important endpoints:

| Endpoint       | Method | Description                |
| -------------- | ------ | -------------------------- |
| /register      | POST   | Register user              |
| /login         | POST   | Login user                 |
| /me            | GET    | Current logged user        |
| /predict       | POST   | Predict single transaction |
| /predict-batch | POST   | Upload CSV transactions    |
| /stats         | GET    | Fraud statistics           |
| /recent        | GET    | Recent predictions         |

---

# 18. Deployment (Future Production Setup)

Recommended production architecture:

```
React Frontend
      |
      |
NGINX Reverse Proxy
      |
      |
FastAPI (Docker Container)
      |
      |
Redis Cache
      |
      |
PostgreSQL Database
      |
      |
ML Models Storage
```

Optional production tools:

* Docker
* Kubernetes
* Kafka streaming
* Redis caching
* Grafana monitoring

---

# 19. Screenshots

You can add screenshots of your dashboard here after building the frontend.

Example:

* Fraud Detection Dashboard
* Transaction Risk Score
* Fraud Alerts Panel

---

# 20. Dataset

This project uses the **Credit Card Fraud Detection Dataset** commonly used in machine learning research.

Dataset characteristics:

* Transactions made by European cardholders
* Highly imbalanced dataset
* Fraud cases are a very small percentage of total transactions

Typical features:

* Time
* Amount
* V1–V28 (PCA transformed features)

Target label:

* `0` → Legitimate Transaction
* `1` → Fraudulent Transaction

The dataset is used to train the ML model located in:

```
training/train_model.py
```

---

# 21. Model Performance Metrics

After training, the model is evaluated using several performance metrics.

Important metrics for fraud detection:

| Metric    | Purpose                                   |
| --------- | ----------------------------------------- |
| Accuracy  | Overall correct predictions               |
| Precision | How many predicted frauds are truly fraud |
| Recall    | Ability to detect fraud transactions      |
| F1 Score  | Balance between precision and recall      |
| ROC-AUC   | Model discrimination capability           |

Example performance (varies depending on training):

```
Accuracy : 0.999
Precision: 0.92
Recall   : 0.89
ROC-AUC  : 0.98
```

These metrics ensure the model detects fraud while minimizing false positives.

---

# 22. How the AI Detects Fraud

The system uses **two complementary ML techniques**.

### 1. Supervised Learning

**XGBoost Classifier** learns patterns from historical labeled transactions.

It detects:

* abnormal transaction amounts
* unusual feature combinations
* hidden fraud patterns

### 2. Anomaly Detection

**Isolation Forest** detects outliers that do not follow normal transaction behavior.

Useful for:

* previously unseen fraud patterns
* zero‑day fraud behavior

Combining both approaches improves fraud detection accuracy.

---

# 23. GitHub Project Badges

You can add badges at the top of your README to make the repository look more professional.

Example badges:

```
![Python](https://img.shields.io/badge/Python-3.10-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-API-green)
![Machine Learning](https://img.shields.io/badge/ML-ScikitLearn-orange)
![React](https://img.shields.io/badge/Frontend-React-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)
```

---

# Author

**Calvin Oker**

GitHub:

[https://github.com/calvinoke](https://github.com/calvinoke)
