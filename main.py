from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import pandas as pd
from model import load_model
from preprocess import validate_and_preprocess_csv, prepare_features_for_prediction

app = FastAPI(title="StuntGuard AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

model, feature_names, metrics = load_model("model.pkl")

@app.get("/health")
async def health():
    """
    Health check endpoint.

    Returns:
        JSON with server status and model availability
    """
    return {
        "status": "ok",
        "model_loaded": model is not None,
        "timestamp": pd.Timestamp.now().isoformat()
    }

@app.get("/model-info")
async def model_info():
    """
    Get model information and performance metrics.

    Returns:
        JSON with accuracy, feature importances, tree depth, etc.
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not trained yet")

    feature_importance = model.feature_importances_.tolist()
    feature_importance_dict = dict(zip(feature_names, feature_importance))

    return {
        "accuracy": metrics["accuracy"],
        "precision": metrics["precision"],
        "recall": metrics["recall"],
        "f1_score": metrics["f1"],
        "n_training_samples": metrics["n_samples"],
        "tree_depth": metrics["tree_depth"],
        "n_leaves": metrics["n_leaves"],
        "class_distribution": metrics["class_distribution"],
        "feature_importances": feature_importance_dict
    }

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """
    Predict stunting risk from uploaded CSV file.

    Expected CSV columns:
    - nama_balita (string): Child name
    - umur_bulan (int): Age in months (0-60)
    - jenis_kelamin (string): Gender (L/P or M/F)
    - tinggi_cm (float): Height in cm
    - berat_kg (float): Weight in kg
    - kecamatan (string): District
    - wilayah (string, optional): Area/village

    Returns:
        JSON with predictions, risk distribution, and summary statistics
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not trained yet. Run 'python model.py' first.")

    try:
        content = await file.read()
        file_content = content.decode('utf-8')
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read file: {str(e)}")

    try:
        df_clean, errors = validate_and_preprocess_csv(file_content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if df_clean is None or df_clean.empty:
        raise HTTPException(status_code=400, detail="No valid data to process")

    X = prepare_features_for_prediction(df_clean)

    predictions = model.predict(X)
    probabilities = model.predict_proba(X)

    class_labels = model.classes_
    confidence_scores = probabilities.max(axis=1)

    results = []
    for idx, row in df_clean.iterrows():
        results.append({
            "name": row['nama_balita'],
            "age_months": int(row['umur_bulan']),
            "gender": row['jenis_kelamin'],
            "height_cm": round(float(row['tinggi_cm']), 2),
            "weight_kg": round(float(row['berat_kg']), 2),
            "bmi": round(float(row['bmi']), 2),
            "risk": predictions[idx],
            "confidence": round(float(confidence_scores[idx]), 4),
            "district": row.get('kecamatan', ''),
            "village": row.get('wilayah', '')
        })

    risk_counts = pd.Series(predictions).value_counts().to_dict()
    total_children = len(predictions)
    at_risk_count = risk_counts.get('High', 0) + risk_counts.get('Medium', 0)
    at_risk_percentage = (at_risk_count / total_children * 100) if total_children > 0 else 0

    area_status = "High" if at_risk_percentage >= 50 else "Medium" if at_risk_percentage >= 30 else "Low"

    per_village_data = []
    if 'wilayah' in df_clean.columns:
        village_groups = df_clean.groupby('wilayah')
        for village, group_indices in village_groups.groups.items():
            village_predictions = predictions[group_indices]
            village_risk_counts = pd.Series(village_predictions).value_counts().to_dict()

            per_village_data.append({
                "village": village,
                "Low": village_risk_counts.get('Low', 0),
                "Medium": village_risk_counts.get('Medium', 0),
                "High": village_risk_counts.get('High', 0)
            })

    distribution = {
        "Low": risk_counts.get('Low', 0),
        "Medium": risk_counts.get('Medium', 0),
        "High": risk_counts.get('High', 0)
    }

    feature_importance = model.feature_importances_.tolist()
    feature_importance_dict = [
        {"feature": feature_names[i], "importance": round(float(feature_importance[i]), 4)}
        for i in range(len(feature_names))
    ]
    feature_importance_dict.sort(key=lambda x: x["importance"], reverse=True)

    return {
        "total": total_children,
        "at_risk": at_risk_count,
        "percentage": round(at_risk_percentage, 2),
        "area_status": area_status,
        "distribution": distribution,
        "per_village": per_village_data,
        "feature_importances": feature_importance_dict,
        "predictions": results
    }

@app.get("/")
async def root():
    """
    Serve the main application page.
    """
    return {"message": "StuntGuard AI API. Open http://localhost:8000/static/index.html"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
