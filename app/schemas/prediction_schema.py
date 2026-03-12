from pydantic import BaseModel
from typing import List, Optional

# -----------------------------
# Single transaction prediction
# -----------------------------
class SinglePredictionRequest(BaseModel):
    features: List[float]

class SinglePredictionResponse(BaseModel):
    label: str
    fraud_probability: float

# -----------------------------
# Batch transaction prediction
# -----------------------------
class BatchPredictionResponseItem(BaseModel):
    label: str
    probability: float

class BatchPredictionResponse(BaseModel):
    total_transactions: int
    results: List[BatchPredictionResponseItem]