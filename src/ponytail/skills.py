#!/usr/bin/env python3
"""
Ponytail skill definitions — the `ponytail:` comment convention and helpers
for working with skills and skill directories.
"""

from pathlib import Path

# Base path to the skills directory (package is in src/, project root is 3 levels up)
SKILLS_DIR = Path(__file__).resolve().parent.parent.parent / "skills"


def get_skill_path(name):
    """Get the path to a skill directory."""
    return SKILLS_DIR / name


def get_skill_content(name):
    """Read the SKILL.md content for a named skill.

    Returns the full text of the skill, or None if not found.
    """
    skill_path = get_skill_path(name) / "SKILL.md"
    try:
        with open(skill_path, encoding="utf-8") as f:
            return f.read()
    except (FileNotFoundError, OSError):
        return None


def list_skills():
    """List all available skill names."""
    if not SKILLS_DIR.exists():
        return []
    return sorted(
        d.name for d in SKILLS_DIR.iterdir()
        if d.is_dir() and (d / "SKILL.md").exists()
    )


# Comment prefixes that mark a ponytail shortcut
# In Python: `# ponytail: ceiling, upgrade_path`
# In JS/TS:  `// ponytail: ceiling, upgrade_path`
PONYTAIL_COMMENT_PATTERNS = [
    r'#\s*ponytail:\s*(.*)',     # Python
    r'//\s*ponytail:\s*(.*)',    # JS/TS/Go
    r'--\s*ponytail:\s*(.*)',    # SQL/Lua
    r'<!--\s*ponytail:\s*(.*?)\s*-->',  # HTML/XML
    r'/\*\s*ponytail:\s*(.*?)\s*\*/',  # Block comments
]