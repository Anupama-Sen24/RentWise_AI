import React, { useState, useEffect } from 'react';
import { AlertTriangle, ShieldCheck, TrendingDown, TrendingUp, RefreshCw, Eye } from 'lucide-react';
import { api } from '../services/api';
import { formatMoney } from '../components/PropertyCard';

export default function DealAnomalyView({ onViewDetails }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('ALL');
  const [currentPage, setCurrentPage] = useState(1);
  const pageSize = 20;

  useEffect(() => {
    fetchBatchAnalysis();
  }, []);

  const fetchBatchAnalysis = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.getBatchAnomalyAnalysis();
      setData(res);
      setCurrentPage(1);
    } catch (err) {
      setError(err.message || 'Failed to run batch deal anomaly detection');
    } finally {
      setLoading(false);
    }
  };

  const results = data?.results || [];

  const underpricedDeals = results.filter((r) => r.status === 'POTENTIAL GOOD DEAL' || r.difference_percent < -10);
  const overpricedDeals = results.filter((r) => r.status === 'OVERPRICED' || r.difference_percent > 15);
  const flaggedAnomalies = results.filter((r) => r.anomaly_flag || r.status === 'MARKET OUTLIER');

  const filteredResults = results.filter((r) => {
    if (filter === 'UNDERPRICED') return r.status === 'POTENTIAL GOOD DEAL' || r.difference_percent < -10;
    if (filter === 'OVERPRICED') return r.status === 'OVERPRICED' || r.difference_percent > 15;
    if (filter === 'ANOMALY') return r.anomaly_flag || r.status === 'MARKET OUTLIER';
    return true;
  });

  const totalPages = Math.ceil(filteredResults.length / pageSize) || 1;
  const paginatedResults = filteredResults.slice((currentPage - 1) * pageSize, currentPage * pageSize);

  return (
    <div className="view-container">
      {/* Banner */}
      <div className="glass-card" style={{ marginBottom: 24, background: 'linear-gradient(135deg, rgba(245,158,11,0.15), rgba(244,63,94,0.1))' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <div style={{ padding: 12, borderRadius: 'var(--radius-md)', background: 'var(--accent-amber)', color: 'white' }}>
              <AlertTriangle size={28} />
            </div>
            <div>
              <h2 style={{ fontSize: '1.4rem' }}>AI Deal & Anomaly Detection Center</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
                Machine learning model (Isolation Forest) scans the market for underpriced hidden gems & overpriced listings.
              </p>
            </div>
          </div>

          <button className="btn btn-secondary" onClick={fetchBatchAnalysis} disabled={loading}>
            <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
            <span>Re-scan Market</span>
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid-3" style={{ marginBottom: 24 }}>
        <div className="glass-card" style={{ borderLeft: '4px solid var(--secondary)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Underpriced / Deals</span>
              <div style={{ fontSize: '1.8rem', fontWeight: 800, color: '#34d399', marginTop: 4 }}>
                {underpricedDeals.length}
              </div>
            </div>
            <TrendingDown size={32} color="#34d399" />
          </div>
        </div>

        <div className="glass-card" style={{ borderLeft: '4px solid var(--accent-rose)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Overpriced Listings</span>
              <div style={{ fontSize: '1.8rem', fontWeight: 800, color: '#f87171', marginTop: 4 }}>
                {overpricedDeals.length}
              </div>
            </div>
            <TrendingUp size={32} color="#f87171" />
          </div>
        </div>

        <div className="glass-card" style={{ borderLeft: '4px solid var(--accent-amber)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Flagged Anomalies</span>
              <div style={{ fontSize: '1.8rem', fontWeight: 800, color: '#fbbf24', marginTop: 4 }}>
                {flaggedAnomalies.length}
              </div>
            </div>
            <AlertTriangle size={32} color="#fbbf24" />
          </div>
        </div>
      </div>

      {/* Filter Tabs */}
      <div style={{ display: 'flex', gap: 10, marginBottom: 16 }}>
        <button className={`btn ${filter === 'ALL' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => { setFilter('ALL'); setCurrentPage(1); }}>
          All Analyzed ({results.length})
        </button>
        <button className={`btn ${filter === 'UNDERPRICED' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => { setFilter('UNDERPRICED'); setCurrentPage(1); }}>
          Great Value Deals ({underpricedDeals.length})
        </button>
        <button className={`btn ${filter === 'OVERPRICED' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => { setFilter('OVERPRICED'); setCurrentPage(1); }}>
          Overpriced ({overpricedDeals.length})
        </button>
        <button className={`btn ${filter === 'ANOMALY' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => { setFilter('ANOMALY'); setCurrentPage(1); }}>
          Flagged Anomalies ({flaggedAnomalies.length})
        </button>
      </div>

      {/* Table */}
      {loading ? (
        <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>
          <RefreshCw className="animate-spin" size={32} style={{ margin: '0 auto 16px' }} />
          <p>Running ML anomaly detection algorithms...</p>
        </div>
      ) : data?.message ? (
        <div className="glass-card" style={{ textAlign: 'center', padding: 40 }}>
          <AlertTriangle size={40} color="var(--accent-amber)" style={{ margin: '0 auto 12px' }} />
          <h3>{data.message}</h3>
        </div>
      ) : (
        <div className="custom-table-wrapper glass-card" style={{ padding: 0 }}>
          <table className="custom-table">
            <thead>
              <tr>
                <th>Property</th>
                <th>Location</th>
                <th>Listed Rent</th>
                <th>Predicted Fair Rent</th>
                <th>Difference %</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {paginatedResults.map((item) => {
                let badgeClass = 'badge-indigo';
                if (item.status === 'POTENTIAL GOOD DEAL') badgeClass = 'badge-emerald';
                else if (item.status === 'OVERPRICED') badgeClass = 'badge-rose';
                else if (item.status === 'MARKET OUTLIER' || item.anomaly_flag) badgeClass = 'badge-amber';

                return (
                  <tr key={item.id}>
                    <td><strong>{item.title}</strong></td>
                    <td style={{ color: 'var(--text-muted)' }}>{item.location}</td>
                    <td style={{ fontWeight: 700, color: 'var(--secondary)' }}>{formatMoney(item.rent)}</td>
                    <td style={{ fontWeight: 700, color: 'var(--primary)' }}>{formatMoney(item.predicted_fair_rent)}</td>
                    <td>
                      <span style={{ fontWeight: 700, color: item.difference_percent < 0 ? '#34d399' : '#f87171' }}>
                        {item.difference_percent > 0 ? `+${item.difference_percent}%` : `${item.difference_percent}%`}
                      </span>
                    </td>
                    <td>
                      <span className={`badge ${badgeClass}`}>
                        {item.status || 'WITHIN EXPECTED RANGE'}
                      </span>
                    </td>
                    <td>
                      <button className="btn btn-secondary" style={{ padding: '6px 12px', fontSize: '0.8rem' }} onClick={() => onViewDetails(item)}>
                        <Eye size={14} /> Inspect
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>

          {/* Pagination Controls */}
          {totalPages > 1 && (
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '16px 20px', borderTop: '1px solid var(--border-color)' }}>
              <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                Showing {(currentPage - 1) * pageSize + 1} - {Math.min(currentPage * pageSize, filteredResults.length)} of {filteredResults.length} properties
              </span>
              <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                <button
                  className="btn btn-secondary"
                  style={{ padding: '6px 14px', fontSize: '0.85rem' }}
                  disabled={currentPage <= 1}
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                >
                  Previous
                </button>
                <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)', padding: '0 8px' }}>
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  className="btn btn-secondary"
                  style={{ padding: '6px 14px', fontSize: '0.85rem' }}
                  disabled={currentPage >= totalPages}
                  onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
