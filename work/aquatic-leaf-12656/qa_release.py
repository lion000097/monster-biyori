import re,sys
from pathlib import Path
out=Path(sys.argv[1])
hook=Path('work/aquatic-leaf-12656/hook.js').read_text()
aliases=dict(canvas='D',VW='U',VH='V',T='P',ZONES='ve',state='Se',cameraX='Ge',cameraY='Ce',zoom='Be',DEFAULT_POND_KEYS='ca',DEFAULT_PATH_KEYS='la',buildMode='Re',moveMode='Ae',selectedBuilding='Te',townMotionSpecies='vu',SPECIES='J',townSceneSeconds='Pf',townSceneActors='Bf',tab='Le',facilityRole='_',mobileMedia12521='Md',mobilePane12521='wd',entranceTap1258='En',hover='Pe')
for name,source in [('web',out/'game.html'),('inner',out/'inner-test-only.html')]:
    s=source.read_text()
    inject=hook if name=='web' else '(' + re.sub(r'\b('+'|'.join(aliases)+r')\b',lambda m:aliases[m[0]],'function(){\n'+hook+'\n}')+')();'
    if name=='inner':
        # The property name is referenced by external test harness.
        inject=inject.replace('center,Se,prepareUI','center,state:Se,prepareUI')
    anchor='if(document.hidden)backgroundVisibility12651();'
    assert s.count(anchor)==1
    (out/(name+'-qa.html')).write_text(s.replace(anchor,inject+'\n'+anchor))
