"""
Модуль побудови графіків
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'plots')
os.makedirs(OUTPUT_DIR, exist_ok=True)

STYLE = {
    'greedy':  {'color': '#2563EB', 'marker': 'o', 'label': 'Жадібний алгоритм'},
    'prob':    {'color': '#DC2626', 'marker': 's', 'label': 'Ймовірнісний алгоритм'},
    'delta':   {'color': '#16A34A', 'marker': '^', 'label': 'Відносне покращення Δ, %'},
    'wide':    {'color': '#7C3AED', 'marker': 'D', 'label': 'Широке дерево'},
    'deep':    {'color': '#EA580C', 'marker': 'v', 'label': 'Вузьке дерево'},
}


def _save(fig, name):
    path = os.path.join(OUTPUT_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return path


def plot_kmax(summary):
    """Графік залежності Tmax та часу від Kmax."""
    kmax_vals = sorted(summary.keys())
    tmax_vals = [summary[k]['avg_tmax'] for k in kmax_vals]
    time_vals = [summary[k]['avg_time'] for k in kmax_vals]
    delta_vals= [summary[k]['avg_delta'] for k in kmax_vals]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    fig.suptitle('Залежність ефективності ймовірнісного алгоритму від Kmax\n(n = 50, K = 30 задач)',
                 fontsize=13, fontweight='bold')

    # Ліворуч: Tmax та Δ
    ax1 = axes[0]
    ax1.plot(kmax_vals, tmax_vals, color=STYLE['prob']['color'],
             marker=STYLE['prob']['marker'], linewidth=2, markersize=7, label='Tmax (ймовірнісний)')
    ax1.set_xlabel('Kmax (кількість запусків)', fontsize=11)
    ax1.set_ylabel('Середній Tmax', fontsize=11, color=STYLE['prob']['color'])
    ax1.tick_params(axis='y', labelcolor=STYLE['prob']['color'])
    ax2 = ax1.twinx()
    ax2.plot(kmax_vals, delta_vals, color=STYLE['delta']['color'],
             marker=STYLE['delta']['marker'], linewidth=2, markersize=7,
             linestyle='--', label='Δ, %')
    ax2.set_ylabel('Відносне покращення Δ, %', fontsize=11, color=STYLE['delta']['color'])
    ax2.tick_params(axis='y', labelcolor=STYLE['delta']['color'])
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, fontsize=9)
    ax1.set_title('Якість розв\'язку від Kmax', fontsize=11)
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(kmax_vals)

    # Праворуч: час
    axes[1].plot(kmax_vals, time_vals, color='#9333EA',
                 marker='o', linewidth=2, markersize=7)
    axes[1].set_xlabel('Kmax (кількість запусків)', fontsize=11)
    axes[1].set_ylabel('Середній час виконання, мс', fontsize=11)
    axes[1].set_title('Час виконання від Kmax', fontsize=11)
    axes[1].grid(True, alpha=0.3)
    axes[1].set_xticks(kmax_vals)

    plt.tight_layout()
    return _save(fig, 'exp1_kmax.png')


def plot_tree_structure(summary):
    """Графік порівняння широкого та вузького дерева."""
    labels = list(summary.keys())
    avg_tg    = [summary[l]['avg_tgreedy'] for l in labels]
    avg_tp    = [summary[l]['avg_tprob']   for l in labels]
    avg_delta = [summary[l]['avg_delta']   for l in labels]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    fig.suptitle('Вплив структури дерева передування на ефективність алгоритмів\n(n = 50, Kmax = 50, K = 30 задач)',
                 fontsize=13, fontweight='bold')

    x = range(len(labels))
    width = 0.35

    axes[0].bar([i - width/2 for i in x], avg_tg, width,
                label='Жадібний', color=STYLE['greedy']['color'], alpha=0.85)
    axes[0].bar([i + width/2 for i in x], avg_tp, width,
                label='Ймовірнісний', color=STYLE['prob']['color'], alpha=0.85)
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels(labels, fontsize=11)
    axes[0].set_ylabel('Середній Tmax', fontsize=11)
    axes[0].set_title('Середній Tmax за типом дерева', fontsize=11)
    axes[0].legend(fontsize=10)
    axes[0].grid(True, alpha=0.3, axis='y')

    axes[1].bar(list(x), avg_delta, color=STYLE['delta']['color'], alpha=0.85)
    axes[1].set_xticks(list(x))
    axes[1].set_xticklabels(labels, fontsize=11)
    axes[1].set_ylabel('Середнє покращення Δ, %', fontsize=11)
    axes[1].set_title('Відносне покращення ймовірнісного\nнад жадібним', fontsize=11)
    axes[1].grid(True, alpha=0.3, axis='y')
    for i, v in enumerate(avg_delta):
        axes[1].text(i, v + 0.05, f'{v:.2f}%', ha='center', fontsize=11, fontweight='bold')

    plt.tight_layout()
    return _save(fig, 'exp2_tree_structure.png')


def plot_size(summary):
    """Два графіки: Tmax(n) та час(n)."""
    n_vals     = sorted(summary.keys())
    tg_vals    = [summary[n]['avg_tgreedy'] for n in n_vals]
    tp_vals    = [summary[n]['avg_tprob']   for n in n_vals]
    tau_g_vals = [summary[n]['avg_tau_g']   for n in n_vals]
    tau_p_vals = [summary[n]['avg_tau_p']   for n in n_vals]
    delta_vals = [summary[n]['avg_delta']   for n in n_vals]

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.suptitle('Вплив розмірності задачі на ефективність алгоритмів\n(Kmax = 50, K = 30 задач)',
                 fontsize=13, fontweight='bold')

    # Tmax
    axes[0].plot(n_vals, tg_vals, **{k: v for k, v in STYLE['greedy'].items()},
                 linewidth=2, markersize=6)
    axes[0].plot(n_vals, tp_vals, **{k: v for k, v in STYLE['prob'].items()},
                 linewidth=2, markersize=6)
    axes[0].set_xlabel('Кількість робіт n', fontsize=11)
    axes[0].set_ylabel('Середній Tmax', fontsize=11)
    axes[0].set_title('Залежність Tmax від n', fontsize=11)
    axes[0].legend(fontsize=9)
    axes[0].grid(True, alpha=0.3)

    # Час
    axes[1].plot(n_vals, tau_g_vals, **{k: v for k, v in STYLE['greedy'].items()},
                 linewidth=2, markersize=6)
    axes[1].plot(n_vals, tau_p_vals, **{k: v for k, v in STYLE['prob'].items()},
                 linewidth=2, markersize=6)
    axes[1].set_xlabel('Кількість робіт n', fontsize=11)
    axes[1].set_ylabel('Час виконання, мс', fontsize=11)
    axes[1].set_title('Залежність часу від n', fontsize=11)
    axes[1].legend(fontsize=9)
    axes[1].grid(True, alpha=0.3)

    # Delta
    axes[2].plot(n_vals, delta_vals, **{k: v for k, v in STYLE['delta'].items()},
                 linewidth=2, markersize=6)
    axes[2].set_xlabel('Кількість робіт n', fontsize=11)
    axes[2].set_ylabel('Відносне покращення Δ, %', fontsize=11)
    axes[2].set_title('Відносне покращення\nймовірнісного над жадібним', fontsize=11)
    axes[2].grid(True, alpha=0.3)
    axes[2].axhline(0, color='gray', linewidth=0.8, linestyle='--')

    plt.tight_layout()
    return _save(fig, 'exp3_size.png')
