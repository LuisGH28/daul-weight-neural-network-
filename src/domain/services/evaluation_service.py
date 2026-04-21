from src.domain.model.mlp import MLP


def evaluate_individual(g, sessions, val, use_dual, max_epochs, rng, individual_idx=None, gen=None):
    net = MLP(g, use_dual=use_dual, rng=rng)
    for s_idx, (Xs, ys) in enumerate(sessions):
        net.train_session(
            Xs, ys,
            max_epochs=max_epochs,
            individual_idx=individual_idx,
            session_idx=s_idx,
            gen=gen,
        )
    return net.accuracy(val[0], val[1])