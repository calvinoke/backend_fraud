# ==========================================
# LOAD MODELS FOR INFERENCE / API
# ==========================================
import joblib
import os

MODEL_DIR = "models"  # adjust path if needed

# 1 Main fraud prediction model (best model, e.g., XGBoost)
fraud_model = joblib.load(os.path.join(MODEL_DIR, "fraud_model.pkl"))

# 2 Feature scaler
scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.pkl"))

# 3 Isolation Forest anomaly detection model
iso_model = joblib.load(os.path.join(MODEL_DIR, "isolation_model.pkl"))

# 4 Feature list (columns)
features = joblib.load(os.path.join(MODEL_DIR, "features.pkl"))

# 5 Threshold for fraud risk classification
threshold = joblib.load(os.path.join(MODEL_DIR, "threshold.pkl"))

print("✅ All models and related objects loaded successfully!")
print("Features:", features)
print("Threshold:", threshold)