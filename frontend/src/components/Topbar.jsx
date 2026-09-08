import React from 'react';
import { Plus, RefreshCw } from 'lucide-react';

export default function Topbar({ title, subtitle, isOnline, onOpenAddProperty, onRefresh }) {
  return (
    <header className="topbar">
      <div className="page-title-group">
        <h2>{title}</h2>
        <p>{subtitle}</p>
      </div>

      <div className="topbar-actions">
        {!isOnline && (
          <div className="status-badge offline">
            <span className="status-dot"></span>
            <span>Offline</span>
          </div>
        )}

        {onRefresh && (
          <button className="btn btn-secondary btn-icon" onClick={onRefresh} title="Refresh Data">
            <RefreshCw size={16} />
          </button>
        )}

        {onOpenAddProperty && (
          <button className="btn btn-primary" onClick={onOpenAddProperty}>
            <Plus size={16} />
            <span>Add Listing</span>
          </button>
        )}
      </div>
    </header>
  );
}
