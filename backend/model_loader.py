from pathlib import Path
import joblib
import torch
from backend.architecture import AttackCNN1D, BinaryCNN1D

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def load_artifacts():
    scaler = joblib.load(MODELS_DIR / "scaler.pkl")
    label_encoder = joblib.load(MODELS_DIR / "label_encoder_attacks.pkl")

    binary_model = BinaryCNN1D(num_classes=2)
    binary_state = torch.load(MODELS_DIR / "cnn1d_binary.pth", map_location="cpu", weights_only=True)
    binary_model.load_state_dict(binary_state, strict=True)
    binary_model.eval()

    attack_model = AttackCNN1D(num_classes=len(label_encoder.classes_))
    attack_state = torch.load(MODELS_DIR / "cnn1d_attacks_only.pth", map_location="cpu", weights_only=True)
    attack_model.load_state_dict(attack_state, strict=True)
    attack_model.eval()

    return scaler, label_encoder, binary_model, attack_model