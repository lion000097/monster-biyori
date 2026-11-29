from pathlib import Path
import sys

def patch(s):
 a="return Math.round(standardUpgradeCost(building)*premium*(1-ranchAid(state.villageLv).discount));"
 b="""const slope=building.type==='clinic'?1/3:building.type==='gallery212'?1/5:1;
 const effectiveLevel=10+(building.level-10)*slope;
 const quote=slope<1&&building.level>10?{...building,level:effectiveLevel}:building;
 return Math.round(standardUpgradeCost(quote)*premium*(1-ranchAid(state.villageLv).discount));"""
 if s.count(a)!=1:raise ValueError(s.count(a))
 return s.replace(a,b,1)
if __name__=='__main__':Path(sys.argv[2]).write_text(patch(Path(sys.argv[1]).read_text()))
