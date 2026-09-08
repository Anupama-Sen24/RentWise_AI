const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

async function request(endpoint, options = {}) {
  const url = `${API_BASE}${endpoint}`;
  const config = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  };

  try {
    const response = await fetch(url, config);
    if (!response.ok) {
      const errorText = await response.text();
      let errorMessage = `HTTP Error ${response.status}: ${response.statusText}`;
      try {
        const errorJson = JSON.parse(errorText);
        if (errorJson.detail) {
          errorMessage = typeof errorJson.detail === 'string'
            ? errorJson.detail
            : JSON.stringify(errorJson.detail);
        }
      } catch (e) { /* use fallback text */ }
      throw new Error(errorMessage);
    }
    return await response.json();
  } catch (err) {
    console.error(`API Call failed [${url}]:`, err);
    throw err;
  }
}

export const api = {
  // ──────────────────────────────────────────────
  // Health
  // ──────────────────────────────────────────────
  checkHealth: () => request('/health'),

  // ──────────────────────────────────────────────
  // Properties  — response shape: { count, total, limit, offset, properties: [] }
  // ──────────────────────────────────────────────
  getProperties: async (params = {}) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, val]) => {
      if (val !== undefined && val !== null && val !== '') {
        query.append(key, val);
      }
    });
    const qs = query.toString();
    const res = await request(`/properties${qs ? `?${qs}` : ''}`);
    // Backend wraps in { properties: [] }
    return Array.isArray(res) ? res : (res?.properties || []);
  },

  // response shape: { count, cities: [] }
  getCities: async () => {
    const res = await request('/properties/cities');
    return Array.isArray(res) ? res : (res?.cities || []);
  },

  getProperty: (id) => request(`/properties/${id}`),

  addProperty: (propertyData) =>
    request('/properties', {
      method: 'POST',
      body: JSON.stringify(propertyData),
    }),

  deleteProperty: (id) =>
    request(`/properties/${id}`, { method: 'DELETE' }),

  // ──────────────────────────────────────────────
  // Recommendations — response: { results: [] }
  // ──────────────────────────────────────────────
  rankProperties: (payload) =>
    request('/recommendations/rank', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  // ──────────────────────────────────────────────
  // Analysis  (prefix: /analysis)
  // ──────────────────────────────────────────────
  getAffordability: (propertyId, income) =>
    request(`/analysis/affordability/${propertyId}?income=${income}`),

  getPropertyAnalysis: (propertyId) => request(`/analysis/property/${propertyId}`),

  // ──────────────────────────────────────────────
  // Features — NO prefix (router has no prefix)
  // ──────────────────────────────────────────────

  // Comparison
  compareProperties: (propertyIds) =>
    request('/compare', {
      method: 'POST',
      body: JSON.stringify(propertyIds),
    }),

  // Favorites
  getFavorites: () => request('/favorites'),
  addFavorite: (propertyId) =>
    request(`/favorites/${propertyId}`, { method: 'POST' }),
  removeFavorite: (propertyId) =>
    request(`/favorites/${propertyId}`, { method: 'DELETE' }),

  // Viewing Checklist
  getChecklist: (propertyId) => request(`/checklist/${propertyId}`),
  saveChecklist: (propertyId, checklistData) =>
    request(`/checklist/${propertyId}`, {
      method: 'PUT',
      body: JSON.stringify(checklistData),
    }),

  // Market Analytics
  getMarketAnalytics: (city = '') =>
    request(`/market-analytics${city ? `?city=${encodeURIComponent(city)}` : ''}`),

  // Batch Anomaly Analysis
  getBatchAnomalyAnalysis: () => request('/anomaly-analysis'),

  // ──────────────────────────────────────────────
  // ML  (prefix: /ml)
  // ──────────────────────────────────────────────
  getMlStatus: () => request('/ml/status'),

  trainMlModel: () => request('/ml/train', { method: 'POST' }),

  predictFairRent: (payload) =>
    request('/ml/fair-rent', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  analyzeDeal: (payload) =>
    request('/ml/deal-analysis', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  // ──────────────────────────────────────────────
  // Location search
  // ──────────────────────────────────────────────
  searchLocations: (query, limit = 20) =>
    request(`/locations/search?query=${encodeURIComponent(query)}&limit=${limit}`),
};
