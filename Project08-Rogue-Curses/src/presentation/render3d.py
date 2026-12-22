"""Task 9 - first person view built with ray casting, 2D stays as a minimap."""

import curses
from math import cos, sin, atan2, hypot, pi, floor

from config import MAP_W, MAP_H, MAP_ROW
from domain.enums import Tile, TRANSPARENT, ItemKind
from presentation import colors
from presentation.render2d import (put, draw_status, draw_message, TILE_CHAR,
                                   ITEM_COLOR)

FOV = pi / 3
MAX_DIST = 26.0
STEP = 0.06
SHADE = "#%*+=~:;-."

MINI_W = 23
MINI_H = 7


def draw(stdscr, game, msg=""):
    stdscr.erase()
    draw_status(stdscr, game)
    _scene(stdscr, game)
    _minimap(stdscr, game)
    draw_message(stdscr, msg or game.last_message)
    stdscr.noutrefresh()
    curses.doupdate()


# --------------------------------------------------------------------- #
def _cast(lvl, px, py, ang):
    """March the ray till it bumps a wall. Returns dist, side, wall frac."""
    dx, dy = cos(ang), sin(ang)
    cx, cy = int(px), int(py)
    d = 0.0
    while d < MAX_DIST:
        d += STEP
        x, y = px + dx * d, py + dy * d
        nx, ny = int(x), int(y)
        if nx == cx and ny == cy:
            continue
        if lvl.tile(nx, ny) not in TRANSPARENT:
            side = 0 if nx != cx else 1
            frac = (y - floor(y)) if side == 0 else (x - floor(x))
            return d, side, frac, lvl.tile(nx, ny)
        cx, cy = nx, ny
    return MAX_DIST, 0, 0.0, Tile.EMPTY


def _wall_char(corr, frac, row_in_wall, height):
    """Brick-ish texture so walking actually looks like walking."""
    idx = min(len(SHADE) - 1, int(corr / 2.4))
    ch = SHADE[idx]
    band = max(1, height // 4)
    brick_row = (row_in_wall // band) % 2
    u = frac * 4.0 + (0.5 if brick_row else 0.0)
    if u % 1.0 < 0.13:
        ch = "|"
    elif row_in_wall % band == 0:
        ch = "-"
    return ch


def _scene(stdscr, game):
    lvl = game.level
    p = game.player
    px, py = p.x + 0.5, p.y + 0.5
    ang = p.facing * (pi / 4)
    zbuf = [MAX_DIST] * MAP_W

    for col in range(MAP_W):
        ray = ang - FOV / 2 + FOV * col / (MAP_W - 1)
        dist, side, frac, tile = _cast(lvl, px, py, ray)
        corr = max(0.2, dist * cos(ray - ang))     # kills the fisheye
        zbuf[col] = corr

        height = min(MAP_H, int(MAP_H / corr))
        top = (MAP_H - height) // 2
        wall_color = "yellow" if tile == Tile.DOOR else "white"
        dim = corr > 8
        bold = corr < 3 and side == 0

        for row in range(MAP_H):
            if row < top:
                continue                            # ceiling stays dark
            if row < top + height:
                ch = _wall_char(corr, frac, row - top, height)
                attr = colors.attr(wall_color, bold=bold, dim=dim)
            else:
                ch = "." if (row + col) % 3 else ","
                attr = colors.attr("white", dim=True)
            put(stdscr, MAP_ROW + row, col, ch, attr)

    _sprites(stdscr, game, px, py, ang, zbuf)


def _sprites(stdscr, game, px, py, ang, zbuf):
    lvl = game.level
    things = []
    for e in lvl.enemies:
        if e.alive and not e.invisible and (e.x, e.y) in game.visible:
            things.append((e.x, e.y, e.symbol, e.color))
    for it in lvl.items:
        if (it.x, it.y) in game.visible:
            color = (it.subtype if it.kind == ItemKind.KEY.value
                     else ITEM_COLOR.get(it.kind, "white"))
            things.append((it.x, it.y, it.symbol, color))
    ex, ey = lvl.exit_pos
    if (ex, ey) in game.visible:
        things.append((ex, ey, ">", "yellow"))

    for tx, ty, sym, color in sorted(
            things, key=lambda t: -hypot(t[0] + .5 - px, t[1] + .5 - py)):
        rx, ry = tx + 0.5 - px, ty + 0.5 - py
        dist = hypot(rx, ry)
        if dist < 0.35:
            continue
        rel = (atan2(ry, rx) - ang + pi) % (2 * pi) - pi
        if abs(rel) > FOV / 2:
            continue
        center = int((rel + FOV / 2) / FOV * (MAP_W - 1))
        size = max(1, min(MAP_H - 2, int(MAP_H / (dist * 1.6))))
        half = max(0, size // 2)
        row0 = MAP_H // 2 - half // 2
        attr = colors.attr(color, bold=True)
        for col in range(center - half, center + half + 1):
            if not (0 <= col < MAP_W) or dist >= zbuf[col]:
                continue
            for row in range(row0, row0 + max(1, half)):
                if 0 <= row < MAP_H:
                    put(stdscr, MAP_ROW + row, col, sym, attr)


def _minimap(stdscr, game):
    """Small 2D view pinned to the top right corner."""
    lvl = game.level
    p = game.player
    ox = max(0, min(MAP_W - MINI_W, p.x - MINI_W // 2))
    oy = max(0, min(MAP_H - MINI_H, p.y - MINI_H // 2))
    left = MAP_W - MINI_W

    for ry in range(MINI_H):
        for rx in range(MINI_W):
            x, y = ox + rx, oy + ry
            ch, attr = " ", colors.attr("white", dim=True)
            if 0 <= x < MAP_W and 0 <= y < MAP_H and lvl.explored[y][x]:
                tile = lvl.grid[y][x]
                ch = TILE_CHAR.get(tile, " ")
                if (x, y) in game.visible:
                    enemy = lvl.enemy_at(x, y)
                    item = lvl.item_at(x, y)
                    if enemy is not None and not enemy.invisible:
                        ch, attr = enemy.symbol, colors.attr(enemy.color)
                    elif item is not None:
                        ch, attr = item.symbol, colors.attr("yellow")
            if x == p.x and y == p.y:
                ch, attr = "@", colors.attr("cyan", bold=True)
            put(stdscr, MAP_ROW + ry, left + rx, ch, attr)
