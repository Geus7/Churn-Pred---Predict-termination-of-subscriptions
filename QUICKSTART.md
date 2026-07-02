# Quick Start Guide

## Step 1: Prepare the Backend (2-3 minutes)

### Install Python packages
```bash
cd app/backend
pip install -r requirements.txt
```

### Train ML models
```bash
python train.py
```
This will:
- Load the churn.csv from the project root
- Train 3 ML models (Logistic Regression, Random Forest, XGBoost)
- Save models and artifacts to `models/` directory
- Output performance metrics

**Expected output**:
```
============================================================
Customer Churn Prediction - Model Training
============================================================

[1/2] Preparing data...
Found churn data at: ...
Copied to: ...

[2/2] Training models...
✓ Training completed successfully!
```

### Verify MongoDB is running
```bash
# Windows: MongoDB should be installed and running
# macOS: brew services start mongodb-community
# Linux: sudo systemctl start mongod
```

### Start the API server
```bash
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

**Expected output**:
```
Uvicorn running on http://0.0.0.0:8000
Application startup complete
```

**Test the API**:
- Visit http://localhost:8000/docs for interactive API documentation
- Check http://localhost:8000/api/health for server status

## Step 2: Prepare the Frontend (2 minutes)

### Install Node packages
```bash
cd app/frontend
npm install
```

### Start the development server
```bash
npm start
```
This will automatically open http://localhost:3000

## Step 3: Use the Application

### Make Predictions
1. Go to the **Prediction** tab
2. Fill in customer information (or use defaults)
3. Click **Predict Churn**
4. View the churn probability and risk level

### View Model Insights
1. Go to the **Model Insights** tab
2. See dataset statistics
3. Compare model performance
4. Review feature importance

## Configuration

### Backend (.env)
Located at: `app/backend/.env`
```
MONGO_URL=mongodb://localhost:27017
DB_NAME=churn_prediction
CORS_ORIGINS=http://localhost:3000,http://localhost:5000
```

### Frontend (.env)
Located at: `app/frontend/.env`
```
REACT_APP_BACKEND_URL=http://localhost:8000
```

## Project Layout

```
Customer Churn Prediction/
├── churn.csv                    # Dataset
├── app/
│   ├── backend/
│   │   ├── server.py            # FastAPI server
│   │   ├── train.py             # Training script
│   │   ├── ml/
│   │   │   └── pipeline.py      # ML logic
│   │   ├── data/                # Dataset location
│   │   └── models/              # Saved models
│   └── frontend/
│       ├── src/
│       │   ├── App.js
│       │   ├── compoenents/
│       │   │   ├── ChurnPredictionForm.jsx
│       │   │   └── ModelInfo.jsx
│       │   └── styles/
│       └── package.json
└── README.md
```

## API Overview

### Check API Health
```bash
curl http://localhost:8000/api/health
```

### Make a Prediction
```bash
curl -X POST http://localhost:8000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "tenure": 12,
    "MonthlyCharges": 65.0,
    "TotalCharges": 780.0,
    "gender": "Male",
    "Partner": "No",
    "Dependents": "No",
    "PhoneService": "Yes",
    "MultipleLines": "No",
    "InternetService": "Fiber optic",
    "OnlineSecurity": "No",
    "OnlineBackup": "No",
    "DeviceProtection": "No",
    "TechSupport": "No",
    "StreamingTV": "No",
    "StreamingMovies": "No",
    "Contract": "Month-to-month",
    "PaperlessBilling": "Yes",
    "PaymentMethod": "Electronic check",
    "SeniorCitizen": 0
  }'
```

### Get Model Information
```bash
curl http://localhost:8000/api/model-info
```

### Get Feature Importance
```bash
curl http://localhost:8000/api/feature-importance
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Dataset not found" | Run `python train.py` from `app/backend/` |
| "MongoDB connection error" | Ensure MongoDB service is running |
| "CORS errors" | Update `CORS_ORIGINS` in `app/backend/.env` |
| "Model not loaded" | Ensure training completed; check `app/backend/models/` directory |
| "npm install fails" | Delete `node_modules/` and `package-lock.json`, then retry |

## Performance Tips

1. **First prediction is slow**: The first API call initializes the model
2. **Training time**: ~30-60 seconds depending on system
3. **Prediction latency**: Usually <100ms after model is loaded

## Next Steps

- Modify model hyperparameters in `app/backend/ml/pipeline.py`
- Add new features to the prediction form in `app/frontend/src/compoenents/ChurnPredictionForm.jsx`
- Customize the UI styling in `app/frontend/src/styles/`
- Deploy to production (see individual framework docs)
