import React, { useState, useEffect } from 'react';
import { Building2, Search, SlidersHorizontal, Plus, RefreshCw, Trash2 } from 'lucide-react';
import { api } from '../services/api';
import PropertyCard from '../components/PropertyCard';

export default function PropertyExplorerView({
  favorites,
  onToggleFavorite,
  comparedIds,
  onToggleCompare,
  onViewDetails,
  onOpenAddProperty
}) {
  const [properties, setProperties] = useState([]);
  const [cities, setCities] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCity, setSelectedCity] = useState('');
  const [maxRent, setMaxRent] = useState('');
  const [minBhk, setMinBhk] = useState('');
  const [furnished, setFurnished] = useState('');
  const [sortBy, setSortBy] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadCities();
  }, []);

  useEffect(() => {
    fetchProperties();
  }, [selectedCity, maxRent, minBhk, furnished, sortBy]);

  const loadCities = async () => {
    try {
      const list = await api.getCities();
      setCities(list || []);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchProperties = async () => {
    setLoading(true);
    try {
      const params = { limit: 150 };
      if (selectedCity) params.city = selectedCity;
      if (maxRent) params.max_rent = Number(maxRent);
      if (minBhk) params.bedrooms = Number(minBhk);
      if (furnished === 'Furnished') params.furnished = true;
      else if (furnished === 'Unfurnished') params.furnished = false;

      const data = await api.getProperties(params);
      setProperties(data || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteProperty = async (id) => {
    if (!window.confirm('Are you sure you want to delete this property listing?')) return;
    try {
      await api.deleteProperty(id);
      setProperties(properties.filter((p) => p.id !== id));
    } catch (err) {
      alert(`Delete failed: ${err.message}`);
    }
  };

  const sortedProperties = [...properties].sort((a, b) => {
    if (sortBy === 'rent_asc') return (a.rent || 0) - (b.rent || 0);
    if (sortBy === 'rent_desc') return (b.rent || 0) - (a.rent || 0);
    if (sortBy === 'area_desc') return (b.area_sqft || 0) - (a.area_sqft || 0);
    return 0;
  });

  const filteredProperties = sortedProperties.filter((p) => {
    if (!searchQuery) return true;
    const q = searchQuery.toLowerCase();
    return (
      p.title?.toLowerCase().includes(q) ||
      p.location?.toLowerCase().includes(q) ||
      p.city?.toLowerCase().includes(q)
    );
  });

  return (
    <div className="view-container">
      {/* Header Bar */}
      <div className="glass-card" style={{ marginBottom: 24 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 16 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
            <div style={{ padding: 10, borderRadius: 'var(--radius-md)', background: 'var(--primary)', color: 'white' }}>
              <Building2 size={24} />
            </div>
            <div>
              <h2 style={{ fontSize: '1.3rem' }}>Rental Property Database Explorer</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                Browse, filter, inspect, or manage all verified rental listings.
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', gap: 12 }}>
            <button className="btn btn-secondary" onClick={fetchProperties}>
              <RefreshCw size={16} />
              <span>Refresh</span>
            </button>
            <button className="btn btn-primary" onClick={onOpenAddProperty}>
              <Plus size={16} />
              <span>Add Property</span>
            </button>
          </div>
        </div>
      </div>

      {/* Filter Controls Bar */}
      <div className="glass-card" style={{ marginBottom: 24, padding: 18 }}>
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr 1fr 1fr 1fr', gap: 12 }}>
          {/* Search Box */}
          <div style={{ position: 'relative' }}>
            <input
              type="text"
              className="input"
              placeholder="Search title, locality or landmark..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              style={{ paddingLeft: 38 }}
            />
            <Search size={16} color="var(--text-dim)" style={{ position: 'absolute', left: 14, top: 14 }} />
          </div>

          {/* City Filter */}
          <select className="select" value={selectedCity} onChange={(e) => setSelectedCity(e.target.value)}>
            <option value="">All Cities</option>
            {cities.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>

          {/* Max Rent */}
          <select className="select" value={maxRent} onChange={(e) => setMaxRent(e.target.value)}>
            <option value="">Any Budget</option>
            <option value="15000">Under ₹15,000</option>
            <option value="25000">Under ₹25,000</option>
            <option value="40000">Under ₹40,000</option>
            <option value="60000">Under ₹60,000</option>
          </select>

          {/* Min BHK */}
          <select className="select" value={minBhk} onChange={(e) => setMinBhk(e.target.value)}>
            <option value="">Any BHK</option>
            <option value="1">1 BHK+</option>
            <option value="2">2 BHK+</option>
            <option value="3">3 BHK+</option>
          </select>

          {/* Sort By */}
          <select className="select" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
            <option value="">Sort: Default</option>
            <option value="rent_asc">Rent: Low to High</option>
            <option value="rent_desc">Rent: High to Low</option>
            <option value="sqft_desc">Size: Largest First</option>
          </select>
        </div>
      </div>

      {/* Grid */}
      {loading ? (
        <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>
          <p>Fetching properties...</p>
        </div>
      ) : filteredProperties.length === 0 ? (
        <div className="glass-card" style={{ textAlign: 'center', padding: 60 }}>
          <Building2 size={48} color="var(--text-dim)" style={{ margin: '0 auto 16px' }} />
          <h3>No Properties Match Your Query</h3>
          <p style={{ color: 'var(--text-muted)' }}>Try clearing your search query or filters.</p>
        </div>
      ) : (
        <div className="grid-3">
          {filteredProperties.map((prop) => {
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
                onDelete={handleDeleteProperty}
              />
            );
          })}
        </div>
      )}
    </div>
  );
}
