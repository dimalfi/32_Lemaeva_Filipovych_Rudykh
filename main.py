"""
Головний модуль консольного застосунку
Задача календарного планування реконструкції будівлі: B3|outtree|Tmax
"""

import sys
import os
import time
import random

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
sys.stdin.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.dirname(__file__))

from algorithms import (
    greedy_algorithm, probabilistic_algorithm,
    generate_task, generate_task_wide, generate_task_deep
)
from experiments import experiment_kmax, experiment_tree_structure, experiment_size
from plots_module import plot_kmax, plot_tree_structure, plot_size

S = [2.0, 1.0, 0.5]   

current_task = {
    'n':        None,
    't':        None,
    'children': None,
    'set':      False,
}

def header(text):
    w = 60
    print("\n" + "─" * w)
    print(f"  {text}")
    print("─" * w)

def print_schedule(schedule, t, s):
    brigade_names = ['B1 (s=2.0)', 'B2 (s=1.0)', 'B3 (s=0.5)']
    print(f"\n  {'Робота':<8} {'Бригада':<14} {'Початок':>10} {'Кінець':>10}")
    print(f"  {'─'*8} {'─'*14} {'─'*10} {'─'*10}")
    for (j, k, Sj, Cj) in sorted(schedule, key=lambda x: x[2]):
        print(f"  J{j+1:<7} {brigade_names[k]:<14} {Sj:>10.2f} {Cj:>10.2f}")

def get_int(prompt, min_val=None, max_val=None):
    while True:
        try:
            val = input(prompt).strip()
            if val == '':
                return None 
            val = int(val)
            if min_val is not None and val < min_val:
                print(f"  [!] Значення має бути не менше {min_val}. Спробуйте ще раз.")
                continue
            if max_val is not None and val > max_val:
                print(f"  [!] Значення має бути не більше {max_val}. Спробуйте ще раз.")
                continue
            return val
        except ValueError:
            print("  [!] Введіть ціле число. Спробуйте ще раз.")

def menu_input():
    header("Введення даних задачі")
    print("  1. Ввести дані вручну")
    print("  2. Згенерувати задачу випадковим чином")
    print("  3. Зчитати задачу з файлу")
    print("  0. Повернутись у головне меню")
    print()

    while True:
        choice = input("  Введіть число: ").strip()
        if choice == '1':
            input_manual()
            break
        elif choice == '2':
            input_random()
            break
        elif choice == '3':
            input_from_file()
            break
        elif choice == '0':
            return
        else:
            print("  [!] Некоректне введення. Введіть 0, 1, 2 або 3.")

def input_manual():
    header("Ручне введення даних")
    
    n = get_int("  Введіть кількість робіт n: ", min_val=1)
    if n is None:
        print("  [!] n не може бути порожнім.")
        return

    while True:
        print(f"  Введіть базові тривалості {n} робіт (цілі числа через пробіл):")
        t_input = input("  t: ").strip()
        try:
            t = list(map(int, t_input.split()))
            if len(t) != n:
                print(f"  [!] Очікувалось {n} чисел, отримано {len(t)}. Спробуйте ще раз.")
                continue
            if any(x <= 0 for x in t):
                print("  [!] Тривалості мають бути додатними. Спробуйте ще раз.")
                continue
            break
        except ValueError:
            print("  [!] Введіть цілі числа через пробіл. Спробуйте ще раз.")

    print(f"  Введіть структуру дерева outtree.")
    print(f"  Для кожної роботи Ji (i=2..{n}) введіть номер батьківської роботи (1..i-1):")
    children = {j: [] for j in range(n)}
    
    for j in range(1, n):
        while True:
            p = get_int(f"  Батько роботи J{j+1}: ", min_val=1, max_val=j)
            if p is None:
                print(f"  [!] Потрібно вказати батька для J{j+1}. Спробуйте ще раз.")
                continue
            p -= 1
            children[p].append(j)
            break

    current_task['n'] = n
    current_task['t'] = t
    current_task['children'] = children
    current_task['set'] = True
    print(f"\n  [✓] Задачу успішно збережено! (n={n})")

def input_random():
    header("Генерація задачі випадковим чином")
    
    n = get_int("  Введіть кількість робіт n: ", min_val=1)
    if n is None:
        print("  [!] n не може бути порожнім.")
        return

    print("  Тип дерева:")
    print("  1. Довільне (за замовчуванням)")
    print("  2. Широке (менша глибина)")
    print("  3. Вузьке (більша глибина / ланцюгове)")
    
    while True:
        tree_type = input("  Оберіть тип [1]: ").strip() or '1'
        if tree_type in ('1', '2', '3'):
            break
        print("  [!] Введіть 1, 2 або 3. Спробуйте ще раз.")

    seed = random.randint(0, 99999)
    if tree_type == '2':
        t, children = generate_task_wide(n, seed=seed)
    elif tree_type == '3':
        t, children = generate_task_deep(n, seed=seed)
    else:
        t, children = generate_task(n, seed=seed)

    current_task['n'] = n
    current_task['t'] = t
    current_task['children'] = children
    current_task['set'] = True
    print(f"\n  [✓] Задачу згенеровано! n={n}, seed={seed}")
    print(f"  Тривалості: {t}")

def input_from_file():
    header("Зчитування задачі з файлу")
    
    while True:
        path = input("  Введіть шлях до файлу (або 0 для повернення): ").strip()
        if path == '0':
            return
        if not path:
            print("  [!] Шлях не може бути порожнім. Спробуйте ще раз.")
            continue
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                lines = [l.strip() for l in f if l.strip()]
            
            if not lines:
                print("  [!] Файл порожній. Спробуйте інший файл.")
                continue
                
            n = int(lines[0])
            if n < 1:
                print("  [!] Кількість робіт має бути додатною. Спробуйте інший файл.")
                continue
                
            t = list(map(int, lines[1].split()))
            if len(t) != n:
                print(f"  [!] Кількість тривалостей ({len(t)}) не відповідає n ({n}). Спробуйте інший файл.")
                continue
                
            children = {j: [] for j in range(n)}
            valid_tree = True
            for line_num, line in enumerate(lines[2:], start=3):
                parts = list(map(int, line.split()))
                if len(parts) == 2:
                    p, j = parts[0] - 1, parts[1] - 1
                    if p < 0 or p >= j or j >= n:
                        print(f"  [!] Некоректне ребро у рядку {line_num}: {line}. Спробуйте інший файл.")
                        valid_tree = False
                        break
                    children[p].append(j)
                else:
                    print(f"  [!] Некоректний формат рядка {line_num}: {line}. Спробуйте інший файл.")
                    valid_tree = False
                    break
            
            if not valid_tree:
                continue
                
            current_task['n'] = n
            current_task['t'] = t
            current_task['children'] = children
            current_task['set'] = True
            print(f"  [✓] Задачу зчитано! n={n}")
            break
            
        except FileNotFoundError:
            print("  [!] Файл не знайдено. Перевірте шлях і спробуйте ще раз.")
        except ValueError as e:
            print(f"  [!] Помилка формату даних: {e}. Спробуйте інший файл.")
        except Exception as e:
            print(f"  [!] Помилка зчитування: {e}. Спробуйте ще раз.")

def menu_solve():
    if not current_task['set']:
        print("\n  [!] Спочатку задайте задачу (пункт 1 головного меню).")
        return

    header("Розв'язання задачі")
    n = current_task['n']
    t = current_task['t']
    ch = current_task['children']

    while True:
        Kmax = get_int("  Введіть Kmax для ймовірнісного алгоритму [50]: ")
        if Kmax is None:
            Kmax = 50
            break
        if Kmax < 1:
            print("  [!] Kmax має бути >= 1. Спробуйте ще раз.")
            continue
        break

    print(f"\n  Розв'язання задачі (n={n}, Kmax={Kmax})...")

    # Жадібний
    t0 = time.perf_counter()
    sched_g, Tg = greedy_algorithm(n, t, ch, S)
    time_g = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    sched_p, Tp = probabilistic_algorithm(n, t, ch, S, Kmax)
    time_p = (time.perf_counter() - t0) * 1000

    delta = (Tg - Tp) / Tg * 100 if Tg > 0 else 0

    print(f"\n  ┌─ Результати алгоритмів {'─'*30}┐")
    print(f"  │  Жадібний алгоритм:      Tmax = {Tg:>8.2f}   час: {time_g:>6.2f} мс  │")
    print(f"  │  Ймовірнісний алгоритм:  Tmax = {Tp:>8.2f}   час: {time_p:>6.2f} мс  │")
    print(f"  │  Покращення Δ:           {delta:>7.2f}%                          │")
    print(f"  └{'─'*55}┘")

    print("\n  Розклад жадібного алгоритму:")
    print_schedule(sched_g, t, S)
    print("\n  Розклад ймовірнісного алгоритму:")
    print_schedule(sched_p, t, S)

    while True:
        save = input("\n  Зберегти результати у файл? (так/ні) [ні]: ").strip().lower()
        if save in ('так', 'т', 'yes', 'y', '1'):
            fname = input("  Введіть назву файлу [results.txt]: ").strip() or "results.txt"
            if os.path.exists(fname):
                while True:
                    ow = input(f"  Файл '{fname}' вже існує. Перезаписати? (так/ні): ").strip().lower()
                    if ow in ('так', 'т', 'yes', 'y', '1'):
                        break
                    elif ow in ('ні', 'н', 'no', 'n', '0', ''):
                        print("  Збереження скасовано.")
                        return
                    else:
                        print("  [!] Введіть 'так' або 'ні'.")
                        continue
            with open(fname, 'w', encoding='utf-8') as f:
                f.write(f"n={n}, Kmax={Kmax}\n")
                f.write(f"Жадібний:     Tmax={Tg:.2f}, час={time_g:.2f}мс\n")
                f.write(f"Ймовірнісний: Tmax={Tp:.2f}, час={time_p:.2f}мс\n")
                f.write(f"Покращення:   delta={delta:.2f}%\n")
            print(f"  [✓] Результати збережено у '{fname}'.")
            break
        elif save in ('ні', 'н', 'no', 'n', '0', ''):
            break
        else:
            print("  [!] Введіть 'так' або 'ні'.")

def menu_show():
    if not current_task['set']:
        print("\n  [!] Спочатку задайте задачу (пункт 1 головного меню).")
        return

    header("Дані поточної задачі")
    n = current_task['n']
    t = current_task['t']
    ch = current_task['children']

    print(f"  Кількість робіт: n = {n}")
    print(f"  Бригади: B1 (s=2.0), B2 (s=1.0), B3 (s=0.5)")
    print(f"  Базові тривалості робіт:")
    row = "  "
    for j in range(n):
        row += f"J{j+1}={t[j]}  "
        if (j + 1) % 10 == 0:
            print(row)
            row = "  "
    if row.strip():
        print(row)

    print(f"\n  Дерево передування (outtree):")
    for j in range(n):
        ch_list = ch.get(j, [])
        if ch_list:
            kids = ", ".join(f"J{u+1}" for u in ch_list)
            print(f"    J{j+1} → {kids}")

    while True:
        save = input("\n  Зберегти дані у файл? (так/ні) [ні]: ").strip().lower()
        if save in ('так', 'т', 'yes', 'y', '1'):
            fname = input("  Введіть назву файлу [task.txt]: ").strip() or "task.txt"
            with open(fname, 'w', encoding='utf-8') as f:
                f.write(f"{n}\n")
                f.write(" ".join(map(str, t)) + "\n")
                for p in range(n):
                    for c in ch.get(p, []):
                        f.write(f"{p+1} {c+1}\n")
            print(f"  [✓] Дані збережено у '{fname}'.")
            break
        elif save in ('ні', 'н', 'no', 'n', '0', ''):
            break
        else:
            print("  [!] Введіть 'так' або 'ні'.")

def menu_experiments():
    header("Проведення експериментів")
    print("  1. Визначення оптимального Kmax (n=50, K=30)")
    print("  2. Вплив структури дерева на ефективність (n=50, Kmax=50, K=30)")
    print("  3. Вплив розмірності задачі (Kmax=50, K=30)")
    print("  0. Повернутись у головне меню")
    print()

    while True:
        choice = input("  Введіть число: ").strip()
        if choice == '1':
            run_exp1()
            break
        elif choice == '2':
            run_exp2()
            break
        elif choice == '3':
            run_exp3()
            break
        elif choice == '0':
            return
        else:
            print("  [!] Некоректне введення. Введіть 0, 1, 2 або 3.")

def run_exp1():
    header("Експеримент 1: визначення оптимального Kmax")
    print("  Параметри: n=50, K=30 задач, Kmax ∈ {10, 20, 50, 100}")
    print("  Виконання може зайняти кілька хвилин...\n")

    summary = experiment_kmax(n=50, K=30, kmax_values=[10, 20, 50, 100], verbose=True)

    print(f"\n  {'Kmax':<8} {'Середній Tmax':>15} {'Покращення Δ,%':>16} {'Час, мс':>10}")
    print(f"  {'─'*8} {'─'*15} {'─'*16} {'─'*10}")
    for km in sorted(summary.keys()):
        d = summary[km]
        print(f"  {km:<8} {d['avg_tmax']:>15.2f} {d['avg_delta']:>15.2f}% {d['avg_time']:>10.2f}")

    path = plot_kmax(summary)
    print(f"\n  [✓] Графік збережено: {path}")

def run_exp2():
    header("Експеримент 2: вплив структури дерева")
    print("  Параметри: n=50, Kmax=50, K=30 задач")
    print("  Виконання може зайняти кілька хвилин...\n")

    summary = experiment_tree_structure(n=50, K=30, Kmax=50, verbose=True)

    print(f"\n  {'Тип дерева':<20} {'Tmax жад.':>12} {'Tmax ймов.':>12} {'Δ, %':>8}")
    print(f"  {'─'*20} {'─'*12} {'─'*12} {'─'*8}")
    for label, d in summary.items():
        print(f"  {label:<20} {d['avg_tgreedy']:>12.2f} {d['avg_tprob']:>12.2f} {d['avg_delta']:>7.2f}%")

    path = plot_tree_structure(summary)
    print(f"\n  [✓] Графік збережено: {path}")

def run_exp3():
    header("Експеримент 3: вплив розмірності задачі")
    print("  Параметри: n ∈ {5,10,20,50,100,200,500}, Kmax=50, K=30 задач")
    print("  Виконання може зайняти декілька хвилин...\n")

    n_vals = [5, 10, 20, 50, 100, 200, 500]
    summary = experiment_size(n_values=n_vals, K=30, Kmax=50, verbose=True)

    print(f"\n  {'n':>5} {'Tmax жад.':>12} {'Tmax ймов.':>12} {'Δ,%':>8} {'τ жад.,мс':>12} {'τ ймов.,мс':>12}")
    print(f"  {'─'*5} {'─'*12} {'─'*12} {'─'*8} {'─'*12} {'─'*12}")
    for n in n_vals:
        d = summary[n]
        print(f"  {n:>5} {d['avg_tgreedy']:>12.2f} {d['avg_tprob']:>12.2f} "
              f"{d['avg_delta']:>7.2f}% {d['avg_tau_g']:>12.3f} {d['avg_tau_p']:>12.3f}")

    path = plot_size(summary)
    print(f"\n  [✓] Графік збережено: {path}")

def main():
    while True:
        status = f"n={current_task['n']}" if current_task['set'] else "Задачу не задано"
        print("\n" + "=" * 60)
        print("  Календарне планування реконструкції будівлі")
        print("  Задача: B3 | outtree | Tmax")
        print(f"  Статус: {status}")
        print("=" * 60)
        print("  1. Задати / ввести дані задачі")
        print("  2. Розв'язати задачу обома алгоритмами")
        print("  3. Провести експерименти")
        print("  4. Вивести дані поточної задачі")
        print("  0. Завершити роботу")
        print()
        
        choice = input("  Введіть число: ").strip()
        if choice == '1':
            menu_input()
        elif choice == '2':
            menu_solve()
        elif choice == '3':
            menu_experiments()
        elif choice == '4':
            menu_show()
        elif choice == '0':
            print("\n  До побачення!\n")
            break
        else:
            print("  [!] Некоректне введення. Введіть число від 0 до 4.")

if __name__ == '__main__':
    main()