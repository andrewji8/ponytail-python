#!/usr/bin/env python3
"""
ponytail — shared configuration resolver.

Resolution order for default mode:
  1. PONYTAIL_DEFAULT_MODE environment variable
  2. Config file defaultMode field:
     - $XDG_CONFIG_HOME/ponytail/config.json (any platform, if set)
     - ~/.config/ponytail/config.json (macOS / Linux fallback)
     - %APPDATA%\\ponytail\\config.json (Windows fallback)
  3. 'full'
"""

import json
import os
import platform
import sys
from pathlib import Path

# The default mode when nothing is configured
DEFAULT_MODE = "full"

# All valid modes including special ones
VALID_MODES = ["off", "lite", "full", "ultra", "review"]

# Runtime intensity modes (subset of VALID_MODES)
RUNTIME_MODES = ["off", "lite", "full", "ultra"]


def normalize_mode(mode):
    """Normalize a mode string to one of the runtime modes, or None."""
    if not isinstance(mode, str):
        return None
    normalized = mode.strip().lower()
    return normalized if normalized in RUNTIME_MODES else None


def normalize_config_mode(mode):
    """Normalize a mode string to any valid mode, or None."""
    if not isinstance(mode, str):
        return None
    normalized = mode.strip().lower()
    return normalized if normalized in VALID_MODES else None


def normalize_persisted_mode(mode):
    """Try runtime modes first, then config modes."""
    return normalize_mode(mode) or normalize_config_mode(mode)


def is_deactivation_command(text):
    """Check if text is a ponytail deactivation command.

    'stop ponytail' / 'normal mode' turn ponytail off, but only as a
    standalone command. Matching the phrase anywhere in the message would
    turn it off mid-task for ordinary requests.
    """
    if not isinstance(text, str):
        return False
    t = text.strip().lower().rstrip(".!?\s")
    return t in ("stop ponytail", "normal mode")


def get_config_dir():
    """Get the ponytail config directory for the current platform."""
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg) / "ponytail"
    if platform.system() == "Windows":
        appdata = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(appdata) / "ponytail"
    return Path.home() / ".config" / "ponytail"


def get_config_path():
    """Get the full path to the ponytail config file."""
    return get_config_dir() / "config.json"


def get_claude_dir():
    """Get the Claude Code config directory."""
    override = os.environ.get("CLAUDE_CONFIG_DIR")
    if override:
        return Path(override)
    return Path.home() / ".claude"


def get_default_mode():
    """Resolve the default mode.

    Priority:
      1. PONYTAIL_DEFAULT_MODE environment variable
      2. Config file defaultMode field
      3. 'full'
    """
    # 1. Environment variable (highest priority)
    env_mode = os.environ.get("PONYTAIL_DEFAULT_MODE", "").strip().lower()
    if env_mode in VALID_MODES:
        return env_mode

    # 2. Config file
    config_path = get_config_path()
    try:
        with open(config_path, encoding="utf-8") as f:
            config = json.load(f)
        if isinstance(config, dict):
            cfg_mode = config.get("defaultMode", "").strip().lower()
            if cfg_mode in VALID_MODES:
                return cfg_mode
    except (FileNotFoundError, json.JSONDecodeError):
        pass

    # 3. Default
    return DEFAULT_MODE


def write_default_mode(mode):
    """Write the default mode to the config file. Returns the mode on success, None on failure."""
    normalized = normalize_config_mode(mode)
    if not normalized:
        return None

    config_path = get_config_path()
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump({"defaultMode": normalized}, f, indent=2)
    return normalized