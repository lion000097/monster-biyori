from pathlib import Path
import argparse
OLD='1.26.24'
NEW='1.26.25'

def apply(source):
    def r(old,new):
        nonlocal source
        count=source.count(old)
        if count!=1: raise ValueError(f'{old[:110]!r}: expected one occurrence, found {count}')
        source=source.replace(old,new,1)
    r(f"GAME_APP_VERSION='{OLD}'",f"GAME_APP_VERSION='{NEW}'")
    r(f'Ver.{OLD} |',f'Ver.{NEW} |')
    r(f'Ver.{OLD} — 世界樹の成長で装飾も解放</footer>',f'Ver.{NEW} — 施設の足元を道で飾れる</footer>')
    compact='if(isPath(l,f)&&!acceptsRoadFloor130(d))return false;' in source
    helper="""// Paving stays below the sprite; it never provides a walkable entrance.
function facilityPaving12625(type) {
  return !!type && Object.hasOwn(B,type) && type!=='worldtree' && !isTownDecor(type) &&
    !frontRoadOptional131(type);
}
function acceptsPavedGround12625(type) {
  return acceptsRoadFloor130(type)||facilityPaving12625(type);
}
"""
    if compact:
        r('if(isPath(l,f)&&!acceptsRoadFloor130(d))return false;', 'if(isPath(l,f)&&!acceptsPavedGround12625(d))return false;')
        r("if(acceptsRoadFloor130(d)&&d!=='roseArch250'&&!roadOrnament(d)){", "if(acceptsPavedGround12625(d)&&d!=='roseArch250'&&!roadOrnament(d)){")
        r("Z[i.type]?.role==='decor'||acceptsRoadFloor130(i.type))&&", "Z[i.type]?.role==='decor'||acceptsPavedGround12625(i.type))&&")
        r('function blocksTerrainBrush130(e,t,n){const o=getBuildingAt(t,n);return!!o&&!(acceptsRoadFloor130(o.type)', helper.replace('hasOwn(B,type)','hasOwn(Q,type)')+'function blocksTerrainBrush130(e,t,n){const o=getBuildingAt(t,n);return!!o&&!(acceptsPavedGround12625(o.type)')
        r("(!$('buildRoad80').checked||acceptsRoadFloor130(e))&&", "(!$('buildRoad80').checked||acceptsPavedGround12625(e))&&")
    else:
        r('if(isPath(u,v)&&!acceptsRoadFloor130(kind))return false;', 'if(isPath(u,v)&&!acceptsPavedGround12625(kind))return false;')
        r("if(acceptsRoadFloor130(kind)&&kind!=='roseArch250'&&!roadOrnament(kind)){", "if(acceptsPavedGround12625(kind)&&kind!=='roseArch250'&&!roadOrnament(kind)){")
        r("townCatalog[moving.type]?.role==='decor'||acceptsRoadFloor130(moving.type)) &&", "townCatalog[moving.type]?.role==='decor'||acceptsPavedGround12625(moving.type)) &&")
        r("function blocksTerrainBrush130(mode,x,y) {\n  const b=getBuildingAt(x,y);\n  return !!b && !(acceptsRoadFloor130(b.type)",
          helper+"function blocksTerrainBrush130(mode,x,y) {\n  const b=getBuildingAt(x,y);\n  return !!b && !(acceptsPavedGround12625(b.type)")
        r("(!$('buildRoad80').checked || acceptsRoadFloor130(type)) &&", "(!$('buildRoad80').checked || acceptsPavedGround12625(type)) &&")
    if compact:
        r("const l=towerSurfaces.get(keyXY(s,n))||(isPath(s,n)?roadSurface(s,n):isPond(s,n)?'pond':'grass');",
          "const apron12625=towerSurfaces.get(keyXY(s,n)),road12625=isPath(s,n);const l=road12625&&(!apron12625||facilityPaving12625(getBuildingAt(s,n)?.type))?roadSurface(s,n):apron12625||(isPond(s,n)?'pond':'grass');")
    else:
        r("const kind=towerSurfaces.get(keyXY(x,y))||(isPath(x,y)?roadSurface(x,y):isPond(x,y)?'pond':'grass');",
          "const apron=towerSurfaces.get(keyXY(x,y)),road=isPath(x,y);\n    const kind=road&&(!apron||facilityPaving12625(getBuildingAt(x,y)?.type))?roadSurface(x,y):apron||(isPond(x,y)?'pond':'grass');")
    r('ベンチや露天風呂を置いたあとでも道や石のタイルを敷けるよ。',
      '施設や一部の装飾の足元にも道やタイルを敷けるよ。建物の余白から見えて、施設を移動しても道は同じ場所に残るよ。施設の下は通り抜けできないから、入口につながる外の道は残してね。')
    r('道や池は1マスずつ、またはドラッグで1列に置けるよ。',
      '道や池は1マスずつ、またはドラッグで1列に置けるよ。道とタイルは施設の足元にも敷けるよ。')
    return source

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('src',type=Path);p.add_argument('dst',type=Path)
    a=p.parse_args();a.dst.write_text(apply(a.src.read_text()))
