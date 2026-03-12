from sqlalchemy import Table, Column, Integer, Float, String, TIMESTAMP
from sqlalchemy.dialects.postgresql import ARRAY
from datetime import datetime, timezone
from ..database.db import metadata

predictions_table = Table(
    "predictions",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("features", ARRAY(Float)),
    Column("fraud_prediction", Integer),
    Column("fraud_probability", Float),
    Column("label", String(20)),
    Column("created_at", TIMESTAMP, default=lambda: datetime.now(timezone.utc))
)

users_table = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("username", String(50), unique=True),
    Column("hashed_password", String(200)),
    Column("created_at", TIMESTAMP, default=lambda: datetime.now(timezone.utc))
)