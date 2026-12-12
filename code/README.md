# Directed link prediction experiments

## Installation

Python 3.12 was used for the recorded experiment. From the repository root:

```bash
python -m pip install -r code/requirements.txt
```

## Reproduction

```bash
python code/main.py
```

The command runs both the original and extended suites, saves numerical results and builds figures and tables. Configurations are [configs/baseline.json](configs/baseline.json) and [configs/studies.json](configs/studies.json). Runs use deterministic CPU operations with one thread. Execution times and platform metadata can differ across machines.

To include compilation of the article, one-slide talk, research presentation and speaker text (requires a complete TeX Live installation with Beamer, XeLaTeX and `latexmk`, or Tectonic):

```bash
python code/main.py --build-pdfs
```

The reporting module generates the LaTeX table and numerical macros directly from saved measurements. To rebuild them without training:

```bash
python code/reporting.py
```

To rebuild figures from saved results:

```bash
python code/plot_results.py
```

To draw the pre-experiment hypothesis sketch:

```bash
python code/plot_results.py --sketch
```

To run protocol checks:

```bash
PYTHONPATH=code python -m unittest discover -s code/tests -v
```

## Data

Vertices have three equally sized roles. An undirected Erdos-Renyi skeleton is sampled with edge probability 0.15 and each skeleton edge receives exactly one direction. For roles a and b, the probability of u → v is (1 + ρ C[a,b])/2, where C[0,1] = C[1,2] = C[2,0] = 1, C is skew-symmetric and its diagonal is zero. Thus ρ = 0 gives random orientation and ρ = 1 gives cyclic orientation between different roles. The skeleton and total edge count remain identical across ρ for a given seed.

Features are six-dimensional Gaussian noise with standard deviation 1; one is added to the coordinate corresponding to the role among the first three coordinates. True roles are used only for graph generation and are not passed to the models. Saved arrays for seed 0 are stored in `data/`; other instances are reconstructed from the configuration.

Unordered vertex pairs are assigned to training, validation and test groups in proportions 80/10/10. Negatives are sampled from absent ordered pairs in the corresponding group at a 1:1 ratio. All models use identical samples within a graph instance. Both orientations of every training query pair are removed before message passing, including the reverse edge of a negative query. Evaluation uses training edges only.

## Models and optimization

All models use two ReLU encoder layers, a 32-dimensional embedding and the same ordered-concatenation decoder architecture (64 → 32 → 1). Decoder weights are fitted separately.

- `MLP`: vertex features only; hidden width 32.
- `Sym`: self and symmetrized-neighborhood mean transformations; hidden width 32.
- `Dir`: self, incoming-mean and outgoing-mean transformations; hidden width 32.
- `SymWide`: symmetrized encoder with hidden width 48, chosen to match `Dir`'s parameter count within 1%.

Training uses Adam with learning rate 0.01, mean binary cross-entropy and λ = 10⁻⁴ times the sum of squared parameters. Batches of up to 512 pairs are fixed within each run. The maximum is 120 epochs, with early stopping after 25 epochs without improvement in validation average precision. The checkpoint with the highest validation average precision is evaluated on test pairs. No hyperparameter search was performed.

The encoder designs follow [GraphSAGE](https://arxiv.org/abs/1706.02216) and [Dir-GNN](https://proceedings.mlr.press/v231/rossi24a.html). The comparison uses mean aggregation and a common decoder to isolate changes in the encoder.

## Outputs

- `results/runs.csv`: metrics, selected epochs, parameter counts and timings for each run.
- `results/summary.csv`: means and sample standard deviations over five seeds.
- `results/paired_differences.csv`: paired differences between directed and symmetrized models.
- `results/learning_curves.csv`: training and validation losses and validation AP by epoch.
- `results/metadata.json`: configuration, software versions and source hashes.
- `paper/figures/`: the orientation comparison, loss curves and hypothesis sketch.
- `paper/baseline_table.tex` and `paper/experiment_numbers.tex`: generated table and numerical values for the article and slide.

Training curves record mean batch BCE during an epoch. The `train_bce` field in `runs.csv` is recomputed at the selected checkpoint with query masking; `train_objective` also includes the L2 penalty. Error bars in the comparison figure show sample standard deviations, not confidence intervals.


## Extended suites

`python code/main.py --suite baseline` repeats the original 100 fits. `--suite extended` runs 200 additional fits: 75 feature-noise fits, 100 fits with nested training subsets, and 25 Email-Eu-core fits. The default is `--suite all`.

`DirUnion` adds a normalization control. With R = A * A.T and D equal to the clamped union-degree diagonal, its two operators are D^-1(A.T - R/2) and D^-1(A - R/2). Their sum equals the symmetrized row-mean operator. Equal neighbor transformations therefore reproduce `Sym` exactly. Independently normalized `Dir` means do not generally share this property. All encoders use the same ordered-pair decoder architecture.

The real graph uses the 42 supplied department indicators as one-hot attributes. It contains 1005 vertices and 24,929 edges after self-loop removal. Raw source archives and checksum verification are in `data/email_eu_core/`. Reciprocal positives stay in the same split.

Direction accuracy ranks each held-out non-reciprocal edge against its reversed absent edge, counting ties as 0.5. This is separate from ROC-AUC/AP on balanced sampled positives and negatives. Training and validation BCE and selected epochs are also saved.

Extended numerical outputs are in `results/extended/`. The plotting module `plot_studies.py` produces the corresponding figures, report, real-data table and numerical macros. Every displayed mean uses five seeds; optimization curves stop at each model's common five-seed horizon. Training BCE uses query-masked graphs, whereas validation BCE uses the full training graph, so their gap also reflects the difference in graph context. Figures can be rebuilt with `python code/plot_studies.py`.

To regenerate all saved-result plots, tables, article and presentation without training:

```bash
python code/main.py --rebuild-only --build-pdfs
```

The PDF build uses pdflatex/latexmk for the English article and one-slide talk, and XeLaTeX for the Russian research talk and speaker text. Tectonic is the alternative when these engines are unavailable. Tectonic may download its TeX resources on the first run. `slides/main.pdf` is the original one-slide talk; `slides/middle.pdf` has nine main slides and four backup slides. `slides/middle_talk_ru.pdf` contains the five-minute script and answers for discussion. The Russian documents and talk figures require Liberation Sans or DejaVu Sans.

`plot_presentation.py` builds the Russian talk figures from the saved CSV measurements, and `build_talk.py` converts the Markdown script to printable LaTeX. The main entry point runs both. Rebuilding saved measurements does not import the training modules.

The original and extended grids repeat some reference settings. Fits with the same seed and configuration are not independent replications. The 300 recorded fits represent five seeds per setting.
