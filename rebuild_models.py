# rebuild_models.py
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
import os

# ==============================
# 1. Paths
# ==============================
BASE_DIR = r"F:\Machine-Learning-python\Fraud-detection-engine\fraud_backend\models"
os.makedirs(BASE_DIR, exist_ok=True)

# ==============================
# 2. Dummy Training Data
# ==============================
# Replace with your actual training data later
n_features = 10
X = np.random.rand(100, n_features)
y = np.random.randint(0, 2, size=100)

# ==============================
# 3. Fraud Detection Model
# ==============================
fraud_model = RandomForestClassifier(n_estimators=100, random_state=42)
fraud_model.fit(X, y)
joblib.dump(fraud_model, os.path.join(BASE_DIR, "fraud_model.pkl"))

# ==============================
# 4. Scaler
# ==============================
scaler = StandardScaler()
scaler.fit(X)
joblib.dump(scaler, os.path.join(BASE_DIR, "scaler.pkl"))

# ==============================
# 5. Isolation Forest Model
# ==============================
iso_model = IsolationForest(contamination=0.1, random_state=42)
iso_model.fit(X)
joblib.dump(iso_model, os.path.join(BASE_DIR, "isolation_model.pkl"))

# ==============================
# 6. Features List
# ==============================
features = [f"feature_{i}" for i in range(n_features)]
joblib.dump(features, os.path.join(BASE_DIR, "features.pkl"))

# ==============================
# 7. Threshold
# ==============================
threshold = 0.5  # example threshold
joblib.dump(threshold, os.path.join(BASE_DIR, "threshold.pkl"))

print(" All models and files rebuilt successfully in:", BASE_DIR)