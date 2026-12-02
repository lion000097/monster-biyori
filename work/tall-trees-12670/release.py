"""Package the approved visitor road preference."""
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

from build import BANK_NAME, HERE, OLD, VERSION, build, sha

NOTES = {
 'CHANGELOG.md': f'# もんすたー日和 {VERSION}　森の木飾り6種の高さと枝幅を調整\n\n1×1の木飾り6種が65〜86ドットの高さになりました。植えてある木にも反映されます。\n',
 'TESTING.md': '草地と白タイルで全24方向を確認。旧セーブ、スマートフォン幅の回転操作、夜のホタルを確認。\n',
 'PROGRESS.md': f'基準は{OLD}。再現用ソースは work/tall-trees-12670。\n'
}
def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')


def assemble_zip(prior, destination, play):
    # Update the existing compressed members in place so unchanged assets never need
    # to be decompressed during packaging. release_preflight performs the final CRC.
    with ZipFile(prior) as source:
        previous = set(source.namelist())
    old_bank = f'town-unlocks-{OLD}.js'
    removed = ['game.html', old_bank, *NOTES]
    assert set(removed) <= previous and BANK_NAME not in previous
    shutil.copyfile(prior, destination)
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        history = stage/'releases'/VERSION
        history.mkdir(parents=True)
        shutil.copyfile(play/'game.html', stage/'game.html')
        shutil.copyfile(play/BANK_NAME, stage/BANK_NAME)
        for name, content in NOTES.items():
            (stage/name).write_text(content)
            (history/name).write_text(content)
        added = ['game.html', BANK_NAME, *NOTES, *(f'releases/{VERSION}/{name}' for name in NOTES)]
        from PIL import Image
        import base64,zlib
        atlas=json.loads((play/'atlas.json').read_text())
        info='建物ドット絵/森の木飾り_素材一覧.json'
        with ZipFile(prior) as source: manifest=json.loads(source.read(info))
        manifest.update(version=VERSION,frameSize=[96,96],groundCentre=[48,88])
        for key,(size,palette,packed) in atlas.items():
            entry=manifest['trees'][key];entry['bounds']=[]
            pixels=zlib.decompress(base64.b64decode(packed))
            for f,face in enumerate(manifest['directions']):
                img=Image.frombytes('P',(size,size),pixels[f*size*size:(f+1)*size*size])
                img.putpalette(bytes.fromhex(palette));img.info['transparency']=0
                rgba=img.convert('RGBA');entry['bounds'].append(rgba.getbbox())
                name='建物ドット絵/'+entry['name']+'/'+face+'.png'
                (stage/name).parent.mkdir(parents=True,exist_ok=True)
                rgba.save(stage/name);added.append(name);removed.append(name)
        dump(stage/info,manifest);added.append(info);removed.append(info)
        env = dict(os.environ, TZ='UTC')
        stamp = 1796169600
        for name in added:
            os.chmod(stage/name, 0o644)
            os.utime(stage/name, (stamp, stamp))
        subprocess.run(['zip','-q','-d',str(destination),*removed],cwd=stage,env=env,check=True)
        subprocess.run(['zip','-q','-X','-9',str(destination),*added],cwd=stage,env=env,check=True)
    with ZipFile(destination) as z:
        names = z.namelist()
        assert set(names) == (previous - set(removed)) | set(added)
        assert len(names) == len(set(names))
        assert z.read(BANK_NAME) == (play/BANK_NAME).read_bytes()
    return len(names)


def publish_candidate(repo, out, prior):
    parent = repo/'releases'/OLD
    base = json.loads((parent/'checked.json').read_text())
    assert sha(prior.read_bytes()) == base['zip_sha256']
    assert sha((repo/'game.html').read_bytes()) == base['web_sha256']
    manifest = json.loads((repo/'latest.json').read_text())
    assert manifest['version'] == OLD and manifest['sha256'] == base['launcher_sha256']
    play = out/'build'
    build(parent, repo, play, False)
    current = json.loads((play/'build.json').read_text())
    expected = json.loads((HERE/'tested.json').read_text())
    # The wrapper and bank include compression, so verify the playable HTML as well.
    for key in ('web_sha256', 'payload_sha256', 'launcher_sha256', 'bank_sha256'):
        assert current[key] == expected[key], key
    folder = out/'releases'/VERSION
    folder.mkdir(parents=True, exist_ok=True)
    for source, name in [('web.html','game.html'),('game.html','launcher-game.html'),(BANK_NAME,BANK_NAME)]:
        shutil.copyfile(play/source, folder/name)
    shutil.copyfile(play/'web.html', out/'game.html')
    for name, note in NOTES.items():
        (folder/name).write_text(note)
    manifest.update(version=VERSION,html_url=manifest['html_url'].replace(OLD,VERSION),sha256=current['launcher_sha256'])
    dump(out/'latest.json', manifest)
    zpath = folder/f'monster-biyori-{VERSION}.zip'
    count = assemble_zip(prior, zpath, play)
    update_archive = runpy.run_path(str(repo/'work/monster-cutouts-12654/package.py'))['update_archive']
    update_archive.__globals__.update(OLD=OLD,VERSION=VERSION)
    update_archive(repo, out, zpath.stat().st_size)
    subprocess.run([sys.executable,str(repo/'tools/release_preflight.py'),'--root',str(out)],check=True)
    report = dict(version=VERSION,web_sha256=current['web_sha256'],launcher_sha256=current['launcher_sha256'],
                  bank_sha256=current['bank_sha256'],launcher_expected_game_sha256=current['payload_sha256'],
                  launcher_bytes=current['launcher_bytes'],zip_name=zpath.name,zip_sha256=sha(zpath.read_bytes()),
                  zip_bytes=zpath.stat().st_size,zip_entries=count,full_zip_crc_passes=1)
    dump(folder/'checked.json', report)
    (folder/'SHA256SUMS').write_text(''.join(
        f'{report[key]}  {name}\n' for key,name in
        [('zip_sha256',zpath.name),('web_sha256','game.html'),('launcher_sha256','launcher-game.html'),('bank_sha256',BANK_NAME)]))
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    publish_candidate(*(Path(item).resolve() for item in sys.argv[1:]))
