from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import json
import joblib
import pandas as pd
import numpy as np
from ml.pipeline import feature_engineer


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# ML Pipeline paths
MODELS_DIR = ROOT_DIR / "models"
PIPELINE_PATH = MODELS_DIR / "pipeline.joblib"
ARTIFACTS_PATH = MODELS_DIR / "artifacts.json"

# Load ML pipeline if available
ml_pipeline = None
artifacts = None
try:
    if PIPELINE_PATH.exists():
        ml_pipeline = joblib.load(PIPELINE_PATH)
        logger = logging.getLogger(__name__)
        logger.info("ML pipeline loaded successfully")
except Exception as e:
    logger = logging.getLogger(__name__)
    logger.warning(f"Could not load ML pipeline: {e}")

try:
    if ARTIFACTS_PATH.exists():
        with open(ARTIFACTS_PATH, 'r') as f:
            artifacts = json.load(f)
except Exception as e:
    logger = logging.getLogger(__name__)
    logger.warning(f"Could not load artifacts: {e}")

# Create the main app without a prefix
app = FastAPI(title="Customer Churn Prediction API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

class ChurnPredictionInput(BaseModel):
    """Input features for churn prediction"""
    tenure: int
    MonthlyCharges: float
    TotalCharges: float
    gender: str
    Partner: str
    Dependents: str
    PhoneService: str
    MultipleLines: str
    InternetService: str
    OnlineSecurity: str
    OnlineBackup: str
    DeviceProtection: str
    TechSupport: str
    StreamingTV: str
    StreamingMovies: str
    Contract: str
    PaperlessBilling: str
    PaymentMethod: str
    SeniorCitizen: int = 0

class ChurnPredictionOutput(BaseModel):
    """Churn prediction result"""
    prediction: int  # 0 = No Churn, 1 = Churn
    probability: float  # Probability of churn
    model_used: str

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World", "service": "Customer Churn Prediction API"}

@api_router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": ml_pipeline is not None,
        "artifacts_loaded": artifacts is not None
    }

@api_router.post("/predict", response_model=ChurnPredictionOutput)
async def predict_churn(input_data: ChurnPredictionInput):
    """Predict if a customer will churn"""
    if ml_pipeline is None:
        raise HTTPException(status_code=503, detail="ML model not loaded")
    
    try:
        # Prepare features in the correct order
        numeric_features = [
            input_data.tenure,
            input_data.MonthlyCharges,
            input_data.TotalCharges,
            # These will be computed later by pipeline
            0,  # monthly_charge_ratio placeholder
            0,  # avg_revenue_per_month placeholder
            input_data.SeniorCitizen,
        ]
        
        categorical_features = [
            input_data.gender,
            input_data.Partner,
            input_data.Dependents,
            input_data.PhoneService,
            input_data.MultipleLines,
            input_data.InternetService,
            input_data.OnlineSecurity,
            input_data.OnlineBackup,
            input_data.DeviceProtection,
            input_data.TechSupport,
            input_data.StreamingTV,
            input_data.StreamingMovies,
            input_data.Contract,
            input_data.PaperlessBilling,
            input_data.PaymentMethod,
            "0-1yr",  # Default tenure_bucket
        ]
        
        # Create a DataFrame
        df = pd.DataFrame({
            'tenure': [input_data.tenure],
            'MonthlyCharges': [input_data.MonthlyCharges],
            'TotalCharges': [input_data.TotalCharges],
            'SeniorCitizen': [input_data.SeniorCitizen],
            'gender': [input_data.gender],
            'Partner': [input_data.Partner],
            'Dependents': [input_data.Dependents],
            'PhoneService': [input_data.PhoneService],
            'MultipleLines': [input_data.MultipleLines],
            'InternetService': [input_data.InternetService],
            'OnlineSecurity': [input_data.OnlineSecurity],
            'OnlineBackup': [input_data.OnlineBackup],
            'DeviceProtection': [input_data.DeviceProtection],
            'TechSupport': [input_data.TechSupport],
            'StreamingTV': [input_data.StreamingTV],
            'StreamingMovies': [input_data.StreamingMovies],
            'Contract': [input_data.Contract],
            'PaperlessBilling': [input_data.PaperlessBilling],
            'PaymentMethod': [input_data.PaymentMethod],
            'tenure_bucket': ['0-1yr'],
        })

        # Add engineered features required by the preprocessor
        df = feature_engineer(df)

        # Get preprocessor and best model
        preprocessor = ml_pipeline['preprocessor']
        best_model_name = ml_pipeline['best']
        best_model = ml_pipeline['models'][best_model_name]
        
        # Preprocess
        numeric_cols = ['tenure', 'MonthlyCharges', 'TotalCharges', 'monthly_charge_ratio', 'avg_revenue_per_month', 'SeniorCitizen']
        categorical_cols = ['gender', 'Partner', 'Dependents', 'PhoneService', 'MultipleLines',
                           'InternetService', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection',
                           'TechSupport', 'StreamingTV', 'StreamingMovies', 'Contract',
                           'PaperlessBilling', 'PaymentMethod', 'tenure_bucket']
        
        X = df[numeric_cols + categorical_cols]
        X_processed = preprocessor.transform(X)
        
        # Predict
        prediction = best_model.predict(X_processed)[0]
        probability = best_model.predict_proba(X_processed)[0][1]
        
        return ChurnPredictionOutput(
            prediction=int(prediction),
            probability=round(float(probability), 4),
            model_used=best_model_name
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")

@api_router.get("/model-info")
async def get_model_info():
    """Get information about the trained model"""
    if artifacts is None:
        raise HTTPException(status_code=503, detail="Model artifacts not available")
    
    return {
        "best_model": artifacts.get("best_model"),
        "model_results": artifacts.get("results"),
        "dataset_stats": artifacts.get("dataset_stats"),
    }

@api_router.get("/feature-importance")
async def get_feature_importance():
    """Get feature importance from the best model"""
    if artifacts is None:
        raise HTTPException(status_code=503, detail="Model artifacts not available")
    
    return {
        "feature_importance": artifacts.get("feature_importance"),
        "total_features": len(artifacts.get("feature_importance", []))
    }

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

