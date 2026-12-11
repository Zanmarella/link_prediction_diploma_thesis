# Extended experiment design

## Question

Does directional aggregation improve missing-edge recovery and orientation ranking when feature quality, available training edges and graph domain change?

## Fixed settings

Five paired seeds (0–4) and five encoders: MLP, Sym, Dir, SymWide, DirUnion. All encoders use the same ordered-concatenation decoder architecture. Selection uses validation AP only. There is no test-based hyperparameter search.

1. Synthetic feature-noise standard deviation: 0, 1, 2 at rho = 1. Graph skeletons and feature-noise draws share their seeds. 75 fits.
2. Retained share of original training dyads: 0.25, 0.5, 0.75, 1 at rho = 1 and noise SD 1. Validation and test samples remain identical, and retained training dyads are nested. 100 fits.
3. Email-Eu-core: the full loop-free graph and the 42 department indicators as node attributes. Five grouped-dyad splits and five encoders. 25 fits.

Total: 200 additional fits. The original 100-fit orientation-strength study remains a separate baseline series.

## Measurements

Test ROC-AUC, average precision on balanced sampled pairs, BCE at the selected checkpoint, parameter count and selected epoch. Direction accuracy ranks a held-out non-reciprocal edge against its reversed absent edge, counting ties as 0.5. Means and sample standard deviations use five seeds. Directed-minus-SymWide comparisons use paired differences.

## Normalization control

Dir uses independently normalized incoming and outgoing means. DirUnion allocates reciprocal edges equally to its two channels and uses a common union-degree denominator. Tying the two neighbor transformations in DirUnion recovers Sym exactly. This equality is tested on graphs containing reciprocal edges and isolated vertices.

No architecture, loss or hyperparameter is selected after inspecting test performance. The real-data protocol uses 60 epochs maximum, patience 12, learning rate 0.005 and batch size 2048 for every encoder; other settings match the baseline.
