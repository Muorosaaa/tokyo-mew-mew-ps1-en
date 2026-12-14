"""Title and command lettering and battle labels, applied after localization."""
from pathlib import Path
import numpy as np
import gedit
import repack

ROOT = Path(__file__).resolve().parents[1]
TITLE = (4,5,6,7,11,12,13,14,15,16)
COMMANDS = (145,149,146,147,148,132,213)
ENTRIES = (0,2,9)

# Narrow lettering for the two long titles. Allow one pixel between glyphs.
ROWS = dict(S='7cce33e', E='fcceccf', x='0099699',
            p='00e999e88', l='3333333', o='0069996', r='0076666',
            e='0069f87', u='0099997', n='00e9999', d='1179997')

def long_title(text):
    pieces=[]
    for c in text:
        rows=([99,119,127,107,99,99,99] if c=='M' else
              [0] if c==' ' else [int(x,16) for x in ROWS[c]])
        mask=np.zeros((9,7),bool)
        for y,v in enumerate(rows):
            mask[y]=[v>>b & 1 for b in range(6,-1,-1)]
        glyph=mask[:,mask.any(0)] if c!=' ' else mask[:,:2]
        if text=='Sound Mode' and c not in 'SM ':
            glyph=np.pad(glyph,((0,0),(0,1)))
            glyph[:,1:] |= glyph[:,:-1].copy()
        pieces.append(glyph)
        pieces.append(np.zeros((9,1),bool))
    return np.hstack(pieces[:-1])

def buttons(g,n):
    original=gedit.Gfx('',repack.raw((ROOT/'orig/D_SYSTEM.BIN').read_bytes(),n))
    ids=TITLE if n==9 else COMMANDS
    width=g.px(ids[0]).shape[1]-28
    bg=np.tile(np.array([10,6,8,10,5,5,5,5,5,5,5,5,5,6,8,10])[:,None],(1,width))
    for k in (TITLE if n==9 else (145,146,147,148,149,132,213,54,150,151)):
        ref=original.px(k)[:,14:-14]
        for edge in (slice(0,4),slice(-4,None)):
            side=ref[:,edge]
            bg[:,edge][side>=5]=side[side>=5]
    for i in ids:
        px=g.px(i)
        r=px[:,14:-14]
        if n==9 and i in (6,14):
            mask=long_title('Explore Mode' if i==6 else 'Sound Mode')
            y,x=np.where(mask)
            y+=4
        else:
            y,x=np.where(np.isin(r,[1,2]))
            y+=1
        x=x-x.min()+(width-2-(x.max()-x.min()))//2
        assert min(x)>0 and max(x)+1<width and max(y)<14
        r[:]=bg
        r[y,x-1]=3
        r[y+1,x+1]=4
        r[y+1,x]=4
        r[y,x+1]=4
        r[y,x]=np.where(y>=11,2,1)
        g.put(i,px)

def apply(g,n):
    if n==2:
        for i in range(1,24,2):
            p=g.px(i)
            y,x=np.where(p)
            dx=max(0,(44-(x.max()+1))//2) if i<13 else 0
            assert y.max()+2<p.shape[0] and x.max()+dx<p.shape[1]
            g.put(i,np.roll(p,(2,dx),(0,1)))
    else:
        buttons(g,n)
        if n==0:
            p=g.px(78)
            # The source label starts at screen y=59. Leave a clear row
            # under the Spirit hearts (last pixel at y=61).
            assert not p[-4:].any()
            g.put(78,np.roll(p,4,0))
