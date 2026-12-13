"""Rebuild just the approved D_SYSTEM graphics on top of the v1.6 archive.

Usage: python -X utf8 tools/build_polish.py path/to/v1.6/D_SYSTEM.BIN
Reads the previous English graphics to retain the exact user artwork,
palette and other labels even without the original Linux font set.
"""
import hashlib
import sys
import tempfile
from pathlib import Path

import build_gfx
import g_polish
import lzlead
import repack
from lz import decompress

ROOT = Path(__file__).resolve().parents[1]


def main(path):
    before = Path(path).read_bytes()
    if hashlib.sha1(before).hexdigest() != '9bf754b29f14439eb359e9d65ef8f4869121de3a':
        raise SystemExit('Expected the v1.6 English D_SYSTEM.BIN')
    orig = (ROOT / 'orig/D_SYSTEM.BIN').read_bytes()
    _, offsets = repack.entries(orig)
    assert len(before) == len(orig) and offsets == repack.entries(before)[1]

    def redraw(index):
        def job(g):
            data, _ = decompress(before, offsets[index]+4, 10**8)
            assert len(g.d) == len(data)
            # The English archive already contains the correct palette and labels.
            g.d[:] = data
            g_polish.apply(g, index)
        return job

    jobs = {i:redraw(i) for i in g_polish.ENTRIES}
    target = ROOT / 'build/D_SYSTEM.BIN'
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        part = Path(tmp)/'part.bin'
        count, extra, _ = build_gfx.build('D_SYSTEM',jobs,part,leadlimit=True)
        if count != len(jobs) or extra:
            raise SystemExit('Incomplete graphics build')
        packed = part.read_bytes()
        result = bytearray(before)
        for i in jobs:
            start = offsets[i]
            end = min(x for x in offsets if x > start)
            original_lead = lzlead.lead_profile(orig,start+4,0)
            lead = lzlead.lead_profile(packed,start+4,0)
            print(i, lead, original_lead, flush=True)
            assert lead <= original_lead, i
            result[start:end] = packed[start:end]
        assert len(result) == len(before)
        part.write_bytes(result)
        part.replace(target)


if __name__ == '__main__':
    main(sys.argv[1])
