from pydantic import BaseModel, Field


class FlowFeaturesRequest(BaseModel):
    features: list[float] = Field(..., min_length=78, max_length=78)
    threshold: float = Field(default=0.5, ge=0.0, le=1.0)


class BatchFlowsRequest(BaseModel):
    flows: list[list[float]] = Field(..., min_length=1)
    threshold: float = Field(default=0.5, ge=0.0, le=1.0)


class PredictionResponse(BaseModel):
    status: str          # "BENIGN" ou "ATTACK"
    attack_type: str     # "BENIGN" ou nom de l'attaque (ex: "DDoS")
    confidence: float
    attack_probability: float | None = None  # proba binaire d'attaque (sert à la sévérité)
    alert: bool