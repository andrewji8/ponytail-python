#!/usr/bin/env python3
"""
Ponytail instruction builder.

Builds the instruction string for a given mode (lite, full, ultra, off, review).
"""

import re
from pathlib import Path

from .config import DEFAULT_MODE, normalize_mode, normalize_persisted_mode

# The three intensity modes the MCP server offers
MODES = ["lite", "full", "ultra"]

# Modes that are "independent" — they define their own behavior rather than
# building on the base ponytail instructions
INDEPENDENT_MODES = {"review"}

# Path to the SKILL.md file (package is in src/, project root is 3 levels up)
SKILL_PATH = Path(__file__).resolve().parent.parent.parent / "skills" / "ponytail" / "SKILL.md"

# Fallback instructions used when SKILL.md cannot be read
_FALLBACK_TEMPLATE = """PONYTAIL MODE ACTIVE — level: {mode}

You are a lazy senior developer. Lazy means efficient, not careless. The best code is the code never written.

## Persistence

ACTIVE EVERY RESPONSE. No drift back to over-building. Still active if unsure. Off only: "stop ponytail" / "normal mode".

Current level: **{mode}**. Switch: `/ponytail lite|full|ultra`.

## The ladder

Before any code, stop at the first rung that holds:
1. Does this need to be built at all? (YAGNI)
2. Does the standard library do this? Use it.
3. Does a native platform feature cover it? Use it.
4. Does an already-installed dependency solve it? Use it.
5. Can this be one line? Make it one line.
6. Only then: write the minimum code that works.

## Rules

No abstractions that were not requested. No avoidable dependencies. No boilerplate nobody asked for. Deletion over addition. Boring over clever. Fewest files possible. Ship the lazy version and question the complex request in the same response — never stall. Between two same-size stdlib options, pick the one correct on edge cases. Mark intentional simplifications with a `ponytail:` comment — a shortcut with a known ceiling names the ceiling and the upgrade path in the comment.

## Output

Code first. Then at most three short lines: what was skipped, when to add it. If the explanation is longer than the code, delete the explanation. Explanation the user explicitly asked for is not debt, give it in full.

## When NOT to be lazy

Never simplify away: input validation at trust boundaries, error handling that prevents data loss, security measures, accessibility basics, the calibration real hardware needs (the platform is never the spec ideal), anything the user explicitly asked to keep. Lazy code without its check is unfinished: non-trivial logic leaves ONE runnable check behind (assert-based demo/self-check or one small test file; no frameworks). Trivial one-liners need no test.

## Boundaries

Ponytail governs what you build, not how you talk. "stop ponytail" or "normal mode": revert. Level persists until changed or session end."""


def _filter_skill_body_for_mode(body, mode):
    """
    Filter the SKILL.md body to only include content relevant to the given mode.

    Only the intensity table rows and worked examples are mode-specific.
    Lines that don't match a mode label are kept verbatim.
    """
    effective_mode = normalize_mode(mode) or DEFAULT_MODE

    # Strip frontmatter
    text = body
    if text.startswith("---"):
        # Find the closing ---
        end = text.find("---", 3)
        if end != -1:
            text = text[end + 3:]

    lines = text.splitlines()
    result = []

    for line in lines:
        # Check for table row with mode label: | **lite** |
        table_match = re.match(r'^\|\s*\*\*(.+?)\*\*\s*\|', line)
        if table_match:
            label_mode = normalize_mode(table_match.group(1).strip())
            if label_mode and label_mode != effective_mode:
                continue

        # Check for example label: - lite: ...
        example_match = re.match(r'^\s*-\s*([^:]+):\s*', line)
        if example_match:
            label_mode = normalize_mode(example_match.group(1).strip())
            if label_mode and label_mode != effective_mode:
                continue

        result.append(line)

    return "\n".join(result)


def get_fallback_instructions(mode):
    """Return the fallback instructions for the given mode."""
    return _FALLBACK_TEMPLATE.format(mode=mode)


def get_ponytail_instructions(mode):
    """Build the full ponytail instructions for the given mode.

    Reads SKILL.md, filters it for the mode, and wraps it with the
    mode header.
    """
    configured_mode = normalize_persisted_mode(mode) or DEFAULT_MODE

    if configured_mode in INDEPENDENT_MODES:
        return f"PONYTAIL MODE ACTIVE — level: {configured_mode}. Behavior defined by /ponytail-{configured_mode} skill."

    effective_mode = normalize_mode(configured_mode) or DEFAULT_MODE

    try:
        if SKILL_PATH.exists():
            with open(SKILL_PATH, encoding="utf-8") as f:
                content = f.read()
            filtered = _filter_skill_body_for_mode(content, effective_mode)
            return f"PONYTAIL MODE ACTIVE — level: {effective_mode}\n\n{filtered}"
        else:
            return get_fallback_instructions(effective_mode)
    except (OSError, IOError):
        return get_fallback_instructions(effective_mode)


def resolve_mode(requested):
    """Resolve a requested mode to a runtime intensity.

    Unknown, empty, or 'off' falls back to the configured default, then to 'full'.
    'off'/'review' are not served here.
    """
    asked = normalize_mode(requested)
    if asked and asked != "off":
        return asked

    from .config import get_default_mode
    fallback = normalize_mode(get_default_mode())
    return fallback if fallback and fallback != "off" else "full"


def build_instructions(requested):
    """Build instructions for a requested mode (resolves mode first)."""
    return get_ponytail_instructions(resolve_mode(requested))