# Presentations

## Research talk

- [PDF](middle.pdf): seven main slides for a 4–5-minute talk and two backup slides.
- [LaTeX source](middle.tex).
- [Russian speaker text and additional explanations](middle_talk_ru.md).

The talk introduces the question and encoder controls, presents the synthetic and real-network results, and states the limits of the comparison. The backup slides describe the evaluation protocol and training curves.

## One-slide talk

- [PDF](main.pdf).
- [LaTeX source](main.tex).
- [Russian speaker text](talk_ru.md).

## Rebuild

From the repository root, with the Python dependencies and a complete TeX Live installation or Tectonic:

```bash
python code/main.py --rebuild-only --build-pdfs
```

All numerical claims and charts use the saved experiment measurements.
