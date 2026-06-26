"""
Ponytail — lazy senior dev mode for AI agents.

The best code is the code you never wrote.
"""

__version__ = "0.1.0"

from .config import (
    DEFAULT_MODE,
    RUNTIME_MODES,
    VALID_MODES,
    get_default_mode,
    normalize_mode,
)
from .instructions import (
    build_instructions,
    get_ponytail_instructions,
    resolve_mode,
)
from .skills import (
    list_skills,
    get_skill_content,
    get_skill_path,
)

# Convenience aliases matching the JS API
get_instructions = get_ponytail_instructions

__all__ = [
    "get_instructions",
    "get_ponytail_instructions",
    "build_instructions",
    "resolve_mode",
    "normalize_mode",
    "get_default_mode",
    "list_skills",
    "get_skill_content",
    "get_skill_path",
    "DEFAULT_MODE",
    "RUNTIME_MODES",
    "VALID_MODES",
]
