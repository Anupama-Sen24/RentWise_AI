import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import Topbar from './components/Topbar';
import PropertyDetailModal from './components/PropertyDetailModal';
import AddPropertyModal from './components/AddPropertyModal';

// Views
import RecommendationsView from './views/RecommendationsView';
import CompareView from './views/CompareView';
import AffordabilityView from './views/AffordabilityView';
import CommuteView from './views/CommuteView';
import DealAnomalyView from './views/DealAnomalyView';
import ChecklistView from './views/ChecklistView';
import FavoritesView from './views/FavoritesView';
import MarketAnalyticsView from './views/MarketAnalyticsView';
import PropertyExplorerView from './views/PropertyExplorerView';
import MapView from './views/MapView';
import MlModelView from './views/MlModelView';

import { api } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('recommendation');
  const [isOnline, setIsOnline] = useState(true);
  const [favorites, setFavorites] = useState([]);
  const [comparedIds, setComparedIds] = useState([]);

  // Modals
  const [selectedPropertyDetail, setSelectedPropertyDetail] = useState(null);
  const [isAddPropertyOpen, setIsAddPropertyOpen] = useState(false);
  const [checklistPropertyId, setChecklistPropertyId] = useState(null);

  useEffect(() => {
    checkHealth();
    loadFavorites();
    const interval = setInterval(checkHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  const checkHealth = async () => {
    try {
      const res = await api.checkHealth();
      setIsOnline(res && res.status === 'healthy');
    } catch (e) {
      setIsOnline(false);
    }
  };

  const loadFavorites = async () => {
    try {
      const res = await api.getFavorites();
      setFavorites(res || []);
    } catch (e) {
      console.error(e);
    }
  };

  const handleToggleFavorite = async (propertyId) => {
    const isFav = favorites.some((f) => f.id === propertyId);
    try {
      if (isFav) {
        await api.removeFavorite(propertyId);
        setFavorites((prev) => prev.filter((f) => f.id !== propertyId));
      } else {
        await api.addFavorite(propertyId);
        loadFavorites();
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleToggleCompare = (propertyId) => {
    if (comparedIds.includes(propertyId)) {
      setComparedIds((prev) => prev.filter((id) => id !== propertyId));
    } else {
      if (comparedIds.length >= 4) {
        alert('You can compare up to 4 properties at a time.');
        return;
      }
      setComparedIds((prev) => [...prev, propertyId]);
    }
  };

  const handleOpenChecklistFromModal = (propertyId) => {
    setSelectedPropertyDetail(null);
    setChecklistPropertyId(propertyId);
    setActiveTab('checklist');
  };

  const renderActiveView = () => {
    switch (activeTab) {
      case 'recommendation':
        return (
          <RecommendationsView
            favorites={favorites}
            onToggleFavorite={handleToggleFavorite}
            comparedIds={comparedIds}
            onToggleCompare={handleToggleCompare}
            onViewDetails={(prop) => setSelectedPropertyDetail(prop)}
          />
        );
      case 'compare':
        return (
          <CompareView
            comparedIds={comparedIds}
            onRemoveCompare={(id) => setComparedIds((prev) => prev.filter((item) => item !== id))}
            onViewDetails={(prop) => setSelectedPropertyDetail(prop)}
          />
        );
      case 'affordability':
        return <AffordabilityView onViewDetails={(prop) => setSelectedPropertyDetail(prop)} />;
      case 'commute':
        return <CommuteView />;
      case 'anomaly':
        return <DealAnomalyView onViewDetails={(prop) => setSelectedPropertyDetail(prop)} />;
      case 'checklist':
        return <ChecklistView initialPropertyId={checklistPropertyId} />;
      case 'favorites':
        return (
          <FavoritesView
            favorites={favorites}
            onToggleFavorite={handleToggleFavorite}
            comparedIds={comparedIds}
            onToggleCompare={handleToggleCompare}
            onViewDetails={(prop) => setSelectedPropertyDetail(prop)}
          />
        );
      case 'analytics':
        return <MarketAnalyticsView />;
      case 'explorer':
        return (
          <PropertyExplorerView
            favorites={favorites}
            onToggleFavorite={handleToggleFavorite}
            comparedIds={comparedIds}
            onToggleCompare={handleToggleCompare}
            onViewDetails={(prop) => setSelectedPropertyDetail(prop)}
            onOpenAddProperty={() => setIsAddPropertyOpen(true)}
          />
        );
      case 'map':
        return <MapView onViewDetails={(prop) => setSelectedPropertyDetail(prop)} />;
      case 'add-property':
        return (
          <PropertyExplorerView
            favorites={favorites}
            onToggleFavorite={handleToggleFavorite}
            comparedIds={comparedIds}
            onToggleCompare={handleToggleCompare}
            onViewDetails={(prop) => setSelectedPropertyDetail(prop)}
            onOpenAddProperty={() => setIsAddPropertyOpen(true)}
          />
        );
      case 'ml-model':
        return <MlModelView />;
      default:
        return <RecommendationsView />;
    }
  };

  const getPageTitle = () => {
    switch (activeTab) {
      case 'recommendation': return { title: '🏆 Personalized Recommendation', subtitle: 'AI-ranked matches tailored to your weights' };
      case 'compare': return { title: '⚖️ Compare Properties', subtitle: 'Side-by-side spec & pricing comparison matrix' };
      case 'affordability': return { title: '🧮 Affordability Analysis', subtitle: 'True monthly cost & salary ratio calculator' };
      case 'commute': return { title: '🚆 Commute Calculator', subtitle: 'Travel cost vs distance financial trade-off' };
      case 'anomaly': return { title: '🚨 Deal Anomaly AI', subtitle: 'Underpriced deals & overpriced listings detection' };
      case 'checklist': return { title: '📝 Viewing Checklist', subtitle: 'Physical property inspection verification' };
      case 'favorites': return { title: '🔖 Saved Favorites', subtitle: 'Your bookmarked property listings' };
      case 'analytics': return { title: '📈 Market Analytics', subtitle: 'City benchmarks, median rents, & distributions' };
      case 'explorer': return { title: '🏠 Property Explorer', subtitle: 'Search and inspect rental database' };
      case 'map': return { title: '📍 Map View', subtitle: 'Geographic location markers & area clusters' };
      case 'ml-model': return { title: '🤖 ML Model Center', subtitle: 'Random forest fair rent predictor & training' };
      default: return { title: '🏠 RentWise AI', subtitle: 'AI-powered rental decision intelligence' };
    }
  };

  const pageInfo = getPageTitle();

  return (
    <div className="app-layout">
      <Sidebar
        activeTab={activeTab}
        setActiveTab={(tab) => {
          if (tab === 'add-property') {
            setIsAddPropertyOpen(true);
          } else {
            setActiveTab(tab);
          }
        }}
      />

      <main className="main-content">
        <Topbar
          title={pageInfo.title}
          subtitle={pageInfo.subtitle}
          isOnline={isOnline}
          onOpenAddProperty={() => setIsAddPropertyOpen(true)}
          onRefresh={checkHealth}
        />

        {renderActiveView()}
      </main>

      {/* Property Details Modal */}
      {selectedPropertyDetail && (
        <PropertyDetailModal
          property={selectedPropertyDetail}
          onClose={() => setSelectedPropertyDetail(null)}
          onOpenChecklist={handleOpenChecklistFromModal}
        />
      )}

      {/* Add Property Modal */}
      <AddPropertyModal
        isOpen={isAddPropertyOpen}
        onClose={() => setIsAddPropertyOpen(false)}
        onPropertyAdded={(newProp) => {
          setActiveTab('explorer');
        }}
      />
    </div>
  );
}
