"""Preview the v1.6 menu ballot from the repo root. Never write to build/ or tr/.

Run python -X utf8 tools/menu_preview.py [pack] on the original v1.6 build.
The optional packing probe uses a temporary archive and can take several minutes.
The local review page reads work/menu_review/cards.json. Do not regenerate a
submitted ballot with different proposals.
"""
import sys, json, io, base64
import numpy as np
from PIL import Image
sys.path[:0]=['tools','tr']
import gedit, g_loc, g_batch2, repack, build, blk_menu, jpblock, limits
from lz import decompress
from pathlib import Path
out=Path('work/menu_review')
out.mkdir(parents=True,exist_ok=True)
arc=Path('build/D_SYSTEM.BIN').read_bytes()
offset=repack.entries(arc)[1]
data=[]
def gfx(n):
    return gedit.Gfx('',decompress(arc,offset[n]+4,10**8)[0])
def show(g,i):
    px=g.px(i)
    rgba=np.array(g.pal(i),dtype=np.uint8)[px]
    rgba[:,:,3]=np.where((px==0)&(px.shape!=(240,320)),0,255)
    return Image.fromarray(rgba)
def png(im):
    f=io.BytesIO();im.save(f,'PNG');return 'data:image/png;base64,'+base64.b64encode(f.getvalue()).decode()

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
gedit.FONTS['banner']='C:/Windows/Fonts/verdanab.ttf'
def banner(g,i,j):
    px=g.px(i);px[:]=0;w=px.shape[1]
    lines={0:['Strolling','Woods'],2:['Forest of','Truth'],4:['Singing Wind','Plains'],
           5:['Iceberg','Hideout'],7:['Mountain','Path'],11:['Lovely','Flower Field']}.get(j,[g_loc.NAMES[j]])
    opts=[('banner',sz,0) for sz in range(17 if len(lines)==1 else 14,8,-1)]
    gedit.text_block(px,lines,(5,4,w-5,34),opts,[4,5,5,6,6,6,6,7],rings=[(1,1),(8,2)],shadow=(9,1,1),gap=6)
    g.put(i,px)
def preview(n,ids,fn,label,why,scale):
    g=gfx(n)
    pair=[]
    for i in ids:
        before=show(g,i);fn(g,i);after=show(g,i)
        pair.append((before,after))
    w=max(a.width for a,b in pair);h=sum(a.height for a,b in pair)
    result=[]
    for col in [0,1]:
        img=Image.new('RGBA',(w,h));y=0
        for p in pair:
            im=p[col];img.paste(im,((w-im.width)//2,y));y+=im.height
        result.append(img)
    key='G'+str(len(data)+1)
    data.append(dict(id=key,title=label,why=why,images=list(map(png,result)),width=w*scale))
    sheet=Image.new('RGB',((2*w+6)*scale,h*scale),'#443851')
    for i,a in enumerate(result):
        a=a.resize((w*scale,h*scale),Image.Resampling.NEAREST)
        sheet.paste(a,(i*(w+6)*scale,0),a)
    sheet.save(out/(key+'.png'))
def graphics():
    preview(0,range(115,121),names,'Character names','Even out the letter spacing and align all six names. Each full name keeps its own outline color and fits the original 80 × 16 tile.',5)
    preview(55,[0],boot,'Boot warning','Use a deeper rose edge behind the white letters. Keep the wording, character art and stars intact.',1)
    preview(33,range(15),lambda g,i:banner(g,i,i),'Location banners','Remove the extra orange stroke that joins letters. Leave more space between lines and balance the longest location names.',2)
def pack():
    import build_gfx,tempfile
    def redraw(n):
        def job(g):
            base=gfx(n)
            assert len(g.d)==len(base.d)
            g.d[:]=base.d
            if n==0:
                for i in range(115,121):names(g,i)
            elif n==55:boot(g,0)
            elif n==33:
                for i in range(15):banner(g,i,i)
            else:banner(g,0,n-83)
        return job
    jobs={n:redraw(n) for n in [0,55,33,*range(83,98)]}
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        result=build_gfx.build('D_SYSTEM',jobs,str(Path(tmp)/'probe.bin'),leadlimit=True)
        print(result)
        assert result[0]==len(jobs), 'Skipped graphics entries require review'
def menus():
    raw=jpblock.read_raw(Path('orig/SLPM_871.78').read_bytes(),0x107e9,256)
    keys=[jpblock.dec(r) for r in raw]
    old=blk_menu.TR.copy()
    def add(section,i,title,en,why):
        jp=keys[i];current=old[jp]
        assert current!=en
        blk_menu.TR[jp]=en
        data.append(dict(id='M'+str(i),title=title,section=section,old=current,new=en,why=why,
                         jp=jp.replace('/','\n'),ids=[n for n,k in enumerate(keys) if k==jp]))
    def battle(*a):add("Battle",*a)
    def field(*a):add("Field",*a)
    def area(*a):add("Places",*a)
    battle(58,'Items','Use an item instead\nof attacking.','Match the wording of the Skills command.')
    battle(60,'Switch','Swap with a reserve member.','The party screen calls the group Reserve.')
    battle(61,'Special','Spend “Spirit” to unleash a\npowerful move. Some moves\nrequire teammates.','Explain when other party members are involved.')
    battle(62,'Wait','Wait to gain a little “Spirit.”','Lead with what the player gains by waiting.')
    battle(63,'Run',"Try to escape if you're losing.\nYou might not get away！",'Keep the warning that escape can fail and avoid repeating “run.”')
    field(35,'Item Trade reward','Got {fcffff} Item Points！','Use the same reward format as the fixed point bonuses. The number comes from the game.')
    field(38,'Empty party','Choose at least one member\nfor your “Active Party.”','Tell the player how to fix an empty lineup.')
    field(50,'Skills','Set skills for Ichigo.','Keep the game’s Set command and remove distracting quotation marks.')
    field(51,'Party selection','Choose your active party.','Use the same term as the party screen.')
    field(55,'Fast travel',"From “Cottage Woods,” you can\ntravel straight to places\nyou've already visited.",'Clarify where fast travel starts. You can still walk to these destinations.')
    field(177,'Item user','Who will use it？','Shorten the question without implying the item’s target is its user.')
    area(64,'Cottage Woods','Cottage Woods.\nPaths here lead to many\nparts of the island.','Name the starting location and explain why it matters.')
    area(66,'Forest of Truth','Forest of Truth.\nThese woods run fairly deep.','Keep the understated description of the forest’s depth.')
    area(67,'Tranquil Woods',"Tranquil Woods.\nIt's a big forest. Be careful\nnot to get lost！",'Keep the warning together and start with the place name.')
    area(68,'Singing Wind Plains','Singing Wind Plains.\nA vast stretch of grassland.','Give the player a sense of the open landscape.')
    area(69,'Iceberg Hideout','Iceberg Hideout.\nA cave made entirely of ice.\nAim for the top floor！','Use the full banner name here. Keep the short Ice Lair floor labels.')
    area(72,'Lovely Flower Field','Lovely Flower Field.\nFlowers as far as you can see！\nPerfect for a picnic.','Keep the invitation to picnic and give the view a little more life.')
    area(74,'Ranger Forest description',"Ranger Forest. Rare plants grow\nin the woods just outside\nthe rangers' cottage.",'Match the banner and keep the clue about rare plants.')
    area(75,'Mystery Cave','Mystery Cave.\nDiscovered by Mashio.','Use the same name as the banner and identify the discoverer.')
    area(210,'Ranger Cottage','Ranger Cottage','The full name fits and matches the banner.')
    area(213,'Ranger Forest labels','Ranger Forest','Rename the standalone label and both matching lists. The other destinations stay the same.')
    for k,v in old.items():
        if '\nRanger Woods' in v:
            blk_menu.TR[k]=v.replace('Ranger Woods','Ranger Forest')
            data[-1]['ids'] += [n for n,x in enumerate(keys) if x==k]
    for d in data:
        if 'new' not in d:continue
        assert d['old'].count('{fcffff}')==d['new'].count('{fcffff}')
        for i in d['ids']:assert blk_menu.TR[keys[i]]!=old[keys[i]]
    build.build_exe()
    print('Menu entries checked:',sum(len(d.get('ids',[])) for d in data))
if __name__=='__main__':
    graphics()
    if 'pack' in sys.argv:pack()
    menus()
    target=out/'cards.json'
    content=json.dumps(data,ensure_ascii=False)
    if target.exists() and target.read_text(encoding='utf8')!=content:
        sys.exit('Existing ballot differs. Preserve it and start a new review directory.')
    if not target.exists():
        target.write_text(content,encoding='utf8')
