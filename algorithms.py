"""
Модуль алгоритмів календарного планування реконструкції будівлі
Задача: B3|outtree|Tmax
"""

import random
import time


# ─────────────────────────────────────────────
#  Допоміжні функції для роботи з деревом
# ─────────────────────────────────────────────

def compute_levels(n, children):
    """
    Обчислює рівні вершин дерева outtree (від листів до кореня).
    level(v) = t'v + max{ level(u) : u — нащадок v }
    Для листів: level(v) = t'v
    Повертає словник {вершина: рівень}.
    """
    # t'j вже закладено ззовні; тут рахуємо структурний рівень (кількість кроків)
    level = {}
    # Топологічний порядок (BFS від кореня, потім обробляємо знизу вгору)
    order = []
    visited = set()
    queue = [0]
    while queue:
        v = queue.pop(0)
        if v in visited:
            continue
        visited.add(v)
        order.append(v)
        for u in children.get(v, []):
            queue.append(u)

    # Обробляємо у зворотному порядку (від листів до кореня)
    for v in reversed(order):
        ch = children.get(v, [])
        if not ch:
            level[v] = 1
        else:
            level[v] = 1 + max(level[u] for u in ch)
    return level


def compute_weighted_levels(n, children, t_min):
    """
    Зважені рівні: level(v) = t'v + max{ level(u) : u — нащадок v }
    де t'j = tj / smax — мінімальна тривалість роботи.
    """
    level = {}
    order = []
    visited = set()
    queue = [0]
    while queue:
        v = queue.pop(0)
        if v in visited:
            continue
        visited.add(v)
        order.append(v)
        for u in children.get(v, []):
            queue.append(u)

    for v in reversed(order):
        ch = children.get(v, [])
        if not ch:
            level[v] = t_min[v]
        else:
            level[v] = t_min[v] + max(level[u] for u in ch)
    return level


def find_critical_path(children, level):
    """Знаходить множину вершин критичного шляху."""
    # Корінь — вершина з максимальним рівнем
    root = max(level, key=lambda v: level[v])
    cp = set()
    stack = [root]
    while stack:
        v = stack.pop()
        cp.add(v)
        ch = children.get(v, [])
        if ch:
            max_level = max(level[u] for u in ch)
            for u in ch:
                if level[u] == max_level:
                    stack.append(u)
    return cp


def build_parent_map(n, children):
    """Будує словник {вершина: батько}."""
    parent = {0: None}
    for v, ch_list in children.items():
        for u in ch_list:
            parent[u] = v
    return parent


# ─────────────────────────────────────────────
#  Жадібний алгоритм
# ─────────────────────────────────────────────

def greedy_algorithm(n, t, children, s):
    """
    Жадібний алгоритм складання розкладу.
    Параметри:
        n        — кількість робіт
        t        — список базових тривалостей [t0, t1, ..., t_{n-1}]
        children — словник {вершина: [нащадки]}
        s        — список швидкостей бригад [s0, s1, s2]
    Повертає:
        schedule — список (робота, бригада, початок, кінець)
        Tmax     — makespan
    """
    m = len(s)
    smax = max(s)
    t_min = [tj / smax for tj in t]

    # Зважені рівні та критичний шлях
    level = compute_weighted_levels(n, children, t_min)
    cp = find_critical_path(children, level)
    parent = build_parent_map(n, children)

    # Ініціалізація
    free = [0.0] * m          # час звільнення бригади k
    finish = [-1.0] * n       # час завершення роботи j
    assigned = [False] * n
    schedule = []

    remaining = n
    while remaining > 0:
        # Формуємо READY: всі попередники завершені
        ready = []
        for j in range(n):
            if assigned[j]:
                continue
            p = parent[j]
            if p is None or finish[p] >= 0:
                ready.append(j)

        # Сортуємо: спочатку CP за спаданням тривалості, потім решта за спаданням
        cp_ready    = sorted([j for j in ready if j in cp],    key=lambda j: t[j], reverse=True)
        other_ready = sorted([j for j in ready if j not in cp], key=lambda j: t[j], reverse=True)
        ordered = cp_ready + other_ready

        for j in ordered:
            p = parent[j]
            rj = finish[p] if p is not None else 0.0

            best_k = 0
            best_start = float('inf')
            for k in range(m):
                start_k = max(free[k], rj)
                if start_k < best_start or (start_k == best_start and k < best_k):
                    best_start = start_k
                    best_k = k

            Sj = best_start
            Cj = Sj + t[j] / s[best_k]
            free[best_k] = Cj
            finish[j] = Cj
            assigned[j] = True
            schedule.append((j, best_k, Sj, Cj))

        remaining -= len(ordered)

    Tmax = max(finish)
    return schedule, Tmax


# ─────────────────────────────────────────────
#  Ймовірнісний алгоритм
# ─────────────────────────────────────────────

def probabilistic_algorithm(n, t, children, s, Kmax):
    """
    Ймовірнісний алгоритм складання розкладу.
    Параметри:
        Kmax — кількість незалежних запусків
    Повертає:
        best_schedule — найкращий розклад
        best_Tmax     — найкращий makespan
    """
    m = len(s)
    smax = max(s)
    t_min = [tj / smax for tj in t]
    parent = build_parent_map(n, children)
    level = compute_weighted_levels(n, children, t_min)
    cp = find_critical_path(children, level)

    best_Tmax = float('inf')
    best_schedule = None

    for _ in range(Kmax):
        free = [0.0] * m
        finish = [-1.0] * n
        assigned = [False] * n
        schedule = []
        remaining = n

        while remaining > 0:
            ready = []
            for j in range(n):
                if assigned[j]:
                    continue
                p = parent[j]
                if p is None or finish[p] >= 0:
                    ready.append(j)

            cp_ready    = [j for j in ready if j in cp]
            other_ready = [j for j in ready if j not in cp]

            # Ймовірнісний вибір роботи (LPT: ймовірність ~ тривалість)
            S = cp_ready if cp_ready else other_ready
            total = sum(t[j] for j in S)
            if total == 0:
                j_star = random.choice(S)
            else:
                probs = [t[j] / total for j in S]
                r = random.random()
                cumul = 0.0
                j_star = S[-1]
                for idx, j in enumerate(S):
                    cumul += probs[idx]
                    if r <= cumul:
                        j_star = j
                        break

            # Детермінований вибір бригади
            p = parent[j_star]
            rj = finish[p] if p is not None else 0.0
            best_k = 0
            best_start = float('inf')
            for k in range(m):
                start_k = max(free[k], rj)
                if start_k < best_start or (start_k == best_start and k < best_k):
                    best_start = start_k
                    best_k = k

            Sj = best_start
            Cj = Sj + t[j_star] / s[best_k]
            free[best_k] = Cj
            finish[j_star] = Cj
            assigned[j_star] = True
            schedule.append((j_star, best_k, Sj, Cj))
            remaining -= 1

        Tmax = max(finish)
        if Tmax < best_Tmax:
            best_Tmax = Tmax
            best_schedule = schedule[:]

    return best_schedule, best_Tmax


# ─────────────────────────────────────────────
#  Генератор задач
# ─────────────────────────────────────────────

def generate_task(n, seed=None):
    """
    Генерує випадкову задачу:
        t[j] ∈ {1..10}, дерево outtree (кожна вершина підключається до випадкового батька серед попередніх)
    """
    if seed is not None:
        random.seed(seed)
    t = [random.randint(1, 10) for _ in range(n)]
    children = {j: [] for j in range(n)}
    for j in range(1, n):
        p = random.randint(0, j - 1)
        children[p].append(j)
    return t, children


def generate_task_wide(n, seed=None):
    """Широке дерево: більшість вершин підключаються до кореня."""
    if seed is not None:
        random.seed(seed)
    t = [random.randint(1, 10) for _ in range(n)]
    children = {j: [] for j in range(n)}
    for j in range(1, n):
        # 80% шанс підключитись до кореня або першого рівня
        pool = list(range(max(1, j - max(1, n // 5)), j))
        if not pool:
            pool = list(range(j))
        # Широке: переважно підключаємось до перших вершин
        p = random.choice(list(range(min(j, max(1, n // 4)))))
        children[p].append(j)
    return t, children


def generate_task_deep(n, seed=None):
    """Вузьке дерево: ланцюгова структура з невеликими відгалуженнями."""
    if seed is not None:
        random.seed(seed)
    t = [random.randint(1, 10) for _ in range(n)]
    children = {j: [] for j in range(n)}
    for j in range(1, n):
        # 80% шанс підключитись до безпосереднього попередника (ланцюг)
        if random.random() < 0.8:
            p = j - 1
        else:
            p = random.randint(0, j - 1)
        children[p].append(j)
    return t, children
