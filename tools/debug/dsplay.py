"""Drive an isolated portable DuckStation on Windows without taking focus.

  python -X utf8 tools/debug/dsplay.py start DUCKDIR GAME.chd OUTDIR
  python -X utf8 tools/debug/dsplay.py run DUCKDIR STEP..
  python -X utf8 tools/debug/dsplay.py stop DUCKDIR

Keys go to the window with PostMessage. RAM is read through DuckStation's
shared memory export ([Hacks] ExportSharedMemory, switched on by `start`).
Steps:
  L K J I P W A S D   pad (circle cross square triangle start, up left down right)
  W+D:600             hold keys for 600 ms       400   wait 400 ms
  F2 F3 F4            save state, load state, toggle fast forward
  !                   screenshot                 m30   tap circle 30 times
  t30                 tap circle up to 30 times, stop when the map changes
Every `run` ends with a screenshot. The shots of one run are joined in
OUTDIR/sheet.png; each is labelled with the map id, entrance and day.
"""
import ctypes as c, json, mmap, shutil, struct, subprocess, sys, time
from pathlib import Path

u = c.windll.user32
MAP, DAY, ENTRANCE = 0xFF708, 0xFF83A, 0xFF826


def windows(pid):
    found = []

    @c.WINFUNCTYPE(c.c_bool, c.c_void_p, c.c_void_p)
    def visit(h, _):
        p = c.c_uint()
        u.GetWindowThreadProcessId(c.c_void_p(h), c.byref(p))
        if p.value == pid and u.IsWindowVisible(c.c_void_p(h)):
            name = c.create_unicode_buffer(512)
            u.GetWindowTextW(c.c_void_p(h), name, 512)
            found.append((h, name.value))
        return True

    u.EnumWindows(visit, 0)
    return found


def exe_of(pid):
    k = c.windll.kernel32
    h = k.OpenProcess(4096, False, pid)
    b = c.create_unicode_buffer(2048)
    ok = k.QueryFullProcessImageNameW(h, 0, b, c.byref(c.c_ulong(2048)))
    return Path(b.value).resolve() if ok else None


class Duck:
    def __init__(self, root):
        self.root = Path(root).resolve()
        info = json.loads((self.root / 'dsplay.json').read_text())
        self.pid, self.out = info['pid'], Path(info['out'])
        assert exe_of(self.pid) == exe(self.root), 'DuckStation is not running'
        wins = windows(self.pid)
        assert wins, 'no window'
        # the game window, not a dialog
        self.h = max(wins, key=lambda w: self.area(w[0]))[0]
        self.ram = mmap.mmap(-1, 0x200000, tagname=f'duckstation_{self.pid}')
        self.shots = []

    @staticmethod
    def area(h):
        r = (c.c_long * 4)()
        u.GetWindowRect(c.c_void_p(h), r)
        return (r[2] - r[0]) * (r[3] - r[1])

    def u16(self, a):
        return struct.unpack_from('<H', self.ram, a)[0]

    def where(self):
        return f'map {self.u16(MAP)} d{self.u16(DAY)} {self.u16(0xFF70C)},{self.u16(0xFF70E)}'

    def key(self, k, ms=65):
        vs = [111 + int(a[1:]) if a[0] == 'F' and a[1:] else ord(a) for a in k.split('+')]
        for down in (True, False):
            for v in vs:
                lp = 1 + (u.MapVirtualKeyW(v, 0) << 16) + (0 if down else 0xC0000000)
                assert u.PostMessageW(c.c_void_p(self.h), 256 if down else 257, v, c.c_void_p(lp))
            time.sleep(ms / 1000 if down else .045)

    def shot(self):
        folder = self.root / 'screenshots'
        before = set(folder.glob('*.png'))
        self.key('F10', 48)
        for _ in range(40):
            fresh = set(folder.glob('*.png')) - before
            if fresh:
                time.sleep(.1)
                name = self.out / f'{len(list(self.out.glob("[0-9]*.png"))) + 1:04d}.png'
                shutil.move(str(fresh.pop()), name)
                self.shots.append((name, self.where()))
                return
            time.sleep(.035)
        print('screenshot missed', self.where())

    def run(self, steps):
        with open(self.out / 'inputs.txt', 'a') as f:
            print(' '.join(steps), file=f)
        for s in steps:
            if s == '!':
                self.shot()
            elif s.isdigit():
                time.sleep(int(s) / 1000)
            elif s[0] in 'mt':
                start = self.u16(MAP)
                for i in range(int(s[1:])):
                    self.key('L', 50)
                    if i % 24 == 23:
                        self.shot()
                    if s[0] == 't' and self.u16(MAP) != start:
                        break
            else:
                k, _, ms = s.partition(':')
                self.key(k, int(ms or 65))
        self.shot()
        self.sheet()

    def sheet(self):
        from PIL import Image, ImageDraw
        cols = min(4, len(self.shots)) or 1
        rows = -(-len(self.shots) // cols)
        im = Image.new('RGB', (cols * 324, max(rows, 1) * 254))
        d = ImageDraw.Draw(im)
        for i, (p, text) in enumerate(self.shots):
            x, y = i % cols * 324, i // cols * 254
            im.paste(Image.open(p).convert('RGB').resize((320, 240)), (x, y + 12))
            d.text((x + 2, y), f'{p.stem}  {text}', fill='yellow')
        im.save(self.out / 'sheet.png')
        print(' | '.join(f'{p.stem} {t}' for p, t in self.shots))


def exe(root):
    return next(Path(root).resolve().glob('duckstation-qt*.exe')).resolve()


def start(root, game, out):
    root, out = Path(root).resolve(), Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    assert (root / 'portable.txt').exists(), 'not a portable DuckStation'
    ini = root / 'settings.ini'
    text = ini.read_text(encoding='utf-8')
    if 'ExportSharedMemory' not in text:
        ini.write_text(text.rstrip() + '\n\n[Hacks]\nExportSharedMemory = true\n', encoding='utf-8')
    si = subprocess.STARTUPINFO()
    si.dwFlags, si.wShowWindow = subprocess.STARTF_USESHOWWINDOW, 4  # show, no activate
    p = subprocess.Popen([str(exe(root)), '-batch', '--', str(Path(game).resolve())],
                         cwd=root, startupinfo=si)
    (root / 'dsplay.json').write_text(json.dumps({'pid': p.pid, 'out': str(out)}))
    time.sleep(6)
    print('pid', p.pid, windows(p.pid))


if __name__ == '__main__':
    cmd, root, *rest = sys.argv[1:]
    if cmd == 'start':
        start(root, *rest)
    elif cmd == 'run':
        Duck(root).run(rest)
    elif cmd == 'stop':
        duck = Duck(root)
        u.PostMessageW(c.c_void_p(duck.h), 16, 0, 0)
