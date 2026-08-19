# RentWise AI v3

Single-folder Streamlit + FastAPI rental decision assistant.

## Included features
- Personalized recommendation
- Compare properties
- Affordability analysis
- Commute cost calculator
- Price-per-sqft analysis
- ML-backed rental deal anomaly detection
- Viewing checklist
- Favorites
- Market analytics
- Property detail analyzer
- Map view
- Add property
- **ML fair-rent prediction (Random Forest)"
- **ML anomaly detection (Isolation Forest)**
- FastAPI Swagger docs
- SQLite persistence

## Run on Windows
```powershell
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

Only `streamlit run app.py` is needed. The app automatically starts FastAPI on `http://127.0.0.1:8000`.

Streamlit UI: `http://localhost:8501`
Swagger: `http://127.0.0.1:8000/docs`

## ML note
The repository contains a small demo dataset, so the ML training frame is expanded synthetically at runtime to make a teachable working model. For a production system, replace this with a sufficiently large, location-specific rental dataset and retrain/evaluate the models properly.
