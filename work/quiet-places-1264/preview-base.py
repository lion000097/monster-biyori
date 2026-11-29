"""Build the unpublished browser candidate from the verified 1.26.3 browser distribution."""
from pathlib import Path
from hashlib import sha256
import argparse,base64,io,json
from PIL import Image
HERE=Path(__file__).resolve().parent
BASE='c86b3d50d5d3ba4309f6a42cfcc9ed95480c7f23e278b95781e9f8849703565c'
FACES=['down','left','up','right']

def compact(value):return json.dumps(value,ensure_ascii=False,separators=(',',':'))

def pack(layout):
    frames={};parts=[]
    for p in sorted((HERE/'sprites').glob('*/*.png')):
        face,sep,layer=p.stem.partition('-');im=Image.open(p).convert('RGBA');x,y,r,b=im.getbbox();rect=[0,0,r-x,b-y,x,y,im.width];parts.append((im.crop((x,y,r,b)),rect));frames[p.parent.name+'/'+str(FACES.index(face))+'/'+(layer or 'day')]=rect
    width=768;x=y=row=0
    for tile,rect in sorted(parts,key=lambda pair:-pair[0].height):
        if x+tile.width>width:x=0;y+=row+2;row=0
        rect[0:2]=[x,y];x+=tile.width+2;row=max(row,tile.height)
    atlas=Image.new('RGBA',(width,y+row));
    for tile,rect in parts:atlas.paste(tile,rect[:2])
    data=io.BytesIO();atlas.save(data,'WEBP',lossless=True,exact=True,method=6);layout['frames']=frames
    return 'data:image/webp;base64,'+base64.b64encode(data.getvalue()).decode()

def build(base,qa=None):
    raw=base.read_bytes();assert sha256(raw).hexdigest()==BASE,'Use the verified 1.26.3 browser game.'
    s=raw.decode();spec=json.loads((HERE/'src/places.json').read_text());layout=json.loads((HERE/'src/anchors.json').read_text());uri=pack(layout)
    def patch(old,new):
        nonlocal s
        assert s.count(old)==1,(old[:140],s.count(old));s=s.replace(old,new,1)
    patch('const townCatalog = {','const quietPlaces='+compact(spec)+';\nconst townCatalog = {\n  ...quietPlaces,')
    # All existing registries (construction, category/menu, discovery, fixed facilities and road floors) consume townCatalog.
    patch("  if(!townBusinessOpen(site))return false;\n  if(site.type==='rainPavilion')", "  if(!townBusinessOpen(site)||!quietHours(site.type,state.hour))return false;\n  if(site.type==='rainPavilion')")
    patch("  if(site.type==='catLedge'&&SPECIES[actor.kind]?.large)return false;","  if(site.type==='birdRestBranch'&&townMotionAsset(actor)?.motion!=='fly')return false;\n  if(site.type==='catLedge'&&SPECIES[actor.kind]?.large)return false;")
    patch("  if(venue.site.type==='musicHall'&&!buckets.monster.length)return [];","  if(venue.site.type==='saplingKeeperHut'&&(!buckets.citizen.length||!buckets.monster.length))return [];\n  if(venue.site.type==='musicHall'&&!buckets.monster.length)return [];")
    patch("  let mode='visit',min=rule.min,max=rule.max;","  let mode=rule.ensemble?'quiet':'visit',min=rule.min,max=rule.max;")
    patch("return ['music','festival','meeting','chase'].includes(v.mode);","return ['music','festival','meeting','chase','quiet'].includes(v.mode);")
    patch("  if(!townGroupMode(v))return;\n  const kind=v.mode", "  if(!townGroupMode(v))return;\n  if(v.mode==='quiet'){quietStepGroup(v,dt);return;}\n  const kind=v.mode")
    patch("  return site.type==='bubblePot'?ranchSiteRoads124(site):entranceRoads(site);", "  return site.type==='bubblePot'||quietEdgeVisit(site.type)?ranchSiteRoads124(site):entranceRoads(site);")
    patch("  if(!door||!entranceRoads(site).some(([x,y])=>x===door[0]&&y===door[1])||", "  if(!door||!(quietEdgeVisit(site.type)?ranchSiteRoads124(site):entranceRoads(site)).some(([x,y])=>x===door[0]&&y===door[1])||")
    patch("  if(!walk)return false;\n  const seat=townSeat(site,m.slot,m.mode);", "  if(!walk)return false;\n  if(quietRules[site.type]){quietEnter(m,walk);return true;}\n  const seat=townSeat(site,m.slot,m.mode);")
    patch("  m.stay+=dt;m.helpTime=", "  if(type==='monsterBellStand'&&m.stay<1.2&&m.stay+dt>=1.2)playTown75([[784,880,1046][m.bellIndex]],.024);\n  m.stay+=dt;m.helpTime=")
    patch("  const v=m.venue,t=m.stay,type=v.site.type,sway=Math.sin(t*11);", "  const v=m.venue,t=m.stay,type=v.site.type,sway=Math.sin(t*11);\n  if(quietRules[type])return quietPose(actor,size,m);")
    patch("  if(pose.shake){\n    const t=townSceneActors.get(actor).stay;", "  if(pose.water)quietDrawWatering(pose,x,foot,size);\n  if(pose.tap>.72){ctx.fillStyle='#785239';ctx.fillRect(Math.round(pose.bellX)-2,Math.round(pose.bellY)-1,5,3);ctx.fillStyle='#efca8e';ctx.fillRect(Math.round(pose.bellX)-1,Math.round(pose.bellY)-1,3,2);}\n  if(pose.shake){\n    const t=townSceneActors.get(actor).stay;")
    patch("  const lift=motionAsset?.motion==='fly'?Math.round(size*.12):0;", "  if(townPose?.heightScale)height=Math.round(size*townPose.heightScale);\n  const lift=motionAsset?.motion==='fly'?Math.round(size*.12*(1-(townPose?.grounded||0))):0;")
    patch('art=motionAsset?townMotionArt(o,motionAsset):monster?', 'art=motionAsset?townMotionArt(o,motionAsset,townPose):monster?')
    patch('  if(seatWeight<.5){ctx.fillStyle=', '  if(seatWeight<.5&&!townPose?.hideShadow){ctx.fillStyle=')
    patch('function townMotionArt(monster, asset) {\n  const pose = townMotionPose(monster);', 'function townMotionArt(monster, asset, scenic=null) {\n  const pose = scenic?.facing!==undefined?scenic:townMotionPose(monster);')
    patch("  return ['musicHall','festivalPlaza','rainPavilion','travelerRestPlaza','monsterPlayPlaza'].includes(walk.site.type);", "  return !!quietRules[walk.site.type]||['musicHall','festivalPlaza','rainPavilion','travelerRestPlaza','monsterPlayPlaza'].includes(walk.site.type);")
    patch('  const art=facility?.art || (townCatalog[b.type]?', '  const art=quietArt.map(b,facing,preview)||facility?.art || (townCatalog[b.type]?')
    patch('    if(townCatalog[b.type])townLotEffects(b,rect,worldAnimationMs);', '    if(quietPlaces[b.type])quietArt.effects(b,rect);\n    else if(townCatalog[b.type])townLotEffects(b,rect,worldAnimationMs);')
    patch("    if(b.type==='onsen130'&&(state.hour>=17||state.hour<5)){", "    if(b.type==='hangingNutLight'){const r=plotImageRect(b),p=quietArtData.lamp[validFacing(b.facing)];place('window',r.x+p[0],r.y+p[1],.30);continue;}\n    if(b.type==='onsen130'&&(state.hour>=17||state.hour<5)){")
    patch("  townForeground(objects,now,visibleLots);", "  quietForeground(objects,visibleLots);\n  townForeground(objects,now,visibleLots);")
    # Only the independently generated test game gets a separate save namespace.
    s=s.replace('monster_biyori_','monster_biyori_quiet_review_')
    art=(HERE/'src/art.js').read_text().replace('__QUIET_LAYOUT__',compact(layout)).replace('__QUIET_ATLAS__',json.dumps(uri));scenes=(HERE/'src/scenes.js').read_text()
    patch('claimSave12556();\nconst didLoad=load();',art+'\n'+scenes+'\nclaimSave12556();\nconst didLoad=load();')
    patch('— まものの宮殿と街の9施設</footer>','— 確認用　世界樹と宮殿の新しい10種</footer>');
    if qa:patch('\n})();\n</script>\n</body>', '\n'+qa.read_text()+'\n})();\n</script>\n</body>')
    return s

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('base',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--qa',type=Path);a=ap.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(build(a.base,a.qa));print(a.out)
