"""Check the registration and the exact extent of changes on the shipped art sheets."""
from argparse import ArgumentParser
from io import BytesIO
import json
from math import isclose
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
FACES = ('down', 'left', 'up', 'right')


def read(archive, name):
    return Image.open(BytesIO(archive.read(name))).convert('RGBA')


def on_axis(p, q):
    return p[0] != q[0] and isclose(abs(p[0]-q[0]), 2*abs(p[1]-q[1]), abs_tol=1e-6)


def verify(repo, cache):
    quiet = repo/'work/quiet-places-1265'
    town = repo/'work/town-facilities-1263'
    layout = json.loads((town/'art/layout.json').read_text())
    old_atlas = Image.open(town/'art/full.webp').convert('RGBA')
    expected = old_atlas.copy()
    runner = json.loads((HERE/'runner.json').read_text())
    stand = json.loads((HERE/'stand.json').read_text())
    anchors = json.loads((quiet/'src/anchors.json').read_text())['bells']
    new_anchors = json.loads((cache/'quiet/layout.json').read_text())['bells']
    changed = {}
    with (ZipFile(quiet/'art/monsterBellStand.zip') as old_bells,
          ZipFile(HERE/'monsterBellStand.zip') as new_bells,
          ZipFile(HERE/'palace-paving.zip') as paving,
          ZipFile(town/'approved/palace.zip') as palace):
        for i, face in enumerate(FACES):
            step, edge = runner[face]['step'], runner[face]['freeEdge']
            assert all(on_axis(p,q) for p,q in zip(step+edge,step[::-1]+edge[::-1]))
            assert all(on_axis(p,q) for p,q in zip(step,edge))
            slab = stand[face]['slab']
            assert all(on_axis(p,q) for p,q in zip(slab,slab[1:]+slab[:1]))
            assert on_axis(*stand[face]['beam'])
            assert new_anchors[i] == stand[face]['hinges']
            still = read(new_bells, face+'-frame.png')
            for bell in range(3):
                file = f'{face}-bell-{bell}.png'
                old, new = read(old_bells,file), read(new_bells,file)
                dx,dy = [n-o for n,o in zip(new_anchors[i][bell],anchors[i][bell])]
                translated = Image.new('RGBA',old.size)
                translated.paste(old,(dx,dy))
                assert translated.tobytes()==new.tobytes(), file
                still.alpha_composite(new)
            assert still.tobytes()==read(new_bells,face+'.png').tobytes()
            patch = read(paving,face+'.png')
            alpha = patch.getchannel('A')
            changed[face] = 384*384-alpha.histogram()[0]
            for layer in ('emission','lights-on','upgrade-lv2','upgrade-lv4'):
                authored = read(palace,f'{face}/palace-{face}-{layer}.png')
                assert not ImageChops.multiply(authored.getchannel('A'),alpha).getbbox()
            x,y,w,h,dx,dy = layout['tiles'][layout['frames']['palace'][i][1]]
            portion = patch.crop((dx,dy,dx+w,dy+h))
            expected.paste(portion,(x,y),portion)
    assert changed == {'down':355,'left':0,'up':0,'right':367}, changed
    result = Image.open(cache/'town/full.webp').convert('RGBA')
    assert expected.tobytes() == result.tobytes()
    print('Four registered mats and bell stands, 12 original moving bells. Exposed palace paving pixels:', changed)


if __name__=='__main__':
    parser = ArgumentParser()
    parser.add_argument('repo',type=Path)
    parser.add_argument('cache',type=Path)
    args = parser.parse_args()
    verify(args.repo,args.cache)
