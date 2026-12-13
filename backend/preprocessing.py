import numpy as np


def preprocess_features(features: list[float], scaler) -> np.ndarray:
    arr = np.asarray(features, dtype=np.float32).reshape(1, -1)
    if arr.shape[1] != scaler.n_features_in_:
        raise ValueError(f"78 variables attendues, {arr.shape[1]} reçues.")
    arr = np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0)
    return scaler.transform(arr).astype(np.float32)