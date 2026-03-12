from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import sys
import os

# Add fraud_backend/app to sys.path for proper imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)

# Import routes
from .routes import auth_routes, prediction_routes, stats_routes, websocket_routes

# Database imports
from .database.db import engine, metadata
from .database import models  # ensure tables are loaded


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    # create_all with checkfirst=True avoids duplicate table errors
    metadata.create_all(bind=engine, checkfirst=True)
    print("Database tables checked/created successfully")

    yield

    # Shutdown logic (optional)
    print("Application shutting down")


app = FastAPI(
    title="Fraud Detection APIs",
    version="1.3",
    lifespan=lifespan
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_routes.router)
app.include_router(prediction_routes.router)
app.include_router(stats_routes.router)
app.include_router(websocket_routes.router)