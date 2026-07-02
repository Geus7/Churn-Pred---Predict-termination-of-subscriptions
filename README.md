# Customer Churn Prediction

A full-stack machine learning application that predicts customer churn using FastAPI backend and React frontend.

## Project Structure

```
.
├── churn.csv                          # Original dataset
├── api/                               # Alternative API (optional)
│   └── main.py
├── app/
│   ├── backend/                       # FastAPI backend
│   │   ├── server.py                  # Main API server
│   │   ├── .env                       # Backend configuration
│   │   ├── requirements.txt           # Python dependencies
│   │   ├── train.py                   # Training script
│   │   ├── ml/
│   │   │   └── pipeline.py            # ML pipeline (training & inference)
│   │   ├── data/                      # Dataset directory (auto-created)
│   │   └── models/                    # Trained models (auto-created)
│   └── frontend/                      # React frontend
│       ├── package.json               # Node dependencies
│       ├── .env                       # Frontend configuration
│       ├── public/
│       └── src/
│           ├── App.js                 # Main app component
│           ├── compoenents/
│           │   ├── ChurnPredictionForm.jsx
│           │   └── ModelInfo.jsx
│           └── styles/
│               ├── ChurnPredictionForm.css
│               └── ModelInfo.css
└── design_guidelines.json
```

## Features

- **ML Pipeline**: Trains 3 models (Logistic Regression, Random Forest, XGBoost) with SMOTE for class imbalance
- **RESTful API**: FastAPI endpoints for predictions and model information
- **Interactive UI**: React frontend with churn prediction form and model insights
- **Real-time Prediction**: Get churn probability for individual customers
- **Model Performance**: View metrics, feature importance, and model comparisons

## Setup & Installation

### Prerequisites

- Python 3.8+
- Node.js 16+
- MongoDB (local or remote)

### Backend Setup

1. **Install Python dependencies**:
   ```bash
   cd app/backend
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   Edit `app/backend/.env`:
   ```
   MONGO_URL=mongodb://localhost:27017
   DB_NAME=churn_prediction
   CORS_ORIGINS=http://localhost:3000,http://localhost:5000
   ```

3. **Train the ML models**:
   ```bash
   python train.py
   ```
   This will:
   - Locate the churn.csv dataset
   - Train 3 ML models with the dataset
   - Save trained models and artifacts
   - Display model performance metrics

4. **Start the backend server**:
   ```bash
   uvicorn server:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend Setup

1. **Install Node dependencies**:
   ```bash
   cd app/frontend
   npm install
   ```

2. **Configure environment**:
   Update `app/frontend/.env`:
   ```
   REACT_APP_BACKEND_URL=http://localhost:8000
   ```

3. **Start the frontend**:
   ```bash
   npm start
   ```
   The app will open at `http://localhost:3000`

## API Endpoints

### Health & Info
- `GET /api/` - Hello World
- `GET /api/health` - Server health check
- `GET /api/model-info` - Model performance metrics and dataset stats
- `GET /api/feature-importance` - Top 15 important features

### Predictions
- `POST /api/predict` - Make a churn prediction
  
  **Request body**:
  ```json
  {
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
  }
  ```

  **Response**:
  ```json
  {
    "prediction": 1,
    "probability": 0.7234,
    "model_used": "xgboost"
  }
  ```

### Status Tracking (MongoDB)
- `POST /api/status` - Create a status check
- `GET /api/status` - Retrieve all status checks

## Frontend Pages

### Prediction Page (`/`)
- Interactive form for customer data input
- Real-time churn predictions
- Visual probability indicator
- Reset functionality

### Model Insights Page (`/insights`)
- Dataset statistics
- Model performance comparison
- Feature importance rankings
- Top 3 model metrics (Precision, Recall, F1, ROC-AUC)

## ML Models Included

1. **Logistic Regression**
   - Fast and interpretable baseline
   - Linear relationships

2. **Random Forest**
   - Ensemble method
   - Captures non-linear patterns

3. **XGBoost**
   - Gradient boosting
   - Often provides best performance

All models are evaluated on the same test set and the best performer (by ROC-AUC) is used for predictions.

## Dataset

The project uses the **IBM Telco Customer Churn** dataset:
- **Customers**: 7,043
- **Features**: 21 (demographics, services, account info)
- **Target**: Churn (Yes/No)
- **Class Distribution**: ~26% churn rate

## Technologies

**Backend**:
- FastAPI - Web framework
- Uvicorn - ASGI server
- Scikit-learn - ML models and preprocessing
- XGBoost - Gradient boosting
- SMOTE - Class imbalance handling
- Motor - Async MongoDB driver
- Pydantic - Data validation

**Frontend**:
- React 19.0.0
- React Router 7.5.1
- Axios - HTTP client
- Tailwind CSS - Styling (via config)
- Radix UI - Component library

**Database**:
- MongoDB - Data persistence

## Performance

Expected model performance on test set:
- **Precision**: 80-85%
- **Recall**: 75-80%
- **F1 Score**: 0.77-0.82
- **ROC-AUC**: 0.84-0.87

## Troubleshooting

### Dataset not found
Run `python train.py` from `app/backend/` to automatically locate and copy the dataset.

### MongoDB connection error
Ensure MongoDB is running:
```bash
# On Windows
mongod

# On macOS (with Homebrew)
brew services start mongodb-community

# On Linux
sudo systemctl start mongod
```

### CORS errors
Update `CORS_ORIGINS` in `app/backend/.env` to match your frontend URL.

### Model artifacts not loading
The backend will work without pre-trained models but predictions will fail. Run:
```bash
cd app/backend
python train.py
```

## Development

To modify the ML pipeline:
1. Edit `app/backend/ml/pipeline.py`
2. Run `python train.py` to retrain
3. API predictions will automatically use the new model

To add new features to the frontend:
1. Create component in `app/frontend/src/compoenents/`
2. Add styles in `app/frontend/src/styles/`
3. Import in `App.js`

## License

This project is provided as-is for educational and commercial use.

## Support

For issues or questions, refer to the inline documentation in:
- `app/backend/server.py` - API endpoints
- `app/backend/ml/pipeline.py` - ML pipeline
- `app/frontend/src/compoenents/` - React components
