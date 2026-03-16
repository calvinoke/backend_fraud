from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy import text
from datetime import datetime
import pandas as pd
import numpy as np
import joblib
import asyncio
from ..database.db import engine
from ..services.websocket_manager import manager
from ..core.security import get_current_user

router = APIRouter()

# Load models and features at startup
features = joblib.load("models/features.pkl")
scaler = joblib.load("models/scaler.pkl")
fraud_model = joblib.load("models/fraud_model.pkl")
isolation_model = joblib.load("models/isolation_model.pkl")

@router.get("/recent")
async def recent_predictions(current_user: str = Depends(get_current_user)):
    try:
        with engine.connect() as conn:
            rows = conn.execute(
                text("""
                SELECT transaction_id, label, fraud_probability, created_at 
                FROM predictions 
                WHERE user_id = :user_id
                ORDER BY created_at DESC 
                LIMIT 10
                """),
                {"user_id": current_user.id}
            ).fetchall()
            
            results = [{
                "transaction_id": r.transaction_id,
                "label": r.label,
                "fraud_probability": float(r.fraud_probability),
                "time": r.created_at.isoformat()
            } for r in rows]

        await manager.send_personal_message(current_user, {
            "type": "recent_transactions",
            "transactions": results,
            "time": datetime.utcnow().isoformat()
        })

        return results

    except Exception as e:
        raise HTTPException(500, detail=str(e))

@router.get("/stats")
async def get_stats(current_user: str = Depends(get_current_user)):
    try:
        with engine.connect() as conn:
            fraud = conn.execute(
                text("SELECT COUNT(*) FROM predictions WHERE user_id = :user_id AND label = 'Fraud'"),
                {"user_id": current_user.id}
            ).scalar()
            
            legitimate = conn.execute(
                text("SELECT COUNT(*) FROM predictions WHERE user_id = :user_id AND label = 'Legitimate'"),
                {"user_id": current_user.id}
            ).scalar()

        return {"fraud": fraud, "legitimate": legitimate}

    except Exception as e:
        raise HTTPException(500, detail=str(e))