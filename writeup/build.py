#!/usr/bin/env python3
"""Deterministic builder: parses every challenge README and emits LaTeX -> PDF (tectonic)."""
import os, re, subprocess, sys
from collections import OrderedDict
from markdown_it import MarkdownIt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'writeup')
MATHDIR = os.path.join(OUT, 'math')
MAXLINES, KEEPLINES = 60, 40

CATCOL = {
    'OSINT': '0E7C86', 'Forensics': '6A3FA0', 'Cryptography': 'C0392B',
    'Reverse Engineering': 'D35400', 'Steganography': '1E8449', 'Hardware': '2E4053',
    'Miscellaneous': 'B7950B', 'Pwn': '922B21', 'Web': '1F618D', 'Sanity': '5D6D7E',
}
# characters missing from the main/mono fonts -> rendered with a fallback font
FALLBACK = set('∈−√∞∪∫≈≡≤≥⟨⟩‖↔⊕→←')
EMOJI = {'🔒': '\\fbemoji{🔒}'}

# ---------------------------------------------------------------- escaping
SPECIAL = {'⁶': '\\textsuperscript{6}', '\\': '\\textbackslash{}', '{': '\\{', '}': '\\}', '#': '\\#', '$': '\\$',
           '%': '\\%', '&': '\\&', '_': '\\_', '^': '\\textasciicircum{}',
           '~': '\\textasciitilde{}', '<': '\\textless{}', '>': '\\textgreater{}',
           '|': '\\textbar{}', '"': '"'}

def esc_char(ch):
    if ch in SPECIAL:
        return SPECIAL[ch]
    if ch in FALLBACK:
        return '\\fb{%s}' % ch
    if ch in EMOJI:
        return EMOJI[ch]
    return ch

def esc(s):
    return ''.join(esc_char(c) for c in s)

def esc_break(s):
    """Escape and allow a line break after every character (for code/flags)."""
    return '\\hspace{0pt}'.join(esc_char(c) for c in s)

def esc_text(s):
    # long unbroken tokens in prose get break points
    out = []
    for tok in re.split(r'(\s+)', s):
        if len(tok) > 16 and not tok.isspace():
            out.append(esc_break(tok))
        else:
            out.append(esc(tok))
    return ''.join(out)

# ---------------------------------------------------------------- root table
def parse_index():
    rows, cat = [], None
    for line in open(os.path.join(ROOT, 'README.md'), encoding='utf-8'):
        h = re.match(r'^### (.+)$', line)
        if h:
            cat = h.group(1).strip(); continue
        m = re.match(r'^\| \[(.+?)\]\(([^)]+?)/\) \| (\d+) \| (.+) \|\s*$', line)
        if not m or not cat:
            continue
        flag = m.group(4)
        fm = re.fullmatch(r'`(.*)`', flag)
        if fm:
            flag = fm.group(1)
        flag = flag.replace('`', '')
        rows.append(dict(name=m.group(1), cat=cat, pts=int(m.group(3)), flag=flag, path=m.group(2)))
    assert rows, 'no challenges parsed from README.md'
    return rows

# ---------------------------------------------------------------- md -> latex
md = MarkdownIt('commonmark').enable('table').enable('strikethrough')

MATHSTORE = {}
PH_RE = re.compile(r'ZZM(\d+)QZ')

def unph(s):
    return PH_RE.sub(lambda m: MATHSTORE[m.group(0)][1], s)

def text_with_math(s):
    out, pos = [], 0
    for m in PH_RE.finditer(s):
        out.append(esc_text(s[pos:m.start()]))
        kind, src = MATHSTORE[m.group(0)]
        if kind == 'D':
            out.append('\\[%s\\]' % src.strip()[2:-2])
        else:
            out.append('\\(%s\\)' % src[1:-1])
        pos = m.end()
    out.append(esc_text(s[pos:]))
    return ''.join(out)

def extract_math(src):
    """Replace $$..$$ / $..$ inside '## Mathematics' sections by placeholders (outside code)."""
    lines = src.split('\n')
    out, inmath, infence = [], False, False
    buf = []
    def flush():
        txt = '\n'.join(buf)
        def rep(m, kind):
            key = 'ZZM%dQZ' % len(MATHSTORE)
            MATHSTORE[key] = (kind, m.group(0))
            return key
        parts = re.split(r'(`[^`\n]*`)', txt)
        for k in range(0, len(parts), 2):
            p = re.sub(r'\$\$.+?\$\$', lambda m: rep(m, 'D'), parts[k], flags=re.S)
            p = re.sub(r'(?<![\\$])\$(?!\s)([^$\n]+?)(?<!\s)\$(?!\d)', lambda m: rep(m, 'I'), p)
            parts[k] = p
        out.append(''.join(parts)); buf.clear()
    for line in lines:
        if line.startswith('## ') and not infence:
            if buf: flush()
            inmath = line[3:].strip().lower() == 'mathematics'
            out.append(line); continue
        if line.lstrip().startswith(('```', '~~~')):
            if buf: flush()
            infence = not infence
            out.append(line); continue
        if inmath and not infence:
            buf.append(line)
        else:
            out.append(line)
    if buf: flush()
    return '\n'.join(out)

def render_inline(children):
    out = []
    for t in children or []:
        ty = t.type
        if ty == 'text':
            out.append(text_with_math(t.content))
        elif ty == 'code_inline':
            out.append('\\icode{%s}' % esc_break(unph(t.content)))
        elif ty == 'strong_open': out.append('\\textbf{')
        elif ty == 'strong_close': out.append('}')
        elif ty == 'em_open': out.append('\\emph{')
        elif ty == 'em_close': out.append('}')
        elif ty == 's_open': out.append('\\sout{')
        elif ty == 's_close': out.append('}')
        elif ty == 'link_open':
            href = t.attrGet('href') or ''
            if re.match(r'https?://', href):
                out.append('\\href{%s}{' % href.replace('\\', '/').replace('%', '\\%').replace('#', '\\#'))
            else:
                out.append('{')
        elif ty == 'link_close': out.append('}')
        elif ty == 'softbreak': out.append(' ')
        elif ty == 'hardbreak': out.append('\\\\\n')
        elif ty == 'html_inline': out.append(esc_text(t.content))
        elif ty == 'image': out.append('[image: %s]' % esc_text(t.content))
        else:
            out.append(esc_text(t.content))
    return ''.join(out)

def code_block(content, lang, repo_dir):
    content = unph(content)
    content = content.expandtabs(4).rstrip('\n')
    lines = content.split('\n')
    note = ''
    if len(lines) > MAXLINES:
        more = len(lines) - KEEPLINES
        lines = lines[:KEEPLINES]
        note = ('\\truncnote{Listing truncated: %d more lines; full code in the repository at %s/}'
                % (more, esc_break(repo_dir)))
    body = '\n'.join(l.replace('\\end{Verbatim}', '\\end {Verbatim}') for l in lines)
    label = esc(lang) if lang else 'text'
    return ('\\begin{codebox}{%s}\n\\begin{Verbatim}\n%s\n\\end{Verbatim}\n\\end{codebox}\n%s\n'
            % (label, body, note))

def render_tokens(tokens, repo_dir):
    """Return list of (h2_heading_or_None, latex) chunks."""
    chunks = [[None, []]]
    i = 0
    list_stack = []
    table = None
    while i < len(tokens):
        t = tokens[i]
        ty = t.type
        emit = chunks[-1][1].append
        if ty == 'heading_open':
            level = int(t.tag[1])
            text_tok = tokens[i + 1]
            plain = text_tok.content
            if level == 1:
                i += 3; continue
            if level == 2:
                chunks.append([plain, []])
                emit = chunks[-1][1].append
                emit('\\chsec{%s}\n' % render_inline(text_tok.children))
            else:
                emit('\\chsubsec{%s}\n' % render_inline(text_tok.children))
            i += 3; continue
        if ty == 'paragraph_open':
            inl = tokens[i + 1]
            txt = render_inline(inl.children)
            if table is None:
                emit(txt + ('\n' if list_stack else '\n\n'))
            i += 3; continue
        if ty == 'bullet_list_open':
            list_stack.append('itemize'); emit('\\begin{itemize}\n')
        elif ty == 'ordered_list_open':
            list_stack.append('enumerate')
            start = t.attrGet('start')
            emit('\\begin{enumerate}%s\n' % ('[start=%s]' % start if start else ''))
        elif ty in ('bullet_list_close', 'ordered_list_close'):
            emit('\\end{%s}\n' % list_stack.pop())
        elif ty == 'list_item_open':
            emit('\\item ')
        elif ty in ('fence', 'code_block'):
            lang = (t.info or '').strip().split(' ')[0] if ty == 'fence' else ''
            emit(code_block(t.content, lang, repo_dir))
        elif ty == 'blockquote_open':
            emit('\\begin{quotebox}\n')
        elif ty == 'blockquote_close':
            emit('\\end{quotebox}\n')
        elif ty == 'hr':
            emit('\\par\\noindent{\\color{black!25}\\rule{\\linewidth}{0.4pt}}\\par\n')
        elif ty == 'html_block':
            emit(code_block(t.content, 'html', repo_dir))
        elif ty == 'table_open':
            table = {'rows': [], 'cur': None}
        elif ty == 'tr_open':
            table['cur'] = []
        elif ty in ('th_open', 'td_open'):
            inl = tokens[i + 1]
            table['cur'].append((ty == 'th_open', render_inline(inl.children)))
            i += 3; continue
        elif ty == 'tr_close':
            table['rows'].append(table['cur'])
        elif ty == 'table_close':
            emit(render_table(table['rows']))
            table = None
        i += 1
    return chunks

def render_table(rows):
    n = max(len(r) for r in rows)
    w = '\\dimexpr(\\linewidth-%d\\tabcolsep)/%d\\relax' % (2 * n, n)
    spec = '|'.join(['>{\\raggedright\\arraybackslash\\small}p{%s}' % w] * n)
    out = ['{\\renewcommand{\\arraystretch}{1.25}\\setlength{\\LTpre}{4pt}\\setlength{\\LTpost}{6pt}',
           '\\begin{longtable}{%s}' % spec]
    head = rows[0]
    hl = ' & '.join('\\textcolor{white}{\\textbf{%s}}' % c for _, c in head) + ' \\\\'
    out.append('\\rowcolor{accent}' + hl + '\n\\endfirsthead')
    out.append('\\rowcolor{accent}' + hl + '\n\\endhead')
    for k, r in enumerate(rows[1:]):
        cells = [c for _, c in r] + [''] * (n - len(r))
        out.append(('\\rowcolor{accent!7}' if k % 2 else '') + ' & '.join(cells) + ' \\\\')
    out.append('\\end{longtable}}\n')
    return '\n'.join(out)

# ---------------------------------------------------------------- per challenge
def challenge_tex(row):
    rd = os.path.join(ROOT, row['path'])
    src = open(os.path.join(rd, 'README.md'), encoding='utf-8').read()
    tokens = md.parse(extract_math(src))
    # drop the duplicated "**Category:** ... **Points:**" paragraph
    for k, t in enumerate(tokens):
        if t.type == 'inline' and re.search(r'Category:\*\*|\*\*Category', t.content) and k < 12:
            del tokens[k - 1:k + 2]
            break
    chunks = render_tokens(tokens, row['path'])
    slug = os.path.basename(row['path'])
    mathf = os.path.join(MATHDIR, slug + '.tex')
    mathtex = None
    if os.path.exists(mathf):
        mathtex = '\\begin{mathbox}\n%s\n\\end{mathbox}\n' % open(mathf, encoding='utf-8').read()
    body = []
    flag_chunk_found = False
    inserted = False
    approach_idx = None
    for idx, (h, _) in enumerate(chunks):
        if h and re.search(r'approach', h, re.I) and approach_idx is None:
            approach_idx = idx
    for idx, (h, parts) in enumerate(chunks):
        if h and h.strip().lower() == 'flag':
            flag_chunk_found = True
            continue
        if h and h.strip().lower() == 'mathematics':
            if mathtex:
                continue  # supplement file replaces the README maths
            body.append('\\begin{mathbox}\n%s\n\\end{mathbox}\n' % ''.join(parts[1:]))
            continue
        body.extend(parts)
        if mathtex and idx == approach_idx:
            body.append(mathtex); inserted = True
    if mathtex and not inserted:
        body.append(mathtex)
    flag = row['flag']
    if flag.strip('() ').lower() == 'not recorded':
        flagtex = '(not recorded)'
    else:
        flagtex = '\\ttfamily ' + esc_break(flag)
    head = ('\\challenge{%s}{%s}{%d}\n' % (esc(row['name']), esc(row['cat']), row['pts']))
    return head + ''.join(body) + '\\flagbox{%s}\n\\clearpage\n' % flagtex

# ---------------------------------------------------------------- document
PREAMBLE = r'''\documentclass[10pt,a4paper]{article}
\usepackage[a4paper,margin=2.1cm,headheight=14pt]{geometry}
\usepackage{fontspec}
\setmainfont{Noto Serif}
\setsansfont{Noto Sans}
\setmonofont{Noto Sans Mono}[Scale=0.86]
\newfontfamily\mathfb{Noto Sans Math}
\newfontfamily\symfb{Noto Sans Symbols 2}
\newfontfamily\emojifb{Noto Sans Symbols 2}
\newcommand{\fb}[1]{{\mathfb #1}}
\newcommand{\fbemoji}[1]{[lock]}
\usepackage{amsmath,amssymb}
\usepackage[table]{xcolor}
\usepackage{longtable,array,booktabs}
\usepackage[normalem]{ulem}
\usepackage{enumitem}
\setlist{itemsep=2pt,topsep=3pt}
\usepackage{fvextra}
\fvset{breaklines=true,breakanywhere=true,fontsize=\footnotesize,breaksymbolleft={\tiny\textcolor{black!40}{$\hookrightarrow$}}}
\usepackage[most]{tcolorbox}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{needspace}
\usepackage{tocloft}
\usepackage[hidelinks,bookmarksnumbered,bookmarksopen]{hyperref}
\hypersetup{colorlinks=true,linkcolor=black!80,urlcolor=blue!60!black,pdftitle={BYPASS CTF Write-ups},pdfauthor={Jemin Morabiya (jemin-023)}}
\usepackage{bookmark}
\emergencystretch=4em
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}
\definecolor{accent}{HTML}{34495E}
\definecolor{ink}{HTML}{1B2631}
\definecolor{flaggreen}{HTML}{1E8449}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small\sffamily\textcolor{accent}{BYPASS CTF Write-ups}}
\fancyhead[R]{\small\sffamily\textcolor{black!60}{\leftmark}}
\fancyfoot[C]{\small\sffamily\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\headrule}{\color{accent}\hrule width\headwidth height\headrulewidth}
\titleformat{\section}{\sffamily\Large\bfseries\color{accent}}{}{0pt}{}
\titleformat{\subsection}{\sffamily\large\bfseries\color{accent}}{}{0pt}{}
\setcounter{secnumdepth}{0}
\setcounter{tocdepth}{2}
\newcommand{\icode}[1]{{\ttfamily\setlength{\fboxsep}{1pt}\colorbox{black!6}{\strut #1}}}
\renewcommand{\icode}[1]{\texttt{\textcolor{accent!70!black}{#1}}}
\newcommand{\chsec}[1]{\par\needspace{6\baselineskip}\vspace{6pt}{\sffamily\bfseries\large\textcolor{accent}{#1}}\par\nopagebreak\vspace{-2pt}{\color{accent!40}\rule{\linewidth}{0.6pt}}\par\nopagebreak}
\newcommand{\chsubsec}[1]{\par\needspace{4\baselineskip}\vspace{3pt}{\sffamily\bfseries\textcolor{accent!80!black}{#1}}\par\nopagebreak}
\newtcolorbox{codebox}[1]{enhanced,breakable,colback=black!3,colframe=accent!60,boxrule=0.5pt,arc=2pt,left=4pt,right=4pt,top=2pt,bottom=2pt,
  fonttitle=\sffamily\scriptsize\bfseries,coltitle=white,colbacktitle=accent!75,title={#1},attach boxed title to top right={yshift=-2mm,xshift=-3mm},boxed title style={arc=1pt,boxrule=0pt}}
\newtcolorbox{quotebox}{enhanced,breakable,colback=accent!5,colframe=accent!5,borderline west={2.5pt}{0pt}{accent},sharp corners,boxrule=0pt,left=8pt}
\newtcolorbox{mathbox}{enhanced,breakable,colback=blue!3,colframe=blue!50!black,boxrule=0.6pt,arc=3pt,title={\sffamily\bfseries Mathematics},fonttitle=\sffamily\bfseries,colbacktitle=blue!50!black}
\newcommand{\truncnote}[1]{\begin{tcolorbox}[enhanced,colback=orange!10,colframe=orange!70!black,boxrule=0.5pt,arc=2pt,left=4pt,top=2pt,bottom=2pt]\small\sffamily\textbf{Note:} #1\end{tcolorbox}}
\newcommand{\flagbox}[1]{\par\vspace{6pt}\begin{tcolorbox}[enhanced,colback=flaggreen!8,colframe=flaggreen,boxrule=0.9pt,arc=3pt,left=6pt,right=6pt,
  title={\sffamily\bfseries\faFlag\ Flag},fonttitle=\sffamily\bfseries,colbacktitle=flaggreen]\raggedright\large #1\end{tcolorbox}}
\newcommand{\faFlag}{\(\blacktriangleright\)}
\newcommand{\challenge}[3]{\phantomsection\addcontentsline{toc}{subsection}{#1 \textcolor{black!50}{(#3)}}\markboth{#2}{#2}
\begin{tcolorbox}[enhanced,colback=accent,colframe=accent,arc=3pt,boxrule=0pt,left=8pt,right=8pt,top=6pt,bottom=6pt]
{\color{white}\sffamily{\LARGE\bfseries #1}\par\vspace{3pt}{\normalsize #2 \hfill \colorbox{white}{\textcolor{accent}{\bfseries\,#3 points\,}}}}
\end{tcolorbox}\vspace{2pt}}
\newcommand{\catpart}[2]{\clearpage\definecolor{accent}{HTML}{#2}\phantomsection\addcontentsline{toc}{section}{#1}\markboth{#1}{#1}
\thispagestyle{empty}\vspace*{5cm}\begin{tcolorbox}[enhanced,colback=accent,colframe=accent,arc=4pt,boxrule=0pt,top=18pt,bottom=18pt]
\centering{\color{white}\sffamily\Huge\bfseries #1}\end{tcolorbox}\clearpage}
\renewcommand{\cftsecfont}{\sffamily\bfseries}
\renewcommand{\cftsubsecfont}{\small}
\renewcommand{\cftsubsecpagefont}{\small}
\setlength{\cftbeforesecskip}{6pt}
\begin{document}
'''

def main():
    rows = parse_index()
    cats = OrderedDict()
    for r in rows:
        cats.setdefault(r['cat'], []).append(r)
    T = [PREAMBLE]
    # cover
    T.append(r'''\begin{titlepage}\newgeometry{margin=0pt}\pagecolor{ink}\color{white}
\vspace*{6cm}\begin{center}{\sffamily\fontsize{46}{52}\selectfont\bfseries BYPASS CTF}\par\vspace{0.6cm}
{\sffamily\LARGE Challenge Write-ups}\par\vspace{1.2cm}
{\color{white!70!ink}\rule{0.55\paperwidth}{1pt}}\par\vspace{1.2cm}
{\sffamily\Large %d challenges \quad\textbullet\quad %d points}\par\vspace{0.5cm}
{\sffamily\large ''' % (len(rows), sum(r['pts'] for r in rows)))
    T.append(' \\enspace '.join('\\colorbox[HTML]{%s}{\\strut\\,%s\\,}' % (CATCOL.get(c, '555555'), esc(c)) for c in cats))
    T.append(r'''}\par\vfill
{\sffamily\Large Jemin Morabiya (jemin-023)}\par\vspace{2.5cm}\end{center}
\end{titlepage}\restoregeometry\nopagecolor\color{black}
''')
    # overview
    T.append('\\section*{Overview}\\addcontentsline{toc}{section}{Overview}\\markboth{Overview}{Overview}\n')
    T.append('This document collects the write-ups for all %d challenges solved at BYPASS CTF, for a total of %d points. '
             'Each challenge section is generated directly from the write-up in the repository (\\texttt{<category>/\\hspace{0pt}<slug>/\\hspace{0pt}README.md}); '
             'long source listings are truncated in print with a visible note and are kept in full in the repository.\n\n'
             % (len(rows), sum(r['pts'] for r in rows)))
    T.append('\\begin{center}\\begin{tabular}{>{\\sffamily}l r r}\\toprule\\textbf{Category} & \\textbf{Solved} & \\textbf{Points}\\\\\\midrule\n')
    for c, rs in cats.items():
        T.append('\\textcolor[HTML]{%s}{\\rule{8pt}{8pt}}\\ %s & %d & %d\\\\\n' % (CATCOL.get(c, '555555'), esc(c), len(rs), sum(r['pts'] for r in rs)))
    T.append('\\midrule\\textbf{Total} & \\textbf{%d} & \\textbf{%d}\\\\\\bottomrule\\end{tabular}\\end{center}\n' % (len(rows), sum(r['pts'] for r in rows)))
    T.append('\\clearpage\\tableofcontents\\clearpage\n')
    # flag summary
    T.append('\\section*{Flag Summary}\\addcontentsline{toc}{section}{Flag Summary}\\markboth{Flag Summary}{Flag Summary}\n')
    T.append('{\\small\\renewcommand{\\arraystretch}{1.25}\\begin{longtable}{>{\\raggedright\\arraybackslash}p{4.2cm} r >{\\raggedright\\arraybackslash\\ttfamily}p{10.2cm}}\n'
             '\\toprule\\textbf{Challenge} & \\textbf{Pts} & \\textrm{\\textbf{Flag}}\\\\\\midrule\\endhead\n')
    for c, rs in cats.items():
        T.append('\\multicolumn{3}{l}{\\cellcolor[HTML]{%s}\\textcolor{white}{\\sffamily\\bfseries %s}}\\\\\n' % (CATCOL.get(c, '555555'), esc(c)))
        for r in rs:
            T.append('%s & %d & %s\\\\\n' % (esc(r['name']), r['pts'], esc_break(r['flag'])))
    T.append('\\bottomrule\\end{longtable}}\n')
    T.append(r'''\clearpage\thispagestyle{empty}\markboth{}{}\vspace*{0.1cm}
\begin{center}
\includegraphics[height=4.6cm]{img/statue.jpg}\par\vspace{0.1cm}
{\sffamily\small\itshape\color{black!60} me at stage 54 of 55 (yes, this guy was a challenge: What Silence Conceals)}\par\vspace{0.5cm}
{\sffamily\fontsize{40}{46}\selectfont\bfseries\color{accent} LARP BEGINS HERE}\par\vspace{0.3cm}
{\sffamily\large\color{black!60} please put on your hoodie and open a green-on-black terminal}\par\vspace{1cm}
\begin{minipage}[c]{0.19\linewidth}\centering\includegraphics[width=\linewidth]{img/tank_l.png}\end{minipage}\hfill\begin{minipage}[c]{0.58\linewidth}
\begin{tcolorbox}[enhanced,width=\linewidth,colback=black!90,colframe=black,arc=3pt,halign=left,fontupper=\ttfamily\color{green!75!white}]
\$ whoami\\ definitely\_a\_hacker\\[4pt]
\$ sudo solve --all-challenges\\ {}[sudo] password for definitely\_a\_hacker: hunter2\\ I'm in.
\end{tcolorbox}
\end{minipage}\hfill\begin{minipage}[c]{0.19\linewidth}\centering\includegraphics[width=\linewidth]{img/tank_r.png}\end{minipage}\par\vspace{0.6cm}
\begin{minipage}[c]{0.19\linewidth}\centering\includegraphics[width=\linewidth]{img/tank_l.png}\end{minipage}\hfill\begin{minipage}[c]{0.58\linewidth}
\begin{tcolorbox}[enhanced,width=\linewidth,colback=yellow!12,colframe=orange!80!black,arc=3pt,fonttitle=\sffamily\bfseries,title={The five stages of a CTF},halign=left]
\sffamily 1. ``This one looks easy.''\\ 2. \texttt{strings file | grep CTF}\\ 3. Rot13. Base64. Rot13 again, just in case.\\ 4. ``The challenge is broken.''\\ 5. ``Oh. It was in the description.''
\end{tcolorbox}
\end{minipage}\hfill\begin{minipage}[c]{0.19\linewidth}\centering\includegraphics[width=\linewidth]{img/tank_r.png}\end{minipage}\par\vspace{0.6cm}
\begin{tcolorbox}[enhanced,width=0.86\linewidth,colback=blue!4,colframe=blue!50!black,arc=3pt,halign=center]
\sffamily Nobody:\\ Absolutely nobody:\\ The challenge authors: {\bfseries ``what if it was 61 sealed stages''}
\end{tcolorbox}\vspace{1cm}
{\sffamily\fontsize{26}{32}\selectfont\bfseries\color{flaggreen} Source: Trust me bro}\par\vspace{0.2cm}
{\sffamily\small\color{black!55} (and the 82 write-ups that follow)}
\end{center}
''')
    for c, rs in cats.items():
        T.append('\\catpart{%s}{%s}\n' % (esc(c), CATCOL.get(c, '555555')))
        for r in rs:
            T.append(challenge_tex(r))
    T.append('\\end{document}\n')
    tex = os.path.join(OUT, 'main.tex')
    open(tex, 'w', encoding='utf-8').write(''.join(T))
    if '--no-compile' in sys.argv:
        return
    res = subprocess.run(['tectonic', '--keep-logs', '-o', OUT, tex], cwd=OUT)
    if res.returncode == 0:
        os.replace(os.path.join(OUT, 'main.pdf'), os.path.join(OUT, 'BYPASS_CTF_Writeup.pdf'))
    sys.exit(res.returncode)

if __name__ == '__main__':
    main()
