# DeliverWise

AI-Powered Restaurant Analytics and Delivery Prediction Platform

DeliverWise is an internal analytics dashboard for restaurant managers. It helps answer three questions:

1. **What happened?** — Analytics dashboard
2. **What will happen?** — Delivery delay prediction
3. **What should we do?** — Rule-based recommendations

This is **not** a food-ordering app.

Application code is in `backend/` and `frontend/`. `notebooks/analysis.ipynb` trains the model. `models/` is gitignored, so prediction is unavailable until that notebook has been run locally. `internship_report/` and `ppt/` are internship write-ups and are not required to run the app.

## Dataset

Kaggle datasets enhanced with synthetic business and restaurant features.

File: `data/deliverwise_dataset_200000.csv` (~200,000 orders)

## Tech Stack

- **Frontend:** HTML, CSS, JavaScript, Bootstrap, Plotly
- **Backend:** Python, FastAPI
- **Data:** Pandas, NumPy
- **ML:** Scikit-learn, XGBoost
- **Storage:** Uploaded CSV / XLSX / JSON → normalized active CSV

## Project Structure

```text
deliverwise/
├── data/
├── backend/
├── frontend/
├── models/
├── notebooks/
├── requirements.txt
└── README.md
```

## Setup (Python 3.10+)

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Train the Model (required before first run)

1. Open `notebooks/analysis.ipynb` (use the project `.venv` kernel)
2. Run all cells
3. Confirm these files exist under `models/`:
   - `best_model.joblib`
   - `preprocessor.joblib`
   - `metrics.json`

Delayed orders are rare (~1.2%). The notebook applies class-imbalance handling and selects the final model by **F1-score**.

## Run the Application

```bash
uvicorn backend.main:app --reload
```

Open: [http://127.0.0.1:8000](http://127.0.0.1:8000)

1. Upload a restaurant operations file from the Home page (**CSV • XLSX • JSON**). You can use `data/deliverwise_dataset_200000.csv`.
2. Review Dataset Overview / Readiness (mappings, derived fields, prediction availability).
3. Click **Start Analysis** to open the dashboard. Use Prediction (when available), Recommendations, and Report from the unlocked navigation.

## Version 2 Scope

- Multi-format upload with column alias mapping and safe feature derivation
- Graceful Analytics / Recommendations when some columns are missing
- Prediction enabled only when all 10 required features are present (fixed trained model)
- Executive PDF report from the current uploaded dataset

## Version 1 Scope (core modules)

- Analytics dashboard (with filters)
- Delivery delay prediction (Logistic Regression vs Random Forest vs XGBoost)
- Rule-based recommendations with supporting statistics

## Future Scope

- SQLite persistence
- Demand / staff forecasting
- Authentication and deployment
- AI chatbot recommendations
- Auto-retraining on new datasets
