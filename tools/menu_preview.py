"""Preview the v1.6 menu ballot from the repo root. Never write to build/ or tr/.

Run python -X utf8 tools/menu_preview.py [pack] with v1.6 D_SYSTEM.BIN in work/v17.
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
arc=Path('work/v17/D_SYSTEM.BIN').read_bytes()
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

from g_polish import names, boot, banner, apply, ENTRIES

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
            apply(g,n)
        return job
    jobs={n:redraw(n) for n in ENTRIES}
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        result=build_gfx.build('D_SYSTEM',jobs,str(Path(tmp)/'probe.bin'),leadlimit=True)
        print(result)
        assert result[0]==len(jobs), 'Skipped graphics entries require review'
def menus():
    raw=jpblock.read_raw(Path('orig/SLPM_871.78').read_bytes(),0x107e9,256)
    keys=[jpblock.dec(r) for r in raw]
    import ast, subprocess
    source=subprocess.check_output(['git','show','c75dbccf:tr/blk_menu.py']).decode('utf8')
    old=ast.literal_eval(ast.parse(source).body[0].value)
    special=blk_menu.TR[keys[61]]
    blk_menu.TR.update(old)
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
    # Preserve the historical ballot, but test the follow-up vote in the EXE.
    blk_menu.TR[keys[61]]=special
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
