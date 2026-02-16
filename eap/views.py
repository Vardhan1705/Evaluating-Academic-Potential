from django.http import JsonResponse, HttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import os
import json
import pickle
import datetime
import joblib
import threading
import uuid
import time
from django.utils import timezone

try:
    # import Job model if migrations have been applied
    from .models import Job
except Exception:
    Job = None

import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import accuracy_score
from sklearn.impute import SimpleImputer
import pandas as pd

# Simple in-memory job store for background training (lives while server runs)
_TRAIN_JOBS = {}
_TRAIN_JOBS_LOCK = threading.Lock()


def index(request):
    return HttpResponse(
        """
        <h1>Evaluating Academic Potential (EAP) API</h1>
        <p>Endpoints:</p>
        <ul>
          <li>POST /api/eap/train/ — train a demo MLP model (or accept uploaded data in a future extension)</li>
          <li>POST /api/eap/predict/ — predict with JSON {"features": [f1,f2,...]}</li>
          <li>GET  /api/eap/status/ — check whether a trained model exists</li>
        </ul>
        <p><a href="/api/eap/test/">Try the interactive test page</a></p>
        """,
        content_type='text/html',
    )


def test_api(request):
    """Interactive page to test the API with a form."""
    return render(request, 'eap/test_api.html')


def upload_page(request):
    """Simple upload UI: choose CSV and optionally enter the target column name (label).

    The form posts to /api/eap/datasets/upload/ with enctype multipart/form-data and
    an optional field `label` for the name of the target column. If omitted,
    the server will assume the last column is the label.
    """
    return render(request, 'eap/upload.html')


def job_status(request, job_id):
    """Return status for a background training job.

    Prefer DB-backed Job if available, otherwise fall back to in-memory store.
    """
    # try DB model first
    if Job is not None:
        try:
            job = Job.objects.filter(id=job_id).first()
            if not job:
                return JsonResponse({'error': 'job-not-found'}, status=404)
            return JsonResponse({'job_id': str(job.id), 'status': job.status, 'progress': job.progress, 'dataset': job.dataset_name, 'result': job.result})
        except Exception:
            pass

    # fallback to in-memory
    with _TRAIN_JOBS_LOCK:
        job = _TRAIN_JOBS.get(job_id)
        if not job:
            return JsonResponse({'error': 'job-not-found'}, status=404)
        return JsonResponse({'job_id': job_id, 'status': job.get('status'), 'progress': job.get('progress'), 'dataset': job.get('dataset'), 'result': job.get('result')})


@csrf_exempt
def train(request):
    """Train a pipeline (StandardScaler + MLP) and save a versioned model file.

    Saves the trained pipeline as models/eap_model_<timestamp>.pkl and also
    writes a copy to the project root as eap_model.pkl for backwards
    compatibility with the predict endpoint.
    """
    try:
        # numpy already imported at top
        pass
    except Exception as e:
        return JsonResponse({'error': 'missing-dependencies', 'details': str(e), 'hint': 'pip install -r requirements.txt'}, status=500)

    # Synthetic dataset for demo — replace with real dataset later
    rng = np.random.default_rng(42)
    X = rng.random((300, 6))
    y = rng.integers(0, 2, size=(300,))

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('clf', MLPClassifier(max_iter=500, random_state=42)),
    ])

    # small grid search for demo — keeps training time reasonable
    param_grid = {
        'clf__hidden_layer_sizes': [(64, 32), (32,)],
        'clf__alpha': [1e-4, 1e-3],
    }

    gs = GridSearchCV(pipeline, param_grid, cv=3, n_jobs=1)
    gs.fit(X_train, y_train)

    best = gs.best_estimator_
    y_pred = best.predict(X_test)
    acc = float(accuracy_score(y_test, y_pred))

    # prepare models dir and filenames
    models_dir = os.path.join(settings.BASE_DIR, 'models')
    os.makedirs(models_dir, exist_ok=True)
    ts = datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    model_filename = f'eap_model_{ts}.pkl'
    model_path = os.path.join(models_dir, model_filename)

    # save with joblib
    joblib.dump(best, model_path)

    # Also save a copy at project root as eap_model.pkl for backward compatibility
    root_model_path = os.path.join(settings.BASE_DIR, 'eap_model.pkl')
    joblib.dump(best, root_model_path)

    return JsonResponse({'status': 'trained', 'accuracy': acc, 'model_path': model_path, 'model_version': model_filename})


@csrf_exempt
def predict(request):
    """Expect JSON body {"features": [f1, f2, ...]}. Loads the saved model and
    returns a prediction (and probabilities if available).
    """
    try:
        payload = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'invalid-json'}, status=400)

    features = payload.get('features')
    if not isinstance(features, (list, tuple)):
        return JsonResponse({'error': 'features-must-be-list'}, status=400)

    root_model_path = os.path.join(settings.BASE_DIR, 'eap_model.pkl')
    if not os.path.exists(root_model_path):
        return JsonResponse({'error': 'model-not-found', 'hint': 'Train model first at /api/eap/train/'}, status=400)

    # Try loading with joblib (preferred). Fall back to pickle for older files.
    try:
        clf = joblib.load(root_model_path)
    except Exception:
        try:
            with open(root_model_path, 'rb') as f:
                clf = pickle.load(f)
        except Exception as e:
            return JsonResponse({'error': 'model-load-error', 'details': str(e)}, status=500)

    try:
        arr = np.array(features).reshape(1, -1)
        pred = clf.predict(arr).tolist()
        proba = clf.predict_proba(arr).tolist() if hasattr(clf, 'predict_proba') else None
    except Exception as e:
        return JsonResponse({'error': 'prediction-error', 'details': str(e)}, status=500)

    return JsonResponse({'prediction': pred, 'probability': proba})


def status(request):
    root_model_path = os.path.join(settings.BASE_DIR, 'eap_model.pkl')
    model_exists = os.path.exists(root_model_path)
    model_version = None
    models_dir = os.path.join(settings.BASE_DIR, 'models')
    if model_exists:
        # try to find a versioned filename in models/ that matches the root copy
        try:
            # select newest model file in models/ if present
            if os.path.isdir(models_dir):
                files = [f for f in os.listdir(models_dir) if f.startswith('eap_model_') and f.endswith('.pkl')]
                if files:
                    files.sort()
                    model_version = files[-1]
        except Exception:
            model_version = None

    return JsonResponse({'model_exists': model_exists, 'model_version': model_version})


def list_models(request):
    """Return a list of saved model files in the models/ directory."""
    models_dir = os.path.join(settings.BASE_DIR, 'models')
    if not os.path.isdir(models_dir):
        return JsonResponse({'models': []})

    files = []
    for fname in sorted(os.listdir(models_dir)):
        if not fname.endswith('.pkl'):
            continue
        path = os.path.join(models_dir, fname)
        stat = os.stat(path)
        files.append({'name': fname, 'size': stat.st_size, 'mtime': stat.st_mtime})

    return JsonResponse({'models': files})


@csrf_exempt
def set_active_model(request):
    """Set an existing model as the active model by copying it to eap_model.pkl.

    Expects JSON {"model": "eap_model_YYYY...pkl"}
    """
    try:
        payload = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'invalid-json'}, status=400)

    model_name = payload.get('model')
    if not model_name:
        return JsonResponse({'error': 'model-required'}, status=400)

    models_dir = os.path.join(settings.BASE_DIR, 'models')
    src = os.path.join(models_dir, model_name)
    if not os.path.exists(src):
        return JsonResponse({'error': 'model-not-found'}, status=400)

    dst = os.path.join(settings.BASE_DIR, 'eap_model.pkl')
    try:
        # load and re-dump using joblib to ensure consistent format
        m = joblib.load(src)
        joblib.dump(m, dst)
    except Exception as e:
        return JsonResponse({'error': 'set-model-failed', 'details': str(e)}, status=500)

    return JsonResponse({'status': 'ok', 'active_model': model_name})


def list_datasets(request):
    """List uploaded CSV datasets in data/ directory."""
    data_dir = os.path.join(settings.BASE_DIR, 'data')
    if not os.path.isdir(data_dir):
        return JsonResponse({'datasets': []})

    files = []
    for fname in sorted(os.listdir(data_dir)):
        if not fname.lower().endswith('.csv'):
            continue
        path = os.path.join(data_dir, fname)
        stat = os.stat(path)
        files.append({'name': fname, 'size': stat.st_size, 'mtime': stat.st_mtime})

    return JsonResponse({'datasets': files})


@csrf_exempt
def upload_and_train(request):
    """Upload a CSV file and train a model on it.

    Expected multipart form-data with field 'file'. The CSV should have a
    target column as the last column (label). Returns training accuracy and
    saved model info. Falls back to synthetic training if file missing/invalid.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'method-not-allowed'}, status=405)

    uploaded = request.FILES.get('file')
    data_dir = os.path.join(settings.BASE_DIR, 'data')
    os.makedirs(data_dir, exist_ok=True)

    if not uploaded:
        return JsonResponse({'error': 'file-required', 'hint': 'POST a CSV file under field name "file"'}, status=400)

    # Save uploaded file
    safe_name = uploaded.name.replace('..', '_')
    dest_path = os.path.join(data_dir, safe_name)
    with open(dest_path, 'wb') as out:
        for chunk in uploaded.chunks():
            out.write(chunk)

    # Try to load CSV with pandas
    try:
        df = pd.read_csv(dest_path)
    except Exception as e:
        return JsonResponse({'error': 'invalid-csv', 'details': str(e)}, status=400)

    if df.shape[1] < 2:
        return JsonResponse({'error': 'not-enough-columns', 'details': 'CSV must have at least one feature column and one target column'}, status=400)

    # allow optional `label` form field to name the target column
    label = request.POST.get('label') or request.GET.get('label')
    # optional background flag
    background = (request.POST.get('background') or request.GET.get('background') or '').lower()
    background = background in ('1', 'true', 'yes', 'on')
    if label:
        if label not in df.columns:
            return JsonResponse({'error': 'label-not-found', 'details': f'label "{label}" not found in CSV columns', 'available_columns': df.columns.tolist()}, status=400)
        y = df[label].values
        X = df.drop(columns=[label]).values
    else:
        # assume target is last column
        X = df.iloc[:, :-1].values
        y = df.iloc[:, -1].values

    def _do_training(save_df, dataset_name, job_progress_callback=None):
        """Internal training function — returns dict with 'accuracy', 'model_path', 'model_version'.
        job_progress_callback, if provided, will be called with numeric progress 0..100.
        """
        # Basic preprocessing: impute missing and scale
        try:
            X_local = save_df.drop(columns=[label]).values if label else save_df.iloc[:, :-1].values
        except Exception:
            X_local = save_df.iloc[:, :-1].values

        y_local = save_df[label].values if label else save_df.iloc[:, -1].values

        imputer = SimpleImputer(strategy='mean')
        X_local = imputer.fit_transform(X_local)

        X_train, X_test, y_train, y_test = train_test_split(X_local, y_local, test_size=0.2, random_state=42)

        pipeline = Pipeline([
            ('scaler', StandardScaler()),
            ('clf', MLPClassifier(max_iter=500, random_state=42, early_stopping=True)),
        ])

        param_grid = {
            'clf__hidden_layer_sizes': [(64, 32), (32,), (16,)],
            'clf__alpha': [1e-4, 1e-3, 1e-2],
        }
        gs = GridSearchCV(pipeline, param_grid, cv=3, n_jobs=1)
        gs.fit(X_train, y_train)

        best = gs.best_estimator_
        y_pred = best.predict(X_test)
        acc_local = float(accuracy_score(y_test, y_pred))

        # save model
        models_dir = os.path.join(settings.BASE_DIR, 'models')
        os.makedirs(models_dir, exist_ok=True)
        ts = datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
        model_filename_local = f'eap_model_{ts}.pkl'
        model_path_local = os.path.join(models_dir, model_filename_local)
        joblib.dump(best, model_path_local)
        root_model_path = os.path.join(settings.BASE_DIR, 'eap_model.pkl')
        joblib.dump(best, root_model_path)

        return {'accuracy': acc_local, 'model_path': model_path_local, 'model_version': model_filename_local}

    if background:
        # start background thread and return job id
        job_id = uuid.uuid4().hex
        with _TRAIN_JOBS_LOCK:
            _TRAIN_JOBS[job_id] = {'status': 'queued', 'progress': 0, 'result': None, 'dataset': safe_name}

        def _job_runner(jid, df_copy):
            try:
                with _TRAIN_JOBS_LOCK:
                    _TRAIN_JOBS[jid]['status'] = 'running'
                    _TRAIN_JOBS[jid]['progress'] = 5

                # run training
                res = _do_training(df_copy, safe_name)

                with _TRAIN_JOBS_LOCK:
                    _TRAIN_JOBS[jid]['status'] = 'done'
                    _TRAIN_JOBS[jid]['progress'] = 100
                    _TRAIN_JOBS[jid]['result'] = res
            except Exception as ex:
                with _TRAIN_JOBS_LOCK:
                    _TRAIN_JOBS[jid]['status'] = 'failed'
                    _TRAIN_JOBS[jid]['progress'] = 0
                    _TRAIN_JOBS[jid]['result'] = {'error': str(ex)}

        # copy dataframe to avoid potential file handles issues
        df_copy = df.copy()
        thread = threading.Thread(target=_job_runner, args=(job_id, df_copy), daemon=True)
        thread.start()

        return JsonResponse({'status': 'started', 'job_id': job_id, 'dataset': safe_name})

    # synchronous training (default)
    try:
        res = _do_training(df, safe_name)
    except Exception as e:
        return JsonResponse({'error': 'training-failed', 'details': str(e)}, status=500)

    return JsonResponse({'status': 'trained', 'accuracy': res['accuracy'], 'model_path': res['model_path'], 'dataset': safe_name, 'model_version': res['model_version']})
