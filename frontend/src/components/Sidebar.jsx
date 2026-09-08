import React from 'react';
import {
  Sparkles,
  Columns3,
  Calculator,
  TrainFront,
  AlertTriangle,
  ClipboardCheck,
  Bookmark,
  BarChart3,
  Building2,
  MapPin,
  PlusCircle,
  Cpu,
  Home
} from 'lucide-react';

const NAV_ITEMS = [
  { id: 'recommendation', label: 'Personalized Recommendation', icon: Sparkles },
  { id: 'compare', label: 'Compare Properties', icon: Columns3 },
  { id: 'affordability', label: 'Affordability Analysis', icon: Calculator },
  { id: 'commute', label: 'Commute Calculator', icon: TrainFront },
  { id: 'anomaly', label: 'Deal Anomaly AI', icon: AlertTriangle },
  { id: 'checklist', label: 'Viewing Checklist', icon: ClipboardCheck },
  { id: 'favorites', label: 'Favorites', icon: Bookmark },
  { id: 'analytics', label: 'Market Analytics', icon: BarChart3 },
  { id: 'explorer', label: 'Property Explorer', icon: Building2 },
  { id: 'map', label: 'Map View', icon: MapPin },
  { id: 'add-property', label: 'Add Property', icon: PlusCircle },
  { id: 'ml-model', label: 'ML Model & Predictor', icon: Cpu },
];

export default function Sidebar({ activeTab, setActiveTab }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="brand-logo">
          <Home size={22} />
        </div>
        <div>
          <h1 className="brand-title">RentWise AI</h1>
          <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>v7.2.0 • AI Assistant</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              className={`nav-item ${isActive ? 'active' : ''}`}
              onClick={() => setActiveTab(item.id)}
            >
              <Icon size={18} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>
    </aside>
  );
}
