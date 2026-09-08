import React, { useState, useEffect } from 'react';
import { TrainFront, Car, Bike, Bus, Navigation, DollarSign, TrendingUp } from 'lucide-react';
import { api } from '../services/api';
import { formatMoney } from '../components/PropertyCard';

const TRANSPORT_MODES = [
  { id: 'cab', name: 'Taxi / Cab (Uber/Ola)', rate: 14, icon: Car },
  { id: 'car', name: 'Personal Car (Petrol/Diesel)', rate: 9, icon: Car },
  { id: 'bike', name: 'Two-Wheeler (Motorcycle/Scooter)', rate: 3.5, icon: Bike },
  { id: 'metro', name: 'Metro / Rapid Transit', rate: 2.5, icon: TrainFront },
  { id: 'bus', name: 'Public Bus', rate: 1.8, icon: Bus },
];

export default function CommuteView() {
  const [properties, setProperties] = useState([]);
  const [selectedPropertyId, setSelectedPropertyId] = useState('');

  const [distanceKm, setDistanceKm] = useState(12);
  const [workDays, setWorkDays] = useState(22);
  const [transportMode, setTransportMode] = useState('bike');
  const [customRate, setCustomRate] = useState(3.5);

  useEffect(() => {
    loadProperties();
  }, []);

  const loadProperties = async () => {
    try {
      const data = await api.getProperties();
      setProperties(data || []);
      if (data && data.length > 0) {
        setSelectedPropertyId(data[0].id);
        if (data[0].distance_km) setDistanceKm(data[0].distance_km);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handlePropertyChange = (e) => {
    const id = Number(e.target.value);
    setSelectedPropertyId(id);
    const found = properties.find((p) => p.id === id);
    if (found && found.distance_km) {
      setDistanceKm(found.distance_km);
    }
  };

  const handleModeChange = (modeId) => {
    setTransportMode(modeId);
    const modeObj = TRANSPORT_MODES.find((m) => m.id === modeId);
    if (modeObj) setCustomRate(modeObj.rate);
  };

  const prop = properties.find((p) => p.id === Number(selectedPropertyId));

  // Calculations
  const roundTripKm = distanceKm * 2;
  const dailyCost = roundTripKm * customRate;
  const monthlyCommuteCost = Math.round(dailyCost * workDays);
  const yearlyCommuteCost = monthlyCommuteCost * 12;

  const baseRent = prop ? prop.rent : 0;
  const maintenance = prop ? (prop.maintenance || 0) : 0;
  const totalLivingCost = baseRent + maintenance + monthlyCommuteCost;

  return (
    <div className="view-container">
      {/* Header Banner */}
      <div className="glass-card" style={{ marginBottom: 24, background: 'linear-gradient(135deg, rgba(139,92,246,0.15), rgba(6,182,212,0.1))' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <div style={{ padding: 12, borderRadius: 'var(--radius-md)', background: 'var(--accent-purple)', color: 'white' }}>
            <TrainFront size={28} />
          </div>
          <div>
            <h2 style={{ fontSize: '1.4rem' }}>Smart Commute Expense Calculator</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Calculate daily & monthly travel expenses to reveal the real financial impact of distance vs. lower rent.
            </p>
          </div>
        </div>
      </div>

      <div className="grid-2" style={{ gap: 24 }}>
        {/* Controls */}
        <div className="glass-card">
          <h3 style={{ fontSize: '1.1rem', marginBottom: 20 }}>1. Commute Parameters</h3>

          <div className="form-group">
            <label className="form-label">Target Property</label>
            <select className="select" value={selectedPropertyId} onChange={handlePropertyChange}>
              {properties.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title} ({p.location})
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">
              <span>One-Way Distance to Work/Hub</span>
              <strong style={{ color: 'var(--accent-purple)' }}>{distanceKm} km</strong>
            </label>
            <input
              type="range"
              min="1"
              max="50"
              step="1"
              value={distanceKm}
              onChange={(e) => setDistanceKm(Number(e.target.value))}
            />
          </div>

          <div className="form-group">
            <label className="form-label">
              <span>Work Days per Month</span>
              <strong>{workDays} days</strong>
            </label>
            <input
              type="range"
              min="1"
              max="30"
              step="1"
              value={workDays}
              onChange={(e) => setWorkDays(Number(e.target.value))}
            />
          </div>

          <div className="form-group">
            <label className="form-label" style={{ marginBottom: 10 }}>Primary Mode of Transit</label>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {TRANSPORT_MODES.map((mode) => {
                const Icon = mode.icon;
                const isSelected = transportMode === mode.id;
                return (
                  <button
                    key={mode.id}
                    className={`nav-item ${isSelected ? 'active' : ''}`}
                    onClick={() => handleModeChange(mode.id)}
                    style={{ justifyContent: 'space-between', padding: '10px 14px' }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <Icon size={16} />
                      <span>{mode.name}</span>
                    </div>
                    <span style={{ fontSize: '0.8rem', opacity: 0.8 }}>₹{mode.rate}/km</span>
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        {/* Results */}
        <div className="glass-card">
          <h3 style={{ fontSize: '1.1rem', marginBottom: 20 }}>2. Travel Cost Analysis</h3>

          <div className="grid-2" style={{ marginBottom: 24 }}>
            <div style={{ padding: 16, background: 'rgba(0,0,0,0.2)', borderRadius: 'var(--radius-md)', textAlign: 'center' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Daily Round-Trip (2×{distanceKm}km)</span>
              <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--accent-cyan)', marginTop: 4 }}>
                {formatMoney(dailyCost)}
              </div>
            </div>

            <div style={{ padding: 16, background: 'rgba(0,0,0,0.2)', borderRadius: 'var(--radius-md)', textAlign: 'center' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Monthly Travel Outflow</span>
              <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--accent-purple)', marginTop: 4 }}>
                {formatMoney(monthlyCommuteCost)}
              </div>
            </div>
          </div>

          <div className="glass-card" style={{ padding: 20, marginBottom: 24, background: 'rgba(255,255,255,0.02)' }}>
            <h4 style={{ fontSize: '0.95rem', color: 'var(--text-muted)', marginBottom: 12 }}>Total Living Outflow Breakdown</h4>

            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid var(--border-color)' }}>
              <span>Base Rent</span>
              <strong>{formatMoney(baseRent)}</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid var(--border-color)' }}>
              <span>Maintenance Fee</span>
              <strong>{formatMoney(maintenance)}</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid var(--border-color)' }}>
              <span>Monthly Commute Cost</span>
              <strong style={{ color: 'var(--accent-purple)' }}>+{formatMoney(monthlyCommuteCost)}</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '12px 0 0', fontWeight: 800, fontSize: '1.1rem', color: 'var(--primary)' }}>
              <span>True Effective Monthly Cost</span>
              <span>{formatMoney(totalLivingCost)}</span>
            </div>
          </div>

          <div style={{ padding: 16, borderRadius: 'var(--radius-md)', background: 'rgba(99,102,241,0.1)', border: '1px solid rgba(99,102,241,0.3)', display: 'flex', gap: 12, alignItems: 'flex-start' }}>
            <TrendingUp size={20} color="var(--primary)" style={{ flexShrink: 0, marginTop: 2 }} />
            <p style={{ fontSize: '0.85rem', color: 'var(--text-main)', lineHeight: 1.4 }}>
              <strong>Financial Insight:</strong> Over a 1-year lease, commute expenses will total <strong>{formatMoney(yearlyCommuteCost)}</strong>. Factor this into your decision before renting further from your workplace!
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
