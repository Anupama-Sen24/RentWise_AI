import React, { useState, useEffect } from 'react';
import { Calculator, CheckCircle2, AlertCircle, Info, DollarSign } from 'lucide-react';
import { api } from '../services/api';
import { formatMoney } from '../components/PropertyCard';

export default function AffordabilityView({ onViewDetails }) {
  const [properties, setProperties] = useState([]);
  const [selectedPropertyId, setSelectedPropertyId] = useState('');
  const [income, setIncome] = useState(85000);
  const [analysis, setAnalysis] = useState(null);
  const [selectedProperty, setSelectedProperty] = useState(null);

  useEffect(() => {
    loadProperties();
  }, []);

  const loadProperties = async () => {
    try {
      const data = await api.getProperties();
      setProperties(data || []);
      if (data && data.length > 0) {
        setSelectedPropertyId(data[0].id);
        setSelectedProperty(data[0]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    if (selectedPropertyId) {
      const prop = properties.find((p) => p.id === Number(selectedPropertyId));
      setSelectedProperty(prop);
      calculate(selectedPropertyId, income);
    }
  }, [selectedPropertyId, income]);

  const calculate = async (propId, inc) => {
    try {
      const res = await api.getAffordability(propId, inc);
      setAnalysis(res);
    } catch (err) {
      console.error(err);
    }
  };

  const trueCost = selectedProperty ? (selectedProperty.true_monthly_cost || (selectedProperty.rent + (selectedProperty.maintenance || 0) + (selectedProperty.transport_cost || 0))) : 0;
  const ratio = income > 0 ? Math.round((trueCost / income) * 100) : 0;
  const maxRecommendedRent = Math.round(income * 0.3);

  return (
    <div className="view-container">
      {/* Banner */}
      <div className="glass-card" style={{ marginBottom: 24, background: 'linear-gradient(135deg, rgba(6,182,212,0.15), rgba(99,102,241,0.1))' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <div style={{ padding: 12, borderRadius: 'var(--radius-md)', background: 'var(--accent-cyan)', color: 'white' }}>
            <Calculator size={28} />
          </div>
          <div>
            <h2 style={{ fontSize: '1.4rem' }}>Smart Affordability & True Cost Analyzer</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Evaluate overall financial health by accounting for base rent, maintenance fees, transit expenses, and gross income.
            </p>
          </div>
        </div>
      </div>

      <div className="grid-2" style={{ gap: 24 }}>
        {/* Controls */}
        <div className="glass-card">
          <h3 style={{ fontSize: '1.1rem', marginBottom: 20 }}>1. Select Property & Financial Inputs</h3>

          <div className="form-group">
            <label className="form-label">Rental Property</label>
            <select className="select" value={selectedPropertyId} onChange={(e) => setSelectedPropertyId(e.target.value)}>
              {properties.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title} — {formatMoney(p.rent)}/mo ({p.location})
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">
              <span>Gross Monthly Salary / Income</span>
              <strong style={{ color: 'var(--accent-cyan)' }}>{formatMoney(income)}</strong>
            </label>
            <input
              type="range"
              min="20000"
              max="300000"
              step="5000"
              value={income}
              onChange={(e) => setIncome(Number(e.target.value))}
            />
            <input
              type="number"
              className="input"
              style={{ marginTop: 8 }}
              value={income}
              onChange={(e) => setIncome(Number(e.target.value))}
              placeholder="Or type income in ₹"
            />
          </div>

          {selectedProperty && (
            <div style={{ marginTop: 24, padding: 16, borderRadius: 'var(--radius-md)', background: 'rgba(0,0,0,0.2)' }}>
              <h4 style={{ fontSize: '0.9rem', color: 'var(--text-muted)', marginBottom: 10 }}>True Monthly Cost Components</h4>
              <div style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border-color)' }}>
                <span>Base Listed Rent</span>
                <strong>{formatMoney(selectedProperty.rent)}</strong>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border-color)' }}>
                <span>Maintenance Fee</span>
                <strong>{formatMoney(selectedProperty.maintenance)}</strong>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border-color)' }}>
                <span>Estimated Commute Cost</span>
                <strong>{formatMoney(selectedProperty.transport_cost)}</strong>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 0 0', fontWeight: 700, fontSize: '1rem', color: 'var(--primary)' }}>
                <span>Total True Monthly Cost</span>
                <span>{formatMoney(trueCost)}</span>
              </div>
            </div>
          )}
        </div>

        {/* Verdict & Analysis */}
        <div className="glass-card">
          <h3 style={{ fontSize: '1.1rem', marginBottom: 20 }}>2. Affordability Verdict</h3>

          {analysis ? (
            <div>
              {/* Ratio Gauge */}
              <div style={{ textAlign: 'center', marginBottom: 24 }}>
                <div style={{
                  fontSize: '3.5rem',
                  fontWeight: 800,
                  background: ratio <= 30 ? 'linear-gradient(135deg, #10b981, #06b6d4)' : ratio <= 40 ? 'linear-gradient(135deg, #f59e0b, #eab308)' : 'linear-gradient(135deg, #f43f5e, #e11d48)',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent'
                }}>
                  {ratio}%
                </div>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>of your monthly income goes to housing costs</p>

                <div style={{ height: 10, background: 'rgba(255,255,255,0.1)', borderRadius: 9999, overflow: 'hidden', margin: '16px 0' }}>
                  <div style={{
                    height: '100%',
                    width: `${Math.min(ratio, 100)}%`,
                    background: ratio <= 30 ? 'var(--secondary)' : ratio <= 40 ? 'var(--accent-amber)' : 'var(--accent-rose)',
                    borderRadius: 9999,
                    transition: 'var(--transition-smooth)'
                  }} />
                </div>
              </div>

              {/* Verdict Banner */}
              <div className="glass-card" style={{
                padding: 18,
                marginBottom: 24,
                borderColor: ratio <= 30 ? 'rgba(16,185,129,0.3)' : ratio <= 40 ? 'rgba(245,158,11,0.3)' : 'rgba(244,63,94,0.3)',
                background: ratio <= 30 ? 'rgba(16,185,129,0.1)' : ratio <= 40 ? 'rgba(245,158,11,0.1)' : 'rgba(244,63,94,0.1)'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                  {ratio <= 30 ? <CheckCircle2 color="#34d399" size={24} /> : <AlertCircle color={ratio <= 40 ? '#fbbf24' : '#f87171'} size={24} />}
                  <div>
                    <h4 style={{ fontSize: '1.05rem', color: ratio <= 30 ? '#34d399' : ratio <= 40 ? '#fbbf24' : '#f87171' }}>
                      Status: {analysis.status}
                    </h4>
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: 2 }}>
                      {ratio <= 30
                        ? 'Excellent financial balance! Rent stays well below 30% of income.'
                        : ratio <= 40
                        ? 'Manageable budget, but leaves less room for emergency savings.'
                        : 'Budget alert! Housing cost exceeds 40% of gross salary.'}
                    </p>
                  </div>
                </div>
              </div>

              {/* Recommended Guideline */}
              <div className="grid-2">
                <div style={{ padding: 14, background: 'rgba(0,0,0,0.2)', borderRadius: 'var(--radius-md)', textAlign: 'center' }}>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>30% Financial Rule Max Rent</span>
                  <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--secondary)', marginTop: 4 }}>
                    {formatMoney(maxRecommendedRent)}/mo
                  </div>
                </div>
                <div style={{ padding: 14, background: 'rgba(0,0,0,0.2)', borderRadius: 'var(--radius-md)', textAlign: 'center' }}>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Yearly Outflow</span>
                  <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--text-main)', marginTop: 4 }}>
                    {formatMoney(trueCost * 12)}
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <p style={{ color: 'var(--text-muted)' }}>Select a property to calculate affordability.</p>
          )}
        </div>
      </div>
    </div>
  );
}
