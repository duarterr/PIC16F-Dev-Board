# Funções e estilos comuns aos geradores de esquemático (CircuiTikZ) do Projeto ePIC.
out = []   # linhas TikZ da folha em construção
P = {}     # pinos: P[ref][numero] = (x, y)

def w(s): out.append(s)
def f(v): return f"{v:.2f}"
def pt(p): return f"({f(p[0])},{f(p[1])})"

def ic(ref, title, x, y, left, right, wd=3.4, pitch=0.6, stub=0.8):
    """Retângulo com pinos à esquerda e à direita; devolve {numero: (x, y) da ponta}."""
    n = max(len(left), len(right))
    h = (n + 1) * pitch
    w(f"\\draw[ic] ({f(x)},{f(y)}) rectangle ({f(x+wd)},{f(y-h)});")
    w(f"\\node[reflbl,anchor=south west] at ({f(x)},{f(y+0.05)}) {{\\textbf{{{ref}}}\\ {title}}};")
    P[ref] = {}
    for i, (num, name) in enumerate(left):
        py = y - (i + 1) * pitch
        w(f"\\draw ({f(x)},{f(py)}) -- ({f(x-stub)},{f(py)});")
        w(f"\\node[pinnum,anchor=south] at ({f(x-stub/2)},{f(py)}) {{{num}}};")
        w(f"\\node[pinname,anchor=west] at ({f(x+0.08)},{f(py)}) {{{name}}};")
        P[ref][str(num)] = (x - stub, py)
    for i, (num, name) in enumerate(right):
        py = y - (i + 1) * pitch
        w(f"\\draw ({f(x+wd)},{f(py)}) -- ({f(x+wd+stub)},{f(py)});")
        w(f"\\node[pinnum,anchor=south] at ({f(x+wd+stub/2)},{f(py)}) {{{num}}};")
        w(f"\\node[pinname,anchor=east] at ({f(x+wd-0.08)},{f(py)}) {{{name}}};")
        P[ref][str(num)] = (x + wd + stub, py)
    return P[ref]

def net(p, name, d="r", L=0.5):
    """Rótulo de net na ponta p, na direção d (r, l, u, d)."""
    anc = {"r": "west", "l": "east", "u": "south", "d": "north"}[d]
    dx, dy = {"r": (L, 0), "l": (-L, 0), "u": (0, L), "d": (0, -L)}[d]
    w(f"\\draw {pt(p)} -- ++({dx},{dy}) node[net,anchor={anc}] {{{name}}};")

def nc(p, d="r"):
    dx = 0.3 if d == "r" else -0.3
    w(f"\\draw {pt(p)} -- ++({dx},0) node[ncx]{{}};")

def vcc(p, name="5V"):
    x, y = p
    w(f"\\draw ({f(x)},{f(y)}) -- ({f(x)},{f(y+0.35)}); \\draw[thick] ({f(x-0.22)},{f(y+0.35)}) -- ({f(x+0.22)},{f(y+0.35)}) node[pwr,anchor=south] at ({f(x)},{f(y+0.37)}) {{{name}}};")

def gnd(p): w(f"\\draw {pt(p)} node[ground]{{}};")
def dot(p): w(f"\\fill {pt(p)} circle (0.06);")

def frame(x0, y0, x1, y1, title):
    w(f"\\draw[frame] ({x0},{y0}) rectangle ({x1},{y1});")
    w(f"\\node[ftitle,anchor=north west] at ({x0+0.15},{y1-0.1}) {{{title}}};")

def folha(titulo, sub):
    """Fecha a folha de esquemático em construção e limpa o estado."""
    s = ("\\begin{tikzpicture}\n\\useasboundingbox (0,0) rectangle (41.4,29.7);\n"
         f"\\node[anchor=south west,font=\\Large\\bfseries] at (0,29.3) {{{titulo}}};\n"
         f"\\node[anchor=south east,font=\\footnotesize] at (41.4,29.35) {{{sub}}};\n"
         + "\n".join(out) + "\n\\end{tikzpicture}\n")
    out.clear(); P.clear()
    return s

# ---------------- lista de materiais ----------------
ORIG = {"D": ("Temos --- doação/reaproveitado", "green!14", "\\ding{51}"),
        "E": ("Temos --- estoque GEDRE", "green!14", "\\ding{51}"),
        "C": ("Comprar", "orange!22", "\\ding{55}"),
        "F": ("Fabricar", "blue!10", "\\ding{55}")}

def folha_bom(titulo, sub, rows, resumo):
    """rows: (ref, qtd, componente, especificação, origem D/E/C/F, observação)."""
    lines = []
    for i, (ref, q, comp, spec, o, obs) in enumerate(rows, 1):
        lab, col, mk = ORIG[o]
        lines.append(f"\\rowcolor{{{col}}} {i} & {ref} & {q} & {comp} & {spec} & {mk}\\ {lab} & {obs} \\\\")
    nC = sum(1 for r in rows if r[4] == "C"); nT = sum(1 for r in rows if r[4] in "DE")
    tab = ("\\renewcommand{\\arraystretch}{1.5}\\fontsize{12}{14.5}\\selectfont"
           "\\begin{tabular}{r >{\\raggedright\\arraybackslash}p{3.0cm} >{\\raggedright\\arraybackslash}p{2.6cm} >{\\raggedright\\arraybackslash}p{5.6cm} >{\\raggedright\\arraybackslash}p{8.4cm} >{\\raggedright\\arraybackslash}p{6.6cm} >{\\raggedright\\arraybackslash}p{11.6cm}}\\toprule "
           "\\textbf{\\#} & \\textbf{Ref.} & \\textbf{Qtd/placa} & \\textbf{Componente} & \\textbf{Especificação} & \\textbf{Origem} & \\textbf{Observação} \\\\ \\midrule "
           + " ".join(lines) + " \\bottomrule\\end{tabular}")
    return ("\\begin{tikzpicture}\n\\useasboundingbox (0,0) rectangle (41.4,29.7);\n"
            f"\\node[anchor=south west,font=\\Large\\bfseries] at (0,29.3) {{{titulo}}};\n"
            f"\\node[anchor=south east,font=\\footnotesize] at (41.4,29.35) {{{sub}}};\n"
            f"\\node[anchor=north west,inner sep=0] (tab) at (0,28.6) {{{tab}}};\n"
            f"\\node[anchor=north west,font=\\large,text width=40cm,align=left] at ([yshift=-5mm]tab.south west) "
            f"{{\\textbf{{Resumo:}} {len(rows)} itens --- {nT} já disponíveis, {nC} a comprar. {resumo}}};\n"
            "\\end{tikzpicture}\n")

PREAMBULO = r"""\PassOptionsToPackage{table}{xcolor}
\documentclass[tikz,border=4mm]{standalone}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[scaled=0.95]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage[siunitx,european,straightvoltages]{circuitikz}
\usetikzlibrary{shapes.misc,decorations.pathreplacing}
\usepackage{enumitem,booktabs,array,pifont,textcomp}
\ctikzset{bipoles/length=1.1cm, resistors/scale=0.75, capacitors/scale=0.8, diodes/scale=0.6}
\tikzset{
 ic/.style={draw, thick, fill=yellow!6},
 ncx/.style={cross out, draw, minimum size=5pt, inner sep=0pt},
 reflbl/.style={font=\scriptsize},
 pinnum/.style={font=\fontsize{5}{6}\selectfont, inner sep=1pt, text=black!70},
 pinname/.style={font=\fontsize{6.5}{7}\selectfont, inner sep=1pt},
 net/.style={draw, rounded corners=1.5pt, fill=blue!6, font=\fontsize{6.5}{7}\selectfont\bfseries, inner sep=1.6pt},
 pwr/.style={font=\fontsize{6.5}{7}\selectfont\bfseries, inner sep=1pt},
 frame/.style={draw=black!45, dashed, rounded corners=3pt},
 ftitle/.style={font=\small\bfseries},
 note/.style={font=\fontsize{7}{8.6}\selectfont, align=left},
}
\begin{document}
"""

def salvar(nome, paginas):
    open(nome, "w", encoding="utf-8").write(PREAMBULO + "".join(paginas) + "\\end{document}\n")
    print("ok", nome)
