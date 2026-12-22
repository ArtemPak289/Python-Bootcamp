"""The controller: keyboard in, renderer out. Keeps domain and curses apart."""

import curses

from config import MIN_COLS, MIN_ROWS
from datalayer.repository import SaveRepository, StatsRepository
from domain.enums import ItemKind
from domain.game import Game
from presentation import colors, render2d, render3d, screens

MOVES = {
    ord("w"): (0, -1), ord("W"): (0, -1), curses.KEY_UP: (0, -1),
    ord("s"): (0, 1), ord("S"): (0, 1), curses.KEY_DOWN: (0, 1),
    ord("a"): (-1, 0), ord("A"): (-1, 0), curses.KEY_LEFT: (-1, 0),
    ord("d"): (1, 0), ord("D"): (1, 0), curses.KEY_RIGHT: (1, 0),
}

FORWARD = (ord("w"), ord("W"), curses.KEY_UP)
BACKWARD = (ord("s"), ord("S"), curses.KEY_DOWN)
TURN_LEFT = (ord("a"), ord("A"), curses.KEY_LEFT)
TURN_RIGHT = (ord("d"), ord("D"), curses.KEY_RIGHT)


def main(stdscr):
    curses.curs_set(0)
    stdscr.keypad(True)
    colors.init()
    saves = SaveRepository()
    scores = StatsRepository()

    while True:
        if not _fits(stdscr):
            continue
        choice = screens.menu(stdscr, saves.exists())
        if choice == "quit":
            return
        if choice == "new":
            game = Game(saves, scores)
            game.new_game()
            _play(stdscr, game)
        elif choice == "continue":
            data = saves.load()
            game = Game(saves, scores)
            if data and game.load(data):
                _play(stdscr, game)
            else:
                saves.clear()
        elif choice == "stats":
            screens.leaderboard(stdscr, scores.top())
        elif choice == "help":
            screens.help_screen(stdscr)


def _fits(stdscr) -> bool:
    h, w = stdscr.getmaxyx()
    if h >= MIN_ROWS and w >= MIN_COLS:
        return True
    stdscr.erase()
    render2d.put(stdscr, 0, 0, "terminal too small", colors.attr("red", bold=True))
    render2d.put(stdscr, 1, 0, f"need {MIN_COLS}x{MIN_ROWS}, got {w}x{h}")
    render2d.put(stdscr, 2, 0, "resize the window, then press any key")
    stdscr.refresh()
    stdscr.getch()
    return False


def _render(stdscr, game, msg):
    if game.mode3d:
        render3d.draw(stdscr, game, msg)
    else:
        render2d.draw(stdscr, game, msg)


def _play(stdscr, game):
    msg = ""
    while True:
        if not _fits(stdscr):
            continue
        _render(stdscr, game, msg)
        if game.over:
            screens.run_summary(stdscr, game)
            return

        ch = stdscr.getch()
        if ch == curses.KEY_RESIZE:
            continue
        mark = len(game.messages)
        if _handle(stdscr, game, ch) == "quit":
            game.save()
            return
        msg = " | ".join(game.messages[mark:])


def _handle(stdscr, game, ch):
    if ch in (ord("q"), ord("Q"), 27):
        return "quit"
    if ch in (ord("v"), ord("V")):
        game.mode3d = not game.mode3d
        return None
    if ch in (ord("i"), ord("I")):
        screens.backpack_screen(stdscr, game)
        return None
    if ch == ord("?"):
        screens.help_screen(stdscr)
        return None

    if ch in (ord("h"), ord("H")):
        return _use(stdscr, game, ItemKind.WEAPON, "weapons",
                    game.use_weapon, zero_label="fight bare handed")
    if ch in (ord("j"), ord("J")):
        return _use(stdscr, game, ItemKind.FOOD, "food", game.use_food)
    if ch in (ord("k"), ord("K")):
        return _use(stdscr, game, ItemKind.ELIXIR, "elixirs", game.use_elixir)
    if ch in (ord("e"), ord("E")):
        return _use(stdscr, game, ItemKind.SCROLL, "scrolls", game.use_scroll)

    if game.mode3d:
        if ch in FORWARD:
            game.move_forward()
        elif ch in BACKWARD:
            game.move_forward(back=True)
        elif ch in TURN_LEFT:
            game.rotate(-1)
        elif ch in TURN_RIGHT:
            game.rotate(1)
        return None

    delta = MOVES.get(ch)
    if delta:
        game.move_player(*delta)
    return None


def _use(stdscr, game, kind, title, action, zero_label=None):
    items = game.player.backpack.items(kind)
    if not items and zero_label is None:
        game.log(f"no {title} in the backpack")
        return None
    pick = screens.choose_item(stdscr, title, items, zero_label=zero_label)
    if pick is not None:
        action(pick)
    return None
