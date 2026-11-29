"""Apply the second set of images to the privately accepted first-set renderer."""
from pathlib import Path
import argparse
import json
import re


def replace_once(source, original, replacement):
    if source.count(original) != 1:
        raise ValueError(f'Could not identify the expected drawing code: {original[:100]}')
    return source.replace(original, replacement, 1)


def drop_retired_image(source, name):
    # Both editions keep the old bitmap in an array of integers, quoted palettes and image strings.
    opening = re.compile(r'(?<=[{,])(?:' + name + r'|"' + name + r'"):\[\d+,[\'"]')
    matches = list(opening.finditer(source))
    if len(matches) != 1:
        raise ValueError(f'Expected one bitmap entry for {name}, found {len(matches)}')
    start = matches[0].start()
    array = source.index('[', start)
    depth, quoted, end = 1, None, array + 1
    while depth:
        c = source[end]
        end += 1
        if quoted:
            if c == quoted:
                quoted = None
        elif c in ("'", '"'):
            quoted = c
        else:
            depth += (c == '[') - (c == ']')
    if source[end] == ',':
        end += 1
    elif source[start - 1] == ',':
        start -= 1
    else:
        raise ValueError(f'Could not remove the bitmap for {name}')
    return source[:start] + source[end:]


def apply(source, folder):
    additions = json.loads((folder / 'assets.json').read_text())
    for name in additions:
        source = drop_retired_image(source, name)
    prefix = '  const layout = '
    start = source.index(prefix, source.index('const courtyardArt =')) + len(prefix)
    end = source.index(';\n', start)
    layout = json.loads(source[start:end])
    if set(layout) & set(additions):
        raise ValueError('These drawings are already installed')
    layout.update(additions)
    source = source[:start] + json.dumps(layout, separators=(',', ':')) + source[end:]
    source = replace_once(source, "||type==='relicPolisher';\n  async function load()", "||type==='relicPolisher'||type==='forestArchive'||type==='bookBind'||type==='guideOffice';\n  async function load()")
    point = '  function drawing(type, face, visual) {\n'
    return replace_once(source, point, point + """    if(type==='moonBasin'){
      const layer=visual.phase75===3?'night':visual.phase75===2?'rain':'day';
      return image(type,face,layer);
    }
    if(type==='routeMap'){
      // Map progress is painted on the parchment face. The wood reverse is the same in every state.
      const step=face===0||face===3?Math.max(0,Math.min(15,visual.phase75||0)):0;
      return image(type,face,step?'route'+step:'day');
    }
""")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_text(apply(args.source.read_text(), Path(__file__).resolve().parent))
