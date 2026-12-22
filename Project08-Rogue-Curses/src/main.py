#!/usr/bin/env python3
"""Rogue - entry point. Run it with: python3 main.py"""

import curses
import sys

from presentation.app import main

if __name__ == "__main__":
    if sys.version_info < (3, 10):
        sys.exit("python 3.10+ is required")
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
