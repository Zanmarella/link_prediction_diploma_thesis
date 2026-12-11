# Figures

The plotting modules read saved graph arrays or CSV measurements. `code/plot_results.py` builds the original figures and `code/plot_studies.py` builds the extended analysis. Neither module trains models.

| File in `figures/` | Content | Use |
| --- | --- | --- |
| `data_example.pdf` | Training adjacency before and after symmetrization, sorted by generating roles | Supplementary data illustration |
| `orientation_effect.pdf` | Test ROC-AUC and average precision over all encoders and orientation strengths | Complete experiment comparison in the article |
| `loss_curves.pdf` | Training and validation BCE at seed 0 and maximum directional strength | Supplementary optimization diagnostic |
| `one_slide_chart.pdf` | Directed encoder versus the capacity control, with test ROC-AUC and sample SD | Main message of the one-slide talk |
| `expected_curve.pdf` | Schematic hypothesis without measured values | Experiment plan |

PNG versions support previews in Markdown. `expected_curve.pdf` is generated separately with `python code/plot_results.py --sketch`.


## Extended analysis

| File in `figures/` | Content | Use |
| --- | --- | --- |
| `sensitivity.pdf` | Feature-noise response and train/validation BCE against retained training dyads | Error analysis, with five-seed variation |
| `robustness_talk.pdf` | Test AP against feature noise and retained training dyads | Mini-presentation |
| `real_results.pdf` | Real graph AP and conditional direction accuracy | Distinguishes two prediction tasks |
| `real_learning_curves.pdf` | Real graph training and validation BCE by epoch | All five seeds at every displayed point |

`code/plot_studies.py` reads only saved CSV measurements. The original synthetic adjacency visualization is retained as a supplementary data illustration.
