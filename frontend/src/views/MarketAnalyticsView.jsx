import React, { useState, useEffect } from 'react';
import { BarChart3, TrendingUp, DollarSign, Building2, Layers } from 'lucide-react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  PointElement,
  LineElement,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';
import { api } from '../services/api';
import { formatMoney } from '../components/PropertyCard';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  PointElement,
  LineElement
);

export default function MarketAnalyticsView() {
  const [cities, setCities] = useState([]);
  const [selectedCity, setSelectedCity] = useState('');
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadCities();
  }, []);

  useEffect(() => {
    fetchAnalytics(selectedCity);
  }, [selectedCity]);

  const loadCities = async () => {
    try {
      const list = await api.getCities();
      setCities(list || []);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchAnalytics = async (city) => {
    setLoading(true);
    try {
      const data = await api.getMarketAnalytics(city);
      setAnalytics(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Bedroom Chart Data
  const bedroomsData = analytics?.by_bedrooms || {};
  const bhkLabels = Object.keys(bedroomsData).map((k) => `${k} BHK`);
  const bhkValues = Object.values(bedroomsData);

  const bhkChartData = {
    labels: bhkLabels,
    datasets: [
      {
        label: 'Average Rent (₹)',
        data: bhkValues,
        backgroundColor: 'rgba(99, 102, 241, 0.7)',
        borderColor: '#6366f1',
        borderWidth: 1,
        borderRadius: 8,
      },
    ],
  };

  // Location Chart Data
  const locationData = analytics?.by_location || {};
  const locLabels = Object.keys(locationData).slice(0, 10);
  const locValues = Object.values(locationData).slice(0, 10);

  const locationChartData = {
    labels: locLabels,
    datasets: [
      {
        label: 'Average Rent by Locality (₹)',
        data: locValues,
        backgroundColor: 'rgba(16, 185, 129, 0.7)',
        borderColor: '#10b981',
        borderWidth: 1,
        borderRadius: 8,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        labels: { color: '#9ca3af', font: { family: 'Plus Jakarta Sans' } },
      },
    },
    scales: {
      x: {
        ticks: { color: '#9ca3af' },
        grid: { color: 'rgba(255,255,255,0.05)' },
      },
      y: {
        ticks: { color: '#9ca3af' },
        grid: { color: 'rgba(255,255,255,0.05)' },
      },
    },
  };

  return (
    <div className="view-container">
      {/* Banner */}
      <div className="glass-card" style={{ marginBottom: 24, background: 'linear-gradient(135deg, rgba(99,102,241,0.15), rgba(6,182,212,0.1))' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <div style={{ padding: 12, borderRadius: 'var(--radius-md)', background: 'var(--primary)', color: 'white' }}>
              <BarChart3 size={28} />
            </div>
            <div>
              <h2 style={{ fontSize: '1.4rem' }}>Real Estate Market Intelligence</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
                Statistical market distributions, median rent benchmarks, and price per sqft trends across localities.
              </p>
            </div>
          </div>

          <div style={{ width: 220 }}>
            <select className="select" value={selectedCity} onChange={(e) => setSelectedCity(e.target.value)}>
              <option value="">All Market Cities</option>
              {cities.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>
          <p>Analyzing rental market statistics...</p>
        </div>
      ) : analytics && analytics.count > 0 ? (
        <div>
          {/* Key Metric Cards */}
          <div className="grid-4" style={{ marginBottom: 24 }}>
            <div className="glass-card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Sample Size</span>
              <div style={{ fontSize: '1.8rem', fontWeight: 800, color: 'var(--text-main)', marginTop: 4 }}>
                {analytics.count} Properties
              </div>
            </div>

            <div className="glass-card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Average Monthly Rent</span>
              <div style={{ fontSize: '1.8rem', fontWeight: 800, color: 'var(--secondary)', marginTop: 4 }}>
                {formatMoney(analytics.average_rent)}
              </div>
            </div>

            <div className="glass-card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Median Rent</span>
              <div style={{ fontSize: '1.8rem', fontWeight: 800, color: 'var(--primary)', marginTop: 4 }}>
                {formatMoney(analytics.median_rent)}
              </div>
            </div>

            <div className="glass-card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Avg Price / Sqft</span>
              <div style={{ fontSize: '1.8rem', fontWeight: 800, color: 'var(--accent-cyan)', marginTop: 4 }}>
                ₹{analytics.average_price_per_sqft}
              </div>
            </div>
          </div>

          {/* Charts Grid */}
          <div className="grid-2" style={{ gap: 24 }}>
            <div className="glass-card">
              <h3 style={{ fontSize: '1.1rem', marginBottom: 16 }}>Rent Distribution by Bedroom (BHK)</h3>
              <Bar data={bhkChartData} options={chartOptions} />
            </div>

            <div className="glass-card">
              <h3 style={{ fontSize: '1.1rem', marginBottom: 16 }}>Top Locality Rent Benchmarks</h3>
              <Bar data={locationChartData} options={chartOptions} />
            </div>
          </div>
        </div>
      ) : (
        <div className="glass-card" style={{ textAlign: 'center', padding: 60 }}>
          <Layers size={48} color="var(--text-dim)" style={{ margin: '0 auto 16px' }} />
          <h3>No Market Data Found</h3>
        </div>
      )}
    </div>
  );
}
