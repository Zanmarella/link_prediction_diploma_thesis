"""Entry point for baseline and extended link-prediction experiments."""

import argparse
import json
import subprocess
import shutil
from pathlib import Path

def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path(__file__).parent / "configs/baseline.json")
    parser.add_argument("--output", type=Path, default=root)
    parser.add_argument("--suite", choices=["all","baseline","extended"], default="all")
    parser.add_argument("--rebuild-only", action="store_true", help="Use saved numerical measurements without training")
    parser.add_argument("--build-pdfs", action="store_true", help="Compile article, presentations and speaker text")
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    args.output.mkdir(parents=True, exist_ok=True)
    if args.suite in ("all","baseline"):
        if not args.rebuild_only:
            from experiment import run
            run(config, args.output)
        from reporting import export
        export(args.output)
        from plot_results import plot_all, sketch
        plot_all(args.output)
        sketch(args.output)
    if args.suite in ("all","extended"):
        from plot_studies import export as export_studies
        if not args.rebuild_only:
            from run_studies import run_studies
            run_studies(args.output,config,json.loads((Path(__file__).parent/'configs/studies.json').read_text()))
        export_studies(args.output)
    if (args.output/'results/extended/summary.csv').exists():
        from plot_presentation import export as export_presentation
        from build_talk import export as export_talk
        export_presentation(args.output)
        export_talk(args.output)
    if args.build_pdfs:
        for folder,name in (("paper","main.tex"),("slides","main.tex"),
                            ("slides","middle.tex"),("slides","middle_talk_ru.tex")):
            needs_xetex = name in ('middle.tex', 'middle_talk_ru.tex')
            has_format = bool(shutil.which('kpsewhich')) and subprocess.run(
                ['kpsewhich','--engine=pdftex','pdflatex.fmt'],capture_output=True).returncode == 0
            if needs_xetex and shutil.which('xelatex'):
                command=['xelatex','-interaction=nonstopmode','-halt-on-error',name]
                subprocess.run(command,cwd=args.output/folder,check=True)
            elif not needs_xetex and shutil.which('latexmk') and has_format:
                command=['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error',name]
            elif shutil.which('tectonic'):
                command=['tectonic','--keep-logs',name]
            else:
                raise RuntimeError('Install TeX Live with XeLaTeX and latexmk, or Tectonic, to build PDFs')
            subprocess.run(command,cwd=args.output/folder,check=True)


if __name__ == "__main__":
    main()

