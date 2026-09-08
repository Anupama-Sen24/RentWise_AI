import React, { useState, useEffect } from 'react';
import { Cpu, Play, CheckCircle2, AlertCircle, RefreshCw, Sparkles, DollarSign } from 'lucide-react';
import { api } from '../services/api';
import { formatMoney } from '../components/PropertyCard';

export default function MlModelView() {
  const [mlStatus, setMlStatus] = useState(null);
  const [training, setTraining] = useState(false);
  const [trainMessage, setTrainMessage] = useState('');

  // Predictor Form State
  const [predictForm, setPredictForm] = useState({
    area_sqft: 950,
    bedrooms: 2,
    bathrooms: 2,
    balconies: 1,
    area_rate: 38,
    property_type: 'Apartment',
    city: 'Nagpur',
    furnished: 'Semi-Furnished',
  });

  const [prediction, setPrediction] = useState(null);
  const [predicting, setPredicting] = useState(false);

  useEffect(() => {
    fetchMlStatus();
  }, []);

  const fetchMlStatus = async () => {
    try {
      const res = await api.getMlStatus();
      setMlStatus(res);
    } catch (err) {
      console.error(err);
    }
  };

  const handleTrainModel = async () => {
    setTraining(true);
    setTrainMessage('');
    try {
      const res = await api.trainMlModel();
      setTrainMessage(res.message || 'Machine learning model retrained successfully!');
      fetchMlStatus();
    } catch (err) {
      setTrainMessage(`Training failed: ${err.message}`);
    } finally {
      setTraining(false);
    }
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    setPredicting(true);
    try {
      const res = await api.predictFairRent(predictForm);
      setPrediction(res);
    } catch (err) {
      console.error(err);
    } finally {
      setPredicting(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value, type } = e.target;
    setPredictForm((prev) => ({
      ...prev,
      [name]: type === 'number' ? Number(value) : value,
    }));
  };

  return (
    <div className="view-container">
      {/* Banner */}
      <div className="glass-card" style={{ marginBottom: 24, background: 'linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.1))' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <div style={{ padding: 12, borderRadius: 'var(--radius-md)', background: 'var(--primary)', color: 'white' }}>
              <Cpu size={28} />
            </div>
            <div>
              <h2 style={{ fontSize: '1.4rem' }}>Machine Learning Model Management</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
                Random Forest Regressor & Isolation Forest anomaly detector trained on rental market datasets.
              </p>
            </div>
          </div>

          <button className="btn btn-primary" onClick={handleTrainModel} disabled={training}>
            <Play size={16} className={training ? 'animate-spin' : ''} />
            <span>{training ? 'Retraining...' : 'Retrain ML Models'}</span>
          </button>
        </div>
      </div>

      {trainMessage && (
        <div style={{ padding: 14, borderRadius: 'var(--radius-md)', background: 'rgba(16,185,129,0.15)', color: '#34d399', border: '1px solid rgba(16,185,129,0.3)', marginBottom: 24, fontSize: '0.9rem' }}>
          {trainMessage}
        </div>
      )}

      {/* Model Status Card */}
      <div className="glass-card" style={{ marginBottom: 24 }}>
        <h3 style={{ fontSize: '1.1rem', marginBottom: 16 }}>Model Status & Evaluation Metrics</h3>
        <div className="grid-4">
          <div style={{ padding: 14, background: 'rgba(0,0,0,0.2)', borderRadius: 'var(--radius-md)' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Status</span>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 4 }}>
              <CheckCircle2 size={18} color="#34d399" />
              <strong style={{ color: '#34d399' }}>{mlStatus?.model ? 'Model Trained & Ready' : 'Initializing'}</strong>
            </div>
          </div>
          <div style={{ padding: 14, background: 'rgba(0,0,0,0.2)', borderRadius: 'var(--radius-md)' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Training Dataset</span>
            <div style={{ fontSize: '1.1rem', fontWeight: 700, marginTop: 4, color: 'var(--text-main)' }}>
              {mlStatus?.training_rows?.toLocaleString('en-IN') || '—'} samples
            </div>
          </div>
          <div style={{ padding: 14, background: 'rgba(0,0,0,0.2)', borderRadius: 'var(--radius-md)' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Mean Absolute Error (MAE)</span>
            <div style={{ fontSize: '1.1rem', fontWeight: 700, marginTop: 4, color: 'var(--accent-amber)' }}>
              {mlStatus?.mae ? `₹${Math.round(mlStatus.mae).toLocaleString('en-IN')}` : '—'}
            </div>
          </div>
          <div style={{ padding: 14, background: 'rgba(0,0,0,0.2)', borderRadius: 'var(--radius-md)' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Model Accuracy (R²)</span>
            <div style={{ fontSize: '1.1rem', fontWeight: 700, marginTop: 4, color: 'var(--secondary)' }}>
              {mlStatus?.r2 ? `${(mlStatus.r2 * 100).toFixed(1)}%` : '—'}
            </div>
          </div>
        </div>
      </div>

      {/* Custom Predictor Form */}
      <div className="grid-2" style={{ gap: 24 }}>
        <div className="glass-card">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 20 }}>
            <Sparkles size={20} color="var(--primary)" />
            <h3 style={{ fontSize: '1.1rem' }}>Live Fair Rent Predictor</h3>
          </div>

          <form onSubmit={handlePredict}>
            <div className="grid-2">
              <div className="form-group">
                <label className="form-label">City</label>
                <input
                  type="text"
                  name="city"
                  className="input"
                  value={predictForm.city}
                  onChange={handleInputChange}
                />
              </div>
              <div className="form-group">
                <label className="form-label">Furnished Status</label>
                <select name="furnished" className="select" value={predictForm.furnished} onChange={handleInputChange}>
                  <option value="Unfurnished">Unfurnished</option>
                  <option value="Semi-Furnished">Semi-Furnished</option>
                  <option value="Fully Furnished">Fully Furnished</option>
                </select>
              </div>
            </div>

            <div className="grid-3">
              <div className="form-group">
                <label className="form-label">Area (Sqft)</label>
                <input
                  type="number"
                  name="area_sqft"
                  className="input"
                  value={predictForm.area_sqft}
                  onChange={handleInputChange}
                />
              </div>
              <div className="form-group">
                <label className="form-label">Bedrooms (BHK)</label>
                <input
                  type="number"
                  name="bedrooms"
                  className="input"
                  value={predictForm.bedrooms}
                  onChange={handleInputChange}
                />
              </div>
              <div className="form-group">
                <label className="form-label">Bathrooms</label>
                <input
                  type="number"
                  name="bathrooms"
                  className="input"
                  value={predictForm.bathrooms}
                  onChange={handleInputChange}
                />
              </div>
            </div>

            <div className="grid-2">
              <div className="form-group">
                <label className="form-label">Locality Rate (₹/sqft)</label>
                <input
                  type="number"
                  name="area_rate"
                  className="input"
                  value={predictForm.area_rate}
                  onChange={handleInputChange}
                />
              </div>
              <div className="form-group">
                <label className="form-label">Property Type</label>
                <select name="property_type" className="select" value={predictForm.property_type} onChange={handleInputChange}>
                  <option value="Apartment">Apartment</option>
                  <option value="Independent House">Independent House</option>
                  <option value="Villa">Villa</option>
                </select>
              </div>
            </div>

            <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: 12 }} disabled={predicting}>
              <Sparkles size={16} />
              <span>{predicting ? 'Predicting Fair Rent...' : 'Run ML Prediction'}</span>
            </button>
          </form>
        </div>

        {/* Prediction Results Display */}
        <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
          {prediction ? (
            <div style={{ textAlign: 'center', padding: 20 }}>
              <span className="badge badge-emerald" style={{ marginBottom: 16 }}>ML Model Prediction Result</span>
              <h4 style={{ fontSize: '0.95rem', color: 'var(--text-muted)', marginTop: 8 }}>Predicted Fair Market Rent</h4>

              <div style={{ fontSize: '3rem', fontWeight: 800, color: 'var(--secondary)', margin: '12px 0' }}>
                {formatMoney(prediction.predicted_fair_rent || prediction.fair_rent || prediction.prediction)}
                <span style={{ fontSize: '0.9rem', color: 'var(--text-dim)' }}>/month</span>
              </div>

              <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', maxWidth: 400, margin: '0 auto' }}>
                Based on regression modeling across {predictForm.area_sqft} sqft, {predictForm.bedrooms} BHK in {predictForm.city}.
              </p>
            </div>
          ) : (
            <div style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>
              <Cpu size={48} color="var(--text-dim)" style={{ margin: '0 auto 16px' }} />
              <h3>Enter Property Specifications</h3>
              <p style={{ fontSize: '0.85rem' }}>Fill in the specs form and click 'Run ML Prediction' to generate a fair rent estimate.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
