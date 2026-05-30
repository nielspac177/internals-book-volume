# Conventions — the house style every volume follows

This file is the style contract shared by all series in the Neuroimaging Internals book
program. The SKILL.md tells you *when* to read it; this is the *what*. The goal of every
volume is the same: a beginner who has read the earlier volumes can follow a real
codebase line by line, learning the programming language as it appears, and could open
the actual source file and read along because the margin line numbers are real.

## The accuracy bar (non-negotiable)

This is the whole point of the series, so it overrides every stylistic preference:

- **Every code listing is copied verbatim from the local clone.** Never paraphrase,
  reformat, "clean up", or invent code. Read the real file and reproduce the exact bytes.
- **`firstnumber` matches the real line number.** Use
  `\begin{lstlisting}[firstnumber=N]` where `N` is the actual first line of the excerpt
  in the file. Confirm `N` with a `grep -n` / numbered read of the clone — do not
  estimate. When prose cites "line 10932", that number must be the real one.
- **Quote contiguous, real ranges.** If you skip lines, either show the gap honestly
  (`...` on its own line, as the source does) or start a new listing block with the
  correct `firstnumber`. Never stitch non-adjacent lines into one block as if contiguous.
- If you cannot find or verify a line, say so and pick a different exemplar — do not
  fabricate. A wrong line number is worse than a missing one; it destroys the reader's
  trust the moment they open the file.

## Length standard

Each volume is a substantial **~30–40 page A4 PDF** (the program-wide standard since
AFNI Vol 6). That depth comes from *teaching*, not padding: more verbatim excerpts walked
line by line, comparison tables, worked byte-level/data examples, and exercises. If a
draft is coming out short, the fix is more real code explained more carefully — not more
adjectives. If a topic genuinely overflows ~40 pp, it is a signal to split it into two
volumes (update SERIES.md accordingly) rather than to compress.

## Cadence

**One complete volume per turn.** A "turn" produces a single finished, compiled volume:
scaffold (if new series) → write all chapters → grep the pitfalls → build twice → flip the
status. Don't start a second volume in the same turn.

## The chapter arc

Volumes follow this pedagogical spine. Chapter files live in `chapters/` and are numbered
so the `\input` order in `main.tex` is obvious (`00_preface`, `01_orientation`, ...,
`NN_appendices`). Adapt the middle to the topic, but keep the shape: orient, teach the
language, show the structure, then the line-by-line walkthrough, then how it connects, then
appendices.

1. **`00_preface`** — "where the last volume left off." A `\chapter*` (unnumbered, added to
   the ToC). Recaps the load-bearing ideas from prior volumes, states what *this* volume
   opens up, and names the real source files it will study. Ends by handing the reader into
   Chapter 1.
2. **Orientation** — the high-level picture: what this subsystem/tool does, where it sits in
   the codebase, what a user runs, what goes in and comes out. Map before territory.
3. **New language concepts** — the language features this volume introduces, taught from
   scratch the first time they appear (e.g. for C: structs, `malloc`, function pointers).
   Use `concept` boxes; assume only what earlier volumes established.
4. **The data structure — in memory *and* on disk** — the central struct/class/object: its
   fields, how it is laid out in memory (bytes, pointers, ownership), and its on-disk or
   serialized form when relevant. This is the backbone the walkthrough hangs on.
5. **Line-by-line walkthrough of the exemplar** — the heart of the volume, usually several
   chapters. Walk the chosen representative function/program top to bottom: signature →
   locals → each meaningful block, with a verbatim listing then prose that explains it
   line by line ("**Line N** — ..."). This is where the page count comes from.
6. **Call graph / data flow** — zoom back out: who calls the exemplar, what it calls, and
   how data moves through (often a TikZ diagram). Connects the dissected function to the
   rest of the program.
7. **`NN_appendices`** — the closing chapter, typically:
   - **Glossary additions** — terms introduced this volume (earlier glossaries still apply).
   - **"Read any sibling yourself"** — the transferable method: how to walk an analogous
     file/tool in the same family without hand-holding. This is what makes the series
     *teach* rather than just *describe*.
   - **Hands-on** — a concrete exercise on real data or the real bytes (a `tryit`).
   - **Roadmap** — where this volume sits: Done / Next / Then, pointing at SERIES.md.
   - A short closing `takeaway` and an "End of Volume N" line.

## Prose style

- Flowing explanatory prose with scientific-writing rigor — not bullet-point notes.
- Heavy, patient beginner teaching of the language, including low-level detail (bytes,
  memory, pointers, byte order) where it illuminates what the code is doing.
- Introduce a term the first time it appears; don't assume jargon. Earlier volumes are
  fair to reference by number ("Volume 1, Chapter 4").
- `\code{...}` for inline identifiers/types, `\fn{...}` for function names.

## Callout boxes — what each one means

Use these throughout (they are defined in `common/preamble.tex`). They break up the prose
and signal *why* a passage matters. Reach for them often, but only with real content.

| Box | Title rendered | Use it for |
|-----|----------------|-----------|
| `concept` | "<Language> Concept: <topic>" | A language feature taught from scratch — pointers, templates, decorators, closures. Takes an argument: `\begin{concept}[malloc]`. |
| `jargon` | "Jargon: <term>" | A neuroimaging / domain term the reader may not know — voxel, RAS, endianness, k-space. Takes an argument. |
| `gotcha` | "✗ Gotcha" | A bug, weak spot, fidelity gap, or improvement target in the real code — the things that make the reader an *improver*, not just a user. Often the most valuable box. |
| `tryit` | "☞ Try it yourself" | A hands-on action: run a command, dump bytes, grep a sibling file. |
| `takeaway` | "Key idea" | The one durable idea of a section/chapter, stated plainly. |

## Series-specific knobs

- **Listings language**: `common/preamble.tex` sets `language=` once for the whole series
  (C, C++, Python, Matlab, R, bash, ...). For a language `listings` doesn't ship (e.g.
  TypeScript, GLSL for niivue), replace that line with a custom `\lstdefinelanguage` block
  and verify it compiles before writing prose.
- **`\serieslabel`**: set once in the preamble; appears in the running header. Each
  volume's `main.tex` sets `\renewcommand{\vollabel}{Vol.~N}`.
- **Type names**: add the series' common types to `morekeywords=[2]{...}` so they color
  consistently (e.g. `MRI,MATRIX` for FreeSurfer; `THD_3dim_dataset` for AFNI).
