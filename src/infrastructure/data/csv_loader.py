import csv
import numpy as np


def load_csv(path: str, num_inputs: int = 64, scale: float = 16.0):
    feats, labels = [], []
    with open(path, newline="") as f:
        for row in csv.reader(f):
            if not row:
                continue
            try:
                float(row[0])
            except ValueError:
                continue
            labels.append(int(float(row[-1])))
            feats.append([float(v) for v in row[:num_inputs]])
    return np.array(feats, dtype=np.float64) / scale, np.array(labels, dtype=np.int64)


def make_one_hot(y: np.ndarray, num_classes: int = 10) -> np.ndarray:
    t = np.zeros((len(y), num_classes), dtype=np.float64)
    t[np.arange(len(y)), y] = 1.0
    return t