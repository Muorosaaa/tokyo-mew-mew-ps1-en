"""Approved v1.7 D_SYSTEM artwork. Requires Verdana Bold for banners."""
import os
import numpy as np
import gedit, g_batch2, g_loc

# Seven-pixel letters with two extra rows for descenders. Each hex digit
# describes one bitmap row, cropped to ink width with a one-dot bearing.
bits=dict(I='7222227',A='699f999',L='4444447',P='e99e888',F='f88e888',
          Z='f11248f',R='e99ea99',a='0061757',b='88e999e',c='0034443',d='1179997',
          e='0069f87',f='1227222',g='007999716',h='88e9999',i='1011111',j='101111116',
          k='4445655',n='00e9999',o='0069996',r='0034444',t='0272221',
          u='0099997',y='009999716',z='0071247')
def letter(c):
    if c==' ':return np.zeros((9,2),bool)
    if c in 'Mmw':
        pattern={'M':[17,27,21,21,17,17,17],'m':[0,0,26,21,21,21,21],
                 'w':[0,0,17,17,21,21,10]}[c]
    else:pattern=[int(x,16) for x in bits[c]]
    g=np.zeros((9,5),bool)
    for y,v in enumerate(pattern):g[y]=[(v>>k)&1 for k in range(4,-1,-1)]
    x=np.where(g.any(0))[0]
    return g[:,x.min():x.max()+1]
def names(g,i):
    px=g.px(i);ink=int(px.max());px[:]=0
    mask=np.hstack([np.hstack([letter(c),np.zeros((9,1),bool)]) for c in g_batch2.LABELS[i]])[:,:-1]
    assert mask.shape[1]<=78,(i,mask.shape)
    gedit.render(px,mask,1,4,[1]*9,rings=[(ink,1)])
    g.put(i,px)
def boot(g,i):
    px=g.px(i)
    rect=px[127:200,:153]
    for k,v in [(166,156),(168,158),(58,139)]:rect[rect==k]=v
    g.put(i,px)
gedit.FONTS['banner']=os.environ.get('TMM_VERDANA_BOLD', 'C:/Windows/Fonts/verdanab.ttf')
def banner(g,i,j):
    px=g.px(i);px[:]=0;w=px.shape[1]
    lines={0:['Strolling','Woods'],2:['Forest of','Truth'],4:['Singing Wind','Plains'],
           5:['Iceberg','Hideout'],7:['Mountain','Path'],11:['Lovely','Flower Field']}.get(j,[g_loc.NAMES[j]])
    opts=[('banner',sz,0) for sz in range(17 if len(lines)==1 else 14,8,-1)]
    gedit.text_block(px,lines,(5,4,w-5,34),opts,[4,5,5,6,6,6,6,7],rings=[(1,1),(8,2)],shadow=(9,1,1),gap=6)
    g.put(i,px)

def apply(g,n):
    if n==0:
        for i in range(115,121):
            names(g,i)
    elif n==55:
        boot(g,0)
    elif n==33:
        for i in range(15):
            banner(g,i,i)
    elif 83<=n<=97:
        banner(g,0,n-83)
    else:
        raise ValueError(n)

ENTRIES=(0,55,33,*range(83,98))
# The optimal stream for Forest of Truth hangs on entry despite matching
# the original peak lead. Keep the greedy stream tested in DuckStation.
OPTIMAL=frozenset(ENTRIES)-{0,85}
