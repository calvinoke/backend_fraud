# ==========================================
# OFFLINE TRAINING PIPELINE (PRODUCTION READY)
# ==========================================

import os
import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from xgboost import XGBClassifier

from sklearn.metrics import roc_auc_score
from imblearn.over_sampling import SMOTE


# ==========================================
# 1 LOAD DATASET
# ==========================================

DATA_PATH = "../data/creditcard.csv"

print("Loading dataset...")
df = pd.read_csv(DATA_PATH)

print("Dataset loaded")
print("Shape:", df.shape)
print("Columns:", df.columns)


# ==========================================
# 2 DETECT FRAUD COLUMN
# ==========================================

possible_targets = [
    "Class","Fraud","fraud","isFraud","is_fraud","target","label"
]

target_col = None

for col in possible_targets:
    if col in df.columns:
        target_col = col
        break

if target_col is None:
    raise Exception("No fraud column found in dataset")

print("Fraud column:", target_col)


# ==========================================
# 3 DROP ID COLUMNS
# ==========================================

if "transaction_id" in df.columns:
    df = df.drop(columns=["transaction_id"])


# ==========================================
# 4 ENCODE CATEGORICAL FEATURES
# ==========================================

categorical_cols = df.select_dtypes(include=["object","string"]).columns

if len(categorical_cols) > 0:
    print("Encoding categorical columns:", list(categorical_cols))
    df = pd.get_dummies(df, columns=categorical_cols)


# ==========================================
# 5 SPLIT FEATURES & TARGET
# ==========================================

X = df.drop(columns=[target_col])
y = df[target_col]

print("Feature columns:", list(X.columns))


# ==========================================
# 6 TRAIN TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# ==========================================
# 7 FEATURE SCALING
# ==========================================

scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)


# ==========================================
# 8 HANDLE IMBALANCE
# ==========================================

sm = SMOTE(random_state=42)

X_train_res, y_train_res = sm.fit_resample(X_train_scaled, y_train)


# ==========================================
# 9 TRAIN MODELS
# ==========================================

models = {}

lr = LogisticRegression(max_iter=1000)
lr.fit(X_train_res, y_train_res)
models["LogisticRegression"] = lr

rf = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    n_jobs=-1
)

rf.fit(X_train_res, y_train_res)
models["RandomForest"] = rf


# ==========================================
# 10 XGBOOST HYPERPARAMETER SEARCH
# ==========================================

xgb = XGBClassifier(eval_metric="logloss")

param_grid = {
    "n_estimators":[200,300],
    "max_depth":[4,6,8],
    "learning_rate":[0.01,0.05,0.1],
    "subsample":[0.7,0.8,1],
    "colsample_bytree":[0.7,0.8,1]
}

search = RandomizedSearchCV(
    xgb,
    param_grid,
    n_iter=10,
    scoring="roc_auc",
    cv=3,
    n_jobs=-1,
    verbose=1
)

search.fit(X_train_res, y_train_res)

best_xgb = search.best_estimator_

models["XGBoost"] = best_xgb


# ==========================================
# 11 ANOMALY MODEL
# ==========================================

iso_model = IsolationForest(
    n_estimators=200,
    contamination=0.002,
    random_state=42
)

iso_model.fit(X_train_scaled)


# ==========================================
# 12 MODEL EVALUATION
# ==========================================

results = {}

for name, model in models.items():

    y_prob = model.predict_proba(X_test_scaled)[:,1]
    roc = roc_auc_score(y_test, y_prob)

    results[name] = roc

    print(f"\n{name} ROC-AUC:", roc)


# ==========================================
# 13 SELECT BEST MODEL
# ==========================================

best_model_name = max(results, key=results.get)
best_model = models[best_model_name]

print("\nBest Model:", best_model_name)


# ==========================================
# 14 SAVE MODELS
# ==========================================

MODEL_DIR = "../models"
os.makedirs(MODEL_DIR, exist_ok=True)

joblib.dump(best_model, f"{MODEL_DIR}/fraud_model.pkl")
joblib.dump(scaler, f"{MODEL_DIR}/scaler.pkl")
joblib.dump(iso_model, f"{MODEL_DIR}/isolation_model.pkl")
joblib.dump(list(X.columns), f"{MODEL_DIR}/features.pkl")

threshold = 0.5
joblib.dump(threshold, f"{MODEL_DIR}/threshold.pkl")

print("\nModels saved successfully!")