#!/usr/bin/env python3
"""
Ponytail CLI — view instructions, list skills, check config.

Usage:
    ponytail [mode]          Show instructions for the given mode (or default)
    ponytail --list          List available skills
    ponytail --config        Show current config path and default mode
    ponytail --set <mode>    Write the default mode to config
    ponytail --help          Show this help
"""

import argparse
import io
import sys

from .config import (
    DEFAULT_MODE,
    RUNTIME_MODES,
    VALID_MODES,
    get_config_dir,
    get_config_path,
    get_default_mode,
    write_default_mode,
)
from .instructions import build_instructions
from .skills import list_skills


def main(argv=None):
    """CLI entry point."""
    if argv is None:
        argv = sys.argv[1:]

    parser = argparse.ArgumentParser(
        description="Ponytail — lazy senior dev mode for AI agents",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Modes: lite, full (default), ultra, off\n\n"
            "Examples:\n"
            "  ponytail           Show instructions for the default mode\n"
            "  ponytail ultra     Show ultra-mode instructions\n"
            "  ponytail --list    List available skills\n"
            "  ponytail --config  Show config\n"
            "  ponytail --set lite  Set default mode to lite\n"
        ),
    )
    parser.add_argument(
        "mode", nargs="?", default=None,
        help=f"Mode: {', '.join(RUNTIME_MODES)} (default: from config or {DEFAULT_MODE})"
    )
    parser.add_argument(
        "--list", action="store_true", help="List available skills"
    )
    parser.add_argument(
        "--config", action="store_true", help="Show config path and default mode"
    )
    parser.add_argument(
        "--set", metavar="MODE", default=None,
        help=f"Set the default mode ({', '.join(VALID_MODES)})"
    )
    parser.add_argument(
        "--version", action="store_true", help="Show version"
    )

    args = parser.parse_args(argv)

    if args.version:
        from . import __version__
        print(f"ponytail {__version__}")
        return 0

    if args.config:
        print(f"Config dir:  {get_config_dir()}")
        print(f"Config file: {get_config_path()}")
        print(f"Default mode: {get_default_mode()}")
        return 0

    if args.set:
        result = write_default_mode(args.set)
        if result:
            print(f"Default mode set to: {result}")
        else:
            print(f"Invalid mode: {args.set}. Valid modes: {', '.join(VALID_MODES)}")
            return 1
        return 0

    if args.list:
        skills = list_skills()
        if skills:
            print("Available skills:")
            for s in skills:
                print(f"  - {s}")
        else:
            print("No skills found.")
        return 0

    # Print instructions for the given or default mode
    mode = args.mode or get_default_mode()
    instructions = build_instructions(mode)
    # Encode/decode for console compatibility (especially Windows GBK)
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfigure):
        try:
            reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    print(instructions)
    return 0


if __name__ == "__main__":
    sys.exit(main())