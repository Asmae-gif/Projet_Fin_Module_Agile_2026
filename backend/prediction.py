import torch
from backend.preprocessing import preprocess_features


def _clean_label(raw_label: str) -> str:
    return raw_label.replace("\ufffd", "-").replace("  ", " - ")


def predict_flow(features: list[float], artifacts, threshold: float = 0.5) -> dict:
    scaler, label_encoder, binary_model, attack_model = artifacts
    scaled = preprocess_features(features, scaler)
    tensor_x = torch.from_numpy(scaled)

    with torch.no_grad():
        bin_probs = torch.softmax(binary_model(tensor_x), dim=1)[0]
        attack_prob = float(bin_probs[1].item())

        if attack_prob < threshold:
            return {
                "status": "BENIGN",
                "attack_type": "BENIGN",
                "confidence": round(float(bin_probs[0].item()), 4),
                "attack_probability": round(attack_prob, 4),
                "alert": False,
            }

        att_probs = torch.softmax(attack_model(tensor_x), dim=1)[0]
        pred_idx = int(torch.argmax(att_probs).item())
        attack_name = _clean_label(str(label_encoder.classes_[pred_idx]))

        return {
            "status": "ATTACK",
            "attack_type": attack_name,
            "confidence": round(float(att_probs[pred_idx].item()), 4),
            "attack_probability": round(attack_prob, 4),
            "alert": True,
        }


def predict_batch(flows: list[list[float]], artifacts, threshold: float = 0.5) -> list[dict]:
    return [predict_flow(row, artifacts, threshold) for row in flows]