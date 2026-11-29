"""Build the two 1.26.4 distributions from the verified previous release."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import runpy
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import launcher
import web

HERE = Path(__file__).resolve().parent
OLD, VERSION = '1.26.3', '1.26.4'
BANK = 'quiet-places-' + VERSION + '.js'
GLOBAL = 'MBQuietPlaces1264'
TITLE = '世界樹と宮殿の新しい施設・装飾'
BASE_WEB = 'c86b3d50d5d3ba4309f6a42cfcc9ed95480c7f23e278b95781e9f8849703565c'
BASE_LAUNCHER = '198c90bc48b9b2e757efc5046fbc09a2d04edf0d83aa03956625dae2d562082f'
BASE_ZIP = 'f7b52624f0c76747dbb1f7c5ca30bd883cc6ef08fe189a76927087f18e918a0b'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def once(source, before, after):
    if source.count(before) != 1:
        raise ValueError('Unexpected source near ' + before[:100])
    return source.replace(before, after, 1)


def data_uri(name):
    return 'data:image/webp;base64,' + base64.b64encode((HERE/'atlas'/name).read_bytes()).decode('ascii')


def compact_json(path):
    return json.dumps(json.loads(path.read_text()), ensure_ascii=False, separators=(',', ':'))


def patch(source, compact, bank):
    catalog = compact_json(HERE/'src/places.json')
    code = (HERE/'src/art.js').read_text().replace('__QUIET_LAYOUT__', compact_json(HERE/'atlas/layout.json'))
    code += '\n'+(HERE/'src/scenes.js').read_text()
    if compact:
        source = launcher.apply(source, catalog)
        code = launcher.bind(code)
        code += '\nquietArt.install('+json.dumps(data_uri('small.webp'))+',1).catch(()=>{});'
        args = ','.join(map(json.dumps,[BANK,VERSION,digest(bank),GLOBAL]))
        code += '\nloadTownArtBank('+args+",v=>typeof v==='string'&&v.startsWith('data:image/webp;base64,'),v=>quietArt.install(v,2).catch(()=>{})).catch(()=>{});"
        anchor = 'claimSave12556();const Tu=load();'
    else:
        source = web.apply(source, catalog)
        code += '\nquietArt.install('+json.dumps(data_uri('full.webp'))+',2).catch(()=>{});'
        anchor = 'claimSave12556();\nconst didLoad=load();'
    source = once(source, anchor, code+'\n'+anchor)
    source = once(source, "GAME_APP_VERSION='"+OLD+"'", "GAME_APP_VERSION='"+VERSION+"'")
    source = once(source, 'Ver.'+OLD+' |', 'Ver.'+VERSION+' |')
    return once(source, 'Ver.'+OLD+' — まものの宮殿と街の9施設</footer>', 'Ver.'+VERSION+' — '+TITLE+'</footer>')


def games(repo, out):
    rel = out/'releases'/VERSION
    rel.mkdir(parents=True, exist_ok=True)
    meta = json.loads((repo/'latest.json').read_text())
    browser = (repo/'game.html').read_bytes()
    updater = (repo/'releases'/OLD/'launcher-game.html').read_bytes()
    assert meta['version'] == OLD and digest(browser) == BASE_WEB
    assert digest(updater) == meta['sha256'] == BASE_LAUNCHER
    bank = ('globalThis.'+GLOBAL+'='+json.dumps(data_uri('full.webp'))+';\n').encode()
    (rel/BANK).write_bytes(bank)
    public = patch(browser.decode(), False, bank).encode()
    (out/'game.html').write_bytes(public)
    (rel/'game.html').write_bytes(public)
    codec = runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))
    raw = patch(codec['unpack_launcher'](updater.decode()), True, bank)
    packed = codec['pack'](raw, binary_assets=True, dictionary=True, zstd_pack=True,
                            wide_words=True, zstd_level=22, embedded_inflater=True)
    assert codec['unpack_launcher'](packed) == raw
    updater = packed.encode()
    assert len(updater) <= 4*1024**2, len(updater)
    (rel/'launcher-game.html').write_bytes(updater)
    meta.update(version=VERSION, html_url=meta['html_url'].replace(OLD,VERSION), sha256=digest(updater))
    (out/'latest.json').write_text(json.dumps(meta, indent=2)+'\n')
    print('Verified browser and updater', len(public), len(updater), flush=True)
    return rel


def package(repo, old_zip, out):
    assert digest(old_zip.read_bytes()) == BASE_ZIP
    rel = out/'releases'/VERSION
    notes = {name:(HERE/name).read_bytes() for name in ('PROGRESS.md','CHANGELOG.md','TESTING.md')}
    for name,data in notes.items():
        (rel/name).write_bytes(data)
    name = 'monster-biyori-'+VERSION+'.zip'
    with ZipFile(old_zip) as before, ZipFile(rel/name, 'w') as after:
        assert digest(before.read('game.html')) == BASE_LAUNCHER
        for item in before.infolist():
            path = item.filename
            if path == 'game.html':
                data = (rel/'launcher-game.html').read_bytes()
            elif path in notes:
                data = notes[path]
            else:
                data = before.read(item)
            after.writestr(item, data)
            if path.endswith('.js') and '/' not in path:
                (rel/path).write_bytes(data)
        item = ZipInfo(BANK, (2026,11,29,0,0,0))
        after.writestr(item, (rel/BANK).read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    archive = (repo/'archive.html').read_text()
    row = re.search(r'<li data-version="'+re.escape(OLD)+r'">.*?</li>',archive)[0]
    new = re.sub(r'\d+\.\d+ MB', f'{(rel/name).stat().st_size/1024**2:.2f} MB', row.replace(OLD,VERSION))
    (out/'archive.html').write_text(once(archive,row,new+'\n'+row.replace(' ・ 現行配布','')))
    (out/'PROGRESS.md').write_bytes(notes['PROGRESS.md']+b'\n'+(repo/'PROGRESS.md').read_bytes())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('repo', type=Path)
    parser.add_argument('old_zip', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--games-only', action='store_true')
    parser.add_argument('--package-only', action='store_true')
    args = parser.parse_args()
    if not args.package_only:
        games(args.repo.resolve(), args.out.resolve())
    if not args.games_only:
        package(args.repo.resolve(), args.old_zip.resolve(), args.out.resolve())
