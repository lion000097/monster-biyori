"""Rebuild the approved editions on the published 1.26.30 base."""
from pathlib import Path
from hashlib import sha256
import base64,json,re,runpy,subprocess,sys
import delivery31,walking32,walking33,walking34
HERE=Path(__file__).resolve().parent
OLD='1.26.30'
VERSION='1.26.35'
BANK='town-unlocks-1.26.35.js'
BASE_ZIP='0713794f2bb45b35474e0b14a03a0e822daf3b9a3032d8e945bfb4982fcbc1b2'
def digest(data):
    return sha256(data).hexdigest()
def one(source,old,new,count=1):
    assert source.count(old)==count,old[:80]
    return source.replace(old,new)
def build_edition(source,compact):
    want_old='b41e2671350fddd93cfad6d967cea66f12e08ec6e9c2a55ce6a9c77b3c455e1a' if compact else 'c235f63a792cd252feb51f3fd01b312fe50a623bd315661facae9760afd6e458'
    assert digest(source.encode())==want_old
    for change in (delivery31.integrate,walking32.fix,walking33.fix,walking34.apply):
        source=change(source,compact)
    def uri(path):
        return 'data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode()
    art={f.stem:uri(f) for f in sorted((HERE/'art').glob('*.webp')) if f.stem not in ['morning','evening']}
    js=(HERE/'ceremony.js').read_text().replace('__ART__',json.dumps(art,separators=(',',':')))
    css=(HERE/'ceremony.css').read_text().replace('__MORNING__',uri(HERE/'art/morning.webp')).replace('__EVENING__',uri(HERE/'art/evening.webp'))
    source=one(source,'1.26.34 確認版','1.26.35 確認版',3)
    source=one(source,'</head>','<style>\n'+css+'</style>\n</head>')
    for start,end,body in [('function celebrateFacilities91(','function growWorldTree193(',js),('function passUpdateParcel(','const loadBeforeUpdateDelivery',(HERE/'delivery.js').read_text())]:
        assert source.count(start)==source.count(end)==1
        body=body.replace('__CAT__','Q' if compact else 'B').replace('__TOWN__','Z' if compact else 'townCatalog').replace('__LION__','Yr' if compact else 'lionImage')
        source=source[:source.index(start)]+body+'\n'+source[source.index(end,source.index(start)):]
    preview='a0f38e3714ffd30d5f44ed4d5ceba623f0fb0d974aebe7d95b76c76ddcf24984' if compact else 'e4549e608767643628c68b34a9dbad5ecec40fad4e2dcee9e967cca92350c9e8'
    assert digest(source.encode())==preview,'does not reproduce the user-approved preview'
    source=one(source,VERSION+' 確認版',VERSION,3)
    return one(source,'モンスターが遊ぶ装飾9種</footer>','世界樹の成長としろガオのお届け・街の重なり修正</footer>')
def instructions(base,result):
    # Copy unchanged byte runs from the embedded game. Anchor on content so inserts do not shift later matches.
    marker=re.compile(rb'[;{}\n]|[/+]A|BAA')
    lookup={}
    last=-512
    for match in marker.finditer(base):
        i=match.start()
        if i-last>=256 and i+90<len(base):
            lookup.setdefault(base[i:i+90],i);last=i
    ops=[];end=0
    def literal(a,b):
        if b>a:ops.append(base64.b64encode(result[a:b]).decode())
    for m in marker.finditer(result):
        j=m.start()
        if j<end:continue
        i=lookup.get(result[j:j+90])
        if i is None:continue
        left=min(j-end,i)
        before=0
        while before+256<=left and result[j-before-256:j-before]==base[i-before-256:i-before]:before+=256
        while before<left and result[j-before-1]==base[i-before-1]:before+=1
        length=90;max_len=min(len(base)-i,len(result)-j)
        for step in (8192,256,16,1):
            while length+step<=max_len and result[j+length:j+length+step]==base[i+length:i+length+step]:length+=step
        literal(end,j-before);ops.append([i-before,i+length]);end=j+length
    literal(end,len(result))
    rebuilt=b''.join(base[o[0]:o[1]] if isinstance(o,list) else base64.b64decode(o) for o in ops)
    assert rebuilt==result
    return json.dumps(ops,separators=(',',':')).encode()
def program(base,decode,out):
    out.mkdir(exist_ok=True,parents=True)
    rel=base/'releases'/OLD
    packed=(rel/'launcher-game.html').read_text()
    assert digest(packed.encode())=='d82b785b43a84dd3ef3b2c62fb000c7c9a05ad11e2522ccdf7d2a57fe0d85921'
    embedded=decode(packed)
    prev=(rel/'play-decor-1.26.30.js').read_text()
    assert digest(prev.encode())=='6919e80bbdfaad14fc0ed6bd3d155dbc35e8500a66d8c95cf1211d1ee3ce3ebb'
    old=embedded
    for a,b in json.loads(prev.removeprefix('globalThis.playDecorRelease=').removesuffix(';\n')):
        assert a in old;old=old.replace(a,b)
    compact=build_edition(old,True);web=build_edition((base/'game.html').read_text(),False)
    bank=base64.b64encode(subprocess.run(['zstd','-q','-12','-c'],input=instructions(embedded.encode(),compact.encode()),capture_output=True,check=True).stdout).decode()
    (out/BANK).write_text('globalThis.biyoriTownArt35="'+bank+'";\n')
    loader=(HERE/'loader.js').read_text().replace('BANK_HASH',digest(bank.encode())).replace('BODY_HASH',digest(compact.encode()))
    p1=packed.index("const bank='play-decor-1.26.30.js'");p2=packed.index('  if(!html.includes("GAME_APP_VERSION=',p1)
    packed=one(packed[:p1]+loader+'\n'+packed[p2:],"GAME_APP_VERSION='"+OLD+"'","GAME_APP_VERSION='"+VERSION+"'")
    assert len(packed.encode())<=4194304
    for n,s in [('game.html',web),('offline-program.html',compact),('launcher-game.html',packed)]: (out/n).write_text(s)
    checked=dict(webSHA256=digest(web.encode()),unpackedLauncherSHA256=digest(compact.encode()),launcherSHA256=digest(packed.encode()))
    (out/'approved.json').write_text(json.dumps(checked))
    print(checked,flush=True)
if __name__=='__main__':
    base,codec,out=map(Path,sys.argv[1:])
    program(base,runpy.run_path(str(codec.resolve()))['unpack_launcher'],out)
