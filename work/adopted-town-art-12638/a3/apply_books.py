"""Update only the two day sprite sheets in a v1.26.36 game or launcher body."""
from pathlib import Path
import argparse
import base64
import json
import re

ROOT = Path(__file__).resolve().parent
SIZES = {'bookBind': 160, 'forestArchive': 128}

def apply(html):
    anchor = '  const layout = {"rainPavilion":'
    if html.count(anchor) != 1:
        raise ValueError('Could not identify the town courtyard asset table.')
    start = html.index(anchor)
    end = html.index(';', start)
    table = html[start:end]
    for kind, size in SIZES.items():
        entry = re.compile(r'("' + kind + r'":)(\{[^{}]*\})')
        found = list(entry.finditer(table))
        if len(found) != 1:
            raise ValueError('Expected one sprite definition for ' + kind)
        match = found[0]
        old = json.loads(match[2])
        if old.get('size') != size or old.get('keys') != ['day']:
            raise ValueError('Unexpected dimensions or layers for ' + kind)
        data = base64.b64encode((ROOT / (kind + '.webp')).read_bytes()).decode('ascii')
        frame = {'size': size, 'keys': ['day'], 'rgba': True, 'pixels': data}
        replacement = json.dumps(frame, separators=(',', ':'))
        table = table[:match.start(2)] + replacement + table[match.end(2):]
    return html[:start] + table + html[end:]

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error('Use a separate output path for the private review copy.')
    args.output.write_text(apply(args.source.read_text()))
