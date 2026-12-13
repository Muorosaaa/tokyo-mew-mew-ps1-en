"""Stage approved UI changes from the verified English v1.7.1 archive."""
from pathlib import Path
import hashlib
import sys
import tempfile
import build_gfx, g_buttons, lz, lzlead, repack

def main(source,target):
    base=Path(source).read_bytes()
    if hashlib.sha1(base).hexdigest()!='060770654b2a3f1b08f5835f452260126e86a0bc':
        raise SystemExit('Expected D_SYSTEM.BIN from v1.7.1')
    original=(g_buttons.ROOT/'orig/D_SYSTEM.BIN').read_bytes()
    _,o=repack.entries(base)
    assert o==repack.entries(original)[1] and len(base)==len(original)
    def job(i):
        def draw(g):
            g.d[:]=lz.decompress(base,o[i]+4,10**8)[0]
            g_buttons.apply(g,i)
        return draw
    jobs={i:job(i) for i in g_buttons.ENTRIES}
    with tempfile.TemporaryDirectory(dir=Path(target).parent) as tmp:
        part=Path(tmp)/'part.bin'
        count,extra,_=build_gfx.build('D_SYSTEM',jobs,part,leadlimit=True)
        if count!=len(jobs) or extra:
            raise SystemExit('Incomplete build')
        packed=part.read_bytes()
        result=bytearray(base)
        for i in jobs:
            s,e=o[i:i+2]
            lead=lzlead.lead_profile(packed,s+4,0)
            limit=lzlead.lead_profile(original,s+4,0)
            print(i,lead,limit,flush=True)
            assert lead<=limit
            result[s:e]=packed[s:e]
        part.write_bytes(result)
        part.replace(target)

if __name__=='__main__':
    main(*sys.argv[1:])
