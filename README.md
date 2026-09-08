# RentWise AI v7.2 (React + FastAPI)

AI-powered rental decision intelligence platform built with a modern **React (HTML/CSS/JS + Vite)** frontend and **FastAPI** backend.

## 🚀 Features & Modules
- 🏆 **Personalized Recommendation Engine**: Multi-criteria weighted ranking (Rent, Sqft, Commute, Deposit, BHK).
- ⚖️ **Property Comparison Matrix**: Side-by-side comparison of up to 4 rental listings.
- 🧮 **Affordability Analysis**: Gross salary ratio gauge & financial health verdict (Comfortable / Moderate / Stretched).
- 🚆 **Commute Expense Calculator**: Travel distance vs. rent cost trade-off analysis across transit modes.
- 🚨 **AI Deal & Anomaly Detection**: Isolation Forest machine learning model scanning for hidden deals & overpriced listings.
- 📝 **Physical Viewing Checklist**: 7-point inspection verification framework saved directly to SQLite database.
- 🔖 **Favorites**: Bookmarked listings for quick access.
- 📈 **Market Analytics**: Interactive Chart.js graphs for city benchmarks, median rent, and sqft trends.
- 🏠 **Property Explorer**: Search, filter, inspect, add, and manage property listings.
- 📍 **Geographic Map View**: Leaflet / OpenStreetMap interactive markers with price badges and popups.
- ➕ **Add Listing**: Instant listing creation with live database persistence.
- 🤖 **ML Model Center**: Random Forest fair rent predictor & retraining trigger.

## 🛠️ Stack & Architecture
- **Frontend**: React 18, Vite, Vanilla CSS Design System (Glassmorphism / Dark Mode), Lucide Icons, Chart.js, Leaflet OpenStreetMap.
- **Backend**: FastAPI, SQLAlchemy ORM, SQLite database, Scikit-learn (Random Forest & Isolation Forest ML models).

## 🏃 Running the Application on Windows

### Option 1: Quick Launch Script (Recommended)
Double-click `run_app.bat` or run in PowerShell:
```powershell
.\run_app.bat
```
This automatically starts both the FastAPI backend on `http://127.0.0.1:8000` and the React frontend on `http://localhost:5173`.

### Option 2: Manual Terminal Setup

1. **Start FastAPI Backend**:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
   ```

2. **Start React Frontend**:
   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

- **React App**: [http://localhost:5173](http://localhost:5173)
- **FastAPI Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
