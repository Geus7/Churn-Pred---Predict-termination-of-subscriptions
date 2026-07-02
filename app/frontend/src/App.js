import { useEffect, useState } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import axios from "axios";
import ChurnPredictionForm from "@/compoenents/ChurnPredictionForm";
import ModelInfo from "@/compoenents/ModelInfo";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Home = () => {
  const [health, setHealth] = useState(null);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await axios.get(`${API}/health`);
        setHealth(response.data);
      } catch (e) {
        console.error("Health check error:", e);
      }
    };

    checkHealth();
  }, []);

  return (
    <div className="home-container">
      <section className="hero">
        <div className="hero-content">
          <h1>Customer Churn Prediction</h1>
          <p>Predict customer churn probability using machine learning</p>
          <div className="hero-status">
            {health ? (
              <span className={`status ${health.model_loaded ? "active" : "inactive"}`}>
                {health.model_loaded ? "✓ Model Ready" : "⚠ Model Loading"}
              </span>
            ) : (
              <span className="status inactive">Checking Status...</span>
            )}
          </div>
        </div>
      </section>

      <nav className="navbar">
        <div className="nav-links">
          <Link to="/" className="nav-link active">
            Prediction
          </Link>
          <Link to="/insights" className="nav-link">
            Model Insights
          </Link>
        </div>
      </nav>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Home />
        <Routes>
          <Route path="/" element={<ChurnPredictionForm />} />
          <Route path="/insights" element={<ModelInfo />} />
        </Routes>
        <footer className="app-footer">
          <p>© 2024 Customer Churn Prediction. Built with React, FastAPI, and ML.</p>
        </footer>
      </BrowserRouter>
    </div>
  );
}

export default App;


