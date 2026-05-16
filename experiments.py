"""
Модуль проведення експериментів
"""

import time
import random
from algorithms import (
    greedy_algorithm, probabilistic_algorithm,
    generate_task, generate_task_wide, generate_task_deep
)

S = [2.0, 1.0, 0.5]   # швидкості бригад (фіксовані)
K_EXPERIMENTS = 30     # кількість незалежних задач для усереднення


# ─────────────────────────────────────────────
#  Експеримент 1: визначення оптимального Kmax
# ─────────────────────────────────────────────

def experiment_kmax(n=50, K=K_EXPERIMENTS, kmax_values=None, verbose=True):
    """
    Визначає ефективне значення Kmax ймовірнісного алгоритму.
    Фіксований розмір задачі n=50, K незалежних задач.
    """
    if kmax_values is None:
        kmax_values = [10, 20, 50, 100]

    results = {km: {'tmax': [], 'time': [], 'delta': []} for km in kmax_values}

    if verbose:
        print(f"\n  Прогрес: ", end="", flush=True)

    for i in range(K):
        t, children = generate_task(n, seed=i * 17)
        _, Tgreedy = greedy_algorithm(n, t, children, S)

        for km in kmax_values:
            t0 = time.perf_counter()
            _, Tprob = probabilistic_algorithm(n, t, children, S, km)
            elapsed = time.perf_counter() - t0

            delta = (Tgreedy - Tprob) / Tgreedy * 100 if Tgreedy > 0 else 0
            results[km]['tmax'].append(Tprob)
            results[km]['time'].append(elapsed * 1000)  # мс
            results[km]['delta'].append(delta)

        if verbose and (i + 1) % 5 == 0:
            print(f"{i+1}/{K} ", end="", flush=True)

    if verbose:
        print()

    # Усереднення
    summary = {}
    for km in kmax_values:
        summary[km] = {
            'avg_tmax':  sum(results[km]['tmax'])  / K,
            'avg_time':  sum(results[km]['time'])  / K,
            'avg_delta': sum(results[km]['delta']) / K,
        }
    return summary


# ─────────────────────────────────────────────
#  Експеримент 2: вплив структури дерева
# ─────────────────────────────────────────────

def experiment_tree_structure(n=50, K=K_EXPERIMENTS, Kmax=50, verbose=True):
    """
    Порівнює жадібний і ймовірнісний алгоритми на широких та вузьких деревах.
    """
    generators = {
        'Широке дерево':  generate_task_wide,
        'Вузьке дерево':  generate_task_deep,
    }
    summary = {}

    for label, gen in generators.items():
        deltas, tgreedy_list, tprob_list = [], [], []

        if verbose:
            print(f"\n  {label}: ", end="", flush=True)

        for i in range(K):
            t, children = gen(n, seed=i * 31)
            _, Tg = greedy_algorithm(n, t, children, S)
            _, Tp = probabilistic_algorithm(n, t, children, S, Kmax)
            delta = (Tg - Tp) / Tg * 100 if Tg > 0 else 0
            deltas.append(delta)
            tgreedy_list.append(Tg)
            tprob_list.append(Tp)

            if verbose and (i + 1) % 5 == 0:
                print(f"{i+1}/{K} ", end="", flush=True)

        if verbose:
            print()

        summary[label] = {
            'avg_delta':   sum(deltas) / K,
            'avg_tgreedy': sum(tgreedy_list) / K,
            'avg_tprob':   sum(tprob_list) / K,
        }
    return summary


# ─────────────────────────────────────────────
#  Експеримент 3: вплив розмірності
# ─────────────────────────────────────────────

def experiment_size(n_values=None, K=K_EXPERIMENTS, Kmax=50, verbose=True):
    """
    Досліджує вплив кількості робіт n на Tmax та час виконання.
    """
    if n_values is None:
        n_values = [5, 10, 20, 50, 100, 200, 500]

    summary = {}

    for n in n_values:
        tg_list, tp_list, tau_g, tau_p, delta_list = [], [], [], [], []

        if verbose:
            print(f"\n  n={n}: ", end="", flush=True)

        for i in range(K):
            t, children = generate_task(n, seed=i * 7 + n)

            t0 = time.perf_counter()
            _, Tg = greedy_algorithm(n, t, children, S)
            tau_g.append((time.perf_counter() - t0) * 1000)

            t0 = time.perf_counter()
            _, Tp = probabilistic_algorithm(n, t, children, S, Kmax)
            tau_p.append((time.perf_counter() - t0) * 1000)

            delta = (Tg - Tp) / Tg * 100 if Tg > 0 else 0
            tg_list.append(Tg)
            tp_list.append(Tp)
            delta_list.append(delta)

            if verbose and (i + 1) % 5 == 0:
                print(f"{i+1}/{K} ", end="", flush=True)

        if verbose:
            print()

        summary[n] = {
            'avg_tgreedy': sum(tg_list)   / K,
            'avg_tprob':   sum(tp_list)   / K,
            'avg_tau_g':   sum(tau_g)     / K,
            'avg_tau_p':   sum(tau_p)     / K,
            'avg_delta':   sum(delta_list)/ K,
        }
    return summary
