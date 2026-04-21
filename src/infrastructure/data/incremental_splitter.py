import numpy as np


def split_incremental(X, y, n_sessions=6, ppc=20, num_classes=10, rng=None):
    if rng is None:
        rng = np.random.default_rng()

    class_idx = [np.where(y == c)[0].copy() for c in range(num_classes)]
    for idx in class_idx:
        rng.shuffle(idx)

    batches_idx = [[] for _ in range(n_sessions)]
    val_idx = []

    for c in range(num_classes):
        needed = ppc * n_sessions
        pool = class_idx[c][:needed]
        val_idx.extend(class_idx[c][needed:].tolist())
        for s in range(n_sessions):
            batches_idx[s].extend(pool[s * ppc:(s + 1) * ppc].tolist())

    sessions = []
    for s in range(n_sessions):
        idx = np.array(batches_idx[s])
        rng.shuffle(idx)
        sessions.append((X[idx], y[idx]))

    val = np.array(val_idx)
    rng.shuffle(val)
    return sessions, (X[val], y[val])