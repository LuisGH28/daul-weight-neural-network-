import time
import numpy as np

from src.domain.model.genotype import Genotype
from src.domain.model.mlp import MLP
from src.domain.services.evaluation_service import evaluate_individual
from src.infrastructure.data.incremental_splitter import split_incremental
from src.infrastructure.events.stdout_event_publisher import emit


def run_evolution(
    X_train, y_train, X_test, y_test,
    pop_size=100, n_generations=1800, use_dual=True,
    max_epochs=5000, mutation_std=0.05, top_frac=0.10,
    seed=42, verbose_individuals=3,
):
    master_rng = np.random.default_rng(seed)

    emit(
        "config",
        pop_size=pop_size,
        n_generations=n_generations,
        use_dual=use_dual,
        max_epochs=max_epochs,
        n_train=len(X_train),
        n_test=len(X_test),
    )

    population = [Genotype.random(master_rng) for _ in range(pop_size)]
    fitness = np.zeros(pop_size)

    for gen in range(n_generations):
        t0 = time.time()

        gen_rng = np.random.default_rng(master_rng.integers(0, 2**31))
        sessions, val = split_incremental(X_train, y_train, rng=gen_rng)

        emit("gen_start", gen=gen, n_gen=n_generations, pop_size=pop_size)

        for i, g in enumerate(population):
            eval_rng = np.random.default_rng(master_rng.integers(0, 2**31))

            if i < verbose_individuals:
                fitness[i] = evaluate_individual(
                    g, sessions, val, use_dual, max_epochs, eval_rng,
                    individual_idx=i, gen=gen,
                )
            else:
                net = MLP(g, use_dual=use_dual, rng=eval_rng)
                for Xs, ys in sessions:
                    net.train_session(Xs, ys, max_epochs=max_epochs)
                fitness[i] = net.accuracy(val[0], val[1])

            emit("individual_done", gen=gen, individual=i, fitness=round(float(fitness[i]), 4))

        ranked = np.argsort(fitness)[::-1]
        top10_mean = float(fitness[ranked[:max(1, pop_size // 10)]].mean())
        pop_mean = float(fitness.mean())

        best_g = population[ranked[0]]
        emit(
            "gen_end",
            gen=gen,
            best_fitness=round(float(fitness[ranked[0]]), 4),
            top10_mean=round(top10_mean, 4),
            pop_mean=round(pop_mean, 4),
            elapsed=round(time.time() - t0, 2),
            best_genotype=best_g.to_dict(),
            fitness_all=[round(float(f), 4) for f in fitness[ranked]],
        )

        survivors = [population[i] for i in ranked[:pop_size // 2]]
        parent_rng = np.random.default_rng(master_rng.integers(0, 2**31))
        children = [
            p.crossover_mutate(
                survivors[parent_rng.integers(0, len(survivors))],
                mutation_std,
                parent_rng,
            )
            for p in survivors
        ]
        population = survivors + children

    emit("final_start")
    final_sessions, final_val = split_incremental(
        X_train, y_train,
        rng=np.random.default_rng(master_rng.integers(0, 2**31))
    )

    for i, g in enumerate(population):
        eval_rng = np.random.default_rng(master_rng.integers(0, 2**31))
        net = MLP(g, use_dual=use_dual, rng=eval_rng)
        for Xs, ys in final_sessions:
            net.train_session(Xs, ys, max_epochs=max_epochs)
        fitness[i] = net.accuracy(final_val[0], final_val[1])

    ranked = np.argsort(fitness)[::-1]
    top_n = max(1, int(top_frac * pop_size))
    top_individuals = [population[i] for i in ranked[:top_n]]

    test_accs = []
    session_accs = []

    for g in top_individuals:
        test_sessions, _ = split_incremental(
            X_train, y_train,
            rng=np.random.default_rng(master_rng.integers(0, 2**31))
        )
        net = MLP(
            g,
            use_dual=use_dual,
            rng=np.random.default_rng(master_rng.integers(0, 2**31)),
        )
        s_accs = []
        for Xs, ys in test_sessions:
            net.train_session(Xs, ys, max_epochs=max_epochs)
            s_accs.append(round(net.accuracy(X_test, y_test) * 100, 2))
        session_accs.append(s_accs)
        test_accs.append(net.accuracy(X_test, y_test))

    mean_acc = float(np.mean(test_accs)) * 100
    std_acc = float(np.std(test_accs)) * 100

    emit(
        "final_result",
        mean_acc=round(mean_acc, 2),
        std_acc=round(std_acc, 2),
        session_accs=session_accs[0] if session_accs else [],
        best_genotype=top_individuals[0].to_dict(),
        target_acc=95.07,
    )

    emit("done")