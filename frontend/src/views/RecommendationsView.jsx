import React, { useState, useEffect } from 'react';
import { Sparkles, Sliders, RefreshCw, Layers } from 'lucide-react';
import { api } from '../services/api';
import PropertyCard from '../components/PropertyCard';

export default function RecommendationsView({
  favorites,
  onToggleFavorite,
  comparedIds,
  onToggleCompare,
  onViewDetails
}) {
  const [cities, setCities] = useState([]);
  const [selectedCity, setSelectedCity] = useState('');
  const [budget, setBudget] = useState(30000);
  const [minBhk, setMinBhk] = useState(1);
  const [furnished, setFurnished] = useState('All');
  const [tenant, setTenant] = useState('All');

  // Weights
  const [rentWeight, setRentWeight] = useState(0.4);
  const [sqftWeight, setSqftWeight] = useState(0.2);
  const [commuteWeight, setCommuteWeight] = useState(0.15);
  const [depositWeight, setDepositWeight] = useState(0.15);
  const [bhkWeight, setBhkWeight] = useState(0.1);

  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    loadCities();
  }, []);

  const loadCities = async () => {
    try {
      const cityList = await api.getCities();
      setCities(cityList || []);
      if (cityList && cityList.length > 0) {
        setSelectedCity(cityList[0]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchRecommendations = async () => {
    setLoading(true);
    setError('');
    try {
      const payload = {
        preferred_location: selectedCity || null,
        bedrooms: Number(minBhk),
        furnished_required: furnished === 'Fully Furnished',
        budget: Number(budget),
        max_distance_km: 20,
      };

      const result = await api.rankProperties(payload);
      // Backend returns { results: [...] }
      const list = Array.isArray(result) ? result : (result?.results || []);
      setRecommendations(list);
    } catch (err) {
      setError(err.message || 'Failed to fetch personalized recommendations');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRecommendations();
  }, [selectedCity, minBhk, furnished, tenant]);

  return (
    <div className="view-container">
      {/* Header Banner */}
      <div className="glass-card" style={{ marginBottom: 24, background: 'linear-gradient(135deg, rgba(99,102,241,0.15), rgba(16,185,129,0.1))', borderColor: 'var(--border-color-glow)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <div style={{ padding: 12, borderRadius: 'var(--radius-md)', background: 'var(--primary)', color: 'white' }}>
            <Sparkles size={28} />
          </div>
          <div>
            <h2 style={{ fontSize: '1.4rem' }}>AI Multi-Criteria Recommendation Engine</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Tailor weights for rent, square footage, deposit, and commute costs to find your ideal home match.
            </p>
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '320px 1fr', gap: 24 }}>
        {/* Filters Sidebar */}
        <div className="glass-card" style={{ height: 'fit-content' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 18, borderBottom: '1px solid var(--border-color)', pb: 12 }}>
            <Sliders size={18} color="var(--primary)" />
            <h3 style={{ fontSize: '1.05rem' }}>Preferences & Weights</h3>
          </div>

          <div className="form-group">
            <label className="form-label">City</label>
            <select className="select" value={selectedCity} onChange={(e) => setSelectedCity(e.target.value)}>
              <option value="">All Cities</option>
              {cities.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">
              <span>Max Budget</span>
              <span>₹{Number(budget).toLocaleString('en-IN')}</span>
            </label>
            <input
              type="range"
              min="5000"
              max="150000"
              step="2500"
              value={budget}
              onChange={(e) => setBudget(Number(e.target.value))}
            />
          </div>

          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">Min BHK</label>
              <select className="select" value={minBhk} onChange={(e) => setMinBhk(Number(e.target.value))}>
                <option value="1">1 BHK+</option>
                <option value="2">2 BHK+</option>
                <option value="3">3 BHK+</option>
                <option value="4">4 BHK+</option>
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Furnishing</label>
              <select className="select" value={furnished} onChange={(e) => setFurnished(e.target.value)}>
                <option value="All">All</option>
                <option value="Unfurnished">Unfurnished</option>
                <option value="Semi-Furnished">Semi-Furnished</option>
                <option value="Fully Furnished">Fully Furnished</option>
              </select>
            </div>
          </div>

          <div style={{ marginTop: 16, paddingTop: 16, borderTop: '1px solid var(--border-color)' }}>
            <h4 style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: 12 }}>Priority Weights</h4>

            <div className="form-group">
              <label className="form-label"><span>Rent Priority</span><span>{Math.round(rentWeight * 100)}%</span></label>
              <input type="range" min="0" max="1" step="0.05" value={rentWeight} onChange={(e) => setRentWeight(Number(e.target.value))} />
            </div>

            <div className="form-group">
              <label className="form-label"><span>Space / Sqft</span><span>{Math.round(sqftWeight * 100)}%</span></label>
              <input type="range" min="0" max="1" step="0.05" value={sqftWeight} onChange={(e) => setSqftWeight(Number(e.target.value))} />
            </div>

            <div className="form-group">
              <label className="form-label"><span>Commute / Transit</span><span>{Math.round(commuteWeight * 100)}%</span></label>
              <input type="range" min="0" max="1" step="0.05" value={commuteWeight} onChange={(e) => setCommuteWeight(Number(e.target.value))} />
            </div>

            <div className="form-group">
              <label className="form-label"><span>Deposit Factor</span><span>{Math.round(depositWeight * 100)}%</span></label>
              <input type="range" min="0" max="1" step="0.05" value={depositWeight} onChange={(e) => setDepositWeight(Number(e.target.value))} />
            </div>
          </div>

          <button className="btn btn-primary" style={{ width: '100%', marginTop: 12 }} onClick={fetchRecommendations}>
            <RefreshCw size={16} />
            <span>Recalculate Rank</span>
          </button>
        </div>

        {/* Results Area */}
        <div>
          {error && (
            <div style={{ padding: 14, background: 'rgba(244,63,94,0.15)', color: '#f87171', borderRadius: 'var(--radius-md)', marginBottom: 16 }}>
              {error}
            </div>
          )}

          {loading ? (
            <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>
              <RefreshCw className="animate-spin" size={32} style={{ margin: '0 auto 16px' }} />
              <p>Analyzing rental property matches...</p>
            </div>
          ) : recommendations.length === 0 ? (
            <div className="glass-card" style={{ textAlign: 'center', padding: 60 }}>
              <Layers size={48} color="var(--text-dim)" style={{ margin: '0 auto 16px' }} />
              <h3>No Matching Properties Found</h3>
              <p style={{ color: 'var(--text-muted)' }}>Try adjusting your budget slider or city filter.</p>
            </div>
          ) : (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                <h3 style={{ fontSize: '1.1rem' }}>Ranked Matches ({recommendations.length})</h3>
                <span className="badge badge-emerald">Sorted by Match Score</span>
              </div>

              <div className="grid-2">
                {recommendations.map((prop) => {
                  const score = prop.score ? Math.round(prop.score) : null;
                  const isFav = favorites.some((f) => f.id === prop.id);
                  const isComp = comparedIds.includes(prop.id);

                  return (
                    <PropertyCard
                      key={prop.id}
                      property={prop}
                      isFavorite={isFav}
                      onToggleFavorite={onToggleFavorite}
                      isCompared={isComp}
                      onToggleCompare={onToggleCompare}
                      onViewDetails={onViewDetails}
                      scoreBadge={score}
                    />
                  );
                })}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
