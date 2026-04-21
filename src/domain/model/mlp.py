import numpy as np

from src.domain.model.genotype import Genotype
from src.infrastructure.data.csv_loader import make_one_hot
from src.infrastructure.events.stdout_event_publisher import emit
from src.shared.utils.math_utils import sigmoid, dsigmoid_from_output


class MLP:
    def __init__(self, g: Genotype, use_dual=True, rng=None):
        if rng is None:
            rng = np.random.default_rng()

        self.g = g
        self.use_dual = use_dual
        self.n_hid = max(1, int(round(g.n_hid)))

        self.mask_ih = (rng.uniform(0, 1, (64, self.n_hid)) < g.c_ih).astype(np.float64)
        self.mask_ho = (rng.uniform(0, 1, (self.n_hid, 10)) < g.c_ho).astype(np.float64)

        self.w_ih = rng.uniform(-g.l_ih, g.u_ih, (65, self.n_hid))
        self.w_ho = rng.uniform(-g.l_ho, g.u_ho, (self.n_hid + 1, 10))

        self.w_ih[0] = rng.uniform(-g.l_hb, g.u_hb, self.n_hid)
        self.w_ho[0] = rng.uniform(-g.l_ob, g.u_ob, 10)

        self.w_ih[1:] *= self.mask_ih
        self.w_ho[1:] *= self.mask_ho

        if use_dual:
            self.fw_ih = np.zeros_like(self.w_ih)
            self.fw_ho = np.zeros_like(self.w_ho)

    def forward(self, x):
        eff_ih = self.w_ih + self.fw_ih if self.use_dual else self.w_ih
        eff_ho = self.w_ho + self.fw_ho if self.use_dual else self.w_ho

        x_b = np.concatenate(([1.0], x))
        hidden = sigmoid(x_b @ eff_ih)
        h_b = np.concatenate(([1.0], hidden))
        out = sigmoid(h_b @ eff_ho)
        return x_b, hidden, h_b, out

    def train_session(self, X, y, max_epochs=5000, individual_idx=None, session_idx=None, gen=None):
        g = self.g
        T = make_one_hot(y)
        N = X.shape[0]
        stop_threshold = int(np.ceil((1.0 - g.tol_s) * N))

        class_counts = {int(c): int(np.sum(y == c)) for c in range(10)}

        emit(
            "session_start",
            gen=gen, individual=individual_idx, session=session_idx,
            n_patterns=N, class_counts=class_counts,
            arch={
                "n_in": 64,
                "n_hid": self.n_hid,
                "n_out": 10,
                "c_ih": round(g.c_ih, 3),
                "c_ho": round(g.c_ho, 3),
                "use_dual": self.use_dual,
            }
        )

        for epoch in range(max_epochs):
            if self.use_dual:
                self.fw_ih *= (1.0 - g.fw_decay)
                self.fw_ho *= (1.0 - g.fw_decay)

            if g.lam > 0:
                self.w_ih[1:] *= (1.0 - g.lam)
                self.w_ho[1:] *= (1.0 - g.lam)

            idx = np.random.permutation(N)
            correct = 0
            total_ce = 0.0

            for p in idx:
                x_b, hidden, h_b, out = self.forward(X[p])
                t = T[p]
                eps = 1e-12
                total_ce += -float(np.sum(t * np.log(out + eps) + (1 - t) * np.log(1 - out + eps)))

                if np.max(np.abs(out - t)) < g.tol_t:
                    correct += 1
                    continue

                delta_o = out - t
                eff_ho = self.w_ho + self.fw_ho if self.use_dual else self.w_ho
                delta_h = (eff_ho[1:] @ delta_o) * dsigmoid_from_output(hidden, g.ospo)

                grad_ho = np.outer(h_b, delta_o)
                grad_ih = np.outer(x_b, delta_h)
                grad_ih[1:] *= self.mask_ih
                grad_ho[1:] *= self.mask_ho

                self.w_ho -= g.eta_ho * grad_ho
                self.w_ho[0] -= g.eta_ob * delta_o
                self.w_ih -= g.eta_ih * grad_ih
                self.w_ih[0] -= g.eta_hb * delta_h

                if self.use_dual:
                    self.fw_ho -= (g.fw_scale * g.eta_ho) * grad_ho
                    self.fw_ho[0] -= (g.fw_scale * g.eta_ob) * delta_o
                    self.fw_ih -= (g.fw_scale * g.eta_ih) * grad_ih
                    self.fw_ih[0] -= (g.fw_scale * g.eta_hb) * delta_h
                    self.fw_ih[1:] *= self.mask_ih
                    self.fw_ho[1:] *= self.mask_ho

            if epoch % 50 == 0:
                emit(
                    "epoch",
                    gen=gen, individual=individual_idx, session=session_idx,
                    epoch=epoch, correct=correct, n=N,
                    ce=round(total_ce / N, 5),
                )

            if correct >= stop_threshold:
                emit(
                    "session_end",
                    gen=gen, individual=individual_idx, session=session_idx,
                    epochs_run=epoch + 1, correct=correct, n=N,
                )
                return epoch + 1

        emit(
            "session_end",
            gen=gen, individual=individual_idx, session=session_idx,
            epochs_run=max_epochs, correct=correct, n=N,
        )
        return max_epochs

    def accuracy(self, X, y):
        correct = sum(1 for i in range(len(X)) if np.argmax(self.forward(X[i])[3]) == y[i])
        return correct / len(X)