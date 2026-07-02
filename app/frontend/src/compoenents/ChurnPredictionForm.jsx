import React, { useState } from 'react';
import axios from 'axios';
import '@/styles/ChurnPredictionForm.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ChurnPredictionForm = () => {
  const [formData, setFormData] = useState({
    tenure: 12,
    MonthlyCharges: 65.0,
    TotalCharges: 780.0,
    SeniorCitizen: 0,
    gender: 'Male',
    Partner: 'No',
    Dependents: 'No',
    PhoneService: 'Yes',
    MultipleLines: 'No',
    InternetService: 'Fiber optic',
    OnlineSecurity: 'No',
    OnlineBackup: 'No',
    DeviceProtection: 'No',
    TechSupport: 'No',
    StreamingTV: 'No',
    StreamingMovies: 'No',
    Contract: 'Month-to-month',
    PaperlessBilling: 'Yes',
    PaymentMethod: 'Electronic check',
  });

  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    const { name, value, type } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: type === 'number' ? parseFloat(value) : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setPrediction(null);

    try {
      const response = await axios.post(`${API}/predict`, formData);
      setPrediction(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to get prediction');
      console.error('Prediction error:', err);
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      tenure: 12,
      MonthlyCharges: 65.0,
      TotalCharges: 780.0,
      SeniorCitizen: 0,
      gender: 'Male',
      Partner: 'No',
      Dependents: 'No',
      PhoneService: 'Yes',
      MultipleLines: 'No',
      InternetService: 'Fiber optic',
      OnlineSecurity: 'No',
      OnlineBackup: 'No',
      DeviceProtection: 'No',
      TechSupport: 'No',
      StreamingTV: 'No',
      StreamingMovies: 'No',
      Contract: 'Month-to-month',
      PaperlessBilling: 'Yes',
      PaymentMethod: 'Electronic check',
    });
    setPrediction(null);
    setError(null);
  };

  return (
    <div className="churn-prediction-container">
      <div className="form-wrapper">
        <h2 className="form-title">Customer Churn Prediction</h2>
        <p className="form-subtitle">Enter customer information to predict churn probability</p>

        <form onSubmit={handleSubmit} className="churn-form">
          <div className="form-section">
            <h3 className="section-title">Demographics</h3>
            <div className="form-grid">
              <div className="form-group">
                <label htmlFor="gender">Gender</label>
                <select
                  id="gender"
                  name="gender"
                  value={formData.gender}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>Male</option>
                  <option>Female</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="SeniorCitizen">Senior Citizen</label>
                <select
                  id="SeniorCitizen"
                  name="SeniorCitizen"
                  value={formData.SeniorCitizen}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option value={0}>No</option>
                  <option value={1}>Yes</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="Partner">Has Partner</label>
                <select
                  id="Partner"
                  name="Partner"
                  value={formData.Partner}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>No</option>
                  <option>Yes</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="Dependents">Has Dependents</label>
                <select
                  id="Dependents"
                  name="Dependents"
                  value={formData.Dependents}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>No</option>
                  <option>Yes</option>
                </select>
              </div>
            </div>
          </div>

          <div className="form-section">
            <h3 className="section-title">Account Information</h3>
            <div className="form-grid">
              <div className="form-group">
                <label htmlFor="tenure">Tenure (months)</label>
                <input
                  id="tenure"
                  name="tenure"
                  type="number"
                  min="0"
                  max="72"
                  value={formData.tenure}
                  onChange={handleChange}
                  className="form-input"
                />
              </div>
              <div className="form-group">
                <label htmlFor="MonthlyCharges">Monthly Charges ($)</label>
                <input
                  id="MonthlyCharges"
                  name="MonthlyCharges"
                  type="number"
                  min="0"
                  step="0.01"
                  value={formData.MonthlyCharges}
                  onChange={handleChange}
                  className="form-input"
                />
              </div>
              <div className="form-group">
                <label htmlFor="TotalCharges">Total Charges ($)</label>
                <input
                  id="TotalCharges"
                  name="TotalCharges"
                  type="number"
                  min="0"
                  step="0.01"
                  value={formData.TotalCharges}
                  onChange={handleChange}
                  className="form-input"
                />
              </div>
              <div className="form-group">
                <label htmlFor="Contract">Contract Type</label>
                <select
                  id="Contract"
                  name="Contract"
                  value={formData.Contract}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>Month-to-month</option>
                  <option>One year</option>
                  <option>Two year</option>
                </select>
              </div>
            </div>
          </div>

          <div className="form-section">
            <h3 className="section-title">Services</h3>
            <div className="form-grid">
              <div className="form-group">
                <label htmlFor="PhoneService">Phone Service</label>
                <select
                  id="PhoneService"
                  name="PhoneService"
                  value={formData.PhoneService}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>No</option>
                  <option>Yes</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="InternetService">Internet Service</label>
                <select
                  id="InternetService"
                  name="InternetService"
                  value={formData.InternetService}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>DSL</option>
                  <option>Fiber optic</option>
                  <option>No</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="OnlineSecurity">Online Security</label>
                <select
                  id="OnlineSecurity"
                  name="OnlineSecurity"
                  value={formData.OnlineSecurity}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>No</option>
                  <option>Yes</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="OnlineBackup">Online Backup</label>
                <select
                  id="OnlineBackup"
                  name="OnlineBackup"
                  value={formData.OnlineBackup}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>No</option>
                  <option>Yes</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="TechSupport">Tech Support</label>
                <select
                  id="TechSupport"
                  name="TechSupport"
                  value={formData.TechSupport}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>No</option>
                  <option>Yes</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="DeviceProtection">Device Protection</label>
                <select
                  id="DeviceProtection"
                  name="DeviceProtection"
                  value={formData.DeviceProtection}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>No</option>
                  <option>Yes</option>
                </select>
              </div>
            </div>
          </div>

          <div className="form-section">
            <h3 className="section-title">Payment</h3>
            <div className="form-grid">
              <div className="form-group">
                <label htmlFor="PaymentMethod">Payment Method</label>
                <select
                  id="PaymentMethod"
                  name="PaymentMethod"
                  value={formData.PaymentMethod}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>Electronic check</option>
                  <option>Mailed check</option>
                  <option>Bank transfer (automatic)</option>
                  <option>Credit card (automatic)</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="PaperlessBilling">Paperless Billing</label>
                <select
                  id="PaperlessBilling"
                  name="PaperlessBilling"
                  value={formData.PaperlessBilling}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option>No</option>
                  <option>Yes</option>
                </select>
              </div>
            </div>
          </div>

          <div className="form-actions">
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Predicting...' : 'Predict Churn'}
            </button>
            <button type="button" className="btn btn-secondary" onClick={resetForm}>
              Reset
            </button>
          </div>
        </form>
      </div>

      {error && (
        <div className="alert alert-error">
          <strong>Error:</strong> {error}
        </div>
      )}

      {prediction && (
        <div className="result-wrapper">
          <div className={`result-card ${prediction.prediction === 1 ? 'churn' : 'retain'}`}>
            <h3 className="result-title">
              {prediction.prediction === 1 ? '⚠️ High Churn Risk' : '✅ Low Churn Risk'}
            </h3>
            <div className="result-content">
              <p className="result-prediction">
                <strong>Prediction:</strong> {prediction.prediction === 1 ? 'Customer will likely CHURN' : 'Customer likely to RETAIN'}
              </p>
              <p className="result-probability">
                <strong>Churn Probability:</strong> {(prediction.probability * 100).toFixed(2)}%
              </p>
              <p className="result-model">
                <strong>Model Used:</strong> {prediction.model_used}
              </p>
            </div>
            <div className="probability-bar">
              <div
                className="probability-fill"
                style={{ width: `${prediction.probability * 100}%` }}
              ></div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ChurnPredictionForm;
