# How the EAP (Evaluating Academic Potential) Project Works

## Project Overview
This project implements a machine learning API that evaluates academic potential using a Multilayer Perceptron (MLP) neural network. The system consists of:

1. A Django backend with API endpoints
2. A machine learning model (scikit-learn MLP Classifier)
3. A web interface for testing

## Project Structure
```
django/                      # Project root
├── manage.py               # Django management script
├── requirements.txt        # Python dependencies
├── eap_model.pkl          # Trained model file (created after training)
├── mysite/                # Django project settings
│   ├── settings.py        # Project settings
│   └── urls.py           # Main URL routing
└── eap/                   # Main application
    ├── views.py          # API endpoints and logic
    ├── urls.py           # API URL routing
    └── templates/        # HTML templates
        └── eap/
            └── test_api.html  # Interactive testing interface

```

## How It Works

### 1. Machine Learning Component
- **Model**: Uses scikit-learn's MLPClassifier (Multilayer Perceptron)
- **Training Data**: Currently uses synthetic data (6 features, binary classification)
- **Storage**: Model is trained and saved as `eap_model.pkl`

### 2. API Endpoints

#### a. Training Endpoint (`POST /api/eap/train/`)
```python
# How training works:
1. Generates synthetic training data (6 features)
2. Splits data into training and test sets
3. Trains an MLP classifier
4. Saves model to eap_model.pkl
5. Returns training accuracy
```

#### b. Prediction Endpoint (`POST /api/eap/predict/`)
```python
# How prediction works:
1. Accepts JSON with 6 features
2. Loads saved model
3. Makes prediction
4. Returns prediction and probabilities
```

#### c. Status Endpoint (`GET /api/eap/status/`)
```python
# How status check works:
1. Checks if eap_model.pkl exists
2. Returns model availability status
```

### 3. Web Interface (`/api/eap/test/`)
- Provides a user-friendly form to:
  - Train the model
  - Input feature values
  - Get predictions
  - View results

## Data Flow
1. **Training Flow**:
   ```
   User Request → Train Endpoint → Generate Data → Train Model → Save Model → Return Accuracy
   ```

2. **Prediction Flow**:
   ```
   User Input → Predict Endpoint → Load Model → Make Prediction → Return Results
   ```

## How to Use

### 1. Setup and Installation
```powershell
# Activate virtual environment
.\myVenv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt

# Start server
python manage.py runserver
```

### 2. Using the API

#### a. Via Web Interface
1. Visit http://127.0.0.1:8000/api/eap/test/
2. Click "Train Model"
3. Enter 6 feature values
4. Click "Get Prediction"

#### b. Via API Directly
```bash
# Train model
curl -X POST http://127.0.0.1:8000/api/eap/train/

# Make prediction
curl -X POST http://127.0.0.1:8000/api/eap/predict/ \
     -H "Content-Type: application/json" \
     -d '{"features": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]}'

# Check status
curl http://127.0.0.1:8000/api/eap/status/
```

## Technical Details

### Model Architecture
- **Type**: MLPClassifier (Neural Network)
- **Hidden Layers**: (64, 32) neurons
- **Training**: Uses scikit-learn's backpropagation
- **Output**: Binary classification (0 or 1)

### API Response Formats

1. **Training Response**:
```json
{
    "status": "trained",
    "accuracy": 0.85,
    "model_path": "path/to/eap_model.pkl"
}
```

2. **Prediction Response**:
```json
{
    "prediction": [1],
    "probability": [[0.2, 0.8]]
}
```

3. **Status Response**:
```json
{
    "model_exists": true
}
```

## Future Enhancements
1. Replace synthetic data with real academic features
2. Add data preprocessing pipeline
3. Implement user authentication
4. Add model versioning
5. Include feature importance analysis
6. Add data visualization components

## Error Handling
The system includes comprehensive error handling for:
- Missing model file
- Invalid input features
- Training failures
- Prediction errors
- JSON formatting issues

## Security Notes
- Currently in development mode (DEBUG = True)
- CSRF protection disabled for API endpoints
- No authentication required (add for production)