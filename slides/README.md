# Presentations

- [Mini-presentation PDF](middle.pdf) and [LaTeX source](middle.tex)
- [Speaker guide in Russian](middle_talk_ru.md), approximately 4–5 minutes
- [Original one-slide PDF](main.pdf) and [source](main.tex)
- [Original one-minute talk](talk_ru.md)

The mini-presentation covers the question, aggregation and normalization controls, synthetic sensitivity studies, the real network, and limitations. Numerical values are imported from generated LaTeX macros. The original one-slide talk remains available as the historical first-stage result.

## Build

From the repository root:

```bash
python code/main.py --rebuild-only --build-pdfs
```

This rebuilds figures and numerical tables from saved measurements and compiles the article and both presentations. It requires the Python dependencies and either complete TeX Live with latexmk, or Tectonic. Omit `--rebuild-only` to rerun all 300 fits.
