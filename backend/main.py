import io
import os
from contextlib import asynccontextmanager

import pandas as pd
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from backend import auth as auth_service
from backend import history_db
from backend.auth_routes import router as auth_router
from backend.history_db import severity_from_proba
from backend.history_routes import router as history_router
from backend.admin_routes import router as admin_router
from backend.model_loader import load_artifacts
from backend.prediction import predict_batch, predict_flow
from backend.schemas import BatchFlowsRequest, FlowFeaturesRequest, PredictionResponse

load_dotenv()

artifacts = None
MAX_ROWS = 5000


def _cors_origins():
    raw = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    origins = [o.strip() for o in raw.split(",") if o.strip()]
    return origins or ["http://localhost:5173", "http://127.0.0.1:5173"]


def _docs_enabled():
    return os.getenv("ENV", "").strip().lower() == "dev"


@asynccontextmanager
async def lifespan(app: FastAPI):
    global artifacts
    auth_service.validate_security_config()
    history_db.init_db()
    artifacts = load_artifacts()
    yield


app = FastAPI(
    title="DeepIDS — API CNN-1D CICIDS2017",
    lifespan=lifespan,
    docs_url="/docs" if _docs_enabled() else None,
    redoc_url=None,
    openapi_url="/openapi.json" if _docs_enabled() else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(auth_router)
app.include_router(history_router)
app.include_router(admin_router)


def save_results(results, source):
    """Enregistre les prédictions dans detections (+ une alerte par flux ATTACK).

    La probabilité stockée est la probabilité binaire d'attaque : c'est elle qui
    fixe la sévérité de l'alerte (voir history_db.severity_from_proba).
    """
    rows = [
        ("ATTACK" if r["alert"] else "NORMAL",
         r["attack_type"] if r["alert"] else None,
         r.get("attack_probability", r["confidence"]))
        for r in results
    ]
    history_db.insert_many(rows, source)


@app.get("/health")
def health():
    return {"status": "ok", "models_loaded": artifacts is not None}


@app.get("/model/info")
def model_info(_user: dict = Depends(auth_service.get_current_user)):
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
def predict_single(payload: FlowFeaturesRequest, _user: dict = Depends(auth_service.get_current_user)):
    try:
        res = predict_flow(payload.features, artifacts, payload.threshold)
        save_results([res], "api:/predict")
        return res
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/predict/batch", response_model=list[PredictionResponse])
def predict_multiple(payload: BatchFlowsRequest, _user: dict = Depends(auth_service.get_current_user)):
    try:
        results = predict_batch(payload.flows, artifacts, payload.threshold)
        save_results(results, "api:/predict/batch")
        return results
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/predict/csv")
def predict_csv(
    file: UploadFile = File(...),
    threshold: float = 0.5,
    _user: dict = Depends(auth_service.get_current_user),
):
    content = file.file.read()
    try:
        df = pd.read_csv(io.BytesIO(content), nrows=MAX_ROWS + 1)
    except pd.errors.EmptyDataError as exc:
        raise HTTPException(status_code=400, detail="Le fichier CSV est vide.") from exc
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
    save_results(results, file.filename or "upload.csv")
    attacks_count = sum(1 for r in results if r["alert"])
    by_type = {}
    max_severity = "NONE"
    severity_rank = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
    for r in results:
        if r["alert"]:
            by_type[r["attack_type"]] = by_type.get(r["attack_type"], 0) + 1
            sev = severity_from_proba(r.get("attack_probability", r["confidence"]))
            if severity_rank.get(sev, 0) > severity_rank.get(max_severity, 0):
                max_severity = sev
    return {
        "filename": file.filename,
        "analyzed_rows": len(results),
        "intrusions_detected": attacks_count,
        "normal_detected": len(results) - attacks_count,
        "attack_types": by_type,
        "max_severity": max_severity,
        "summary": {
            "intrusions_detected": attacks_count,
            "by_type": by_type,
            "max_severity": max_severity,
        },
        "predictions": results[:100],
    }
