"""Autopilot for a DuckStation started with dsplay.py: walks by the game's own map data.

  python -X utf8 tools/debug/dsnav.py DUCKDIR map            draw the current map, its exits, events and actors
  python -X utf8 tools/debug/dsnav.py DUCKDIR CMD [CMD ..]
CMD:
  exit:45       walk to the exit tiles that lead to map 45
  go:86         cross maps to map 86 (world.json = exits of every map, from D_FIELD)
  event:10f     walk onto an event tile with that id (low 12 bits, hex)
  to:X,Y        walk to a tile
  actor:N       walk next to actor N and press circle
  talk:30       tap circle up to 30 times, stop when Ichigo can move again (fights are won on the way)
  any dsplay step (A:200, F2, !, ...)

Field data (docs/re/README.md "Field map"): context *(0x800FEAA4), actors *(0x800FEAB0).
Battle assist: while *(0x800FEACC) is set, the party is kept at full HP and enemies are cut to 1 HP, so a fight
ends with the first hits. While walking, the random-encounter step counter (0x800FF71C) is held at 0, so only story
fights start. That changes RAM only, no story flags. Use --fair to switch both off.
"""
import collections, heapq, json, struct, sys, time
from pathlib import Path
from dsplay import Duck, MAP

VARIANTS = (16, 26), (77, 78), (86, 87), (94, 95), (105, 111), (109, 135), (110, 136)       # same place, map id chosen by story flags
# pixel steps; the game walks 2:1
DIRS = {'W': (0, -4), 'S': (0, 4), 'A': (-8, 0), 'D': (8, 0),
        'W+A': (-8, -4), 'W+D': (8, -4), 'S+A': (-8, 4), 'S+D': (8, 4)}
# blocked part of a tile by attr >> 12 (jump table 0x800114C4); x, y = 0-15 inside the tile
SHAPES = {1: lambda x, y: True,
          2: lambda x, y: y < 8 or y - 8 < (15 - x) >> 1, 3: lambda x, y: y < 8 and y < (15 - x) >> 1,
          4: lambda x, y: y < 8 and y < x >> 1, 5: lambda x, y: y < 8 or y - 8 < x >> 1,
          6: lambda x, y: y >= 8 or x >> 1 < y, 7: lambda x, y: y >= 8 and x >> 1 < y - 8,
          8: lambda x, y: y >= 8 and (15 - x) >> 1 < y - 8, 9: lambda x, y: y >= 8 or (15 - x) >> 1 < y,
          10: lambda x, y: y < 15 - x, 11: lambda x, y: y < x, 12: lambda x, y: x < y, 13: lambda x, y: 15 - x < y,
          14: lambda x, y: y < 8, 15: lambda x, y: y >= 8}


class Nav(Duck):
    fair = trace = False
    blocked = collections.defaultdict(set)

    def u32(self, a):
        return struct.unpack_from('<I', self.ram, a & 0x1fffff)[0]

    def s16(self, a):
        return struct.unpack_from('<h', self.ram, a & 0x1fffff)[0]

    # --- state
    def battle(self):
        return 0x80010000 < self.u32(0xFEACC) < 0x801F0000     # 0 or -1 outside battles

    def ready(self):
        """True in the field with a map loaded (not while a battle or a map loads)."""
        m, c = self.u32(0xFEAA4), self.u32(0xFEAB0)
        if self.battle() or not (0x80010000 < m < 0x801D0000 and 0x80010000 < c < 0x801F0000):
            return False
        w, h = struct.unpack_from('<HH', self.ram, (m & 0x1fffff) + 0x2113C)
        return 8 <= w <= 256 and 8 <= h <= 256 and self.ram[c & 0x1fffff] & 1 == 1

    def wait(self, secs=20):
        t = time.time()
        while time.time() - t < secs:
            if self.battle():
                self.talk(400)
            elif self.ready():
                time.sleep(.15)
                if self.ready():
                    return True
            time.sleep(.05)
        print('field not ready', self.where())
        return False

    def pos(self):
        c = self.u32(0xFEAB0)
        if not 0x80010000 < c < 0x801F0000:
            return 0, 0
        return self.s16(c + 12), self.s16(c + 14)

    def tile(self):
        x, y = self.pos()
        return x // 16, y // 16

    def field(self):
        if not self.ready():
            self.wait(5)
        if not self.ready():
            raise SystemExit(f'no field map: a menu or a fight is open, {self.where()}')
        m =self.u32(0xFEAA4) & 0x1fffff
        w, h = struct.unpack_from('<HH', self.ram, m + 0x2113C)
        stride = self.u16(m + 12)
        base = ((self.u32(m + 0x21134) & 0x1fffff) - m - 0x10024) // 2
        rows = []
        for y in range(h):
            a = struct.unpack_from(f'<{w}H', self.ram, m + 0x24 + 2 * (base + y * stride))
            b = struct.unpack_from(f'<{w}H', self.ram, m + 0x10024 + 2 * (base + y * stride))
            rows.append([(p, self.u16(m + 0x20074 + 2 * (q & 0x7ff))) for p, q in zip(a, b)])
        return rows

    def actors(self):
        c, out = self.u32(0xFEAB0) & 0x1fffff, []
        for i in range(1, 100):
            r = c + i * 0x3C
            x, y = self.s16(r + 12), self.s16(r + 14)
            if self.ram[r] & 1 and x > 0 and y > 0 and x != 0x7fff:
                out.append((i, x // 16, y // 16, self.u16(r + 2)))
        return out

    def draw(self):
        f, keys, pool = self.field(), {}, 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
        me, acts = self.tile(), {(x, y): i for i, x, y, _ in self.actors()}
        print(self.where(), 'progress', self.ram[0xFF722 + 0x178 // 8], 'at', me, 'size', len(f[0]), len(f))
        for y, row in enumerate(f):
            s = ''
            for x, (a, t) in enumerate(row):
                s += ('@' if (x, y) == me else '*' if (x, y) in acts else keys.setdefault(a, pool[len(keys) % 52]) if a
                      else '#' if t >> 12 == 1 else ',' if t >> 12 else '.')
            print(f'{y:3} {s}')
        for a, k in keys.items():
            print(f'  {k} {a:04x}', f'exit to map {a & 0xff} entrance {a >> 8 & 0x7f:x}' if a & 0x8000 else 'event')
        print('  actors', self.actors())

    # --- walking
    def grid(self):
        """blocked(x, y) with the game's own test (0x8006050C): four foot points, 16 sub-tile shapes (attr >> 12)."""
        f = self.field()
        h, w, learned = len(f) * 16, len(f[0]) * 16, self.blocked[self.u16(MAP)]
        shape = [[t >> 12 for _, t in row] for row in f]
        memo = {}

        def hit(x, y):
            if not (0 <= x < w and 0 <= y < h):
                return True
            k = shape[y >> 4][x >> 4]
            return k != 0 and SHAPES[k](x & 15, y & 15)

        def blocked(x, y):
            v = memo.get((x, y))
            if v is None:
                v = memo[x, y] = ((x >> 3, y >> 2) in learned or hit(x - 16, y) or hit(x, y - 8) or hit(x + 16, y)
                                  or hit(x, y + 8))
            return v
        return f, blocked

    def path(self, goals):
        """Cheapest way from here to a goal tile as [(key, x, y), ..] in 8x4 pixel steps."""
        f, blocked = self.grid()
        start = self.pos()
        dist, prev, q = {start: 0}, {}, [(0, start, '')]
        while q:
            d, n, key = heapq.heappop(q)
            if d > dist[n]:
                continue
            if (n[0] >> 4, n[1] >> 4) in goals:
                out = []
                while n in prev:
                    n2, k = prev[n]
                    out.append((k, *n))
                    n = n2
                return out[::-1]
            for k, (dx, dy) in DIRS.items():
                m = n[0] + dx, n[1] + dy
                mid = n[0] + dx // 2, n[1] + dy // 2
                tile = m[0] >> 4, m[1] >> 4
                if not (0 <= tile[1] < len(f) and 0 <= tile[0] < len(f[0])):
                    continue
                if blocked(*m) or blocked(*mid):
                    continue
                cost = 1.5 if k != key and key else 1
                if blocked(m[0] + 8, m[1]) or blocked(m[0] - 8, m[1]) or blocked(m[0], m[1] + 6) or blocked(m[0], m[1] - 6):
                    cost += 2
                a = f[tile[1]][tile[0]][0]
                if a and tile not in goals:
                    cost += 60 if a & 0x8000 else 8       # keep off other exits and events
                if d + cost < dist.get(m, 1e9):
                    dist[m], prev[m] = d + cost, (n, k)
                    heapq.heappush(q, (d + cost, m, k))
        return None

    def press(self, k, down):
        import ctypes as c
        u = c.windll.user32
        for v in map(ord, k.split('+')):
            lp = 1 + (u.MapVirtualKeyW(v, 0) << 16) + (0 if down else 0xC0000000)
            u.PostMessageW(c.c_void_p(self.h), 256 if down else 257, v, c.c_void_p(lp))

    def hold(self, k, done, limit=2.5):
        """Hold one direction until done() or until the position stops changing. Returns True if it moved."""
        self.press(k, True)
        first = last = self.pos()
        t0 = still = time.time()
        while time.time() - t0 < limit:
            if done() or self.battle():
                break
            if not self.fair:
                struct.pack_into('<H', self.ram, 0xFF71C, 0)       # random-encounter step counter
            p = self.pos()
            if p != last:
                last, still = p, time.time()
            elif time.time() - still > .16:
                break
            time.sleep(.001)
        self.press(k, False)
        time.sleep(.05)
        return self.pos() != first

    def go(self, goals, limit=240):
        goals, start, t0, fails = set(goals), self.u16(MAP), time.time(), collections.Counter()
        while time.time() - t0 < limit:
            if not self.wait():
                return False
            if self.u16(MAP) != start:
                return True
            me = self.pos()
            if (me[0] >> 4, me[1] >> 4) in goals:
                return True
            p = self.path(goals)
            if not p:                                    # the map may still be settling
                time.sleep(1)
                p = self.path(goals)
            if not p:
                print('no path from', me, 'learned', sorted(self.blocked[start]))
                return False
            k, n = p[0][0], 0                             # longest straight run
            while n + 1 < len(p) and p[n + 1][0] == k:
                n += 1
            tx, ty = p[n][1:]
            (dx, dy), slack = DIRS[k], 10 if n > 1 else 4

            def done():
                x, y = self.pos()
                return ((tx - x) * dx <= slack * 8 if dx else (ty - y) * dy <= slack * 4) or self.u16(MAP) != start
            if self.trace:
                print('  at', me, k, 'to', (tx, ty), end=' ')
            moved = self.hold(k, done)
            if self.trace:
                print('->', self.pos(), flush=True)
            if moved or self.battle():
                continue
            if self.u16(MAP) != start:
                return True
            ahead = p[0][1] >> 3, p[0][2] >> 2
            fails[ahead] += 1
            if self.free():                              # no box open: something stands there
                if fails[ahead] > 1:
                    self.blocked[start].add(ahead)
            else:
                self.talk(60)
        print('walk timed out')
        return False

    def travel(self, goal):
        """Cross maps to GOAL along tools/debug/world.json, replanning after every transition."""
        g = {int(k): list(v) for k, v in json.loads((Path(__file__).parent / 'world.json').read_text()).items()}
        # story flags swap some map ids; the variants are the same place
        for a, b in VARIANTS:
            for k, v in g.items():
                if a in v or b in v:
                    g[k] = sorted(set(v) | {a, b})
            g[a] = g[b] = sorted(set(g[a]) | set(g[b]))
        closed, visits = set(), collections.Counter()
        for _ in range(60):
            if not self.wait():
                return False
            here = self.u16(MAP)
            if here == goal or any({here, goal} == set(v) for v in VARIANTS):
                print('arrived', self.where())
                return True
            visits[here] += 1
            if visits[here] > 3:
                print('going in circles at', here)
                return False
            prev, q = {here: None}, collections.deque([here])
            while q:
                n = q.popleft()
                for m in g.get(n, []):
                    if m not in prev and (n, m) not in closed:
                        prev[m] = n
                        q.append(m)
            if goal not in prev:
                print('no route from', here, 'closed', closed)
                return False
            p = [goal]
            while prev[p[-1]] is not None:
                p.append(prev[p[-1]])
            nxt = p[-2]
            here_exits = {a & 0xff for r in self.field() for a, _ in r if a & 0x8000}
            ids = [x for x in [nxt, *(x for v in VARIANTS if nxt in v for x in v)] if x in here_exits]
            print('route', p[::-1], flush=True)
            if not ids or not self.command(f'exit:{ids[0]}') or self.u16(MAP) == here and not self.settle(here):
                closed.add((here, nxt))
            time.sleep(.5)
            self.talk(6)
        return False

    def settle(self, old, tries=30):
        for _ in range(tries):
            if self.u16(MAP) != old:
                time.sleep(.4)
                return True
            time.sleep(.1)
        return False

    # --- dialogue and fights
    def assist(self):
        b = self.u32(0xFEACC)
        if not b or self.fair:
            return
        for i in range(12):
            r = (b & 0x1fffff) + i * 0x44
            hp, top = self.u16(r + 0x24), self.u16(r + 0x26)
            if not 0 < top < 10000 or hp > top:
                continue
            if i < 3 and hp:
                struct.pack_into('<H', self.ram, r + 0x24, top)
            elif i >= 3 and hp > 1:
                struct.pack_into('<H', self.ram, r + 0x24, 1)

    def free(self):
        """Can Ichigo walk? Try a tiny step each way."""
        if not self.ready():
            return False
        a = self.pos()
        time.sleep(.4)
        if self.pos() != a:                              # a scene is walking Ichigo
            return False
        for k in 'ASDW':
            self.key(k, 35)
            if self.pos() != a:
                return True
        return False

    def talk(self, n):
        start, fought = self.u16(MAP), False
        for i in range(n):
            if self.battle():
                if not fought:
                    print('battle', self.where())
                    self.shot()
                fought = True
                self.assist()
            self.key('L', 45)
            if i % 16 == 15:
                self.shot()
            if i % 6 == 5 and not self.battle() and self.free():
                return
            if self.u16(MAP) != start:
                start = self.u16(MAP)
                print('now', self.where())

    def command(self, s):
        op, _, arg = s.partition(':')
        if op == 'map':
            self.draw()
        elif op == 'exit':
            f = self.field()
            g = [(x, y) for y, r in enumerate(f) for x, (a, _) in enumerate(r) if a & 0x8000 and a & 0xff == int(arg)]
            here = self.u16(MAP)
            ok = bool(g) and self.go(g)
            if ok and self.u16(MAP) == here and not self.settle(here, 6):
                for k in 'WASD':                         # on the exit tile: push outwards
                    self.hold(k, lambda: self.u16(MAP) != here, .6)
                    if self.settle(here, 4):
                        break
            print(s, 'ok' if ok else 'FAILED', self.where(), self.tile())
        elif op == 'event':
            f = self.field()
            g = [(x, y) for y, r in enumerate(f) for x, (a, _) in enumerate(r) if a and a & 0xfff == int(arg, 16)]
            print(s, 'ok' if g and self.go(g) else 'FAILED', self.where(), self.tile())
        elif op == 'to':
            print(s, 'ok' if self.go([tuple(map(int, arg.split(',')))]) else 'FAILED', self.where(), self.tile())
        elif op == 'actor':
            x, y = next((x, y) for i, x, y, _ in self.actors() if i == int(arg))
            near = [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
            ok = self.go(near)
            mx, my = self.tile()
            k = ('D' if x > mx else 'A') if abs(x - mx) >= abs(y - my) else ('S' if y > my else 'W')
            self.key(k, 60)
            self.key('L', 60)
            print(s, ok, self.where(), self.tile())
        elif op == 'go':
            self.travel(int(arg))
        elif op == 'talk':
            self.talk(int(arg or 60))
        else:
            return False
        return True


if __name__ == '__main__':
    root, *cmds = sys.argv[1:]
    n = Nav(root)
    if '--fair' in cmds:
        cmds.remove('--fair')
        n.fair = True
    if '--trace' in cmds:
        cmds.remove('--trace')
        n.trace = True
    try:
        for s in cmds:
            if not n.command(s):
                if s == '!':
                    n.shot()
                elif s.isdigit():
                    time.sleep(int(s) / 1000)
                else:
                    k, _, ms = s.partition(':')
                    n.key(k, int(ms or 65))
    finally:
        n.shot()
        n.sheet()
