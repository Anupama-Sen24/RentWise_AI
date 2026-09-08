import React, { useState, useEffect } from 'react';
import { MapPin, Building2, ExternalLink } from 'lucide-react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { api } from '../services/api';
import { formatMoney } from '../components/PropertyCard';

// Custom Leaflet pin icon fix
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

export default function MapView({ onViewDetails }) {
  const [properties, setProperties] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadProperties();
  }, []);

  const loadProperties = async () => {
    setLoading(true);
    try {
      const data = await api.getProperties();
      setProperties(data || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Center on first property with valid coords or default (Nagpur 21.1458, 79.0882)
  const defaultCenter = [21.1458, 79.0882];
  const firstWithCoords = properties.find((p) => p.latitude && p.longitude);
  const center = firstWithCoords ? [firstWithCoords.latitude, firstWithCoords.longitude] : defaultCenter;

  return (
    <div className="view-container" style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 130px)' }}>
      {/* Banner */}
      <div className="glass-card" style={{ marginBottom: 16, padding: '16px 24px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <div style={{ padding: 8, borderRadius: 'var(--radius-md)', background: 'var(--primary)', color: 'white' }}>
              <MapPin size={22} />
            </div>
            <div>
              <h2 style={{ fontSize: '1.2rem' }}>Geographic Interactive Property Map</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                Visualize rental locations, compare neighborhood clusters, and click markers for pricing previews.
              </p>
            </div>
          </div>

          <span className="badge badge-emerald">{properties.length} Properties Mapped</span>
        </div>
      </div>

      {/* Map Container */}
      <div className="glass-card" style={{ flex: 1, padding: 0, overflow: 'hidden', position: 'relative' }}>
        {loading ? (
          <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>
            <p>Loading interactive map tiles...</p>
          </div>
        ) : (
          <MapContainer center={center} zoom={12} scrollWheelZoom={true} style={{ width: '100%', height: '100%' }}>
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            {properties.map((prop, idx) => {
              // Synthetic coordinate offset for demo if lat/lng missing
              const lat = prop.latitude || (21.1458 + (idx % 7 - 3) * 0.02);
              const lng = prop.longitude || (79.0882 + (idx % 5 - 2) * 0.02);

              return (
                <Marker key={prop.id} position={[lat, lng]}>
                  <Popup>
                    <div style={{ color: '#f9fafb', width: 220, fontFamily: 'Plus Jakarta Sans' }}>
                      <strong style={{ fontSize: '0.95rem', display: 'block', marginBottom: 4, color: '#f9fafb' }}>{prop.title}</strong>
                      <p style={{ fontSize: '0.8rem', color: '#9ca3af', margin: '2px 0 8px' }}>{prop.location}</p>

                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', margin: '8px 0' }}>
                        <span style={{ fontSize: '1.05rem', fontWeight: 800, color: '#34d399' }}>
                          {formatMoney(prop.rent)}/mo
                        </span>
                        <span style={{ fontSize: '0.75rem', background: 'rgba(99,102,241,0.2)', color: '#818cf8', border: '1px solid rgba(99,102,241,0.4)', padding: '2px 8px', borderRadius: 9999 }}>
                          {prop.bedrooms} BHK
                        </span>
                      </div>

                      {onViewDetails && (
                        <button
                          onClick={() => onViewDetails(prop)}
                          style={{
                            width: '100%',
                            padding: '8px',
                            background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
                            color: 'white',
                            border: 'none',
                            borderRadius: 8,
                            cursor: 'pointer',
                            fontSize: '0.8rem',
                            fontWeight: 600,
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: 6
                          }}
                        >
                          <ExternalLink size={13} /> Inspect Listing
                        </button>
                      )}
                    </div>
                  </Popup>
                </Marker>
              );
            })}
          </MapContainer>
        )}
      </div>
    </div>
  );
}
