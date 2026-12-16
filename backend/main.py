import pandas as pd
import io
from contextlib import asynccontextmanager
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from backend import history_db
from backend.history_routes import router as history_router
from backend.model_loader import load_artifacts
from backend.prediction import predict_batch, predict_flow
from backend.schemas import BatchFlowsRequest, FlowFeaturesRequest, PredictionResponse

artifacts = None
MAX_ROWS = 5000


@asynccontextmanager
async def lifespan(app: FastAPI):
    global artifacts
    init_db()
    artifacts = load_artifacts()
    yield


app = FastAPI(title="DeepIDS — API CNN-1D CICIDS2017", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(history_router)


def save_results(results, source):
    """Enregistre les prédictions dans detections (+ alertes pour les attaques)."""
    rows = [
        ("ATTACK" if r["alert"] else "NORMAL",
         r["attack_type"] if r["alert"] else None,
         r["confidence"])
        for r in results
    ]
    history_db.insert_many(rows, source)

@app.get("/health")
def health():
    return {"status": "ok", "models_loaded": artifacts is not None}


@app.get("/model/info")
def model_info():
    _, label_encoder, _, _ = artifacts
    attacks = [str(c).replace("\ufffd", "-") for c in label_encoder.classes_]
    return {
        "model_source": "saidimn/ids-cnn-cicids2017",
        "architecture": "CNN-1D Cascade (Binary + 14-Class Attacks)",
        "input_features": 78,
        "normal_class": "BENIGN",
        "attack_classes": attacks,
    }


@app.post("/predict", response_model=PredictionResponse)
def predict_single(payload: FlowFeaturesRequest):
    try:
        res = predict_flow(payload.features, artifacts, payload.threshold)
        log_prediction(res)
        return res
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/predict/batch", response_model=list[PredictionResponse])
def predict_multiple(payload: BatchFlowsRequest):
    try:
        results = predict_batch(payload.flows, artifacts, payload.threshold)
        for res in results:
            log_prediction(res)
        return results
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/predict/csv")
def predict_csv(file: UploadFile = File(...), threshold: float = 0.5):
    content = file.file.read()
    df = pd.read_csv(io.BytesIO(content), nrows=MAX_ROWS + 1)
    if len(df) > MAX_ROWS:
        raise HTTPException(
            status_code=413,
            detail=f"Fichier trop volumineux (maximum {MAX_ROWS} lignes). Utilise un extrait.",
        )
    df.columns = [c.strip() for c in df.columns]
    if "Label" in df.columns:
        df = df.drop(columns=["Label"])
    numeric_df = df.select_dtypes(include=["number"])
    if numeric_df.shape[1] != 78:
        raise HTTPException(
            status_code=400,
            detail=f"Le CSV doit contenir 78 colonnes numériques (trouvé : {numeric_df.shape[1]}).",
        )

    results = predict_batch(numeric_df.values.tolist(), artifacts, threshold)
    for res in results:
        log_prediction(res)
    attacks_count = sum(1 for r in results if r["alert"])
    return {
        "filename": file.filename,
        "analyzed_rows": len(results),
        "intrusions_detected": attacks_count,
        "normal_detected": len(results) - attacks_count,
        "predictions": results[:100],
    }


@app.get("/alerts")
def get_alerts(limit: int = 50):
    return fetch_history(limit=limit, alerts_only=True)


@app.get("/statistics")
def get_statistics():
    return fetch_statistics()


@app.get("/history")
def get_history(limit: int = 50):
    return fetch_history(limit=limit, alerts_only=False)