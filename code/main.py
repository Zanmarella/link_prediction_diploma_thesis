"""Entry point for baseline and extended link-prediction experiments."""

import argparse
import json
import subprocess
import shutil
from pathlib import Path

from experiment import run


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path(__file__).parent / "configs/baseline.json")
    parser.add_argument("--output", type=Path, default=root)
    parser.add_argument("--suite", choices=["all","baseline","extended"], default="all")
    parser.add_argument("--rebuild-only", action="store_true", help="Use saved numerical measurements without training")
    parser.add_argument("--build-pdfs", action="store_true", help="Compile article and presentations with latexmk")
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    args.output.mkdir(parents=True, exist_ok=True)
    if args.suite in ("all","baseline"):
        if not args.rebuild_only:
            run(config, args.output)
        from reporting import export
        export(args.output)
        from plot_results import plot_all, sketch
        plot_all(args.output)
        sketch(args.output)
    if args.suite in ("all","extended"):
        from run_studies import run_studies
        from plot_studies import export as export_studies
        if not args.rebuild_only:
            run_studies(args.output,config,json.loads((Path(__file__).parent/'configs/studies.json').read_text()))
        export_studies(args.output)
    if args.build_pdfs:
        for folder,name in (("paper","main.tex"),("slides","main.tex"),("slides","middle.tex")):
            has_format = bool(shutil.which('kpsewhich')) and subprocess.run(
                ['kpsewhich','pdflatex.fmt'],capture_output=True).returncode == 0
            if shutil.which('latexmk') and has_format:
                command=['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error',name]
            elif shutil.which('tectonic'):
                command=['tectonic','--keep-logs',name]
            else:
                raise RuntimeError('Install TeX Live with pdflatex/latexmk or Tectonic to build PDFs')
            subprocess.run(command,cwd=args.output/folder,check=True)


if __name__ == "__main__":
    main()

