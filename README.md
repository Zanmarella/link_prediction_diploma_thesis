# A Study of Edge Orientation in Graph Neural Networks for Link Prediction

| | |
| --- | --- |
| Author | Nikita Scheglov |
| Advisor | Victor Kitov, PhD |

## Abstract

When does preserving edge direction during graph aggregation improve static directed link prediction? The study separates encoder directionality, decoder asymmetry and graph normalization. It includes a controlled cyclic-role generator and the real Email-Eu-core communication graph. On the synthetic graph with strong cyclic orientation, directed aggregation improves ROC-AUC against a control with a matched parameter count. On the real graph, average precision is similar for these two models; a second directed normalization improves conditional orientation accuracy while reducing average precision. The comparison uses five seeds per setting and fixed optimization budgets.

## Findings

- On the synthetic graph at maximum directional strength, Dir obtains ROC-AUC 0.723 ± 0.030 versus 0.575 ± 0.050 for a symmetrized capacity control. No consistent gain appears at weak directional structure.
- Feature noise and observed training size affect the comparison. With clean role features the model differences shrink, and scarce observed training structure limits every model.
- On Email-Eu-core, edge-existence AP and orientation accuracy favor different aggregators. The result supports task-specific evaluation, not a universal directed-model advantage.

| Real graph model | Test AP | Direction accuracy |
| --- | ---: | ---: |
| MLP | 0.833 ± 0.007 | 0.589 ± 0.028 |
| Sym | 0.928 ± 0.006 | 0.668 ± 0.026 |
| Dir | 0.932 ± 0.010 | 0.702 ± 0.008 |
| SymWide | 0.931 ± 0.015 | 0.661 ± 0.026 |
| DirUnion | 0.912 ± 0.030 | 0.782 ± 0.035 |

Means ± sample SD across five paired split/initialization seeds. AP uses balanced sampled positives and negatives. Direction accuracy compares each held-out non-reciprocal edge with its reversed absent edge.

## Materials

- [Article PDF](paper/main.pdf) and [LaTeX source](paper/main.tex)
- [Mini-presentation PDF](slides/middle.pdf) and [source](slides/middle.tex)
- [Speaker guide in Russian](slides/middle_talk_ru.md)
- [Original one-slide talk](slides/main.pdf)
- [Literature review](LINKREVIEW.md) and [bibliography](paper/references.bib)
- [Original experiment](results/REPORT.md) and [extended experiments](results/extended/REPORT.md)
- [Extended design](results/extended/PLAN.md), [configuration](code/configs/studies.json) and [raw runs](results/extended/runs.csv)
- [Dataset provenance](data/email_eu_core/README.md)
- [Code and protocol](code/README.md)

## Reproduction

Python 3.12 is the recorded environment. From the repository root:

```bash
python -m pip install -r code/requirements.txt
python code/main.py --build-pdfs
```

The default `all` suite contains 100 original and 200 extended fits, with some reference settings repeated across grids. Each setting uses five seeds. PDF compilation requires a complete TeX Live installation with `latexmk` and XeLaTeX, or Tectonic. The Russian talk and speaker text use Liberation Sans or DejaVu Sans. CPU operations use one thread. Timings vary across machines.

To rebuild tables, plots and PDFs from saved measurements:

```bash
python code/main.py --rebuild-only --build-pdfs
```

`--suite baseline` and `--suite extended` select one numerical suite. Graph data, fixed configurations, per-run metrics, selected epochs, losses and computational source hashes are retained. The plotting modules do not train models.

## Scope

This is a transductive static recovery study with one real domain and five seeds. The real-network comparison uses a fixed 60-epoch budget; the selected checkpoints for Dir and SymWide reach that limit in every split. The provided department indicators are covariates, not targets. The synthetic node attributes intentionally encode noisy role information. Neither balanced-negative AP nor conditional orientation accuracy should be interpreted as deployment performance.

## License

Project code is distributed under the [MIT License](LICENSE). Email-Eu-core remains attributed to its original [SNAP source](https://snap.stanford.edu/data/email-Eu-core.html).
