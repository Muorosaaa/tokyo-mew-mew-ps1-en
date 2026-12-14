"""Show or change the disc image a DuckStation savestate belongs to.

  python -X utf8 tools/debug/dsstate.py STATE.sav                  print the disc path(s) in it
  python -X utf8 tools/debug/dsstate.py STATE.sav DISC.chd OUT.sav copy of the state that uses DISC.chd

Loading a state makes DuckStation switch to the disc named inside it, whatever disc was booted. A state from an older
build therefore keeps testing the older build. The new path must be exactly as long as the old one (hard-link the disc
to a name of the right length); the state must be saved uncompressed. The program (EXE) in RAM stays the old one, and so
does the script of the current map: only what loads afterwards comes from the new disc.
"""
import re, sys
from pathlib import Path


def discs(d):
    return sorted(set(re.findall(rb'[A-Z]:\\[^\x00-\x1f]{3,250}?\.(?:chd|cue|bin)', d)))


if __name__ == '__main__':
    data = Path(sys.argv[1]).read_bytes()
    found = discs(data)
    print('in state:', [p.decode('utf-8') for p in found])
    if len(sys.argv) > 2:
        disc = Path(sys.argv[2]).resolve()
        assert disc.exists(), disc
        new = str(disc).encode('utf-8')
        assert len(found) == 1 and len(found[0]) == len(new), f'path must be {len(found[0])} bytes, is {len(new)}'
        Path(sys.argv[3]).write_bytes(data.replace(found[0], new))
        print('wrote', sys.argv[3], 'for', disc)
