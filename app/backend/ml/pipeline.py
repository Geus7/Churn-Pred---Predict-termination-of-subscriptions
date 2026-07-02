"""
Customer Churn Prediction - ML Pipeline
Uses real IBM Telco Customer Churn dataset (7,043 customers, 21 features).
Performs preprocessing, feature engineering, SMOTE, and trains 3 models.
"""
import os
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    precision_score, recall_score, f1_score, roc_auc_score,
    confusion_matrix, roc_curve,
)
from imblearn.over_sampling import SMOTE
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "telco_churn.csv"
MODELS_DIR = ROOT / "models"
MODELS_DIR.mkdir(exist_ok=True)
ARTIFACTS_PATH = MODELS_DIR / "artifacts.json"
PIPELINE_PATH = MODELS_DIR / "pipeline.joblib"

NUMERIC_FEATURES = [
    "tenure", "MonthlyCharges", "TotalCharges",
    "monthly_charge_ratio", "avg_revenue_per_month", "SeniorCitizen",
]
CATEGORICAL_FEATURES = [
    "gender", "Partner", "Dependents", "PhoneService", "MultipleLines",
    "InternetService", "OnlineSecurity", "OnlineBackup", "DeviceProtection",
    "TechSupport", "StreamingTV", "StreamingMovies", "Contract",
    "PaperlessBilling", "PaymentMethod", "tenure_bucket",
]


def feature_engineer(df: pd.DataFrame) -> pd.DataFrame:
    """Adds engineered features: tenure_bucket, monthly_charge_ratio, avg_revenue_per_month."""
    df = df.copy()
    # Coerce TotalCharges (some rows are blank strings)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    df["TotalCharges"] = df["TotalCharges"].fillna(df["MonthlyCharges"])

    # tenure_bucket
    def bucket(t):
        if t <= 12:
            return "0-1yr"
        if t <= 24:
            return "1-2yr"
        if t <= 48:
            return "2-4yr"
        return "4yr+"
    df["tenure_bucket"] = df["tenure"].apply(bucket)

    # monthly_charge_ratio = MonthlyCharges / mean(MonthlyCharges)
    mean_mc = df["MonthlyCharges"].mean()
    df["monthly_charge_ratio"] = df["MonthlyCharges"] / (mean_mc if mean_mc else 1.0)

    # avg_revenue_per_month
    df["avg_revenue_per_month"] = df["TotalCharges"] / df["tenure"].replace(0, 1)

    return df


def build_preprocessor() -> ColumnTransformer:
    num_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer([
        ("num", num_pipe, NUMERIC_FEATURES),
        ("cat", cat_pipe, CATEGORICAL_FEATURES),
    ])


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df = feature_engineer(df)
    return df


def evaluate(y_true, y_pred, y_proba):
    cm = confusion_matrix(y_true, y_pred).tolist()
    fpr, tpr, _ = roc_curve(y_true, y_proba)
    # Downsample ROC curve points for transport
    idx = np.linspace(0, len(fpr) - 1, num=min(60, len(fpr))).astype(int)
    return {
        "precision": round(float(precision_score(y_true, y_pred)), 4),
        "recall": round(float(recall_score(y_true, y_pred)), 4),
        "f1": round(float(f1_score(y_true, y_pred)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_proba)), 4),
        "confusion_matrix": cm,
        "roc_curve": {
            "fpr": [round(float(x), 4) for x in fpr[idx]],
            "tpr": [round(float(x), 4) for x in tpr[idx]],
        },
    }


def train_all():
    df = load_data()
    df["Churn_bin"] = (df["Churn"] == "Yes").astype(int)

    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df["Churn_bin"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pre = build_preprocessor()
    X_train_t = pre.fit_transform(X_train)
    X_test_t = pre.transform(X_test)

    # SMOTE for class imbalance
    smote = SMOTE(random_state=42)
    X_train_bal, y_train_bal = smote.fit_resample(X_train_t, y_train)

    models = {
        "logistic_regression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=42
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=200, max_depth=12, class_weight="balanced",
            random_state=42, n_jobs=-1
        ),
        "xgboost": XGBClassifier(
            n_estimators=300, max_depth=5, learning_rate=0.08,
            use_label_encoder=False, eval_metric="logloss", random_state=42,
            n_jobs=-1
        ),
    }

    results = {}
    fitted = {}
    for name, model in models.items():
        model.fit(X_train_bal, y_train_bal)
        y_pred = model.predict(X_test_t)
        y_proba = model.predict_proba(X_test_t)[:, 1]
        results[name] = evaluate(y_test, y_pred, y_proba)
        fitted[name] = model

    # Best model = highest ROC-AUC
    best = max(results.items(), key=lambda kv: kv[1]["roc_auc"])[0]

    # Feature importance from best (RF/XGB) or coef magnitudes (LogReg)
    feature_names = (
        NUMERIC_FEATURES
        + list(pre.named_transformers_["cat"].named_steps["onehot"].get_feature_names_out(CATEGORICAL_FEATURES))
    )
    best_model = fitted[best]
    if hasattr(best_model, "feature_importances_"):
        imp = best_model.feature_importances_
    else:
        imp = np.abs(best_model.coef_[0])

    importance_pairs = sorted(
        zip(feature_names, imp.tolist()), key=lambda x: x[1], reverse=True
    )[:15]
    feature_importance = [
        {"feature": n, "importance": round(float(v), 5)} for n, v in importance_pairs
    ]

    # Dataset stats
    churn_rate = float(df["Churn_bin"].mean())
    stats = {
        "total_customers": int(len(df)),
        "churn_rate": round(churn_rate, 4),
        "churned": int(df["Churn_bin"].sum()),
        "retained": int(len(df) - df["Churn_bin"].sum()),
        "features_used": len(NUMERIC_FEATURES) + len(CATEGORICAL_FEATURES),
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "smote_train_size": int(len(X_train_bal)),
    }

    # Persist
    joblib.dump({"preprocessor": pre, "models": fitted, "best": best}, PIPELINE_PATH)

    artifacts = {
        "results": results,
        "best_model": best,
        "feature_importance": feature_importance,
        "dataset_stats": stats,
    }
    with open(ARTIFACTS_PATH, "w") as f:
        json.dump(artifacts, f, indent=2)

    return artifacts


def load_pipeline():
    if not PIPELINE_PATH.exists():
        return None, None
    bundle = joblib.load(PIPELINE_PATH)
    with open(ARTIFACTS_PATH) as f:
        artifacts = json.load(f)
    return bundle, artifacts


def predict_one(payload: dict, model_name: str = None) -> dict:
    """Predict a single customer. Fills missing fields with reasonable defaults."""
    bundle, artifacts = load_pipeline()
    if bundle is None:
        raise RuntimeError("Model not trained yet")

    # Defaults for missing categorical/numeric fields
    defaults = {
        "gender": "Male", "SeniorCitizen": 0, "Partner": "No", "Dependents": "No",
        "tenure": 12, "PhoneService": "Yes", "MultipleLines": "No",
        "InternetService": "Fiber optic", "OnlineSecurity": "No",
        "OnlineBackup": "No", "DeviceProtection": "No", "TechSupport": "No",
        "StreamingTV": "No", "StreamingMovies": "No", "Contract": "Month-to-month",
        "PaperlessBilling": "Yes", "PaymentMethod": "Electronic check",
        "MonthlyCharges": 70.0, "TotalCharges": 70.0,
    }
    row = {**defaults, **{k: v for k, v in payload.items() if v is not None}}
    df = pd.DataFrame([row])
    df = feature_engineer(df)

    pre = bundle["preprocessor"]
    X = pre.transform(df[NUMERIC_FEATURES + CATEGORICAL_FEATURES])

    model_name = model_name or bundle["best"]
    if model_name not in bundle["models"]:
        model_name = bundle["best"]
    model = bundle["models"][model_name]
    proba = float(model.predict_proba(X)[0, 1])
    pred = bool(proba >= 0.5)

    # Risk band
    if proba < 0.30:
        band = "LOW"
    elif proba < 0.70:
        band = "MEDIUM"
    else:
        band = "HIGH"

    return {
        "churn_probability": round(proba, 4),
        "prediction": pred,
        "risk_band": band,
        "model_used": model_name,
    }


def predict_batch_df(df: pd.DataFrame, model_name: str = None) -> pd.DataFrame:
    bundle, _ = load_pipeline()
    if bundle is None:
        raise RuntimeError("Model not trained yet")
    df_fe = feature_engineer(df)
    pre = bundle["preprocessor"]
    X = pre.transform(df_fe[NUMERIC_FEATURES + CATEGORICAL_FEATURES])
    model_name = model_name or bundle["best"]
    if model_name not in bundle["models"]:
        model_name = bundle["best"]
    model = bundle["models"][model_name]
    proba = model.predict_proba(X)[:, 1]
    out = df.copy()
    out["churn_probability"] = np.round(proba, 4)
    out["prediction"] = (proba >= 0.5)
    out["risk_band"] = pd.cut(
        proba, bins=[-0.01, 0.30, 0.70, 1.01], labels=["LOW", "MEDIUM", "HIGH"]
    ).astype(str)
    return out


if __name__ == "__main__":
    print("Training models...")
    art = train_all()
    print(json.dumps({"best": art["best_model"], "results": art["results"]}, indent=2))
