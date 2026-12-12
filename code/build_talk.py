"""Convert the talk's Markdown script into a printable XeLaTeX document."""

from pathlib import Path
import re


def escape(text):
    replacements = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$',
                    '#': r'\#', '_': r'\_', '{': r'\{', '}': r'\}',
                    '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}
    return ''.join(replacements.get(c, c) for c in text)


def inline(text):
    parts = re.split(r'(\*\*.*?\*\*|`.*?`)', text)
    result = []
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            result.append(r'\textbf{' + escape(part[2:-2]) + '}')
        elif part.startswith('`') and part.endswith('`'):
            result.append(r'\texttt{' + escape(part[1:-1]) + '}')
        else:
            result.append(escape(part))
    return ''.join(result)


def export(root):
    root = Path(root)
    source = (root / 'slides/middle_talk_ru.md').read_text()
    preamble = r'''\documentclass[11pt,a4paper]{article}
\usepackage[margin=22mm,headheight=14pt]{geometry}
\usepackage{fontspec,polyglossia,xcolor,hyperref,fancyhdr,enumitem}
\setdefaultlanguage{russian}
\IfFontExistsTF{Liberation Sans}{\setmainfont{Liberation Sans}\newfontfamily\cyrillicfont{Liberation Sans}}{\setmainfont{DejaVu Sans}\newfontfamily\cyrillicfont{DejaVu Sans}}
\setmonofont{DejaVu Sans Mono}
\newfontfamily\cyrillicfonttt{DejaVu Sans Mono}
\definecolor{navy}{HTML}{172C44}
\definecolor{teal}{HTML}{23867E}
\hypersetup{hidelinks}
\setlength{\parindent}{0pt}
\setlength{\parskip}{4pt}
\linespread{1.04}
\makeatletter
\renewcommand\section{\@startsection{section}{1}{0pt}{9pt}{4pt}{\normalfont\bfseries}}
\renewcommand\subsection{\@startsection{subsection}{2}{0pt}{7pt}{3pt}{\normalfont\bfseries}}
\makeatother
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\color{navy}Учёт направления рёбер в графовых нейросетях}
\fancyfoot[R]{\small\thepage}
\renewcommand{\headrulewidth}{0.3pt}
\begin{document}
\raggedright
'''
    body, paragraph = [], []
    def flush():
        if paragraph:
            body.append(inline(' '.join(paragraph)) + '\n')
            paragraph.clear()
    for line in source.splitlines():
        if not line.strip():
            flush()
        elif line.startswith('# '):
            flush()
            body.append(r'{\LARGE\bfseries\color{navy}' + escape(line[2:]) + r'}\par\medskip')
        elif line.startswith('## '):
            flush()
            title = line[3:]
            if title.startswith('Ответы на вопросы'):
                body.append(r'\clearpage')
            body.append(r'\section*{\large\color{teal}' + escape(title) + '}')
        elif line.startswith('### '):
            flush()
            body.append(r'\subsection*{\normalsize\color{navy}' + escape(line[4:]) + '}')
        elif line.startswith('- '):
            flush()
            body.append(r'\noindent\textbullet\quad ' + inline(line[2:]) + r'\par')
        else:
            paragraph.append(line.strip())
    flush()
    (root / 'slides/middle_talk_ru.tex').write_text(
        '% Generated from middle_talk_ru.md by code/build_talk.py\n' + preamble +
        '\n'.join(body) + '\n\\end{document}\n')


if __name__ == '__main__':
    export(Path(__file__).resolve().parents[1])
