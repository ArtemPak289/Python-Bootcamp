"""Fog of war: bresenham line of sight + ray casting from corridors."""

from config import MAP_W, MAP_H, VIEW_RADIUS
from domain.enums import TRANSPARENT


def bresenham(x0, y0, x1, y1):
    """Classic integer line, start cell included."""
    pts = []
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy
    return pts


def line_of_sight(level, x0, y0, x1, y1) -> bool:
    """Target is visible if nothing opaque sits strictly between."""
    line = bresenham(x0, y0, x1, y1)
    for (x, y) in line[1:-1]:
        if level.tile(x, y) not in TRANSPARENT:
            return False
    return True


def visible_cells(level, px, py, radius=VIEW_RADIUS):
    """Inside a room -> whole room. In a corridor/doorway -> ray cast."""
    vis = set()
    room = level.room_at(px, py)
    if room is not None and room.inside(px, py):
        room.seen = True
        vis.update(room.cells())
    else:
        vis.add((px, py))
        r2 = radius * radius
        for y in range(max(0, py - radius), min(MAP_H, py + radius + 1)):
            for x in range(max(0, px - radius), min(MAP_W, px + radius + 1)):
                if (x - px) ** 2 + (y - py) ** 2 > r2:
                    continue
                if line_of_sight(level, px, py, x, y):
                    vis.add((x, y))
    for (x, y) in vis:
        if 0 <= x < MAP_W and 0 <= y < MAP_H:
            level.explored[y][x] = True
    return vis
