"""Load the launcher's original palette indices from lossless grayscale images."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import base64, json, re, zlib

HERE = Path(__file__).resolve().parent
ENTRY = re.compile(r"\b([A-Za-z0-9_]+):\[(\d+),'([0-9a-f]+)','([A-Za-z0-9+/=]+)'\]")
IMAGE = re.compile(r'data:image/webp;base64,([A-Za-z0-9+/=]+)')

def optimize(source):
    start = source.index('const mf={')
    end = source.index('};const gf=', start) + 1
    with ZipFile(HERE/'runtime/native-indices.zip') as atlas:
        expected = json.loads(atlas.read('sources.json'))
        seen = set()
        def encode(match):
            name, size, palette, old = match.groups()
            raw = zlib.decompress(base64.b64decode(old, validate=True))
            assert name not in seen and len(raw) == 4*int(size)**2
            assert sha256(raw).hexdigest() == expected[name][0]
            seen.add(name)
            image = base64.b64encode(atlas.read(name+'.webp')).decode()
            return f"{name}:[{size},'{palette}','{image}']"
        table = ENTRY.sub(encode, source[start:end])
        assert seen == set(expected)
    decode = (HERE/'decode-indices.js').read_text().strip()
    # Finish async image decoding before the game registers timers that read its state.
    source = source[:start]+source[end+1:]
    opening = "(async()=>{'use strict';"
    assert source.count(opening) == 1
    source = source.replace(opening, opening+'\n'+table+';\n'+decode+'\n')
    original='const s=inflateCharacter12523(Uint8Array.from(atob(i),e=>e.charCodeAt(0)));const l=Uint8Array.from(o.match(/../g)'
    assert source.count(original)==1
    source=source.replace(original, original.replace('s=inflate','s=i instanceof Uint8Array?i:inflate'))
    with ZipFile(HERE/'runtime/launcher-images.zip') as images:
        files={n.removesuffix('.webp') for n in images.namelist()}
        changed=set()
        def smaller(match):
            h=sha256(base64.b64decode(match[1],validate=True)).hexdigest()
            if h not in files:return match[0]
            changed.add(h)
            return 'data:image/webp;base64,'+base64.b64encode(images.read(h+'.webp')).decode()
        source=IMAGE.sub(smaller,source)
        assert changed==files
    return source
