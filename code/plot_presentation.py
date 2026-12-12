"""Russian talk figures, reconstructed from the saved experimental measurements."""

import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

COLORS = {'MLP': '#8993A2', 'Sym': '#477CA0', 'SymWide': '#7770A6',
          'Dir': '#C65E46', 'DirUnion': '#23867E'}


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def export(root):
    root = Path(root)
    dest = root / 'paper/figures'
    dest.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.family': 'Liberation Sans', 'font.size': 13,
                         'axes.labelsize': 14, 'axes.titlesize': 15,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.edgecolor': '#AAB3BD', 'text.color': '#172C44',
                         'axes.labelcolor': '#172C44', 'pdf.fonttype': 42})

    def finish(fig, name):
        fig.savefig(dest / f'{name}.pdf', bbox_inches='tight')
        plt.close(fig)

    baseline = rows(root / 'results/summary.csv')
    extended = rows(root / 'results/extended/summary.csv')
    fig, ax = plt.subplots(figsize=(7.4, 3.8), layout='constrained')
    for mode in ['SymWide', 'Dir']:
        selected = sorted((r for r in baseline if r['model'] == mode), key=lambda r: float(r['rho']))
        x = [float(r['rho']) for r in selected]
        y = [float(r['test_auc_mean']) for r in selected]
        sd = [float(r['test_auc_std']) for r in selected]
        ax.errorbar(x, y, yerr=sd, color=COLORS[mode], label=mode,
                    marker='o', linewidth=2.3, markersize=6, capsize=4)
    ax.set(xlabel=r'Сила направленной структуры $\rho$', ylabel='Тестовая ROC-AUC',
           xticks=[0, .25, .5, .75, 1], xlim=(-.035, 1.035), ylim=(.45, .81))
    ax.axhline(.5, color='#AAB3BD', linestyle=':', linewidth=1)
    ax.grid(alpha=.14)
    ax.legend(frameon=False, loc='upper left', ncol=2)
    finish(fig, 'talk_orientation')

    real = {r['model']: r for r in extended if r['study'] == 'email_eu_core'}
    names = ['SymWide', 'Dir', 'DirUnion']
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 3.8), layout='constrained')
    for ax, metric, title in zip(axes, ['test_ap', 'direction_accuracy'],
                               ['Восстановление связей, AP', 'Выбор направления, DA']):
        y = [float(real[m][metric + '_mean']) for m in names]
        sd = [float(real[m][metric + '_std']) for m in names]
        bars = ax.bar(names, y, yerr=sd, color=[COLORS[m] for m in names],
                      capsize=4, width=.57, error_kw={'linewidth': 1.2})
        for bar, value, spread in zip(bars, y, sd):
            ax.text(bar.get_x() + bar.get_width()/2, value + spread + .025,
                    f'{value:.3f}', ha='center', va='bottom', fontsize=14)
        ax.set(ylim=(0, 1.04), title=title, yticks=[0, .25, .5, .75, 1])
        ax.grid(axis='y', alpha=.14)
        ax.set_axisbelow(True)
        ax.axhline(.5, color='#AAB3BD', linestyle=':', linewidth=1)
    finish(fig, 'talk_real')

    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.0), layout='constrained')
    for ax, study, xlabel, title in zip(
        axes, ['feature_noise', 'training_retention'],
        [r'Шум признаков $\sigma$', 'Доля сохранённых обучающих пар'],
        ['Информация в признаках', 'Доступная структура графа']):
        for mode in ['MLP', 'Sym', 'SymWide', 'Dir', 'DirUnion']:
            selected = sorted((r for r in extended if r['study'] == study and r['model'] == mode),
                              key=lambda r: float(r['setting']))
            ax.errorbar([float(r['setting']) for r in selected],
                        [float(r['test_ap_mean']) for r in selected],
                        yerr=[float(r['test_ap_std']) for r in selected],
                        marker='o', capsize=3, linewidth=1.6, color=COLORS[mode], label=mode)
        ax.set(xlabel=xlabel, ylabel='Тестовая AP', title=title, ylim=(.44, .77))
        ax.set_xticks([0, 1, 2] if study == 'feature_noise' else [.25, .5, .75, 1])
        ax.grid(alpha=.14)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='outside upper center', ncols=5, frameon=False, fontsize=12)
    finish(fig, 'talk_sensitivity')

    curves = rows(root / 'results/extended/learning_curves.csv')
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 3.8), layout='constrained')
    for mode in ['SymWide', 'DirUnion']:
        groups = [sorted((r for r in curves if r['study'] == 'email_eu_core'
                          and r['model'] == mode and int(r['seed']) == seed),
                         key=lambda r: int(r['epoch'])) for seed in range(5)]
        horizon = min(map(len, groups))
        x = np.arange(1, horizon + 1)
        for ax, metric in zip(axes, ['train_bce', 'validation_bce']):
            values = np.array([[float(r[metric]) for r in group[:horizon]] for group in groups])
            mean, sd = values.mean(0), values.std(0, ddof=1)
            ax.plot(x, mean, color=COLORS[mode], label=mode, linewidth=2)
            ax.fill_between(x, mean-sd, mean+sd, color=COLORS[mode], alpha=.13)
    for ax, title in zip(axes, ['Обучающая BCE', 'Валидационная BCE']):
        ax.set(xlabel='Эпоха', ylabel='BCE', title=title)
        ax.grid(alpha=.14)
        ax.legend(frameon=False)
    finish(fig, 'talk_learning')


if __name__ == '__main__':
    export(Path(__file__).resolve().parents[1])
