from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from pydantic import BaseModel
import pandas as pd
import numpy as np
from datetime import datetime
from sqlalchemy import text
from ..database.db import engine
from ..database.models import predictions_table
from ..core.security import get_current_user
from ..services.websocket_manager import manager
import asyncio
import joblib
import os
#import uuid
#from aiokafka import AIOKafkaProducer
#import json
#import logging

router = APIRouter()

# ==========================================
# 1. LOAD ALL MODELS (absolute path)
# ==========================================
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_DIR = os.path.join(PROJECT_ROOT, "models")

fraud_model_path = os.path.join(MODEL_DIR, "fraud_model.pkl")
scaler_path = os.path.join(MODEL_DIR, "scaler.pkl")
isolation_model_path = os.path.join(MODEL_DIR, "isolation_model.pkl")
features_path = os.path.join(MODEL_DIR, "features.pkl")
threshold_path = os.path.join(MODEL_DIR, "threshold.pkl")

# Optional: check if models exist
for path in [fraud_model_path, scaler_path, isolation_model_path, features_path, threshold_path]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Model file not found: {path}")

fraud_model = joblib.load(fraud_model_path)
scaler = joblib.load(scaler_path)
isolation_model = joblib.load(isolation_model_path)
features = joblib.load(features_path)
threshold = joblib.load(threshold_path)

# ==========================================
# 2. HELPER FUNCTION: FRAUD RISK
# ==========================================
def fraud_risk(prob: float, threshold_val: float = threshold):
    if prob < threshold_val * 0.6:
        return "LOW"
    elif prob < threshold_val:
        return "MEDIUM"
    else:
        return "HIGH"

# ==========================================
# 3. SINGLE PREDICTION
# ==========================================
class FeaturesInput(BaseModel):
    features_input: list[float]

@router.post("/predict")
async def predict(request: FeaturesInput, current_user: str = Depends(get_current_user)):
    # Load models and features
    features = joblib.load("models/features.pkl")
    scaler = joblib.load("models/scaler.pkl")
    fraud_model = joblib.load("models/fraud_model.pkl")
    isolation_model = joblib.load("models/isolation_model.pkl")
    
    # Validate input length matches expected features
    if len(request.features_input) != 30:
        raise HTTPException(
            status_code=400,
            detail=f"Expected 30 features, got {len(request.features_input)}"
        )

    # Create DataFrame with correct feature order
    data_dict = dict(zip(features, request.features_input))
    data = pd.DataFrame([data_dict])[features].values

    # Scale features
    scaled = scaler.transform(data)

    # Fraud prediction
    pred = fraud_model.predict(scaled)[0]
    prob = fraud_model.predict_proba(scaled)[0][1]

    # Anomaly detection
    iso_pred = isolation_model.predict(scaled)[0]
    iso_pred = 1 if iso_pred == -1 else 0  # Convert IsolationForest output (-1=anomaly, 1=normal)

    # Combine predictions
    final_pred = int(np.logical_or(pred, iso_pred))
    risk = fraud_risk(prob)  # Your risk calculation function
    label = "Fraud" if final_pred == 1 else "Legitimate"

    # Save to DB
    with engine.connect() as conn:
        conn.execute(predictions_table.insert().values(
            features=list(request.features_input),
            fraud_prediction=int(final_pred),
            fraud_probability=float(prob),
            label=label,
            created_at=datetime.utcnow()
        ))
        conn.commit()

    # WebSocket notification
    asyncio.create_task(manager.send_personal_message(current_user, {
        "type": "new_prediction",
        "fraud_probability": float(prob),
        "risk_level": risk
    }))

    return {
        "label": label,
        "fraud_probability": float(prob),
        "risk": risk,
        "features_used": features  # Return feature names for reference
    }
# ==========================================
# 4. BATCH PREDICTION
# ==========================================
@router.post("/predict-batch")
async def predict_batch(file: UploadFile = File(...), current_user: str = Depends(get_current_user)):
    try:
        # Load features from saved model
        features = joblib.load("models/features.pkl")
        
        # Read CSV file
        df = pd.read_csv(file.file, dtype=str)
        
        # Validate column count
        if df.shape[1] != len(features):
            raise HTTPException(
                status_code=400,
                detail=f"CSV must have {len(features)} columns. Found {df.shape[1]} columns."
            )
        
        # Ensure feature order matches and convert to float
        df = df[features].astype(float)
        
        # Scale features
        scaled = scaler.transform(df.values)
        
        # Fraud prediction
        preds = fraud_model.predict(scaled)
        probs = fraud_model.predict_proba(scaled)[:, 1]
        
        # Anomaly detection
        iso_preds = np.where(isolation_model.predict(scaled) == -1, 1, 0)
        
        # Combine predictions
        final_preds = np.logical_or(preds, iso_preds).astype(int)
        
        # Prepare results
        results = []
        with engine.connect() as conn:
            for i in range(len(final_preds)):
                label = "Fraud" if final_preds[i] == 1 else "Legitimate"
                risk = fraud_risk(probs[i])
                conn.execute(
                    predictions_table.insert().values(
                        transaction_id=f"TX-{i+1}",  # Add sequential ID
                        features=df.iloc[i].tolist(),
                        fraud_prediction=int(final_preds[i]),
                        fraud_probability=float(probs[i]),
                        label=label,
                        created_at=datetime.utcnow(),
                        user_id=current_user.id  # Associate with current user
                    )
                )
                results.append({
                    "transaction_id": f"TX-{i+1}",  # Sequential ID
                    "label": label,
                    "fraud_probability": float(probs[i]),
                    "risk": risk
                })
            conn.commit()
        
        # Send WebSocket batch alert
        asyncio.create_task(manager.send_personal_message(current_user, {
            "type": "batch_prediction",
            "total_transactions": len(results),
            "fraud_count": sum(final_preds)
        }))
        
        return {
            "total_transactions": len(results),
            "fraud_count": sum(final_preds),
            "results": results
        }
    
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="The CSV file is empty.")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid data format: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# ==========================================
# 5. REAL-TIME KAFKA STREAMING
# ==========================================
# Kafka producer setup
#KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"
#KAFKA_TRANSACTIONS_TOPIC = "transactions"

# Initialize Kafka producer
#producer = None

#async def get_kafka_producer():
#    global producer
 #   if producer is None:
 #       producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)
  #      await producer.start()
 #   return producer

#@router.post("/predict-stream")
#async def predict_stream(features_input: list[float], current_user: str = Depends(get_current_user)):
  #  if len(features_input) != len(features):
   #     raise HTTPException(status_code=400,
     #                     detail=f"Expected {len(features)} features, got {len(features_input)}")
    
    #transaction_id = str(uuid.uuid4())
   # transaction = {
   #     "id": transaction_id,
   #     "features": features_input,
   #     "user": current_user
   # }
   # 
   ## # Send to Kafka
   # producer = await get_kafka_producer()
   # try:
   #     await producer.send_and_wait(
   #         KAFKA_TRANSACTIONS_TOPIC,
   #         json.dumps(transaction).encode("utf-8")
   #     )
   #     logging.info(f"Transaction sent to Kafka: {transaction_id}")
   # except Exception as e:
   #     logging.error(f"Failed to send transaction to Kafka: {e}")
   #     raise HTTPException(status_code=500, detail="Failed to send transaction to Kafka")
   # 
   # return {
   #     "message": "Transaction sent to Kafka for real-time prediction",
   #     "transaction_id": transaction_id
   # }
#
# G#raceful shutdown for Kafka producer
##@ro#uter.on_event("shutdown")
#async def shutdown_event():
#    if producer:
#        await producer.stop()