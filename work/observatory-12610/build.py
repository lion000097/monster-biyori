"""Build the approved observatory display on the 1.26.9 browser and launcher."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import runpy
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from PIL import Image

HERE=Path(__file__).resolve().parent
OLD='1.26.9'
VERSION='1.26.10'
TITLE='ほしぞら展望台の青い丸屋根'
OLD_BANK='town-facilities-'+OLD+'.js'
BANK='town-facilities-'+VERSION+'.js'
BASE_WEB='03f240f9153411786319bb24736133d8969f8e261b02baba4afb69514b609c94'
BASE_LAUNCHER='0cb84eca805e9eb312b521b983db704b8dc03e4738d18a9a13bae203bba78808'
BASE_ZIP='68ed50a5b9967b3c09e75e9cfc49c550710cd12bdc8aca5c8f437eba23aee29b'
FACES=('down','left','up','right')
def sha(b):return sha256(b).hexdigest()
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('Unexpected 1.26.9 source near '+a[:75])
    return s.replace(a,b,1)
def uri(data):return 'data:image/webp;base64,'+base64.b64encode(data).decode('ascii')
def webp(im,lossless=True,quality=100):
    buf=BytesIO();im.save(buf,format='WEBP',lossless=lossless,quality=quality,method=6,exact=True,alpha_quality=100);return buf.getvalue()
def decode(data):return Image.open(BytesIO(data)).convert('RGBA')
def bank_bytes(data):return ('globalThis.MBTownFacilities1263='+json.dumps(uri(data))+';\n').encode()
def art_inputs(web):
    original=re.search(r'const townFacilities1263 = \(\(\) => \{\s*const layout = (\{[^\n]+\});',web)[1]
    layout=json.loads(original)
    old_data=base64.b64decode(re.search(r'townFacilities1263\.install\("data:image/webp;base64,([^"]+)",2\)',web)[1])
    old_full=decode(old_data); full=old_full.copy();top=full.height; band=Image.new('RGBA',(full.width,224))
    with ZipFile(HERE/'approved.zip') as z:
        for i,face in enumerate(FACES):
            entry=layout['frames']['tower'][i]
            for part,name in [(1,'day'),(2,'night-light')]:
                index=entry[part];x,y,w,h,_,_=layout['tiles'][index]
                full.paste((0,0,0,0),(x,y,x+w,y+h))
                layer=decode(z.read(f'{face}/{name}.png'));assert layer.size==(256,256)
                box=layer.getchannel('A').getbbox();tile=layer.crop(box)
                ax=i*256;ay=0 if part==1 else 166
                band.paste(tile,(ax,ay))
                layout['tiles'][index]=[ax,top+ay,tile.width,tile.height,box[0],box[1]]
    band=band.crop((0,0,band.width,band.getchannel('A').getbbox()[3]))
    joined=Image.new('RGBA',(full.width,top+band.height));joined.paste(full);joined.paste(band,(0,top))
    new_data=webp(joined)
    out=decode(new_data)
    for i,(x,y,w,h,dx,dy) in enumerate(layout['tiles']):
        actual=out.crop((x,y,x+w,y+h))
        expected=joined.crop((x,y,x+w,y+h)) if i in {p[n] for p in layout['frames']['tower'] for n in (1,2)} else old_full.crop((x,y,x+w,y+h))
        assert actual.tobytes()==expected.tobytes(),i
    return original,json.dumps(layout,separators=(',',':')),old_data,new_data,band

def update_labels(s):
    s=once(s,"GAME_APP_VERSION='"+OLD+"'","GAME_APP_VERSION='"+VERSION+"'")
    s=once(s,'Ver.'+OLD+' |','Ver.'+VERSION+' |')
    s,n=re.subn(r'Ver\.'+re.escape(OLD)+r' — [^<>]+</footer>','Ver.'+VERSION+' — '+TITLE+'</footer>',s)
    assert n==1
    return s

def games(repo,out):
    rel=out/'releases'/VERSION;rel.mkdir(parents=True,exist_ok=True)
    source=(repo/'game.html').read_bytes(); compact=(repo/'releases'/OLD/'launcher-game.html').read_bytes()
    assert sha(source)==BASE_WEB and sha(compact)==BASE_LAUNCHER
    old_layout,new_layout,old_data,new_data,band=art_inputs(source.decode())
    new_bank=bank_bytes(new_data);old_bank=(repo/'releases'/OLD/OLD_BANK).read_bytes();assert old_bank==bank_bytes(old_data)
    web=update_labels(once(once(source.decode(),old_layout,new_layout),'townFacilities1263.install("'+uri(old_data),'townFacilities1263.install("'+uri(new_data)))
    (out/'game.html').write_text(web);(rel/'game.html').write_text(web);(rel/BANK).write_bytes(new_bank)
    codec=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
    raw=update_labels(once(codec['unpack_launcher'](compact.decode()),old_layout,new_layout))
    # Keep the old compact texture byte-for-byte. Its unaffected buildings therefore render exactly as before.
    start=raw.index('const townFacilities1263 =');end=raw.index('const previousFacility1263',start)
    engine=raw[start:end]
    engine=once(engine,'function install(src, priority) {','function install(src, priority, extra) {')
    engine=once(engine,'return image.decode().then(() => {', '''const strip = extra ? new Image() : null;
    if (strip) strip.src = extra;
    return Promise.all([image.decode(),strip?.decode()]).then(() => {''')
    engine=once(engine,'atlas = image;', '''atlas = strip ? pixelSprite(image.width,image.height+strip.height,g => {
        g.drawImage(image,0,0);
        g.drawImage(strip,0,image.height);
      }) : image;''')
    raw=raw[:start]+engine+raw[end:]
    cold=re.search(r'townFacilities1263\.install\("(data:image/webp;base64,[^"]+)",1\)',raw)[1]
    small=webp(band,lossless=False,quality=78)
    assert decode(small).getchannel('A').tobytes()==band.getchannel('A').tobytes()
    raw=once(raw,'townFacilities1263.install("'+cold+'",1)','townFacilities1263.install("'+cold+'",1,"'+uri(small)+'")')
    old_args=','.join(map(json.dumps,(OLD_BANK,OLD,sha(old_bank),'MBTownFacilities1263')))
    new_args=','.join(map(json.dumps,(BANK,VERSION,sha(new_bank),'MBTownFacilities1263')))
    raw=once(raw,'loadTownArtBank('+old_args,'loadTownArtBank('+new_args)
    # Re-encode this existing lossless CSS WebP in the launcher to keep the standalone HTML below 4 MiB.
    # Both formats are WebP, and every decoded RGBA value must match, including transparent pixels.
    def repack_css(m):
        old=base64.b64decode(m[1])
        if sha(old)!='ac5d47f3750542a0ca0eeac931493a97aef8c004197ed7900b8734f84f4e716d':return m[0]
        old_rgba=decode(old);new=webp(old_rgba);assert decode(new).tobytes()==old_rgba.tobytes()
        return uri(new)
    raw=re.sub(r'data:image/webp;base64,([A-Za-z0-9+/=]+)',repack_css,raw)
    packed=codec['pack'](raw,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
    assert codec['unpack_launcher'](packed)==raw
    data=packed.encode();(rel/'launcher-game.html').write_bytes(data)
    print('Browser / launcher bytes',len(web.encode()),len(data),'cold delta bytes',len(small),flush=True)
    assert len(data)<=4*1024**2
    meta=json.loads((repo/'latest.json').read_text())
    assert meta['sha256']==BASE_LAUNCHER and meta['version']==OLD
    meta.update(version=VERSION,html_url=meta['html_url'].replace(OLD,VERSION),sha256=sha(data))
    (out/'latest.json').write_text(json.dumps(meta,indent=2)+'\n')
    for n in ('CHANGELOG.md','PROGRESS.md','TESTING.md'):(rel/n).write_bytes((HERE/n).read_bytes())
    (out/'PROGRESS.md').write_bytes((HERE/'PROGRESS.md').read_bytes()+b'\n'+(repo/'PROGRESS.md').read_bytes())

def package(repo,out,oldzip):
    assert sha(oldzip.read_bytes())==BASE_ZIP
    rel=out/'releases'/VERSION
    fname='monster-biyori-'+VERSION+'.zip'
    notes={n:(HERE/n).read_bytes() for n in ('CHANGELOG.md','PROGRESS.md','TESTING.md')}
    with ZipFile(oldzip) as before, ZipFile(rel/fname,'w') as after:
        assert sha(before.read('game.html'))==BASE_LAUNCHER
        for item in before.infolist():
            old=item.filename;n=BANK if old==OLD_BANK else old
            if old=='game.html':data=(rel/'launcher-game.html').read_bytes()
            elif old==OLD_BANK:data=(rel/BANK).read_bytes()
            elif old in notes:data=notes[old]
            else:data=before.read(old)
            if n!=old:
                item=ZipInfo(n,item.date_time);item.compress_type=ZIP_DEFLATED
            after.writestr(item,data)
            if '/' not in n and n.endswith('.js'):(rel/n).write_bytes(data)
        for n,content in notes.items():
            item=ZipInfo('releases/'+VERSION+'/'+n,before.getinfo('game.html').date_time)
            item.compress_type=ZIP_DEFLATED;after.writestr(item,content)
    archive=(repo/'archive.html').read_text()
    row=re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
    newrow=re.sub(r'\d+\.\d+ MB',f'{(rel/fname).stat().st_size/1024**2:.2f} MB',row.replace(OLD,VERSION))
    (out/'archive.html').write_text(once(archive,row,newrow+'\n'+row.replace(' ・ 現行配布','')))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('repo',type=Path);parser.add_argument('out',type=Path);parser.add_argument('oldzip',type=Path)
    args=parser.parse_args();games(args.repo,args.out);package(args.repo,args.out,args.oldzip)
