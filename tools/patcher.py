"""Rebuild one script entry with translated messages.
Lines that fit go in place (padded with no-op 0x23). Lines that don't fit are moved
into 'caves' carved from other messages' spare space, reached via op 01 (rel jump).
op 01 lo hi : pc = addr + 1 + s16
"""
import os as _os; _ROOT=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import struct,sys
sys.path.insert(0,_ROOT+'/tools')
from sdis import textlen
from encode import encode
NOP=0x23
def find_messages(e):
    from table import load
    T=load(); out=[]; i=0
    while i<len(e)-4:
        if e[i]==0x78:
            m=e[i+1]; h=2+(2 if m&1 else 0)
            p=i+h
            if p<len(e) and (0xf0<=e[p]<=0xfa or e[p] in (0,0xfd)) :
                try: n=textlen(e,p)
                except IndexError: n=0
                body=e[p:p+n-1]
                # validate: all 2-byte codes known
                ok=n>1; j=0
                while ok and j<len(body):
                    b=body[j]
                    if 0xf0<=b<=0xfa:
                        ok=((b-0xf1)*256+body[j+1]) in T; j+=2
                    elif b==0xfc: j+= 5 if body[j+2]==0x3c else 3
                    elif 0x4b<=b<0xf0 or b in (0xfb,0xfe): ok=False
                    else: j+=1
                if ok:
                    out.append(dict(at=i,hdr=e[i:p],text_at=p,end=p+n,spk=(e[i+2] if m&1 else None),mode=m)); i=p+n; continue
        i+=1
    return out
def jmp(at,target):
    v=target-(at+1); assert -32768<=v<32768
    return b'\x01'+struct.pack('<h',v)
# Fallback when no cave fits (2026-11-10): the box before an overlong box is often a consecutive box of the same
# speech with spare bytes. Repack [prev box][next-box commands][this box] into their combined span, sliding the
# 14-byte "next box" command block (7b lo hi = wait for button, 1f 0c lo hi = voice clip, 1f 08 0a 04 00, 28 00)
# left. Only when that block matches exactly and no jump or header entry anywhere in the entry lands on a command
# inside the span (bytes inside text strings are skipped as sources, and targets inside the two texts are ignored).
import re as _re
BOXGAP=_re.compile(rb'\A(\x7b..\x1f\x0c..\x1f\x08\x0a\x04\x00\x28\x00)?\Z',_re.S)   # or nothing: boxes back to back
def _lands_in(e,lo,hi,skip,msgs,texts):
    from sdis import JUMPS
    intext=lambda x:any(a<=x<b for a,b in texts)
    inmsg=[(mm['at'],mm['end']) for mm in msgs]
    for i in range(len(e)-4):
        if skip[0]<=i<skip[1] or e[i] not in JUMPS or any(a<=i<b for a,b in inmsg): continue
        pos,size=JUMPS[e[i]]
        if size!=2: continue
        rel=struct.unpack_from('<h',e,i+pos)[0]
        for t in (i+1+rel,i+pos+rel,i+rel,i+pos+2+rel):
            if lo<t<=hi and not intext(t): return True     # code never jumps into the middle of a text string
    v=struct.unpack_from('<H',e,0)[0]                       # self-relative u16 header table (entry points)
    if v and not v%2 and v<len(e) and v<=0x400:
        for kk in range(v//2):
            t=2*kk+struct.unpack_from('<H',e,2*kk)[0]
            if lo<t<=hi and not intext(t): return True
    return False
def borrow_run(e,orig,msgs,tr,k,free,runs,caved):
    """Repack neighbouring boxes around message k into their combined span, commands between them included.
    Pairs first (previous, then next), then longer runs. Everything is laid out again from the ORIGINAL bytes, so a
    run may swallow an earlier one, but only whole: repacking half of it erased the box set-up the first repack had
    moved into the neighbour's slot, and the game hung on the next box (entry 6 lines 197-199, v1.6-v1.7.1).
    `caved` = messages that were moved out or whose spare space holds a moved line; never touch those."""
    body=lambda j: msgs[j]['hdr']+encode(tr[j])+b'\xff'
    for size in (2,3,4):
        for i in range(k-size+1,k+1):
            run=range(i,i+size)
            if i<0 or i+size>len(msgs) or any(j not in tr or j in caved or orig[msgs[j]['at']]!=0x78 for j in run): continue
            if any(set(r)&set(run) and not set(r)<=set(run) for r in runs): continue
            inrun=set(x for r in runs if set(r)<=set(run) for x in r)
            if any(j!=k and j not in inrun and len(body(j))>msgs[j]['end']-msgs[j]['at'] for j in run): continue
            if any(msgs[j]['end']>msgs[j+1]['at'] for j in run[:-1]): continue     # extra_sce messages are appended
            gaps=[orig[msgs[j]['end']:msgs[j+1]['at']] for j in run[:-1]]+[b'']
            if not all(BOXGAP.match(g) for g in gaps): continue
            lo,hi=msgs[i]['at'],msgs[run[-1]]['end']
            new=b''.join(body(j)+g for j,g in zip(run,gaps))
            if len(new)>hi-lo: continue
            if _lands_in(orig,lo,hi,(lo,hi),msgs,[(msgs[j]['text_at'],msgs[j]['end']) for j in run]): continue
            e[lo:hi]=new+bytes([NOP])*(hi-lo-len(new))
            free[:]=[f for f in free if not (lo<=f[0]<hi)]
            runs[:]=[r for r in runs if not set(r)<=set(run)]+[run]
            return True
    return False
def rebuild(e,msgs,tr):
    e=bytearray(e)
    orig=bytes(e); over=[]; free=[]; runs=[]; caved=set()
    for k,m in enumerate(msgs):
        if k not in tr:
            continue
        body=m['hdr']+encode(tr[k])+b'\xff'
        slot=m['end']-m['at']
        if len(body)<=slot:
            e[m['at']:m['end']]=body+bytes([NOP])*(slot-len(body))
            if slot-len(body)>=8: free.append([m['at']+len(body),m['end']])
        else:
            over.append((k,body))
    # place overflow
    for k,body in sorted(over,key=lambda x:-len(x[1])):
        m=msgs[k]; need=len(body)+3
        cave=None
        for f in sorted(free,key=lambda f:f[1]-f[0]):
            if f[1]-f[0]>=need+3: cave=f; break
        if cave is None:
            if borrow_run(e,orig,msgs,tr,k,free,runs,caved): continue
            raise RuntimeError('no space for msg %d (%d bytes)'%(k,need))
        a,b=cave
        caved.update(j for j,mm in enumerate(msgs) if mm['at']<=a<mm['end'] or j==k)
        e[a:a+3]=jmp(a,b)                 # guard: skip over cave
        c=a+3
        e[c:c+len(body)]=body
        e[c+len(body):c+len(body)+3]=jmp(c+len(body),m['end'])   # back to after original slot
        cave[0]=c+len(body)+3
        # keep the guard valid: the remaining region now starts after our code; next cave adds its own guard
        slot=m['end']-m['at']
        e[m['at']:m['end']]=jmp(m['at'],c)+bytes([NOP])*(slot-3)
    verify(orig,bytes(e),msgs,tr)
    return bytes(e),len(over)
def verify(orig,new,msgs,tr):
    """Walk every translated message in the built entry the way the game does: our no-ops and jumps are skipped, then
    the header + text must be there, and the commands between two messages must come next, byte for byte."""
    def skip(p,stop):
        for _ in range(64):
            if p==stop: return p
            if new[p]==NOP: p+=1
            elif new[p]==0x01: p=p+1+struct.unpack_from('<h',new,p+1)[0]
            else: return p
        raise RuntimeError('endless jumps at %x'%p)
    moved=None                                     # where message k starts if its predecessor was repacked
    order=sorted(range(len(msgs)),key=lambda k:msgs[k]['at'])
    for i,k in enumerate(order):
        m=msgs[k]
        want=m['hdr']+encode(tr[k])+b'\xff' if k in tr else orig[m['at']:m['end']]
        p=skip(m['at'] if moved is None else moved,-1) if k in tr else m['at']
        if new[p:p+len(want)]!=want: raise RuntimeError('msg %d: text missing at %x'%(k,p))
        end=msgs[order[i+1]]['at'] if i+1<len(order) else len(orig)
        gap=orig[m['end']:end]; moved=None
        if k not in tr:
            if new[m['end']:end]!=gap: raise RuntimeError('code after msg %d changed'%k)
            continue
        p=skip(p+len(want),m['end'])
        if p==m['end'] and new[p:end]==gap: continue          # normal: back at the untouched code
        if new[p:p+len(gap)]!=gap: raise RuntimeError('code after msg %d lost (%x)'%(k,p))
        moved=p+len(gap)                                      # repacked: code and next message slid left
