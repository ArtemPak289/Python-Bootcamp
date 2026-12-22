"""Enemy brains: own pattern while idle, shortest path once they spot u."""

from collections import deque

from domain.enums import Tile, PASSABLE, EnemyKind
from domain.combat import enemy_attacks

DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIRS8 = DIRS4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def cheb(a, b) -> int:
    return max(abs(a.x - b.x), abs(a.y - b.y))


def bfs_path(lvl, src, dst, keys=()):
    """Shortest walkable path, excluding src. None if there is no way."""
    if src == dst:
        return []
    prev = {src: None}
    q = deque([src])
    while q:
        cur = q.popleft()
        if cur == dst:
            break
        x, y = cur
        for dx, dy in DIRS4:
            nxt = (x + dx, y + dy)
            if nxt in prev:
                continue
            if lvl.tile(*nxt) not in PASSABLE:
                continue
            lock = lvl.locks.get(nxt)
            if lock is not None and lock not in keys:
                continue
            prev[nxt] = cur
            q.append(nxt)
    if dst not in prev:
        return None
    path = []
    cur = dst
    while cur != src:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path


def _step(e, game, delta, room) -> bool:
    nx, ny = e.x + delta[0], e.y + delta[1]
    if room is not None and not room.inside(nx, ny):
        return False
    if not game.free_cell(nx, ny):
        return False
    e.x, e.y = nx, ny
    return True


def _wander(e, game):
    """Idle pattern, each type moves its own way inside its room."""
    rng = game.rng
    lvl = game.level
    room = lvl.rooms[e.room] if 0 <= e.room < len(lvl.rooms) else None
    kind = e.kind

    if kind == EnemyKind.MIMIC.value:
        return
    if kind == EnemyKind.GHOST.value:
        if room is not None and rng.random() < 0.35:
            spots = [c for c in room.inner() if game.free_cell(*c)]
            if spots:
                e.x, e.y = rng.choice(spots)       # blink across the room
            return
        if rng.random() < 0.25:
            e.invisible = not e.invisible
        _step(e, game, rng.choice(DIRS8), room)
    elif kind == EnemyKind.OGRE.value:
        d = rng.choice(DIRS4)
        _step(e, game, d, room)
        _step(e, game, d, room)                    # two cells at a time
    elif kind == EnemyKind.SNAKE.value:
        if not _step(e, game, (e.dx, e.dy), room):
            e.dx = -e.dx
            if not _step(e, game, (e.dx, e.dy), room):
                e.dy = -e.dy
                _step(e, game, (e.dx, e.dy), room)
        elif rng.random() < 0.5:
            e.dy = -e.dy                           # keeps swapping side
    elif kind == EnemyKind.ZOMBIE.value:
        if rng.random() < 0.6:
            _step(e, game, rng.choice(DIRS4), room)
    else:
        _step(e, game, rng.choice(DIRS4), room)


def take_turn(e, game) -> list:
    lvl = game.level
    p = game.player
    out = []

    if e.rest > 0:
        e.rest -= 1
        return out

    dist = cheb(e, p)

    if e.kind == EnemyKind.MIMIC.value and not e.revealed:
        if dist <= 1:
            e.revealed = True
            e.chasing = True
            return enemy_attacks(game, e)
        return out

    path = None
    if dist <= e.hostility:
        path = bfs_path(lvl, (e.x, e.y), (p.x, p.y), p.backpack.keys)
        if path:
            e.chasing = True
            e.invisible = False
    else:
        e.chasing = False

    if e.chasing and dist <= 1:
        return enemy_attacks(game, e)

    if e.chasing and path:
        steps = 2 if e.kind == EnemyKind.OGRE.value else 1
        for i in range(steps):
            if i >= len(path) - 1:
                break
            nx, ny = path[i]
            if not game.free_cell(nx, ny):
                break
            e.x, e.y = nx, ny
            if cheb(e, p) <= 1:
                return out + enemy_attacks(game, e)
        return out

    _wander(e, game)
    return out
