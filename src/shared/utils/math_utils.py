import numpy as np


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -500, 500)))


def dsigmoid_from_output(y: np.ndarray, ospo: float = 0.0) -> np.ndarray:
    return y * (1.0 - y) + ospo