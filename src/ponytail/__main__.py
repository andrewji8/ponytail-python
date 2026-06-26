#!/usr/bin/env python3
"""Allow running ponytail as `python -m ponytail`."""
import sys
from .cli import main

sys.exit(main())