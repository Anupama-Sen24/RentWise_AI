import React, { useState, useEffect } from 'react';
import { ClipboardCheck, CheckSquare, Square, Save, CheckCircle2, AlertCircle } from 'lucide-react';
import { api } from '../services/api';

export default function ChecklistView({ initialPropertyId }) {
  const [properties, setProperties] = useState([]);
  const [selectedPropertyId, setSelectedPropertyId] = useState(initialPropertyId || '');
  const [checklist, setChecklist] = useState({
    water_supply: false,
    electricity_meter: false,
    mobile_network: false,
    leakage_checked: false,
    parking_checked: false,
    security_checked: false,
    landlord_verified: false,
    notes: '',
  });

  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [successMsg, setSuccessMsg] = useState('');

  useEffect(() => {
    loadProperties();
  }, []);

  useEffect(() => {
    if (selectedPropertyId) {
      fetchChecklist(selectedPropertyId);
    }
  }, [selectedPropertyId]);

  const loadProperties = async () => {
    try {
      const data = await api.getProperties();
      setProperties(data || []);
      if (!selectedPropertyId && data && data.length > 0) {
        setSelectedPropertyId(data[0].id);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchChecklist = async (propId) => {
    setLoading(true);
    try {
      const res = await api.getChecklist(propId);
      if (res) {
        setChecklist({
          water_supply: Boolean(res.water_supply),
          electricity_meter: Boolean(res.electricity_meter),
          mobile_network: Boolean(res.mobile_network),
          leakage_checked: Boolean(res.leakage_checked),
          parking_checked: Boolean(res.parking_checked),
          security_checked: Boolean(res.security_checked),
          landlord_verified: Boolean(res.landlord_verified),
          notes: res.notes || '',
        });
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleToggle = (key) => {
    setChecklist((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const handleSave = async () => {
    if (!selectedPropertyId) return;
    setSaving(true);
    setSuccessMsg('');
    try {
      await api.saveChecklist(selectedPropertyId, checklist);
      setSuccessMsg('Viewing checklist saved successfully to database!');
      setTimeout(() => setSuccessMsg(''), 4000);
    } catch (err) {
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  const prop = properties.find((p) => p.id === Number(selectedPropertyId));

  const items = [
    { key: 'water_supply', title: '24/7 Water Supply & Pressure Verified', desc: 'Checked taps, geyser connections, and overhead tank supply.' },
    { key: 'electricity_meter', title: 'Individual Electricity Meter & Unit Rate', desc: 'Verified commercial vs residential slab tariff.' },
    { key: 'mobile_network', title: 'Mobile Network Signal (4G/5G)', desc: 'Tested indoor signal quality for major telecom operators.' },
    { key: 'leakage_checked', title: 'Wall & Ceiling Leakage Inspection', desc: 'Checked bathroom walls and window frame sealings.' },
    { key: 'parking_checked', title: 'Designated Covered/Uncovered Parking', desc: 'Confirmed slot allocation and ease of access.' },
    { key: 'security_checked', title: 'Security & Gated Guard / CCTV', desc: 'Verified entry locks, society guards, and security measures.' },
    { key: 'landlord_verified', title: 'Landlord Ownership & Agreement Terms', desc: 'Verified property deed copy and lock-in period terms.' },
  ];

  const completedCount = Object.keys(checklist).filter((k) => k !== 'notes' && checklist[k]).length;
  const progressPercent = Math.round((completedCount / items.length) * 100);

  return (
    <div className="view-container">
      {/* Banner */}
      <div className="glass-card" style={{ marginBottom: 24, background: 'linear-gradient(135deg, rgba(16,185,129,0.15), rgba(99,102,241,0.1))' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <div style={{ padding: 12, borderRadius: 'var(--radius-md)', background: 'var(--secondary)', color: 'white' }}>
            <ClipboardCheck size={28} />
          </div>
          <div>
            <h2 style={{ fontSize: '1.4rem' }}>Physical Property Inspection Checklist</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Essential 7-point verification framework to safeguard against hidden defects before signing a rental agreement.
            </p>
          </div>
        </div>
      </div>

      <div className="grid-2" style={{ gap: 24 }}>
        {/* Selector & Progress */}
        <div className="glass-card">
          <h3 style={{ fontSize: '1.1rem', marginBottom: 18 }}>Select Property</h3>

          <div className="form-group">
            <select className="select" value={selectedPropertyId} onChange={(e) => setSelectedPropertyId(e.target.value)}>
              {properties.map((p) => (
                <option key={p.id} value={p.id}>{p.title} ({p.location})</option>
              ))}
            </select>
          </div>

          {prop && (
            <div style={{ marginTop: 20, padding: 16, borderRadius: 'var(--radius-md)', background: 'rgba(0,0,0,0.2)' }}>
              <h4 style={{ fontSize: '1rem', marginBottom: 4 }}>{prop.title}</h4>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>{prop.location}</p>
            </div>
          )}

          <div style={{ marginTop: 24 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
              <span style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>Inspection Progress</span>
              <strong style={{ color: progressPercent === 100 ? '#34d399' : 'var(--primary)' }}>
                {completedCount} of {items.length} Checked ({progressPercent}%)
              </strong>
            </div>

            <div style={{ height: 10, background: 'rgba(255,255,255,0.1)', borderRadius: 9999, overflow: 'hidden' }}>
              <div style={{
                height: '100%',
                width: `${progressPercent}%`,
                background: progressPercent === 100 ? 'var(--secondary)' : 'var(--primary)',
                borderRadius: 9999,
                transition: 'var(--transition-smooth)'
              }} />
            </div>
          </div>
        </div>

        {/* Checklist Form */}
        <div className="glass-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
            <h3 style={{ fontSize: '1.1rem' }}>Inspection Items</h3>
            <button className="btn btn-primary" onClick={handleSave} disabled={saving}>
              <Save size={16} />
              <span>{saving ? 'Saving...' : 'Save Checklist'}</span>
            </button>
          </div>

          {successMsg && (
            <div style={{ padding: 12, borderRadius: 8, background: 'rgba(16,185,129,0.15)', color: '#34d399', border: '1px solid rgba(16,185,129,0.3)', marginBottom: 16, fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: 8 }}>
              <CheckCircle2 size={16} />
              <span>{successMsg}</span>
            </div>
          )}

          <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginBottom: 24 }}>
            {items.map((item) => {
              const isChecked = checklist[item.key];
              return (
                <div
                  key={item.key}
                  onClick={() => handleToggle(item.key)}
                  style={{
                    display: 'flex',
                    alignItems: 'flex-start',
                    gap: 14,
                    padding: 14,
                    borderRadius: 'var(--radius-md)',
                    background: isChecked ? 'rgba(16,185,129,0.08)' : 'rgba(0,0,0,0.2)',
                    border: '1px solid',
                    borderColor: isChecked ? 'rgba(16,185,129,0.3)' : 'var(--border-color)',
                    cursor: 'pointer',
                    transition: 'var(--transition-fast)'
                  }}
                >
                  <div style={{ marginTop: 2, color: isChecked ? '#34d399' : 'var(--text-dim)' }}>
                    {isChecked ? <CheckSquare size={20} /> : <Square size={20} />}
                  </div>
                  <div>
                    <h4 style={{ fontSize: '0.95rem', color: isChecked ? '#34d399' : 'var(--text-main)' }}>
                      {item.title}
                    </h4>
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: 2 }}>
                      {item.desc}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>

          <div className="form-group">
            <label className="form-label">Inspection Notes & Observations</label>
            <textarea
              className="textarea"
              rows={4}
              placeholder="Record any specific damages, landlord promises, or maintenance requests..."
              value={checklist.notes}
              onChange={(e) => setChecklist((prev) => ({ ...prev, notes: e.target.value }))}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
