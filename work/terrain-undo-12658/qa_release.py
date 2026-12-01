import re,sys
from pathlib import Path
out=Path(sys.argv[1])
hook=Path(__file__).with_name('hook.js').read_text()
aliases=dict(canvas='D',VW='U',VH='V',T='P',ZONES='ve',state='Se',cameraX='Ge',cameraY='Ce',zoom='Be',DEFAULT_POND_KEYS='ca',DEFAULT_PATH_KEYS='la',buildMode='Re',moveMode='Ae',selectedBuilding='Te',tab='Le',facilityRole='_',mobileMedia12521='Md',mapUndo1258='Qc',terrainMode='ua',clearMode='Ee',terrainDragging='pa')
for name,source in [('web',out/'game.html'),('inner',out/'inner-test-only.html')]:
 s=source.read_text()
 inject=hook if name=='web' else re.sub(r'\b('+'|'.join(aliases)+r')\b',lambda m:aliases[m[0]],hook)
 anchor='if(document.hidden)backgroundVisibility12651();'
 assert s.count(anchor)==1
 (out/(name+'-qa.html')).write_text(s.replace(anchor,inject+'\n'+anchor))
