"""Install the reviewed shiny sheets at the two native render entry points."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
def once(html,needle,replacement):
    if html.count(needle)!=1:
        raise ValueError('This copy does not match the expected game drawing code: '+needle[:72])
    return html.replace(needle,replacement,1)
def apply(html,*,bank,substitute=once):
    if 'const reviewedShinyAtlas =' in html or 'const shadedShinySheets =' in html:
        raise ValueError('Start with an unmodified copy of v1.26.38.')
    renderer=(HERE/'renderer.js').read_text(encoding='utf-8').replace('__SHINY_BANK__',bank)
    if 'function townMotionArt(e,t,scenic=null){' in html:
        renderer=renderer.replace('characterPixels12523.set(canvas, bytes);','Zr.set(canvas, bytes);')
        portrait='spriteMonsterHD=function(e,t=false){if(e===Ar)'
        html=substitute(html,portrait,renderer+"\nspriteMonsterHD=function(e,t=false){if(t&&reviewedShinyAtlas[J[e]?.id])return reviewedShinyFrame(J[e].id,0);if(e===Ar)")
        flag='const i=e.shiny&&t.shiny;'
        return substitute(html,flag,flag+'if(i&&reviewedShinyAtlas[J[e.kind]?.id])return reviewedShinyFrame(J[e.kind].id,o+1);')
    portrait='spriteMonsterHD=function(kind,shiny=false){\n  if(kind===yuguruAdultKind)'
    html=substitute(html,portrait,renderer+'\nspriteMonsterHD=function(kind,shiny=false){\n  if(shiny && reviewedShinyAtlas[SPECIES[kind]?.id]) return reviewedShinyFrame(SPECIES[kind].id,0);\n  if(kind===yuguruAdultKind)')
    flag='  const shiny = monster.shiny && asset.shiny;'
    return substitute(html,flag,flag+'\n  if(shiny && reviewedShinyAtlas[SPECIES[monster.kind]?.id]) return reviewedShinyFrame(SPECIES[monster.kind].id,tile+1);')
