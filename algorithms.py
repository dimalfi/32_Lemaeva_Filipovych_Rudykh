"""
Модуль алгоритмів календарного планування реконструкції будівлі
Задача: B3|outtree|Tmax
"""

import random
import time

def compute_levels(n, children):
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
            level[v] = 1
        else:
            level[v] = 1 + max(level[u] for u in ch)
    return level

def compute_weighted_levels(n, children, t_min):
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
    parent = {0: None}
    for v, ch_list in children.items():
        for u in ch_list:
            parent[u] = v
    return parent

def greedy_algorithm(n, t, children, s):
    m = len(s)
    smax = max(s)
    t_min = [tj / smax for tj in t]

    level = compute_weighted_levels(n, children, t_min)
    cp = find_critical_path(children, level)
    parent = build_parent_map(n, children)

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

def probabilistic_algorithm(n, t, children, s, Kmax):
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

            if not ready:
                break

            cp_ready = [j for j in ready if j in cp]
            other_ready = [j for j in ready if j not in cp]

            ordered = []
            
            if cp_ready:
                total_cp = sum(t[j] for j in cp_ready)
                temp_cp = cp_ready.copy()
                while temp_cp:
                    if total_cp == 0:
                        chosen = random.choice(temp_cp)
                    else:
                        probs = [t[j] / total_cp for j in temp_cp]
                        r = random.random()
                        cumul = 0.0
                        chosen = temp_cp[-1]
                        for idx, j in enumerate(temp_cp):
                            cumul += probs[idx]
                            if r <= cumul:
                                chosen = j
                                break
                    ordered.append(chosen)
                    temp_cp.remove(chosen)
                    total_cp = sum(t[j] for j in temp_cp) if temp_cp else 0

            if other_ready:
                total_other = sum(t[j] for j in other_ready)
                temp_other = other_ready.copy()
                while temp_other:
                    if total_other == 0:
                        chosen = random.choice(temp_other)
                    else:
                        probs = [t[j] / total_other for j in temp_other]
                        r = random.random()
                        cumul = 0.0
                        chosen = temp_other[-1]
                        for idx, j in enumerate(temp_other):
                            cumul += probs[idx]
                            if r <= cumul:
                                chosen = j
                                break
                    ordered.append(chosen)
                    temp_other.remove(chosen)
                    total_other = sum(t[j] for j in temp_other) if temp_other else 0

            for j in ordered:
                p = parent[j]
                rj = finish[p] if p is not None else 0.0

                best_k = 0
                best_start = float('inf')
                for k in range(m):
                    start_k = max(free[k], rj)
                    if start_k < best_start or (start_k == best_start and s[k] > s[best_k]):
                        best_start = start_k
                        best_k = k

                Sj = best_start
                Cj = Sj + t[j] / s[best_k]
                free[best_k] = Cj
                finish[j] = Cj
                assigned[j] = True
                schedule.append((j, best_k, Sj, Cj))
                remaining -= 1

        Tmax = max(finish) if finish else float('inf')
        
        improved_schedule, improved_Tmax = _local_search(
            schedule, n, t, s, parent, children, finish
        )
        
        if improved_Tmax < Tmax:
            Tmax = improved_Tmax
            schedule = improved_schedule

        if Tmax < best_Tmax:
            best_Tmax = Tmax
            best_schedule = schedule[:]

    return best_schedule, best_Tmax

def _local_search(schedule, n, t, s, parent, children, original_finish):
    """
    Локальний пошук
    """
    m = len(s)
    
    best_schedule = schedule[:]
    best_Tmax = max(finish for (_, _, _, finish) in schedule)
    
    sorted_schedule = sorted(schedule, key=lambda x: x[2])
    
    job_info = {}
    for (j, k, Sj, Cj) in sorted_schedule:
        job_info[j] = {'brigade': k, 'start': Sj, 'finish': Cj}
    
    for idx, (j, k, Sj, Cj) in enumerate(sorted_schedule):
        current_duration = t[j] / s[k]
        
        for better_k in range(m):
            if s[better_k] <= s[k]:
                continue  
                
            better_duration = t[j] / s[better_k]
            time_saved = current_duration - better_duration
            
            if time_saved <= 0:
                continue
                
            new_Cj = Sj + better_duration
            new_start = Sj
            
            valid = True
            for child_j in children.get(j, []):
                if child_j in job_info and job_info[child_j]['start'] < new_Cj:
                    if job_info[child_j]['start'] >= Cj:
                        pass
                    else:
                        valid = False
                        break
            
            if valid:
                test_schedule = []
                test_finish = {}
                free = [0.0] * m
                
                for (job, br, S, C) in sorted_schedule:
                    if job == j:
                        br = better_k
                        C = S + better_duration
                    free[br] = max(free[br], C)
                    test_schedule.append((job, br, S, C))
                    test_finish[job] = C
                
                test_Tmax = max(test_finish.values())
                if test_Tmax < best_Tmax:
                    best_Tmax = test_Tmax
                    best_schedule = test_schedule[:]
    
    return best_schedule, best_Tmax

def generate_task(n, seed=None):
    if seed is not None:
        random.seed(seed)
    t = [random.randint(1, 10) for _ in range(n)]
    children = {j: [] for j in range(n)}
    for j in range(1, n):
        p = random.randint(0, j - 1)
        children[p].append(j)
    return t, children

def generate_task_wide(n, seed=None):
    if seed is not None:
        random.seed(seed)
    t = [random.randint(1, 10) for _ in range(n)]
    children = {j: [] for j in range(n)}
    for j in range(1, n):
        p = random.choice(list(range(min(j, max(1, n // 4)))))
        children[p].append(j)
    return t, children

def generate_task_deep(n, seed=None):
    if seed is not None:
        random.seed(seed)
    t = [random.randint(1, 10) for _ in range(n)]
    children = {j: [] for j in range(n)}
    for j in range(1, n):
        if random.random() < 0.8:
            p = j - 1
        else:
            p = random.randint(0, j - 1)
        children[p].append(j)
    return t, children