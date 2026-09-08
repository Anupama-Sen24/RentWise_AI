import React from 'react';
import {
  MapPin,
  Bed,
  Maximize2,
  Bookmark,
  Scale,
  Eye,
  Trash2,
  DollarSign,
  ShieldCheck
} from 'lucide-react';

export function formatMoney(val) {
  if (val === null || val === undefined || isNaN(val)) return '₹0';
  return `₹${Number(val).toLocaleString('en-IN')}`;
}

export default function PropertyCard({
  property,
  isFavorite = false,
  onToggleFavorite,
  isCompared = false,
  onToggleCompare,
  onViewDetails,
  onDelete,
  scoreBadge,
  anomalyBadge
}) {
  const trueCost = property.true_monthly_cost || (property.rent + (property.maintenance || 0) + (property.transport_cost || 0));

  return (
    <div className="glass-card glass-card-interactive" style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      {/* Top Banner & Badges */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 12 }}>
        <span className="badge badge-indigo">
          {property.bedrooms || 1} BHK • {property.property_type || 'Apartment'}
        </span>

        <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
          {scoreBadge && (
            <span className="badge badge-emerald">
              Match: {scoreBadge}%
            </span>
          )}
          {anomalyBadge && (
            <span className={`badge ${anomalyBadge.includes('Underpriced') || anomalyBadge.includes('Deal') ? 'badge-emerald' : 'badge-amber'}`}>
              {anomalyBadge}
            </span>
          )}
          {onToggleFavorite && (
            <button
              className={`btn-icon ${isFavorite ? 'active' : ''}`}
              style={{ width: 32, height: 32, color: isFavorite ? '#f43f5e' : 'inherit' }}
              onClick={() => onToggleFavorite(property.id)}
              title={isFavorite ? 'Remove Favorite' : 'Save Favorite'}
            >
              <Bookmark size={15} fill={isFavorite ? 'currentColor' : 'none'} />
            </button>
          )}
        </div>
      </div>

      {/* Property Title & Location */}
      <h3 style={{ fontSize: '1.1rem', marginBottom: 4, color: 'var(--text-main)', lineHeight: 1.3 }}>
        {property.title || `Property #${property.id}`}
      </h3>
      <div style={{ display: 'flex', alignItems: 'center', gap: 4, color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: 16 }}>
        <MapPin size={14} color="var(--primary)" />
        <span>{property.location || property.city || 'Location N/A'}</span>
      </div>

      {/* Stats Grid */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(3, 1fr)',
        gap: 8,
        background: 'rgba(0,0,0,0.2)',
        padding: 10,
        borderRadius: 'var(--radius-md)',
        marginBottom: 16,
        textAlign: 'center'
      }}>
        <div>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block' }}>Sqft</span>
          <strong style={{ fontSize: '0.9rem' }}>{property.area_sqft || '—'}</strong>
        </div>
        <div>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block' }}>Baths</span>
          <strong style={{ fontSize: '0.9rem' }}>{property.bathrooms || 1}</strong>
        </div>
        <div>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block' }}>Furnished</span>
          <strong style={{ fontSize: '0.85rem', textTransform: 'capitalize' }}>
            {typeof property.furnished === 'boolean'
              ? (property.furnished ? 'Furnished' : 'Unfurnished')
              : (property.furnished || 'Unfurnished')}
          </strong>
        </div>
      </div>

      {/* Pricing Summary */}
      <div style={{ marginTop: 'auto', paddingTop: 12, borderTop: '1px solid var(--border-color)', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: 16 }}>
        <div>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Listed Rent</span>
          <div style={{ fontSize: '1.3rem', fontWeight: 800, color: 'var(--secondary)' }}>
            {formatMoney(property.rent)}
            <span style={{ fontSize: '0.75rem', fontWeight: 400, color: 'var(--text-dim)' }}>/mo</span>
          </div>
        </div>

        <div style={{ textAlign: 'right' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>True Monthly</span>
          <div style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-main)' }}>
            {formatMoney(trueCost)}
          </div>
        </div>
      </div>

      {/* Card Actions */}
      <div style={{ display: 'flex', gap: 8 }}>
        {onToggleCompare && (
          <button
            className={`btn ${isCompared ? 'btn-primary' : 'btn-secondary'}`}
            style={{ flex: 1, padding: '8px 12px', fontSize: '0.8rem' }}
            onClick={() => onToggleCompare(property.id)}
          >
            <Scale size={14} />
            {isCompared ? 'Comparing' : 'Compare'}
          </button>
        )}

        {onViewDetails && (
          <button
            className="btn btn-secondary"
            style={{ padding: '8px 12px', fontSize: '0.8rem' }}
            onClick={() => onViewDetails(property)}
            title="View Details"
          >
            <Eye size={14} />
          </button>
        )}

        {onDelete && (
          <button
            className="btn btn-danger"
            style={{ padding: '8px 12px', fontSize: '0.8rem' }}
            onClick={() => onDelete(property.id)}
            title="Delete Property"
          >
            <Trash2 size={14} />
          </button>
        )}
      </div>
    </div>
  );
}
