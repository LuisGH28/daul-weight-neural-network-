#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse

from src.domain.services.evolution_service import run_evolution
from src.infrastructure.data.csv_loader import load_csv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--generations", type=int, default=1800)
    ap.add_argument("--pop-size", type=int, default=100)
    ap.add_argument("--max-epochs", type=int, default=5000)
    ap.add_argument("--mutation-std", type=float, default=0.05)
    ap.add_argument("--top-frac", type=float, default=0.10)
    ap.add_argument("--no-dual", action="store_true")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--verbose-indiv", type=int, default=3)
    args = ap.parse_args()

    X_train, y_train = load_csv(args.train)
    X_test, y_test = load_csv(args.test)

    run_evolution(
        X_train, y_train, X_test, y_test,
        pop_size=args.pop_size,
        n_generations=args.generations,
        use_dual=not args.no_dual,
        max_epochs=args.max_epochs,
        mutation_std=args.mutation_std,
        top_frac=args.top_frac,
        seed=args.seed,
        verbose_individuals=args.verbose_indiv,
    )


if __name__ == "__main__":
    main()