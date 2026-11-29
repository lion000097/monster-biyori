"""Build the approved 1.26.14 programs on the exact published 1.26.13."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import runpy
from build import build, HERE
from launcher import optimize
VERSION = '1.26.14'
OLD = '1.26.13'
BROWSER_HASH = '13f57c984adeaeecfde86b9f987894821d32a1710c9837fa139381f0e49f0b3e'
LAUNCHER_HASH = '8100c8dcd7cdec39fed2800110bf3b16a4ef6590897cd4f21d1d9f2d3e5a5508'

def update(game, compact):
    assert game.count(OLD)==3
    game = build(game,HERE/'runtime',compact).replace(OLD,VERSION)
    footer='Ver.'+VERSION+' — 施設の配置ガイドを移動</footer>'
    assert game.count(footer)==1
    game=game.replace(footer,'Ver.'+VERSION+' — ほしぞら展望台の3×3と入口の道</footer>')
    return optimize(game) if compact else game

def main():
    p=ArgumentParser()
    p.add_argument('base',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--repo',type=Path,default=HERE.parents[1])
    args=p.parse_args()
    web=(args.base/'game.html').read_bytes()
    launcher=(args.base/'releases'/OLD/'launcher-game.html').read_bytes()
    assert sha256(web).hexdigest()==BROWSER_HASH and sha256(launcher).hexdigest()==LAUNCHER_HASH
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'game.html').write_text(update(web.decode(),False))
    codec=runpy.run_path(str(args.repo/'work/scene-camera-12581/build.py'))
    raw=update(codec['unpack_launcher'](launcher.decode()),True)
    packed=codec['pack'](raw,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
    assert codec['unpack_launcher'](packed)==raw
    data=packed.encode()
    assert len(data)<=4*1024**2,len(data)
    (args.output/'launcher-game.html').write_bytes(data)

if __name__=='__main__':
    main()
