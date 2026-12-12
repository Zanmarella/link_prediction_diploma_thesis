# Presentations

## Research talk

- [PDF](middle.pdf): nine main slides for a five-minute talk and four backup slides.
- [LaTeX source](middle.tex).
- [Russian speaker text and additional explanations](middle_talk_ru.md).
- [Printable speaker text](middle_talk_ru.pdf).

The Russian talk states the prediction task, research problem and hypothesis; gives the encoder and DirUnion formulas; defines the evaluation protocol and direction accuracy; and presents the synthetic and real-network results. The final main slide separates the methodological, analytical and empirical results of the work. Backup slides contain sensitivity checks, BCE curves, full results and metric definitions.

## One-slide talk

- [PDF](main.pdf).
- [LaTeX source](main.tex).
- [Russian speaker text](talk_ru.md).

## Rebuild

From the repository root, with the Python dependencies and TeX Live (including XeLaTeX) or Tectonic:

```bash
python code/main.py --rebuild-only --build-pdfs
```

Russian slides and the printable speaker text use Liberation Sans, with DejaVu Sans as the fallback. Install one of these font families before rebuilding.

`code/plot_presentation.py` builds the talk figures from saved CSV measurements. `code/build_talk.py` converts the Markdown speaker text to LaTeX. Both run through the main module; neither trains a model. All numerical claims and charts use the saved experiment measurements.
