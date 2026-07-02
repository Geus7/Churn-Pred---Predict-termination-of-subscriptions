import React, { useState, useEffect } from 'react';
import axios from 'axios';
import '@/styles/ModelInfo.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ModelInfo = () => {
  const [modelInfo, setModelInfo] = useState(null);
  const [featureImportance, setFeatureImportance] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [infoRes, featureRes] = await Promise.all([
          axios.get(`${API}/model-info`),
          axios.get(`${API}/feature-importance`),
        ]);
        setModelInfo(infoRes.data);
        setFeatureImportance(featureRes.data);
      } catch (err) {
        setError(err.response?.data?.detail || 'Failed to fetch model information');
        console.error('Error fetching model info:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return <div className="loading">Loading model information...</div>;
  }

  if (error) {
    return <div className="error">Error: {error}</div>;
  }

  return (
    <div className="model-info-container">
      <h2 className="info-title">Model Performance & Insights</h2>

      {modelInfo && (
        <>
          <div className="info-section">
            <h3>Dataset Statistics</h3>
            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-value">{modelInfo.dataset_stats?.total_customers}</div>
                <div className="stat-label">Total Customers</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{(modelInfo.dataset_stats?.churn_rate * 100).toFixed(1)}%</div>
                <div className="stat-label">Churn Rate</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{modelInfo.dataset_stats?.churned}</div>
                <div className="stat-label">Churned Customers</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{modelInfo.dataset_stats?.retained}</div>
                <div className="stat-label">Retained Customers</div>
              </div>
            </div>
          </div>

          <div className="info-section">
            <h3>Best Model Performance</h3>
            <div className="best-model">{modelInfo.best_model}</div>
            {modelInfo.model_results && modelInfo.model_results[modelInfo.best_model] && (
              <div className="metrics-grid">
                <div className="metric-card">
                  <div className="metric-label">Precision</div>
                  <div className="metric-value">
                    {(modelInfo.model_results[modelInfo.best_model].precision * 100).toFixed(2)}%
                  </div>
                </div>
                <div className="metric-card">
                  <div className="metric-label">Recall</div>
                  <div className="metric-value">
                    {(modelInfo.model_results[modelInfo.best_model].recall * 100).toFixed(2)}%
                  </div>
                </div>
                <div className="metric-card">
                  <div className="metric-label">F1 Score</div>
                  <div className="metric-value">
                    {modelInfo.model_results[modelInfo.best_model].f1.toFixed(4)}
                  </div>
                </div>
                <div className="metric-card">
                  <div className="metric-label">ROC-AUC</div>
                  <div className="metric-value">
                    {modelInfo.model_results[modelInfo.best_model].roc_auc.toFixed(4)}
                  </div>
                </div>
              </div>
            )}
          </div>

          {modelInfo.model_results && (
            <div className="info-section">
              <h3>All Model Comparison</h3>
              <div className="comparison-table">
                <table>
                  <thead>
                    <tr>
                      <th>Model</th>
                      <th>Precision</th>
                      <th>Recall</th>
                      <th>F1 Score</th>
                      <th>ROC-AUC</th>
                    </tr>
                  </thead>
                  <tbody>
                    {Object.entries(modelInfo.model_results).map(([modelName, results]) => (
                      <tr key={modelName} className={modelName === modelInfo.best_model ? 'best' : ''}>
                        <td>{modelName}</td>
                        <td>{(results.precision * 100).toFixed(2)}%</td>
                        <td>{(results.recall * 100).toFixed(2)}%</td>
                        <td>{results.f1.toFixed(4)}</td>
                        <td>{results.roc_auc.toFixed(4)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}

      {featureImportance && (
        <div className="info-section">
          <h3>Top 15 Important Features</h3>
          <div className="feature-importance-list">
            {featureImportance.feature_importance?.map((item, idx) => (
              <div key={idx} className="feature-item">
                <div className="feature-name">{item.feature}</div>
                <div className="feature-bar-container">
                  <div
                    className="feature-bar"
                    style={{
                      width: `${(item.importance / Math.max(...featureImportance.feature_importance.map((f) => f.importance))) * 100}%`,
                    }}
                  ></div>
                </div>
                <div className="feature-value">{item.importance.toFixed(5)}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default ModelInfo;
