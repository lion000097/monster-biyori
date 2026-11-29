"""Pack the approved native PNGs into a lossless, trimmed display atlas."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
FACES = ('down','left','up','right')
TYPES = ('park','spring','farm','ranch','sanctuary212','treasureMuseum213','school','tower','workshop','palace')
ART = HERE/'art'
APPROVED = HERE/'approved'


def json_text(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'))


def entry(archive,name,content):
    item=ZipInfo(name,(2026,11,29,0,0,0))
    archive.writestr(item,content,compress_type=ZIP_DEFLATED,compresslevel=6)


def import_review(nine,palace):
    APPROVED.mkdir(exist_ok=True)
    with ZipFile(nine) as nz, ZipFile(palace) as pz:
        nm=json.loads(nz.read('manifest.json'));pm=json.loads(pz.read('manifest.json'))
        assert nm['review_revision']==2 and nm['ready_to_use_png_count']==264
        assert set(pm['approved_views'])==set(FACES) and not pm['pending_author_review']
        catalogue={'version':'1.26.3','approved_on':'2026-11-29','approval':'9施設の第2稿とまものの宮殿の4方向を採用・公開','facilities':{}}
        for t in TYPES:
            meta=nm['facilities'][t] if t!='palace' else pm
            with ZipFile(APPROVED/(t+'.zip'),'w') as out:
                if t=='palace':
                    src=pz
                    files={k.removeprefix('approved/palace/'):k for k in pm['asset_sha256'] if k.startswith('approved/palace/')}
                    digests=pm['asset_sha256']
                else:
                    src=nz
                    files={p.partition('/'+t+'/')[2] if p.startswith('candidate/') else 'layers/'+p.partition('/'+t+'/')[2]:p
                           for p in nm['files'] if p.split('/')[1]==t}
                    digests=nm['files']
                for filename,path in sorted(files.items()):
                    data=src.read(path)
                    assert sha256(data).hexdigest()==digests[path]
                    entry(out,filename,data)
            catalogue['facilities'][t]={'name':meta.get('name') or pm['display_name'],
                'plot':meta['plot_tiles'],'size':meta.get('native_px',pm['frame_px']),
                'ground_center':meta.get('ground_anchor_px',pm['ground']['center_pivot']),
                'facings':list(FACES),'source':t+'.zip','approved':True,
                'sha256':sha256((APPROVED/(t+'.zip')).read_bytes()).hexdigest()}
        (APPROVED/'index.json').write_text(json_text(catalogue)+'\n')


def build_atlas():
    ART.mkdir(exist_ok=True)
    frames={};tiles=[];seen={}
    def add(im):
        rect=im.getchannel('A').getbbox()
        if not rect:return -1
        tile=im.crop(rect)
        clear=Image.new('RGBA',tile.size)
        clear.paste(tile,mask=tile.getchannel('A'))
        assert set(tile.getchannel('A').getdata()) <= {0,255}
        fingerprint=(tile.size,rect[:2],sha256(clear.tobytes()).digest())
        if fingerprint not in seen:
            seen[fingerprint]=len(tiles)
            tiles.append((clear,rect[:2]))
        return seen[fingerprint]
    for t in TYPES:
        with ZipFile(APPROVED/(t+'.zip')) as z:
            def read(name):return Image.open(BytesIO(z.read(name))).convert('RGBA')
            for phase in (('sprout','leaves','ripe') if t=='farm' else ('standard',)):
                directions=[]
                for face in FACES:
                    if t=='palace':
                        pre=face+'/palace-'+face+'-'
                        day,night=read(pre+'day.png'),read(pre+'night.png')
                        glow=ImageChops.lighter(read(pre+'emission.png').getchannel('A'),read(pre+'lights-on.png').getchannel('A'))
                        marks=[read(pre+'upgrade-lv'+str(level)+'.png') for level in (2,4)]
                    else:
                        pre=face+'/'+phase+'/lv1-'
                        day,night=read(pre+'day.png'),read(pre+'night.png')
                        key='layers/'+face+'/night-light.png'
                        glow=read(key).getchannel('A') if key in z.namelist() else Image.new('L',day.size)
                        marks=[read('layers/'+face+'/upgrade-'+str(level)+'.png') for level in (2,4)]
                    night.putalpha(glow.point(lambda a:255 if a else 0))
                    directions.append([day.width,add(day),add(night),*(add(mark) for mark in marks)])
                frames[t if t!='farm' else t+'-'+phase]=directions
    width=1024;x=y=row_height=0;layout=[None]*len(tiles)
    for i in sorted(range(len(tiles)),key=lambda i:(-tiles[i][0].height,-tiles[i][0].width,i)):
        tile,(left,top)=tiles[i]
        if x+tile.width+2>width:x=0;y+=row_height+2;row_height=0
        layout[i]=[x,y,tile.width,tile.height,left,top]
        x+=tile.width+2;row_height=max(row_height,tile.height)
    atlas=Image.new('RGBA',(width,y+row_height))
    for (tile,offset),(x,y,*unused) in zip(tiles,layout):atlas.paste(tile,(x,y))
    atlas.save(ART/'full.webp',lossless=True,quality=100,method=6,exact=True)
    assert Image.open(ART/'full.webp').convert('RGBA').tobytes()==atlas.tobytes()
    # The standalone cold-start copy uses the original pixel grid and exact alpha.
    # The ZIP, ordinary web game and offline cache always have the lossless atlas.
    atlas.save(ART/'compact.webp',quality=78,method=6,alpha_quality=100)
    assert ImageChops.difference(Image.open(ART/'compact.webp').convert('RGBA').getchannel('A'),atlas.getchannel('A')).getbbox() is None
    (ART/'layout.json').write_text(json_text({'frames':frames,'tiles':layout})+'\n')
    print('Atlas',atlas.size,len(tiles),'layers',[(n,(ART/n).stat().st_size) for n in ('full.webp','compact.webp')],flush=True)


def retire_old_sheet(minified):
    text=Path(minified).read_text()
    match=re.search(r"El\.src='data:image/webp;base64,([^']+)'",text)
    original=Image.open(BytesIO(base64.b64decode(match[1]))).convert('RGBA')
    assert original.size==(1536,3648)
    edited=original.copy()
    # These ten rows are replaced at every placed, preview and thumbnail entry point.
    frames=json.loads(re.search(r'const facilityFrames\s*=\s*(\{.*?\});',Path(minified).read_text(),re.S)[1]) if 'const facilityFrames =' in text else {
        'palace':[0,0,384],'tower':[0,1536,256],'sanctuary212':[0,1792,256],
        'school':[0,2048,192],'park':[768,2048,192],'spring':[768,2240,192],
        'workshop':[768,2432,192],'farm':[0,3008,128],'ranch':[0,3264,128],'treasureMuseum213':[1024,3392,128]}
    for t in TYPES:
        x,y,n=frames[t];edited.paste((0,0,0,0),(x,y,x+4*n,y+n))
    edited.save(ART/'retained-facilities.webp',lossless=True,quality=100,method=6,exact=True)
    assert Image.open(ART/'retained-facilities.webp').convert('RGBA').tobytes()==edited.tobytes()
    print('Other facility pixels retained:',(ART/'retained-facilities.webp').stat().st_size,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--nine');parser.add_argument('--palace');parser.add_argument('--base-launcher')
    a=parser.parse_args()
    if a.nine and a.palace:import_review(a.nine,a.palace)
    build_atlas()
    if a.base_launcher:retire_old_sheet(a.base_launcher)
