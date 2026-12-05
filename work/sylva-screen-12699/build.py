"""Apply the Sylva battle view change to the released v1.26.98 game."""
import hashlib,sys
from pathlib import Path
base=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(base).hexdigest()=='1aec6d421730f59e709f4b863c222e964be446ac20ebead6ccb99aa08d290fa3'
s=base.decode()
assert s.count('1.26.98')==3
s=s.replace('1.26.98','1.26.99')
# Use the identical single-raid transition as Regal. Keep the inline canvas for loops only.
def ending(boss):
 i=s.index('  startRaidScene98(b,p);',s.index('function start'+boss+'('))
 return s[i:s.index('\n}',i)]
assert 'mobileMenu12521' in ending('Crown') and 'belowTown86.follow(b)' in ending('Regal')
s=s.replace(ending('Crown'),ending('Regal'),1)
old="  root.classList.toggle('is-live',live);q('.crown-live').hidden=!live;"
assert s.count(old)==1
s=s.replace(old,"""  const inlineRaid=live&&journalLoop(b);
  root.classList.toggle('is-live',inlineRaid);q('.crown-live').hidden=!inlineRaid;""")
assert s.count("paintCrownIntro(g,t,reduced);copyCrownView(g.canvas);return")==1
s=s.replace("paintCrownIntro(g,t,reduced);copyCrownView(g.canvas);return","paintCrownIntro(g,t,reduced);return")
data=s.encode()
Path(sys.argv[2]).write_bytes(data)
print(hashlib.sha256(data).hexdigest(),len(data))
