"""Menus, inventory prompts, leaderboard and the game over screen."""

import curses

from config import MAP_W, MAP_H, LEADERBOARD_SIZE
from domain.stats import COLUMNS
from presentation import colors
from presentation.render2d import put

TITLE = (
    r"  ___                    ",
    r" | _ \___  __ _ _  _ ___ ",
    r" |   / _ \/ _` | || / -_)",
    r" |_|_\___/\__, |\_,_\___|",
    r"          |___/          ",
)


def _center(stdscr, row, text, attr=0):
    h, w = stdscr.getmaxyx()
    put(stdscr, row, max(0, (w - len(text)) // 2), text, attr)


def menu(stdscr, has_save) -> str:
    items = [("new", "New game"), ("continue", "Continue last run"),
             ("stats", "Leaderboard"), ("help", "How to play"),
             ("quit", "Quit")]
    pos = 1 if has_save else 0
    while True:
        stdscr.erase()
        for i, line in enumerate(TITLE):
            _center(stdscr, 2 + i, line, colors.attr("yellow", bold=True))
        _center(stdscr, 8, "a dungeon crawl in 21 floors",
                colors.attr("white", dim=True))
        for i, (key, label) in enumerate(items):
            on = i == pos
            dead = key == "continue" and not has_save
            text = f"{'>' if on else ' '} {label}"
            attr = colors.attr("cyan", bold=True) if on else colors.attr("white")
            if dead:
                attr = colors.attr("white", dim=True)
            _center(stdscr, 11 + i, text.ljust(22), attr)
        _center(stdscr, 18, "arrows or w/s to move, enter to pick",
                colors.attr("white", dim=True))
        stdscr.refresh()

        ch = stdscr.getch()
        if ch in (curses.KEY_UP, ord("w"), ord("W")):
            pos = (pos - 1) % len(items)
        elif ch in (curses.KEY_DOWN, ord("s"), ord("S")):
            pos = (pos + 1) % len(items)
        elif ch in (curses.KEY_ENTER, 10, 13, ord(" ")):
            key = items[pos][0]
            if key == "continue" and not has_save:
                continue
            return key
        elif ch in (27, ord("q")):
            return "quit"


def choose_item(stdscr, title, items, zero_label=None):
    """Prints the slot list and waits for 1-9 (0 when zero_label is given)."""
    if not items and zero_label is None:
        flash(stdscr, "nothing of that kind in the backpack")
        return None

    width = 54
    height = len(items) + (1 if zero_label else 0) + 4
    top = max(0, (MAP_H - height) // 2)
    left = max(0, (MAP_W - width) // 2)

    box = [" " * width for _ in range(height)]
    for i, line in enumerate(box):
        put(stdscr, top + i, left, line, colors.attr("white"))

    put(stdscr, top, left, f" {title} ".center(width, "-"),
        colors.attr("yellow", bold=True))
    row = top + 1
    if zero_label:
        put(stdscr, row, left + 2, f" 0) {zero_label}", colors.attr("cyan"))
        row += 1
    for i, it in enumerate(items, start=1):
        put(stdscr, row, left + 2, f" {i}) {it.label()}"[:width - 3],
            colors.attr("white"))
        row += 1
    put(stdscr, row + 1, left + 2, "pick a number, esc to cancel",
        colors.attr("white", dim=True))
    stdscr.refresh()

    while True:
        ch = stdscr.getch()
        if ch in (27, ord("q")):
            return None
        if ord("0") <= ch <= ord("9"):
            pick = ch - ord("0")
            if pick == 0 and zero_label is None:
                continue
            if pick > len(items):
                continue
            return pick


def flash(stdscr, text):
    put(stdscr, MAP_H + 1, 0, (" " + text)[:MAP_W - 1].ljust(MAP_W - 1),
        colors.attr("yellow"))
    stdscr.refresh()


def leaderboard(stdscr, rows):
    stdscr.erase()
    _center(stdscr, 0, "LEADERBOARD - best runs by treasure",
            colors.attr("yellow", bold=True))
    head = f"{'#':>2}  {'date':<16}" + "".join(f"{lbl:>7}" for _, lbl in COLUMNS)
    head += "  result"
    put(stdscr, 2, 1, head[:MAP_W], colors.attr("cyan", bold=True))

    if not rows:
        put(stdscr, 4, 2, "no runs yet, go get yourself killed",
            colors.attr("white", dim=True))
    height = stdscr.getmaxyx()[0]
    room = max(0, height - 5)
    for i, rec in enumerate(rows[:min(LEADERBOARD_SIZE, room)], start=1):
        line = f"{i:>2}  {rec.get('date', ''):<16}"
        line += "".join(f"{rec.get(key, 0):>7}" for key, _ in COLUMNS)
        line += f"  {rec.get('result', '')}"
        put(stdscr, 2 + i, 1, line[:MAP_W], colors.attr("white"))
    _center(stdscr, MAP_H + 1, "any key to go back", colors.attr("white", dim=True))
    stdscr.refresh()
    stdscr.getch()


def run_summary(stdscr, game):
    stdscr.erase()
    won = game.won
    _center(stdscr, 2, "YOU ESCAPED THE DUNGEON" if won else "YOU DIED",
            colors.attr("green" if won else "red", bold=True))
    st = game.stats
    rows = [
        ("treasure", st.treasures),
        ("deepest level", st.level),
        ("enemies killed", st.kills),
        ("food eaten", st.food),
        ("elixirs drunk", st.elixirs),
        ("scrolls read", st.scrolls),
        ("hits dealt", st.hits_dealt),
        ("hits taken", st.hits_taken),
        ("cells walked", st.steps),
    ]
    for i, (label, value) in enumerate(rows):
        _center(stdscr, 5 + i, f"{label:<16}{value:>8}", colors.attr("white"))
    _center(stdscr, MAP_H + 1, "any key to go back to the menu",
            colors.attr("white", dim=True))
    stdscr.refresh()
    stdscr.getch()


HELP = (
    "MOVE          w a s d  or arrow keys",
    "ATTACK        walk into an enemy",
    "WEAPON        h   (0 puts it back in the bag)",
    "FOOD          j",
    "ELIXIR        k",
    "SCROLL        e",
    "3D VIEW       v   (w/s walk, a/d turn)",
    "BACKPACK      i",
    "MENU / SAVE   q",
    "",
    "MAP           @ you   > stairs down   + door   # corridor",
    "ENEMIES       z zombie  v vampire  g ghost  O ogre  s snake  m mimic",
    "ITEMS         % food  ! elixir  ? scroll  ) weapon  & key",
    "",
    "Coloured doors need the key of the same colour.",
    "21 floors. Treasure only drops from kills. Good luck.",
)


def help_screen(stdscr):
    stdscr.erase()
    _center(stdscr, 0, "HOW TO PLAY", colors.attr("yellow", bold=True))
    for i, line in enumerate(HELP):
        put(stdscr, 2 + i, 4, line[:MAP_W - 5], colors.attr("white"))
    _center(stdscr, MAP_H + 1, "any key to go back", colors.attr("white", dim=True))
    stdscr.refresh()
    stdscr.getch()


def backpack_screen(stdscr, game):
    bp = game.player.backpack
    limit = stdscr.getmaxyx()[0] - 2
    stdscr.erase()
    _center(stdscr, 0, "BACKPACK", colors.attr("yellow", bold=True))
    row = 2
    put(stdscr, row, 4, f"gold: {bp.treasure}", colors.attr("yellow"))
    row += 1
    put(stdscr, row, 4, "keys: " + (", ".join(bp.keys) or "none"),
        colors.attr("white"))
    row += 2
    for kind in ("weapon", "food", "elixir", "scroll"):
        if row >= limit:
            break
        put(stdscr, row, 4, kind + ":", colors.attr("cyan", bold=True))
        row += 1
        box = bp.slots.get(kind, [])
        if not box:
            put(stdscr, row, 6, "- empty -", colors.attr("white", dim=True))
            row += 1
        for i, it in enumerate(box, start=1):
            if row >= limit:
                break
            put(stdscr, row, 6, f"{i}) {it.label()}"[:MAP_W - 7],
                colors.attr("white"))
            row += 1
        row += 1
    _center(stdscr, MAP_H + 1, "any key to go back", colors.attr("white", dim=True))
    stdscr.refresh()
    stdscr.getch()
