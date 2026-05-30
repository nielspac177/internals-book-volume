#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.2.0"]
# ///
"""
MCP server for the "internals-book-volume" workflow.

MCP has no native "skill" primitive, so this server exposes the same content a
Claude Code skill would, mapped onto MCP's primitives:

  • a PROMPT  `internals_book_volume` — the full workflow, optionally parameterized
    by which series to advance; injecting it tells any MCP client how to produce
    one volume.
  • RESOURCES — the design-system template and the reference docs, so the client
    can fetch the actual files (preamble, main.template, conventions, latex-pitfalls,
    and the SKILL.md itself).

Run standalone (stdio):   uv run --script server.py
Self-check (no stdio):    uv run --script server.py --selfcheck
"""
from __future__ import annotations

import sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# The skill lives one level up from this mcp/ directory.
SKILL_DIR = Path(__file__).resolve().parent.parent
SKILL_MD = SKILL_DIR / "SKILL.md"
ASSETS = SKILL_DIR / "assets"
REFERENCE = SKILL_DIR / "reference"

mcp = FastMCP("internals-book-volume")


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"[missing file: {path}]"


def _skill_body() -> str:
    """SKILL.md with its YAML frontmatter stripped (keep just the instructions)."""
    text = _read(SKILL_MD)
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4 :].lstrip("\n")
    return text


# --------------------------------------------------------------------------- #
# Prompt: the workflow
# --------------------------------------------------------------------------- #
@mcp.prompt(title="Write/scaffold the next Internals book volume")
def internals_book_volume(series: str = "") -> str:
    """Return the internals-book-volume workflow, optionally aimed at one series.

    Args:
        series: Which series to advance (e.g. "AFNI", "FreeSurfer", "MRtrix3").
                Leave blank to be guided to pick the next planned volume.
    """
    target = (
        f'The user wants to advance the **{series}** series. '
        if series.strip()
        else "Determine which series to advance (read the program's master index first). "
    )
    return (
        f"{target}Follow this workflow exactly to produce ONE complete volume this turn. "
        "The template files it refers to are available from this same MCP server as "
        "resources (URIs: internals://preamble, internals://main-template, "
        "internals://conventions, internals://latex-pitfalls) — fetch them instead of "
        "re-deriving them.\n\n"
        "----- WORKFLOW -----\n\n"
        f"{_skill_body()}"
    )


# --------------------------------------------------------------------------- #
# Resources: the bundled template + reference files
# --------------------------------------------------------------------------- #
@mcp.resource(
    "internals://preamble",
    title="preamble.tex (shared LaTeX design system)",
    mime_type="text/x-tex",
)
def res_preamble() -> str:
    return _read(ASSETS / "preamble.tex")


@mcp.resource(
    "internals://main-template",
    title="main.template.tex (title page + ToC skeleton)",
    mime_type="text/x-tex",
)
def res_main_template() -> str:
    return _read(ASSETS / "main.template.tex")


@mcp.resource(
    "internals://conventions",
    title="conventions.md (house style, chapter arc, callouts)",
    mime_type="text/markdown",
)
def res_conventions() -> str:
    return _read(REFERENCE / "conventions.md")


@mcp.resource(
    "internals://latex-pitfalls",
    title="latex-pitfalls.md (pre-build grep checklist)",
    mime_type="text/markdown",
)
def res_latex_pitfalls() -> str:
    return _read(REFERENCE / "latex-pitfalls.md")


@mcp.resource(
    "internals://skill",
    title="SKILL.md (full skill definition)",
    mime_type="text/markdown",
)
def res_skill() -> str:
    return _read(SKILL_MD)


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #
def _selfcheck() -> int:
    import asyncio

    async def _run() -> int:
        prompts = await mcp.list_prompts()
        resources = await mcp.list_resources()
        print(f"server name: {mcp.name}")
        print(f"prompts ({len(prompts)}):")
        for p in prompts:
            print(f"  - {p.name}")
        print(f"resources ({len(resources)}):")
        for r in resources:
            print(f"  - {r.uri}  ({r.name})")
        ok = len(prompts) == 1 and len(resources) == 5
        print("SELFCHECK:", "OK" if ok else "UNEXPECTED COUNTS")
        return 0 if ok else 1

    return asyncio.run(_run())


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        raise SystemExit(_selfcheck())
    mcp.run()
