"""Curses color pairs, set up once at boot."""

import curses

NAMES = {
    "red": curses.COLOR_RED,
    "green": curses.COLOR_GREEN,
    "yellow": curses.COLOR_YELLOW,
    "blue": curses.COLOR_BLUE,
    "magenta": curses.COLOR_MAGENTA,
    "cyan": curses.COLOR_CYAN,
    "white": curses.COLOR_WHITE,
}

PAIRS = {}
_ready = False


def init():
    global _ready
    if not curses.has_colors():
        return
    curses.start_color()
    try:
        curses.use_default_colors()
        bg = -1
    except curses.error:
        bg = curses.COLOR_BLACK
    for i, (name, col) in enumerate(NAMES.items(), start=1):
        try:
            curses.init_pair(i, col, bg)
            PAIRS[name] = i
        except curses.error:
            pass
    _ready = True


def attr(name="white", bold=False, dim=False):
    a = curses.color_pair(PAIRS.get(name, 0)) if _ready else 0
    if bold:
        a |= curses.A_BOLD
    if dim:
        a |= curses.A_DIM
    return a
