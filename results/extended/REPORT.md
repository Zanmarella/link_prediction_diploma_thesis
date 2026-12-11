# Extended experiments

Fixed settings: five seeds, balanced positive/negative evaluation, grouped dyad splits and query masking. 
The real-data run uses department one-hot attributes from the dataset. Department labels are covariates, not prediction targets.

| Model | ROC-AUC | AP | Direction accuracy |
| --- | ---: | ---: | ---: |
| MLP | 0.842 ± 0.008 | 0.833 ± 0.007 | 0.589 ± 0.028 |
| Sym | 0.938 ± 0.005 | 0.928 ± 0.006 | 0.668 ± 0.026 |
| Dir | 0.942 ± 0.006 | 0.932 ± 0.010 | 0.702 ± 0.008 |
| SymWide | 0.941 ± 0.013 | 0.931 ± 0.015 | 0.661 ± 0.026 |
| DirUnion | 0.924 ± 0.029 | 0.912 ± 0.030 | 0.782 ± 0.035 |

All values are means ± sample standard deviations across five paired splits. AP concerns a sampled 1:1 class ratio. Direction accuracy compares each held-out non-reciprocal positive edge with its reversed absent edge, with ties worth one half.

![Real graph results](../../paper/figures/real_results.png)

![Sensitivity analyses](../../paper/figures/sensitivity.png)

![Learning curves](../../paper/figures/real_learning_curves.png)

Training BCE uses query-masked graphs, while validation BCE uses the full training graph. Their gap therefore also reflects different graph context. The fixed 60-epoch budget may constrain the real-network comparison: Dir and SymWide select epoch 60 in every split.

Full per-run measurements, selected epochs, internal losses and paired differences are retained in the CSV files in this directory. The study settings are fixed in `code/configs/studies.json`.
