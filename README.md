# StuntGuard AI

Early detection of stunting risk in children under 5 (balita) using machine learning.

## Overview

StuntGuard AI is a web-based dashboard for healthcare workers to upload Posyandu (community health post) data and receive instant predictions on stunting risk levels. The system uses a Decision Tree classifier trained on WHO Height-for-Age standards to identify children at risk of stunting.

## Features

- **CSV Upload**: Drag-and-drop or file picker interface
- **Automatic Validation**: Checks for required columns and valid data ranges
- **Risk Prediction**: Classifies children as Low, Medium, or High risk
- **Interactive Dashboard**: 
  - Metric cards with summary statistics
  - Donut chart showing risk distribution
  - Bar chart showing risk breakdown by village
  - Feature importance visualization
  - Filterable and sortable results table
  - Pagination (10 rows per page)
- **Export**: Download predictions as CSV
- **Confidence Scores**: Probability-based confidence for each prediction
- **Dark Theme**: Modern, accessible UI design

## Requirements

- Python 3.11+
- pip (Python package manager)

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Train the Model (First Time Only)

```bash
python model.py
```

This will:
- Generate synthetic training data (120,999 samples)
- Train a Decision Tree classifier
- Save the model to `model.pkl`
- Display performance metrics

### 3. Run the Application

```bash
uvicorn main:app --reload
```

The server will start at `http://localhost:8000`

### 4. Open in Browser

Navigate to:
```
http://localhost:8000/static/index.html
```

## CSV Format

### Required Columns

| Column | Type | Range | Description |
|--------|------|-------|-------------|
| `nama_balita` | String | - | Child's name |
| `umur_bulan` | Integer | 0-60 | Age in months |
| `jenis_kelamin` | String | L/P, M/F, Laki-laki/Perempuan, male/female | Gender |
| `tinggi_cm` | Float | 30-150 | Height in centimeters |
| `berat_kg` | Float | 2-50 | Weight in kilograms |
| `kecamatan` | String | - | District name |

### Optional Columns

| Column | Type | Description |
|--------|------|-------------|
| `wilayah` | String | Village/area name (enables village-level analysis) |

### Example CSV

```csv
nama_balita,umur_bulan,jenis_kelamin,tinggi_cm,berat_kg,kecamatan,wilayah
Adi Pratama,12,L,75.5,9.2,Kecamatan A,Desa Maju
Budi Santoso,24,L,87.3,12.5,Kecamatan B,Desa Sejahtera
Citra Dewi,18,P,80.2,10.8,Kecamatan A,Desa Maju
```

## API Endpoints

### POST /predict

Upload a CSV file for prediction.

**Request:**
- Content-Type: `multipart/form-data`
- Body: CSV file

**Response:**
```json
{
  "total": 500,
  "at_risk": 301,
  "percentage": 60.2,
  "area_status": "High",
  "distribution": {
    "Low": 199,
    "Medium": 180,
    "High": 121
  },
  "per_village": [
    {
      "village": "Desa A",
      "Low": 40,
      "Medium": 30,
      "High": 20
    }
  ],
  "feature_importances": [
    {
      "feature": "tinggi_cm",
      "importance": 0.45
    }
  ],
  "predictions": [
    {
      "name": "Adi Pratama",
      "age_months": 12,
      "gender": "L",
      "height_cm": 75.5,
      "weight_kg": 9.2,
      "bmi": 16.1,
      "risk": "Low",
      "confidence": 0.87,
      "district": "Kecamatan A",
      "village": "Desa Maju"
    }
  ]
}
```

### GET /health

Check server status and model availability.

**Response:**
```json
{
  "status": "ok",
  "model_loaded": true,
  "timestamp": "2026-05-28T10:30:00"
}
```

### GET /model-info

Get model performance metrics and feature importances.

**Response:**
```json
{
  "accuracy": 0.92,
  "precision": 0.91,
  "recall": 0.90,
  "f1_score": 0.90,
  "n_training_samples": 120999,
  "tree_depth": 8,
  "n_leaves": 156,
  "class_distribution": {
    "Low": 45000,
    "Medium": 38000,
    "High": 37999
  },
  "feature_importances": {
    "tinggi_cm": 0.45,
    "umur_bulan": 0.25,
    "bmi": 0.20,
    "berat_kg": 0.08,
    "jenis_kelamin": 0.02
  }
}
```

## Model Details

### Algorithm

Decision Tree Classifier with Gini Impurity as split criterion.

**Hyperparameters:**
- `criterion`: gini
- `max_depth`: 8
- `min_samples_split`: 20
- `min_samples_leaf`: 10
- `class_weight`: balanced
- `random_state`: 42

### Features

1. **umur_bulan** (Age in months): 0-60
2. **jenis_kelamin** (Gender): 0 (Female) or 1 (Male)
3. **tinggi_cm** (Height): 30-150 cm
4. **berat_kg** (Weight): 2-50 kg
5. **bmi** (Body Mass Index): Computed as `weight_kg / (height_cm / 100)^2`

### Risk Classification

Based on WHO Height-for-Age Z-score:

- **High Risk**: Z-score < -2.0 (height < median - 2 SD)
- **Medium Risk**: -2.0 ≤ Z-score < -1.0
- **Low Risk**: Z-score ≥ -1.0

## File Structure

```
stuntguard/
├── main.py                 # FastAPI application and endpoints
├── model.py                # Decision Tree training and prediction
├── preprocess.py           # CSV validation and feature engineering
├── static/
│   ├── index.html          # Single Page Application
│   ├── style.css           # Dark theme styling
│   └── app.js              # Frontend logic and chart rendering
├── sample_input.csv        # Example CSV for testing
├── requirements.txt        # Python dependencies
├── model.pkl               # Trained model (generated after running model.py)
└── README.md               # This file
```

## Error Handling

The application gracefully handles:

- Missing required columns
- Invalid or non-numeric values
- Age out of range (0-60 months)
- Height/weight out of physiological range
- Impossible BMI values
- Invalid CSV format
- Missing model file

All errors are returned as JSON with descriptive messages.

## Troubleshooting

### Model not found error

Run the training script:
```bash
python model.py
```

### Port 8000 already in use

Use a different port:
```bash
uvicorn main:app --port 8001
```

### CSV parsing errors

Ensure your CSV:
- Uses comma or semicolon as separator
- Has required columns with correct names
- Contains numeric values for age, height, weight
- Uses L/P or M/F for gender

## Performance

- **Accuracy**: ~92%
- **Precision**: ~91%
- **Recall**: ~90%
- **F1-Score**: ~90%

Trained on 120,999 samples with 80/20 train-test split.

## License

Internal use only.

## Support

For issues or questions, contact the development team.
