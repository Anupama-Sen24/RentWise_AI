import React, { useState, useEffect } from 'react';
import { Bookmark, Building2, Layers } from 'lucide-react';
import { api } from '../services/api';
import PropertyCard from '../components/PropertyCard';

export default function FavoritesView({
  favorites,
  onToggleFavorite,
  comparedIds,
  onToggleCompare,
  onViewDetails
}) {
  const [favoriteProperties, setFavoriteProperties] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadFavoriteDetails();
  }, [favorites]);

  const loadFavoriteDetails = async () => {
    setLoading(true);
    try {
      const favList = await api.getFavorites();
      setFavoriteProperties(favList || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="view-container">
      {/* Banner */}
      <div className="glass-card" style={{ marginBottom: 24, background: 'linear-gradient(135deg, rgba(244,63,94,0.15), rgba(139,92,246,0.1))' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <div style={{ padding: 12, borderRadius: 'var(--radius-md)', background: 'var(--accent-rose)', color: 'white' }}>
            <Bookmark size={28} />
          </div>
          <div>
            <h2 style={{ fontSize: '1.4rem' }}>Saved Favorite Properties</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Access bookmarked rental listings for fast inspection, side-by-side comparison, or affordability calculations.
            </p>
          </div>
        </div>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>
          <p>Loading favorites...</p>
        </div>
      ) : favoriteProperties.length === 0 ? (
        <div className="glass-card" style={{ textAlign: 'center', padding: 60 }}>
          <Bookmark size={48} color="var(--text-dim)" style={{ margin: '0 auto 16px' }} />
          <h3>No Favorites Saved Yet</h3>
          <p style={{ color: 'var(--text-muted)' }}>Click the bookmark icon on any property card to save it here.</p>
        </div>
      ) : (
        <div className="grid-3">
          {favoriteProperties.map((prop) => (
            <PropertyCard
              key={prop.id}
              property={prop}
              isFavorite={true}
              onToggleFavorite={onToggleFavorite}
              isCompared={comparedIds.includes(prop.id)}
              onToggleCompare={onToggleCompare}
              onViewDetails={onViewDetails}
            />
          ))}
        </div>
      )}
    </div>
  );
}
