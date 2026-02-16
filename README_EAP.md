# Evaluating Academic Potential — Django API (EAP)

This project contains a small Django API that demonstrates a backend ML model
based on a Multilayer Perceptron (MLP). The goal is a starting point for the
project "Evaluating Academic Potential: An API Based Approach".

What was added
- `eap` Django app with API endpoints:
  - `POST /api/eap/train/` — trains a demo MLP (on synthetic data) and stores the model as `eap_model.pkl` in the project root
  - `POST /api/eap/predict/` — predict with JSON body: `{"features": [f1, f2, ...]}`
  - `GET  /api/eap/status/` — returns whether a trained model exists

Quick start (using your existing virtualenv in `myVenv`)

1. Activate the virtualenv (PowerShell):
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\myVenv\Scripts\Activate.ps1
```

2. Install requirements:
```powershell
pip install -r requirements.txt
```

3. Run the dev server from the project root (where `manage.py` lives):
```powershell
python manage.py runserver
```

4. Train a demo model (this will create `eap_model.pkl`):
```powershell
curl -X POST http://127.0.0.1:8000/api/eap/train/
```

5. Predict using the trained model:
```powershell
curl -X POST http://127.0.0.1:8000/api/eap/predict/ -H "Content-Type: application/json" -d "{\"features\": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]}"
```

Notes & next steps
- Replace the synthetic dataset with your real academic features CSV (upload or DB) and implement data preprocessing.
- Add authentication and rate-limiting to the API for production use.
- Add a simple web front-end that calls the API and shows predicted employment potential.
