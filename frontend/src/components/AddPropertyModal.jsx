import React, { useState } from 'react';
import { X, Plus, Building2 } from 'lucide-react';
import { api } from '../services/api';

export default function AddPropertyModal({ isOpen, onClose, onPropertyAdded }) {
  const [formData, setFormData] = useState({
    title: '',
    location: '',
    city: 'Nagpur',
    rent: 20000,
    area_sqft: 900,
    bedrooms: 2,
    bathrooms: 2,
    balconies: 1,
    deposit: 40000,
    maintenance: 1500,
    transport_cost: 1000,
    furnished: 'Semi-Furnished',
    preferred_tenant: 'Bachelors/Family',
    property_type: 'Apartment',
    area_rate: 35,
    latitude: 21.1458,
    longitude: 79.0882,
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  if (!isOpen) return null;

  const handleChange = (e) => {
    const { name, value, type } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: type === 'number' ? (value === '' ? '' : Number(value)) : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const result = await api.addProperty(formData);
      if (onPropertyAdded) {
        onPropertyAdded(result);
      }
      onClose();
    } catch (err) {
      setError(err.message || 'Failed to add property');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 700 }}>
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Building2 size={20} color="var(--primary)" />
            <h3 style={{ fontSize: '1.2rem' }}>Add New Rental Listing</h3>
          </div>
          <button className="btn-icon" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="modal-body">
          {error && (
            <div style={{ padding: 12, borderRadius: 8, background: 'rgba(244, 63, 94, 0.15)', color: '#f87171', border: '1px solid rgba(244, 63, 94, 0.3)', marginBottom: 16, fontSize: '0.85rem' }}>
              {error}
            </div>
          )}

          <div className="form-group">
            <label className="form-label">Property Title</label>
            <input
              type="text"
              name="title"
              className="input"
              placeholder="e.g. Spacious 2BHK Apartment in Manewada"
              value={formData.title}
              onChange={handleChange}
              required
            />
          </div>

          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">Location (Locality, City)</label>
              <input
                type="text"
                name="location"
                className="input"
                placeholder="e.g. Manewada, Nagpur"
                value={formData.location}
                onChange={handleChange}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">City</label>
              <input
                type="text"
                name="city"
                className="input"
                placeholder="e.g. Nagpur"
                value={formData.city}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="grid-3">
            <div className="form-group">
              <label className="form-label">Monthly Rent (₹)</label>
              <input
                type="number"
                name="rent"
                className="input"
                value={formData.rent}
                onChange={handleChange}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">Area (Sqft)</label>
              <input
                type="number"
                name="area_sqft"
                className="input"
                value={formData.area_sqft}
                onChange={handleChange}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">Bedrooms (BHK)</label>
              <input
                type="number"
                name="bedrooms"
                className="input"
                value={formData.bedrooms}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="grid-3">
            <div className="form-group">
              <label className="form-label">Bathrooms</label>
              <input
                type="number"
                name="bathrooms"
                className="input"
                value={formData.bathrooms}
                onChange={handleChange}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Balconies</label>
              <input
                type="number"
                name="balconies"
                className="input"
                value={formData.balconies}
                onChange={handleChange}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Deposit (₹)</label>
              <input
                type="number"
                name="deposit"
                className="input"
                value={formData.deposit}
                onChange={handleChange}
              />
            </div>
          </div>

          <div className="grid-3">
            <div className="form-group">
              <label className="form-label">Maintenance (₹/mo)</label>
              <input
                type="number"
                name="maintenance"
                className="input"
                value={formData.maintenance}
                onChange={handleChange}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Transport Cost (₹/mo)</label>
              <input
                type="number"
                name="transport_cost"
                className="input"
                value={formData.transport_cost}
                onChange={handleChange}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Area Rate (₹/sqft)</label>
              <input
                type="number"
                name="area_rate"
                className="input"
                value={formData.area_rate}
                onChange={handleChange}
              />
            </div>
          </div>

          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">Furnished Status</label>
              <select name="furnished" className="select" value={formData.furnished} onChange={handleChange}>
                <option value="Unfurnished">Unfurnished</option>
                <option value="Semi-Furnished">Semi-Furnished</option>
                <option value="Fully Furnished">Fully Furnished</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Property Type</label>
              <select name="property_type" className="select" value={formData.property_type} onChange={handleChange}>
                <option value="Apartment">Apartment</option>
                <option value="Independent House">Independent House</option>
                <option value="Villa">Villa</option>
                <option value="Builder Floor">Builder Floor</option>
              </select>
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 12, marginTop: 20 }}>
            <button type="button" className="btn btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              <Plus size={16} />
              <span>{loading ? 'Adding Property...' : 'Save Property'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
