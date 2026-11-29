"""Assemble the tested alignment candidate without modifying the base release."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import runpy
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
FACES = ('down', 'left', 'up', 'right')
TITLE = '謁見の間・鐘ならし台・宮殿の道の角度と幅'
BANKS = [('quiet', 'quiet-places', '1.26.5', 'MBQuietPlaces1265', 'quietArt', 'small.webp'),
         ('town', 'town-facilities', '1.26.3', 'MBTownFacilities1263', 'townFacilities1263', 'compact.webp')]


def digest(data):
    return sha256(data).hexdigest()


def once(source, before, after):
    if source.count(before) != 1:
        raise ValueError('Unrecognized base release near ' + before[:90])
    return source.replace(before, after, 1)


def uri(path):
    return 'data:image/webp;base64,' + base64.b64encode(path.read_bytes()).decode('ascii')


def make_art(repo, cache):
    quiet = repo/'work/quiet-places-1265'
    town = repo/'work/town-facilities-1263'
    staging = cache/'source'
    for folder in ('src', 'art'):
        (staging/folder).mkdir(exist_ok=True, parents=True)
    for p in (quiet/'art').glob('*.zip'):
        copyfile(HERE/p.name if (HERE/p.name).is_file() else p, staging/'art'/p.name)
    copyfile(quiet/'src/places.json', staging/'src/places.json')
    anchors = json.loads((quiet/'src/anchors.json').read_text())
    anchors['bells'] = json.loads((HERE/'hinges.json').read_text())
    (staging/'src/anchors.json').write_text(json.dumps(anchors))
    pack = runpy.run_path(str(quiet/'prepare_art.py'))['make']
    pack.__globals__['HERE'] = staging
    pack(cache/'quiet')
    town_art = cache/'town'
    town_art.mkdir(exist_ok=True)
    layout = json.loads((town/'art/layout.json').read_text())
    atlas = Image.open(town/'art/full.webp').convert('RGBA')
    with ZipFile(HERE/'palace-paving.zip') as patches, ZipFile(town/'approved/palace.zip') as sources:
        for face, (_, base, glow, *_) in zip(FACES, layout['frames']['palace']):
            patch = Image.open(BytesIO(patches.read(face+'.png'))).convert('RGBA')
            box = patch.getbbox()
            if box is None:
                continue
            prefix = face+'/palace-'+face+'-'
            day = Image.open(BytesIO(sources.read(prefix+'day.png'))).convert('RGBA')
            lighting = [Image.open(BytesIO(sources.read(prefix+n+'.png'))).convert('RGBA').getchannel('A')
                        for n in ('emission','lights-on')]
            assert not ImageChops.multiply(ImageChops.lighter(*lighting),patch.getchannel('A')).getbbox()
            assert not ImageChops.subtract(patch.getchannel('A'),day.getchannel('A')).getbbox()
            x,y,w,h,dx,dy = layout['tiles'][base]
            assert dx<=box[0] and dy<=box[1] and dx+w>=box[2] and dy+h>=box[3]
            tile = patch.crop((dx,dy,dx+w,dy+h))
            atlas.paste(tile,(x,y),tile)
    atlas.save(town_art/'full.webp', lossless=True, quality=100, method=6, exact=True)
    atlas.save(town_art/'compact.webp', quality=78, method=6, alpha_quality=100)


def games(repo, cache, out, base, version):
    quiet = repo/'work/quiet-places-1265'
    town = repo/'work/town-facilities-1263'
    base_manifest = json.loads((repo/'latest.json').read_text())
    assert base_manifest['version'] == base
    web = (repo/'game.html').read_text()
    original = (repo/'releases'/base/'launcher-game.html').read_bytes()
    assert base_manifest['sha256'] == digest(original)
    codec = runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
    raw = codec['unpack_launcher'](original.decode())
    rel = out/'releases'/version
    rel.mkdir(exist_ok=True,parents=True)
    old_layout = (quiet/'atlas/layout.json').read_text().strip()
    new_layout = (cache/'quiet/layout.json').read_text().strip()
    for scope, bank, old_version, symbol, renderer, embedded in BANKS:
        prior = quiet/'atlas' if scope=='quiet' else town/'art'
        old_full,new_full = uri(prior/'full.webp'),uri(cache/scope/'full.webp')
        web = once(web,renderer+'.install("'+old_full,renderer+'.install("'+new_full)
        raw = once(raw,renderer+'.install("'+uri(prior/embedded),renderer+'.install("'+uri(cache/scope/embedded))
        name = bank+'-'+version+'.js'
        before = ('globalThis.'+symbol+'='+json.dumps(old_full)+';\n').encode()
        after = ('globalThis.'+symbol+'='+json.dumps(new_full)+';\n').encode()
        (rel/name).write_bytes(after)
        def arguments(path, v, blob):
            return ','.join(map(json.dumps,(path,v,digest(blob),symbol)))
        raw = once(raw,'loadTownArtBank('+arguments(bank+'-'+old_version+'.js',old_version,before),
                   'loadTownArtBank('+arguments(name,version,after))
    def finish(s):
        s=once(s,old_layout,new_layout)
        s=once(s,"GAME_APP_VERSION='"+base+"'","GAME_APP_VERSION='"+version+"'")
        s=once(s,'Ver.'+base+' |','Ver.'+version+' |')
        s,n=re.subn(r'Ver\.'+re.escape(base)+r' — [^<>]*</footer>','Ver.'+version+' — '+TITLE+'</footer>',s)
        assert n==1
        return s
    web, raw = finish(web),finish(raw)
    (out/'game.html').write_text(web)
    (rel/'game.html').write_text(web)
    packed = codec['pack'](raw,binary_assets=True,dictionary=True,zstd_pack=True,
                           wide_words=True,zstd_level=22,embedded_inflater=True)
    assert codec['unpack_launcher'](packed)==raw
    encoded = packed.encode()
    assert len(encoded)<=4*1024**2,len(encoded)
    (rel/'launcher-game.html').write_bytes(encoded)
    base_manifest.update(version=version,html_url=base_manifest['html_url'].replace('/'+base+'/','/'+version+'/'),sha256=digest(encoded))
    (out/'latest.json').write_text(json.dumps(base_manifest,indent=2)+'\n')
    print('Verified programs',version,len(encoded),digest(encoded),flush=True)


def package(repo,out,old_zip,base,version):
    rel=out/'releases'/version
    previous=json.loads((repo/'latest.json').read_text())
    archive_name='monster-biyori-'+version+'.zip'
    notes={name:(HERE/name).read_bytes() for name in ('PROGRESS.md','CHANGELOG.md','TESTING.md')}
    with ZipFile(old_zip) as before, ZipFile(rel/archive_name,'w') as after:
        assert digest(before.read('game.html'))==previous['sha256']
        rename={bank+'-'+old+'.js':bank+'-'+version+'.js' for _,bank,old,*_ in BANKS}
        assert set(rename)<=set(before.namelist())
        for info in before.infolist():
            name=info.filename
            if name=='game.html':data=(rel/'launcher-game.html').read_bytes()
            elif name in rename:
                name=rename[name];data=(rel/name).read_bytes()
                info=ZipInfo(name,info.date_time);info.compress_type=ZIP_DEFLATED
            elif name in notes:data=notes[name]
            else:data=before.read(info)
            after.writestr(info,data)
            if '/' not in name and name.endswith('.js'):(rel/name).write_bytes(data)
        date=before.getinfo('game.html').date_time
        for name,data in notes.items():
            if name not in before.namelist():
                after.writestr(ZipInfo(name,date),data,compress_type=ZIP_DEFLATED)
            info=ZipInfo('releases/'+version+'/'+name,date)
            after.writestr(info,data,compress_type=ZIP_DEFLATED)
    for name,data in notes.items():(rel/name).write_bytes(data)
    archive=(repo/'archive.html').read_text()
    row=re.search(r'<li data-version="'+re.escape(base)+r'">.*?</li>',archive)[0]
    new=re.sub(r'\d+\.\d+ MB',f'{(rel/archive_name).stat().st_size/1024**2:.2f} MB',row.replace(base,version))
    (out/'archive.html').write_text(once(archive,row,new+'\n'+row.replace(' ・ 現行配布','')))
    (out/'PROGRESS.md').write_bytes(notes['PROGRESS.md']+b'\n'+(repo/'PROGRESS.md').read_bytes())


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for arg in ('repo','out','cache'):ap.add_argument(arg,type=Path)
    ap.add_argument('--base',default='1.26.8')
    ap.add_argument('--version',default='1.26.9')
    ap.add_argument('--zip',type=Path)
    ap.add_argument('--package-only',action='store_true')
    a=ap.parse_args()
    if not a.package_only:
        make_art(a.repo,a.cache)
        games(a.repo,a.cache,a.out,a.base,a.version)
    if a.zip:package(a.repo,a.out,a.zip,a.base,a.version)
