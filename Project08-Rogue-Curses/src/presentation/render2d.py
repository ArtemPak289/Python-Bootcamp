"""Task 4 - 2D curses rendering with fog of war."""

import curses

from config import MAP_W, MAP_H, MAP_ROW, STATUS_ROW, MSG_ROW
from domain.enums import Tile, ItemKind
from presentation import colors

TILE_CHAR = {
    Tile.FLOOR: ".",
    Tile.WALL_H: "-",
    Tile.WALL_V: "|",
    Tile.CORRIDOR: "#",
    Tile.DOOR: "+",
    Tile.EXIT: ">",
}

ITEM_COLOR = {
    ItemKind.FOOD.value: "green",
    ItemKind.ELIXIR.value: "magenta",
    ItemKind.SCROLL.value: "cyan",
    ItemKind.WEAPON.value: "white",
    ItemKind.TREASURE.value: "yellow",
    ItemKind.KEY.value: "yellow",
}


def put(win, y, x, text, attr=0):
    """addstr blows up on the very last cell, so just swallow it."""
    try:
        win.addstr(y, x, text, attr)
    except curses.error:
        pass


def draw(stdscr, game, msg=""):
    stdscr.erase()
    draw_status(stdscr, game)
    draw_map(stdscr, game)
    draw_message(stdscr, msg or game.last_message)
    stdscr.noutrefresh()
    curses.doupdate()


def draw_status(stdscr, game):
    p = game.player
    weapon = p.weapon.name if p.weapon else "bare hands"
    keys = ",".join(p.backpack.keys) if p.backpack.keys else "-"
    line = (f" Lvl {game.level_index:<2} "
            f"HP {p.health}/{p.max_health}  "
            f"Str {p.strength}  Agi {p.agility}  "
            f"Gold {p.backpack.treasure}  "
            f"Wpn {weapon}  Keys {keys}")
    if p.effects:
        line += "  [" + ",".join(e.stat[:3] for e in p.effects) + "]"
    if p.sleep:
        line += "  ZZZ"
    put(stdscr, STATUS_ROW, 0, line[:MAP_W].ljust(MAP_W - 1),
        colors.attr("cyan", bold=True))


def draw_message(stdscr, msg):
    put(stdscr, MSG_ROW, 0, (" " + msg)[:MAP_W - 1].ljust(MAP_W - 1),
        colors.attr("white"))


def draw_map(stdscr, game):
    lvl = game.level
    vis = game.visible
    p = game.player

    for y in range(MAP_H):
        row = lvl.grid[y]
        seen_row = lvl.explored[y]
        for x in range(MAP_W):
            if not seen_row[x]:
                continue
            tile = row[x]
            if (x, y) in vis:
                ch, attr = _live_cell(game, lvl, x, y, tile)
            else:
                # remembered room -> walls only, no floor
                if tile == Tile.FLOOR:
                    continue
                ch = TILE_CHAR.get(tile, " ")
                attr = colors.attr(_lock_color(lvl, x, y) or "white", dim=True)
            put(stdscr, MAP_ROW + y, x, ch, attr)

    put(stdscr, MAP_ROW + p.y, p.x, "@", colors.attr("cyan", bold=True))


def _lock_color(lvl, x, y):
    return lvl.locks.get((x, y))


def _live_cell(game, lvl, x, y, tile):
    enemy = lvl.enemy_at(x, y)
    if enemy is not None and not enemy.invisible:
        return enemy.symbol, colors.attr(enemy.color, bold=True)

    item = lvl.item_at(x, y)
    if item is not None:
        color = item.subtype if item.kind == ItemKind.KEY.value else None
        color = color or ITEM_COLOR.get(item.kind, "white")
        return item.symbol, colors.attr(color, bold=True)

    if tile == Tile.EXIT:
        return ">", colors.attr("yellow", bold=True)
    if tile == Tile.DOOR:
        lock = _lock_color(lvl, x, y)
        return "+", colors.attr(lock or "yellow", bold=bool(lock))
    if tile == Tile.CORRIDOR:
        return "#", colors.attr("white", dim=True)
    if tile == Tile.FLOOR:
        return ".", colors.attr("white", dim=True)
    return TILE_CHAR.get(tile, " "), colors.attr("white")
