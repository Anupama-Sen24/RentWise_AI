import React, { useState, useEffect } from 'react';
import { Columns3, Trash2, Plus, ArrowRightLeft } from 'lucide-react';
import { api } from '../services/api';
import { formatMoney } from '../components/PropertyCard';

export default function CompareView({ comparedIds, onRemoveCompare, onViewDetails }) {
  const [allProperties, setAllProperties] = useState([]);
  const [selectedIds, setSelectedIds] = useState(comparedIds);
  const [comparisonData, setComparisonData] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadAllProperties();
  }, []);

  useEffect(() => {
    setSelectedIds(comparedIds);
  }, [comparedIds]);

  useEffect(() => {
    if (selectedIds.length > 0) {
      fetchComparison(selectedIds);
    } else {
      setComparisonData([]);
    }
  }, [selectedIds]);

  const loadAllProperties = async () => {
    try {
      const data = await api.getProperties();
      setAllProperties(data || []);
      if (selectedIds.length === 0 && data && data.length >= 2) {
        setSelectedIds([data[0].id, data[1].id]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchComparison = async (ids) => {
    setLoading(true);
    try {
      const res = await api.compareProperties(ids);
      setComparisonData(res.properties || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddPropertyToCompare = (e) => {
    const id = Number(e.target.value);
    if (id && !selectedIds.includes(id) && selectedIds.length < 4) {
      setSelectedIds([...selectedIds, id]);
    }
  };

  const handleRemoveProperty = (id) => {
    const next = selectedIds.filter((item) => item !== id);
    setSelectedIds(next);
    if (onRemoveCompare) onRemoveCompare(id);
  };

  return (
    <div className="view-container">
      <div className="glass-card" style={{ marginBottom: 24 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <div style={{ padding: 10, borderRadius: 'var(--radius-md)', background: 'var(--accent-purple)', color: 'white' }}>
              <ArrowRightLeft size={24} />
            </div>
            <div>
              <h2 style={{ fontSize: '1.3rem' }}>Property Comparison Matrix</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                Compare up to 4 rental properties side-by-side on true cost, deposit, space, and features.
              </p>
            </div>
          </div>

          <div style={{ width: 260 }}>
            <select className="select" onChange={handleAddPropertyToCompare} value="">
              <option value="" disabled>+ Add property to compare...</option>
              {allProperties
                .filter((p) => !selectedIds.includes(p.id))
                .map((p) => (
                  <option key={p.id} value={p.id}>{p.title} (₹{p.rent})</option>
                ))}
            </select>
          </div>
        </div>
      </div>

      {selectedIds.length === 0 ? (
        <div className="glass-card" style={{ textAlign: 'center', padding: 60 }}>
          <Columns3 size={48} color="var(--text-dim)" style={{ margin: '0 auto 16px' }} />
          <h3>No Properties Selected for Comparison</h3>
          <p style={{ color: 'var(--text-muted)' }}>Select properties from the dropdown above or click Compare on property cards.</p>
        </div>
      ) : (
        <div className="custom-table-wrapper glass-card" style={{ padding: 0 }}>
          <table className="custom-table">
            <thead>
              <tr>
                <th style={{ width: '200px' }}>Attribute</th>
                {comparisonData.map((item) => (
                  <th key={item.id} style={{ textAlign: 'center', minWidth: '220px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                      <strong style={{ fontSize: '1rem', color: 'var(--text-main)' }}>{item.title}</strong>
                      <button className="btn-icon" style={{ width: 28, height: 28 }} onClick={() => handleRemoveProperty(item.id)}>
                        <Trash2 size={14} color="#f87171" />
                      </button>
                    </div>
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{item.location}</span>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Listed Rent</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center', fontSize: '1.1rem', fontWeight: 800, color: 'var(--secondary)' }}>
                    {formatMoney(item.rent)}/mo
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>True Monthly Cost</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center', fontWeight: 700, color: 'var(--primary)' }}>
                    {formatMoney(item.true_monthly_cost)}
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>Yearly Expense</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center', color: 'var(--text-main)' }}>
                    {formatMoney(item.yearly_cost)}
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>Price / Sqft</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center', color: 'var(--accent-cyan)' }}>
                    ₹{item.price_per_sqft}
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>Area Size</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center' }}>
                    {item.area_sqft || '—'} sqft
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>Bedrooms (BHK)</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center' }}>
                    {item.bedrooms} BHK
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>Bathrooms / Balconies</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center' }}>
                    {item.bathrooms || 1} Bath • {item.balconies || 0} Balcony
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>Security Deposit</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center', color: 'var(--accent-amber)' }}>
                    {formatMoney(item.deposit)}
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>Maintenance Cost</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center' }}>
                    {formatMoney(item.maintenance)}/mo
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>Transport / Commute</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center' }}>
                    {formatMoney(item.transport_cost)}/mo
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>Furnishing Status</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center' }}>
                    <span className="badge badge-indigo">{item.furnished || 'Unfurnished'}</span>
                  </td>
                ))}
              </tr>
              <tr>
                <td><strong>Action</strong></td>
                {comparisonData.map((item) => (
                  <td key={item.id} style={{ textAlign: 'center' }}>
                    <button className="btn btn-secondary" style={{ padding: '6px 12px', fontSize: '0.8rem' }} onClick={() => onViewDetails(item)}>
                      Inspect
                    </button>
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
