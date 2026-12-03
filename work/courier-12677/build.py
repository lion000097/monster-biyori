"""Pin the courier footer in both the Web and compact launcher builds."""
import base64,hashlib,json,re,runpy,subprocess,sys
from pathlib import Path
OLD='1.26.76'
VERSION='1.26.77'
PREFIX=b'globalThis.biyoriTownArt35='
BANK_NAME=f'town-unlocks-{VERSION}.js'
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def source_edits(data):
    css=(HERE/'delivery.css').read_bytes()
    marker=b'</head>'
    assert data.count(marker)==1
    i=data.index(marker)
    edits=[(i,i,b'<style id="courier-fixed-12677">\n'+css+b'</style>\n')]
    for m in re.finditer(re.escape(OLD.encode()),data):
        edits.append((m.start(),m.end(),VERSION.encode()))
    assert len(edits)>1
    previous='ユグルの初進化演出</footer>'.encode()
    assert data.count(previous)==1
    i=data.index(previous)
    edits.append((i,i+len(previous),'しろガオのお届け便を改善</footer>'.encode()))
    # Reset the scroll offset when the next card replaces its description.
    m=re.search(rb"([\w$]+)\.removeAttribute\(['\"]role['\"]\);\s*\1\.textContent=([\w$]+)\.desc;",data)
    assert m, 'card description anchor'
    edits.append((m.end(),m.end(),m[1]+b'.scrollTop=0;'))
    return sorted(edits)
def interval(ops,a,b):
    out=[];i=0
    for op in ops:
        size=op[1]-op[0] if isinstance(op,list) else len(op)
        lo=max(a-i,0);hi=min(b-i,size)
        if lo<hi:out.append([op[0]+lo,op[0]+hi] if isinstance(op,list) else op[lo:hi])
        i+=size
        if i>=b:break
    return out
def emit(base,ops):
    return b''.join(base[o[0]:o[1]] if isinstance(o,list) else o for o in ops)
def apply(data,edits):
    return emit(data,splice([[0,len(data)]],edits,len(data)))
def splice(ops,edits,n):
    out=[];at=0
    for lo,hi,insert in edits:
        assert at<=lo<=hi<=n
        out.extend(interval(ops,at,lo));out.append(insert);at=hi
    return out+interval(ops,at,n)
def build(repo,web,wrapper,bank,checked,out):
    c=json.loads(checked.read_bytes())
    original=web.read_bytes();raw_wrapper=wrapper.read_bytes();old_bank=bank.read_bytes()
    for k,b in [('web_sha256',original),('launcher_sha256',raw_wrapper),('bank_sha256',old_bank)]:assert sha(b)==c[k],k
    out.mkdir(parents=True,exist_ok=True)
    unpack=runpy.run_path(str(repo/'work/scene-camera-12581/build.py'))['unpack_launcher']
    base=unpack(raw_wrapper.decode()).encode()
    old_text=json.loads(old_bank.removeprefix(PREFIX)[:-2])
    wire=json.loads(subprocess.check_output(['zstd','-qdc'],input=base64.b64decode(old_text)))
    ops=[x if isinstance(x,list) else base64.b64decode(x) for x in wire]
    inner=emit(base,ops)
    assert sha(inner)==c['launcher_expected_game_sha256']
    (out/'compact-before.html').write_bytes(inner)
    new_web=apply(original,source_edits(original));(out/'web.html').write_bytes(new_web)
    edits=source_edits(inner)
    updated=apply(inner,edits);(out/'compact-after.html').write_bytes(updated)
    new_ops=splice(ops,edits,len(inner))
    assert emit(base,new_ops)==updated
    raw=json.dumps([x if isinstance(x,list) else base64.b64encode(x).decode() for x in new_ops],separators=(',',':')).encode()
    encoded=base64.b64encode(subprocess.check_output(['zstd','-q','-19','-T1','-c'],input=raw))
    wrapper=raw_wrapper.replace(OLD.encode(),VERSION.encode())
    for old,new in [(sha(old_text.encode()),sha(encoded)),(sha(inner),sha(updated))]:
        assert wrapper.count(old.encode())==1
        wrapper=wrapper.replace(old.encode(),new.encode())
    assert len(wrapper)<=4*1024**2
    result=PREFIX+json.dumps(encoded.decode()).encode()+b';\n'
    (out/'game.html').write_bytes(wrapper);(out/BANK_NAME).write_bytes(result)
    result=dict(version=VERSION,web_sha256=sha(new_web),launcher_sha256=sha(wrapper),bank_sha256=sha(result),launcher_expected_game_sha256=sha(updated),launcher_bytes=len(wrapper))
    (out/'build.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':build(*(Path(a).resolve() for a in sys.argv[1:]))
