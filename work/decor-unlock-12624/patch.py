"""Share the catalogue used by the celebration, next-level preview and growth notice."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def replace_once(source, previous, updated):
    if source.count(previous) != 1:
        raise ValueError('Unexpected source near ' + previous[:90])
    return source.replace(previous, updated, 1)


def apply(source, compact=False):
    catalogue = 'Q' if compact else 'B'
    roles = 'M' if compact else 'facilityRoles'
    state = 'Se' if compact else 'state'
    helper = (HERE / 'unlocks.js').read_text().replace('Object.entries(B)', f'Object.entries({catalogue})').replace('facilityRoles.decor', roles + '.decor')
    start = source.index('function newFacilities91(')
    end = source.index('function celebrateFacilities91(', start)
    source = replace_once(source, source[start:end], helper)
    if compact:
        before = 'const t=newFacilities91(e);'
        after = 'const groups=treeUnlockGroups91(e);const t=groups.flatMap(group=>group.types);'
        intro = "t.length?'新しく建てられる施設を'+t.length+'つ紹介するね。'"
        greeting = "t.length?'新しく置ける'+groups.map(group=>group.label).join('と')+'を'+t.length+'種類紹介するね。'"
        old_preview = "const l=Object.entries(Q).filter(([e,n])=>e!=='worldtree'&&n.unlock===t&&facilityCountCap193(e,t)>0);if(l.length)i.push('新しい施設　'+l.map(([,e])=>e.name).join('・'));"
        preview = "for(const group of treeUnlockGroups91(t))i.push('新しい'+group.label+'　'+group.types.map(type=>Q[type].name).join('・'));"
    else:
        before = 'const types=newFacilities91(level);'
        after = 'const groups=treeUnlockGroups91(level);\n  const types=groups.flatMap(group=>group.types);'
        intro = "types.length?'新しく建てられる施設を'+types.length+'つ紹介するね。'"
        greeting = "types.length?'新しく置ける'+groups.map(group=>group.label).join('と')+'を'+types.length+'種類紹介するね。'"
        old_preview = """const buildings=Object.entries(B).filter(([type,b])=>type!=='worldtree' && b.unlock===next && facilityCountCap193(type,next)>0);
  if (buildings.length) lines.push('新しい施設　'+buildings.map(([,b])=>b.name).join('・'));"""
        preview = """for(const group of treeUnlockGroups91(next)){
    lines.push('新しい'+group.label+'　'+group.types.map(type=>B[type].name).join('・'));
  }"""
    old_notice = f"Object.values({catalogue}).filter(b=>b.unlock==={state}.villageLv&&!b.worldTree).map(b=>b.name).join('、')"
    notice = f"treeUnlockGroups91({state}.villageLv).flatMap(group=>group.types).map(type=>{catalogue}[type].name).join('、')"
    for old, new in [(before, after), (intro, greeting), (old_preview, preview), (old_notice, notice)]:
        source = replace_once(source, old, new)
    return source
