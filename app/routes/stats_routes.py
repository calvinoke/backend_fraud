from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from ..database.db import engine
from ..services.websocket_manager import manager
from ..core.security import get_current_user
from datetime import datetime
import asyncio

router = APIRouter()

# ==========================================
# 1. RECENT PREDICTIONS
# ==========================================
@router.get("/recent")
def recent_predictions(current_user: str = Depends(get_current_user)):
    try:
        with engine.connect() as conn:
            rows = conn.execute(
                text("SELECT id,label,fraud_probability,created_at FROM predictions ORDER BY created_at DESC LIMIT 10")
            )
            results = [
                {
                    "id": r.id,
                    "label": r.label,
                    "fraud_probability": float(r.fraud_probability),
                    "time": r.created_at.isoformat()
                }
                for r in rows
            ]

        # Send WebSocket alert asynchronously
        asyncio.create_task(manager.send_personal_message(
            current_user, 
            {
                "type": "recent_transactions",
                "transactions": results,
                "time": datetime.utcnow().isoformat()
            }
        ))

        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================
# 2. STATS
# ==========================================
@router.get("/stats")
def get_stats(current_user: str = Depends(get_current_user)):
    try:
        with engine.connect() as conn:
            fraud_count = conn.execute(
                text("SELECT COUNT(*) FROM predictions WHERE label='Fraud'")
            ).scalar()
            legit_count = conn.execute(
                text("SELECT COUNT(*) FROM predictions WHERE label='Legitimate'")
            ).scalar()

        return {"fraud": fraud_count, "legitimate": legit_count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))