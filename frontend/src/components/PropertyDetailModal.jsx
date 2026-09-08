import React, { useState, useEffect } from 'react';
import { X, MapPin, CheckCircle2, AlertCircle, DollarSign, Calculator, Shield, ClipboardList } from 'lucide-react';
import { api } from '../services/api';
import { formatMoney } from './PropertyCard';

export default function PropertyDetailModal({ property, onClose, onOpenChecklist }) {
  const [income, setIncome] = useState(80000);
  const [affordability, setAffordability] = useState(null);
  const [dealAnalysis, setDealAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (property?.id) {
      loadDetails(property);
    }
  }, [property]);

  const loadDetails = async (prop) => {
    setLoading(true);
    try {
      const [affRes, dealRes] = await Promise.allSettled([
        api.getAffordability(prop.id, income),
        api.analyzeDeal({
          property_id: prop.id,
          rent: prop.rent,
          area_sqft: prop.area_sqft || 800,
          bedrooms: prop.bedrooms || 2,
          bathrooms: prop.bathrooms || 2,
          balconies: prop.balconies || 1,
          area_rate: prop.area_rate || 35,
          property_type: prop.property_type || 'Apartment',
          city: prop.city || 'Nagpur',
          furnished: prop.furnished || 'Unfurnished'
        })
      ]);

      if (affRes.status === 'fulfilled') setAffordability(affRes.value);
      if (dealRes.status === 'fulfilled') setDealAnalysis(dealRes.value);
    } catch (err) {
      console.error("Failed loading details", err);
    } finally {
      setLoading(false);
    }
  };

  const handleCalculateAffordability = async () => {
    if (!property?.id) return;
    try {
      const res = await api.getAffordability(property.id, income);
      setAffordability(res);
    } catch (err) {
      console.error(err);
    }
  };

  if (!property) return null;

  const trueCost = property.true_monthly_cost || (property.rent + (property.maintenance || 0) + (property.transport_cost || 0));
  const psqft = property.price_per_sqft || (property.area_sqft ? Math.round(property.rent / property.area_sqft) : 0);

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 750 }}>
        {/* Header */}
        <div className="modal-header">
          <div>
            <h3 style={{ fontSize: '1.25rem' }}>{property.title || `Property #${property.id}`}</h3>
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--text-muted)', fontSize: '0.85rem' }}>
              <MapPin size={14} color="var(--primary)" />
              <span>{property.location || property.city}</span>
            </div>
          </div>
          <button className="btn-icon" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        {/* Body */}
        <div className="modal-body">
          {/* Key Specs Grid */}
          <div className="grid-4" style={{ marginBottom: 24 }}>
            <div className="glass-card" style={{ padding: 14, textAlign: 'center' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Listed Rent</span>
              <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--secondary)' }}>
                {formatMoney(property.rent)}
              </div>
            </div>
            <div className="glass-card" style={{ padding: 14, textAlign: 'center' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>True Monthly</span>
              <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--primary)' }}>
                {formatMoney(trueCost)}
              </div>
            </div>
            <div className="glass-card" style={{ padding: 14, textAlign: 'center' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Price / Sqft</span>
              <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--accent-cyan)' }}>
                ₹{psqft}
              </div>
            </div>
            <div className="glass-card" style={{ padding: 14, textAlign: 'center' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Deposit</span>
              <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--accent-amber)' }}>
                {formatMoney(property.deposit)}
              </div>
            </div>
          </div>

          {/* Details Table */}
          <div className="glass-card" style={{ padding: 18, marginBottom: 24 }}>
            <h4 style={{ marginBottom: 12, fontSize: '0.95rem', color: 'var(--text-muted)' }}>Property Features & Cost Breakdown</h4>
            <div className="grid-2" style={{ fontSize: '0.9rem', gap: 12 }}>
              <div><strong>BHK:</strong> {property.bedrooms || 1} Bedroom(s)</div>
              <div><strong>Bathrooms:</strong> {property.bathrooms || 1}</div>
              <div><strong>Balconies:</strong> {property.balconies || 0}</div>
              <div><strong>Area Size:</strong> {property.area_sqft || '—'} sqft</div>
              <div><strong>Maintenance:</strong> {formatMoney(property.maintenance)}/mo</div>
              <div><strong>Commute Cost:</strong> {formatMoney(property.transport_cost)}/mo</div>
              <div><strong>Furnished Status:</strong> {property.furnished || 'Unfurnished'}</div>
              <div><strong>Tenant Preference:</strong> {property.preferred_tenant || 'Any'}</div>
              <div><strong>Distance to Hub:</strong> {property.distance_km ? `${property.distance_km} km` : 'N/A'}</div>
              <div><strong>Coordinates:</strong> {property.latitude && property.longitude ? `${property.latitude}, ${property.longitude}` : 'N/A'}</div>
            </div>
          </div>

          {/* AI Deal Evaluation */}
          {dealAnalysis && (
            <div className="glass-card" style={{ padding: 18, marginBottom: 24, borderLeft: '4px solid var(--primary)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
                <Shield size={18} color="var(--primary)" />
                <h4 style={{ fontSize: '0.95rem' }}>AI Deal & Anomaly Verdict</h4>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <span className={`badge ${dealAnalysis.status?.includes('Underpriced') ? 'badge-emerald' : dealAnalysis.status?.includes('Overpriced') ? 'badge-amber' : 'badge-indigo'}`}>
                    {dealAnalysis.status || 'Fair Deal'}
                  </span>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: 4 }}>
                    Estimated Fair Rent: <strong>{formatMoney(dealAnalysis.predicted_fair_rent)}</strong> ({dealAnalysis.difference_percent > 0 ? `+${dealAnalysis.difference_percent}%` : `${dealAnalysis.difference_percent}%`})
                  </p>
                </div>
                {dealAnalysis.anomaly_flag && (
                  <span className="badge badge-rose">
                    <AlertCircle size={12} /> Anomaly Flagged
                  </span>
                )}
              </div>
            </div>
          )}

          {/* Affordability Check */}
          <div className="glass-card" style={{ padding: 18, marginBottom: 24 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
              <Calculator size={18} color="var(--accent-cyan)" />
              <h4 style={{ fontSize: '0.95rem' }}>Instant Salary Affordability Calculator</h4>
            </div>

            <div style={{ display: 'flex', gap: 12, alignItems: 'center', marginBottom: 12 }}>
              <input
                type="number"
                className="input"
                placeholder="Enter Monthly Income (₹)"
                value={income}
                onChange={(e) => setIncome(Number(e.target.value))}
              />
              <button className="btn btn-secondary" onClick={handleCalculateAffordability}>
                Calculate
              </button>
            </div>

            {affordability && (
              <div style={{ background: 'rgba(0,0,0,0.2)', padding: 12, borderRadius: 'var(--radius-md)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Income Share</span>
                  <div style={{ fontSize: '1.1rem', fontWeight: 700 }}>
                    {affordability.ratio_percent}% of monthly salary
                  </div>
                </div>
                <span className={`badge ${affordability.status === 'Comfortable' ? 'badge-emerald' : affordability.status === 'Moderate' ? 'badge-amber' : 'badge-rose'}`}>
                  {affordability.status}
                </span>
              </div>
            )}
          </div>

          {/* Footer Actions */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            {onOpenChecklist && (
              <button className="btn btn-primary" onClick={() => onOpenChecklist(property.id)}>
                <ClipboardList size={16} />
                <span>Open Viewing Checklist</span>
              </button>
            )}
            <button className="btn btn-secondary" onClick={onClose}>
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
