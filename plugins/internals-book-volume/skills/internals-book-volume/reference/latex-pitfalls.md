# LaTeX pitfalls — pre-build checklist

These are the failure modes that have actually broken builds in this book program.
**Grep for each one across the volume's `.tex` files BEFORE running `pdflatex`.** Fixing
them up front is far cheaper than reading a 200-line error log and re-running twice.

Run from inside `volN_topic/`:

```bash
grep -rnE 'PATTERN' main.tex chapters/
```

## The checklist

### 1. Reserved TikZ keys used as node names / labels
`in`, `out`, `at`, `step`, `to`, `edge`, `node`, `grid`, `circle` are TikZ path
keywords. Using them as a node name (`\node (in) ...`) or coordinate makes TikZ try to
parse a path and fail. **Suffix them**: `innode`, `outnode`, `atnode`, `stepbox`, etc.

```bash
grep -nE '\((in|out|at|step|to|edge|node|grid|circle)\)' chapters/*.tex
```

### 2. Unescaped `_ ^ %` inside `\code{}` and prose
Outside listings, `_` and `^` are math/subscript operators and `%` starts a comment.
Inside `\code{...}` and ordinary text they must be `\_`, `\^{}`, `\%`. (Inside a
`lstlisting` block they are fine and must stay verbatim — this rule is for prose only.)

```bash
grep -nE '\\code\{[^}]*[_%^]' chapters/*.tex      # underscores/percent inside \code{}
```

### 3. Math commands inside `\code{}`
`\cdot`, `\text`, `\times`, `\rightarrow`, etc. are math-mode only and error inside the
text-mode `\code{}`. Put the math in real math mode instead: `$a \cdot b$`, or use a
plain glyph. For an arrow inside code prose use `$\rightarrow$` (the preamble's `literate`
rule already renders a literal `→` inside listings).

```bash
grep -nE '\\code\{[^}]*\\(cdot|text|times|rightarrow|le|ge|alpha|beta)' chapters/*.tex
```

### 4. Inline `sin`/`cos` (or other functions) in TikZ `plot coordinates`
`plot coordinates {...}` takes literal numbers, not expressions. `\draw plot
coordinates {(0, sin(0)) ...}` fails. Precompute the points, or use
`plot (\x, {sin(\x r)})` with a `domain=`/`samples=` declaration and the `r` (radians)
suffix — never a bare `sin(\x)` inside a coordinate tuple.

```bash
grep -nE 'plot coordinates.*(sin|cos|tan|exp|ln)\(' chapters/*.tex
```

### 5. Wide figures / tables that overflow the text block
Anything wider than the A4 text block (wide TikZ diagrams, big `tabular`s, long
single-line listings shown as figures) must be wrapped:

```latex
\resizebox{\textwidth}{!}{ ... wide content ... }
```

Visually scan every `tikzpicture` and `tabular` that isn't already inside a `\resizebox`.

### 6. Long `\texttt{}` / file paths in chapter or section headings
A long monospace path in a `\chapter{...}`/`\section{...}` overflows the running header
and the ToC line, and can't line-break. Keep the heading short and put the path on a
small `\emph{}` line directly beneath:

```latex
\section{Reading a volume, line by line}
\emph{\small utils/mriio.cpp · mghRead}
```

```bash
grep -nE '\\(chapter|section|subsection)\{[^}]*\\texttt' chapters/*.tex
```

## After the build

- Open the `.log` and search for `Overfull \hbox` warnings wider than ~15pt — those are
  the lines spilling into the margin; wrap or rebreak them.
- Confirm the page count is in range (~30–40 pp). A volume that came out at 12 pp almost
  always means a chapter failed to `\input` or a listing swallowed the rest of the file
  (an unterminated `\end{lstlisting}`).
- `pdflatex` must run **twice** so the ToC and cross-references resolve.
