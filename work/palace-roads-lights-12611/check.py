"""Repeat the saved-town, white-road and lighting checks in an isolated browser."""
from argparse import ArgumentParser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import runpy
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright

from build import HERE, OLD

SAVE_KEY = 'monster_biyori_guarded_save_v1'
WEB_MARKER = 'claimSave12556();\nconst didLoad=load();'
LIGHT_MARKER = 'claimSave12556();const Tu=load();'
# Bind the isolated review hook to the matching shipped launcher variables.
BINDINGS = {'state':'Se','canvas':'D','VW':'U','VH':'V','T':'P','zoom':'Be',
            'cameraX':'Ge','cameraY':'Ce','worldAnimationMs':'hc','tickAccum':'Fe',
            'guideMarker':'pd','hover':'Pe','buildMode':'Re','ZONES':'ve','MIN_X':'B',
            'MIN_Y':'j','W':'T','H':'I','meadowTerrain':'Bt','facilitySheetReady':'Il',
            'powerMode12550':'bc','terrainMode':'ua'}


class QuietHTTP(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def instrument(source, launcher):
    hook = (HERE/'check-town.js').read_text()
    marker = LIGHT_MARKER if launcher else WEB_MARKER
    if launcher:
        hook = re.sub(r'\b(?:'+'|'.join(BINDINGS)+r')\b', lambda m:BINDINGS[m[0]], hook)
    assert source.count(marker) == 1
    return source.replace(marker, hook+marker)


def identity(save):
    lots = [[b.get(k) for k in ('id','type','x','y','facing','level')] for b in save['buildings']]
    return [lots,sorted(save['paths']),sorted(save['stoneTiles'].items()),
            [save[k] for k in ('coins','food','magic','fame','worldTreeLevel')],
            [[p['id'],p['name']] for p in save['staff']],[[m['id'],m['kind']] for m in save['monsters']]]


def check(base, candidate, fixture, executable):
    codec = runpy.run_path(str(HERE.parents[1]/'work/scene-camera-12581/build.py'))
    seed = json.loads(fixture.read_text())
    seed['speed'] = 0
    with TemporaryDirectory() as temporary, sync_playwright() as playwright:
        directory = Path(temporary)
        (directory/'start.html').write_text('<!doctype html><title>テスト街</title>')
        for path in (base/'releases'/OLD).glob('*.js'):
            (directory/path.name).symlink_to(path.resolve())
        sources = {'old':(base/'game.html').read_text(),'web':(candidate/'game.html').read_text(),
                   'launcher':codec['unpack_launcher']((candidate/'launcher-game.html').read_text())}
        for name, source in sources.items():
            (directory/(name+'.html')).write_text(instrument(source,name=='launcher'))
        server = ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHTTP,directory=directory))
        Thread(target=server.serve_forever,daemon=True).start()
        url = f'http://127.0.0.1:{server.server_port}/'
        engine = playwright.chromium.launch(executable_path=executable,args=['--disable-dev-shm-usage'])
        try:
            for name in ('web','launcher','standalone'):
                mobile = name == 'standalone'
                context = engine.new_context(viewport={'width':390 if mobile else 1180,'height':844},has_touch=mobile)
                page = context.new_page()
                context.route('https://**',lambda route:route.abort())
                page.goto(url+'start.html')
                page.evaluate('([key,v])=>localStorage.setItem(key,JSON.stringify(v))',[SAVE_KEY,seed])

                def open_game(filename, rank):
                    page.goto(url+filename+'.html',wait_until='domcontentloaded')
                    page.wait_for_function('n=>window.whiteRoadReview && whiteRoadReview.ready() && whiteRoadReview.rank()===n',
                                           arg=rank,timeout=60000)
                    page.evaluate('whiteRoadReview.pause()')

                def read_save():
                    assert page.evaluate('whiteRoadReview.save()')
                    return identity(page.evaluate('k=>JSON.parse(localStorage.getItem(k))',SAVE_KEY))

                open_game('old',2)
                before = read_save()
                if mobile:
                    context.route('**/*.js',lambda route:route.abort())
                edition = 'launcher' if mobile else name
                rank = 1 if mobile else 2
                open_game(edition,rank)
                assert read_save() == before
                if mobile:
                    page.evaluate('whiteRoadReview.lowPowerSet(true)')
                    assert page.evaluate('whiteRoadReview.lowPower()')
                for face in range(4):
                    assert len(page.evaluate('f=>whiteRoadReview.palace(f,true).gates',face)) == 2
                    pictures = {h:page.evaluate('a=>whiteRoadReview.lamps(...a).data',[face,h])
                                for h in (0,5,6,12,17,18,22)}
                    assert pictures[6]==pictures[12]==pictures[17]
                    assert pictures[0]==pictures[22]!=pictures[12]
                    assert pictures[18]!=pictures[17] and pictures[5]!=pictures[6]
                report = page.evaluate('whiteRoadReview.brushes()')
                open_game(edition,rank)
                assert page.evaluate('whiteRoadReview.surfaces(8,6)') == [True,'white']
                print(name,report,flush=True)
                context.close()
        finally:
            engine.close()
            server.shutdown()
            server.server_close()


if __name__ == '__main__':
    parser = ArgumentParser()
    for key in ('base','candidate','fixture'):
        parser.add_argument(key,type=Path)
    parser.add_argument('--chromium',help='Path to an installed Chromium executable')
    args=parser.parse_args()
    check(args.base,args.candidate,args.fixture,args.chromium)
