"""Task 3 - level generation.

3x3 sections, one room each, corridors on a random spanning tree + a few
extra loops. Everything gets validated before the level is handed out.
"""

from collections import deque

from config import (
    MAP_W, MAP_H, SECT_W, SECT_H,
    MIN_ROOM_W, MAX_ROOM_W, MIN_ROOM_H, MAX_ROOM_H,
)
from domain.enums import Tile, PASSABLE, ItemKind, KEY_COLORS
from domain.entities import Level, Room, Corridor
from domain import factory

NEI4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def sect_rc(sect):
    return sect % 3, sect // 3


class Generator:
    def __init__(self, rng):
        self.rng = rng

    def generate(self, index: int, tuning: dict = None) -> Level:
        tuning = tuning or {}
        for _ in range(100):
            lvl = self._attempt(index, tuning)
            if lvl is not None:
                return lvl
        raise RuntimeError("level generation failed")

    # ------------------------------------------------------------------ #
    def _attempt(self, index, tuning):
        lvl = Level(index)
        lvl.rooms = [self._make_room(s) for s in range(9)]
        self._carve_rooms(lvl)

        used_doors = set()
        for a, b in self._edges():
            cor = self._connect(lvl, a, b, used_doors)
            if cor is None:
                return None
            lvl.corridors.append(cor)
        self._carve_corridors(lvl)

        self._mark_start_exit(lvl)
        if not self._rooms_connected(lvl):
            return None

        self._populate(lvl, index, tuning)
        self._place_locks(lvl, index)
        if not self._no_softlock(lvl):
            # bad key layout, just drop the locks instead of regenerating
            lvl.locks.clear()
            lvl.items = [i for i in lvl.items if i.kind != ItemKind.KEY.value]
        return lvl

    # --- rooms --------------------------------------------------------- #
    def _make_room(self, sect) -> Room:
        rng = self.rng
        c, r = sect_rc(sect)
        sx, sy = c * SECT_W, r * SECT_H
        w = rng.randint(MIN_ROOM_W, min(MAX_ROOM_W, SECT_W - 2))
        h = rng.randint(MIN_ROOM_H, min(MAX_ROOM_H, SECT_H - 2))
        x = rng.randint(sx + 1, sx + SECT_W - 1 - w)
        y = rng.randint(sy + 1, sy + SECT_H - 1 - h)
        return Room(x=x, y=y, w=w, h=h, sect=sect)

    def _carve_rooms(self, lvl):
        for room in lvl.rooms:
            for x in range(room.x, room.x2 + 1):
                lvl.set_tile(x, room.y, Tile.WALL_H)
                lvl.set_tile(x, room.y2, Tile.WALL_H)
            for y in range(room.y, room.y2 + 1):
                lvl.set_tile(room.x, y, Tile.WALL_V)
                lvl.set_tile(room.x2, y, Tile.WALL_V)
            for x, y in room.inner():
                lvl.set_tile(x, y, Tile.FLOOR)

    # --- graph --------------------------------------------------------- #
    def _neighbors(self, sect):
        c, r = sect_rc(sect)
        out = []
        for dc, dr in NEI4:
            nc, nr = c + dc, r + dr
            if 0 <= nc < 3 and 0 <= nr < 3:
                out.append(nr * 3 + nc)
        return out

    def _edges(self):
        """Random spanning tree so every room is reachable, then extra links."""
        rng = self.rng
        reached = {rng.randrange(9)}
        edges = []
        while len(reached) < 9:
            cand = [(a, b) for a in reached
                    for b in self._neighbors(a) if b not in reached]
            a, b = rng.choice(cand)
            edges.append((a, b))
            reached.add(b)

        allp = [(a, b) for a in range(9) for b in self._neighbors(a) if a < b]
        have = {tuple(sorted(e)) for e in edges}
        extra = [e for e in allp if e not in have]
        rng.shuffle(extra)
        for e in extra[:rng.randint(1, 3)]:
            edges.append(e)
        return edges

    # --- corridors ----------------------------------------------------- #
    def _door(self, room, side, used):
        rng = self.rng
        if side == "r":
            opts = [(room.x2, y) for y in range(room.y + 1, room.y2)]
        elif side == "l":
            opts = [(room.x, y) for y in range(room.y + 1, room.y2)]
        elif side == "t":
            opts = [(x, room.y) for x in range(room.x + 1, room.x2)]
        else:
            opts = [(x, room.y2) for x in range(room.x + 1, room.x2)]
        free = [o for o in opts if o not in used]
        pick = rng.choice(free) if free else rng.choice(opts)
        used.add(pick)
        if pick not in room.doors:
            room.doors.append(pick)
        return pick

    def _connect(self, lvl, a, b, used):
        rng = self.rng
        ca, ra = sect_rc(a)
        cb, rb = sect_rc(b)
        ra_room, rb_room = lvl.rooms[a], lvl.rooms[b]

        if ra == rb:                                  # side by side
            if ca > cb:
                a, b = b, a
                ra_room, rb_room = rb_room, ra_room
            ax, ay = self._door(ra_room, "r", used)
            bx, by = self._door(rb_room, "l", used)
            if bx - ax < 2:
                return None
            mid = rng.randint(ax + 1, bx - 1)
            cells = [(x, ay) for x in range(ax + 1, mid + 1)]
            cells += [(mid, y) for y in range(min(ay, by), max(ay, by) + 1)]
            cells += [(x, by) for x in range(mid, bx)]
        elif ca == cb:                                # stacked
            if ra > rb:
                a, b = b, a
                ra_room, rb_room = rb_room, ra_room
            ax, ay = self._door(ra_room, "b", used)
            bx, by = self._door(rb_room, "t", used)
            if by - ay < 2:
                return None
            mid = rng.randint(ay + 1, by - 1)
            cells = [(ax, y) for y in range(ay + 1, mid + 1)]
            cells += [(x, mid) for x in range(min(ax, bx), max(ax, bx) + 1)]
            cells += [(bx, y) for y in range(mid, by)]
        else:
            return None

        seen = set()
        path = []
        for c in cells:
            if c in seen:
                continue
            seen.add(c)
            path.append(c)

        # a corridor must never cut through a room
        for (x, y) in path:
            if not (0 <= x < MAP_W and 0 <= y < MAP_H):
                return None
            if lvl.room_at(x, y) is not None:
                return None
        return Corridor(a=a, b=b, cells=path, door_a=(ax, ay), door_b=(bx, by))

    def _carve_corridors(self, lvl):
        for cor in lvl.corridors:
            for (x, y) in cor.cells:
                if lvl.tile(x, y) == Tile.EMPTY:
                    lvl.set_tile(x, y, Tile.CORRIDOR)
            lvl.set_tile(*cor.door_a, Tile.DOOR)
            lvl.set_tile(*cor.door_b, Tile.DOOR)

    # --- start / exit -------------------------------------------------- #
    def _mark_start_exit(self, lvl):
        rng = self.rng
        start = rng.randrange(9)
        sc, sr = sect_rc(start)
        far, best = [], -1
        for i in range(9):
            if i == start:
                continue
            c, r = sect_rc(i)
            d = abs(c - sc) + abs(r - sr)
            if d > best:
                best, far = d, [i]
            elif d == best:
                far.append(i)
        exit_room = rng.choice(far)

        lvl.start_room = start
        lvl.rooms[start].is_start = True
        lvl.rooms[exit_room].is_exit = True
        ex, ey = lvl.rooms[exit_room].random_inner(rng)
        lvl.exit_pos = (ex, ey)
        lvl.set_tile(ex, ey, Tile.EXIT)

    # --- validation ---------------------------------------------------- #
    def _flood(self, lvl, start, keys=()):
        """BFS over walkable tiles, locked doors block without the key."""
        seen = {start}
        q = deque([start])
        while q:
            x, y = q.popleft()
            for dx, dy in NEI4:
                nx, ny = x + dx, y + dy
                if (nx, ny) in seen:
                    continue
                if lvl.tile(nx, ny) not in PASSABLE:
                    continue
                lock = lvl.locks.get((nx, ny))
                if lock is not None and lock not in keys:
                    continue
                seen.add((nx, ny))
                q.append((nx, ny))
        return seen

    def _rooms_connected(self, lvl) -> bool:
        start = lvl.rooms[lvl.start_room].center()
        seen = self._flood(lvl, start)
        for room in lvl.rooms:
            if not any(c in seen for c in room.inner()):
                return False
        return lvl.exit_pos in seen

    def _no_softlock(self, lvl) -> bool:
        """Grab keys, re-flood, repeat - exit and every key must be gettable."""
        start = lvl.rooms[lvl.start_room].center()
        keys = set()
        seen = set()
        while True:
            seen = self._flood(lvl, start, keys)
            found = {i.subtype for i in lvl.items
                     if i.kind == ItemKind.KEY.value and (i.x, i.y) in seen}
            if found <= keys:
                break
            keys |= found
        if lvl.exit_pos not in seen:
            return False
        for it in lvl.items:
            if it.kind == ItemKind.KEY.value and (it.x, it.y) not in seen:
                return False
        return True

    # --- content ------------------------------------------------------- #
    def _populate(self, lvl, index, tuning):
        rng = self.rng
        enemy_cap = 1 + index // 4
        item_cap = max(1, 4 - index // 6)
        en_mul = tuning.get("enemies", 1.0)
        it_mul = tuning.get("items", 1.0)
        power = tuning.get("power", 1.0)

        for i, room in enumerate(lvl.rooms):
            if i == lvl.start_room:
                continue
            free = [c for c in room.inner() if c != lvl.exit_pos]
            rng.shuffle(free)

            n_en = min(3, max(0, round(rng.randint(0, enemy_cap) * en_mul)))
            for _ in range(n_en):
                if not free:
                    break
                x, y = free.pop()
                e = factory.make_enemy(rng, factory.pick_kind(rng, index),
                                       index, power)
                e.x, e.y, e.room = x, y, i
                lvl.enemies.append(e)

            n_it = min(4, max(0, round(rng.randint(0, item_cap) * it_mul)))
            for _ in range(n_it):
                if not free:
                    break
                x, y = free.pop()
                it = factory.random_item(rng, index, tuning)
                it.x, it.y = x, y
                lvl.items.append(it)

    # --- task 6: colored doors + keys ---------------------------------- #
    def _room_graph(self, lvl):
        adj = {i: set() for i in range(9)}
        for cor in lvl.corridors:
            adj[cor.a].add(cor.b)
            adj[cor.b].add(cor.a)
        return adj

    def _rooms_reachable(self, adj, start, blocked):
        seen = {start}
        q = deque([start])
        while q:
            cur = q.popleft()
            for nxt in adj[cur]:
                if nxt in blocked or nxt in seen:
                    continue
                seen.add(nxt)
                q.append(nxt)
        return seen

    def _place_locks(self, lvl, index):
        if index < 2:
            return
        rng = self.rng
        adj = self._room_graph(lvl)
        colors = list(KEY_COLORS)
        rng.shuffle(colors)
        locked = set()
        want = min(2, 1 + index // 7)

        taken = {(i.x, i.y) for i in lvl.items}
        taken |= {(e.x, e.y) for e in lvl.enemies}

        for _ in range(want):
            if not colors:
                break
            cands = [i for i in range(9)
                     if i != lvl.start_room and i not in locked and adj[i]]
            rng.shuffle(cands)
            for target in cands:
                blocked = locked | {target}
                reach = self._rooms_reachable(adj, lvl.start_room, blocked)
                hosts = [r for r in reach if r != target]
                if not hosts:
                    continue
                host = lvl.rooms[rng.choice(hosts)]
                spots = [c for c in host.inner()
                         if c not in taken and c != lvl.exit_pos]
                if not spots:
                    continue
                color = colors.pop()
                kx, ky = rng.choice(spots)
                key = factory.make_key(color)
                key.x, key.y = kx, ky
                lvl.items.append(key)
                taken.add((kx, ky))
                for door in lvl.rooms[target].doors:
                    lvl.locks[door] = color
                locked.add(target)
                break
