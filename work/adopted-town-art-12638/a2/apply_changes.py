"""Apply the four reviewed changes to a v1.26.36 full or unpacked launcher HTML."""
from pathlib import Path
import argparse,base64,json,re
ROOT=Path(__file__).resolve().parent
def once(s,old,new):
    if s.count(old)!=1:
        raise ValueError('Cannot identify a unique source marker: '+old[:85])
    return s.replace(old,new,1)
def apply(s):
    compact='function axisSprite(e,t,n=0,o={}){' in s
    if 'const theaterFootRows =' in s:raise ValueError('Already applied')
    palette,web,small=json.loads((ROOT/'playground-palette.json').read_text())
    atlas=re.compile(r'''(["']?monsterPlayPlaza["']?:\[256,)(["'])[a-f0-9]+\2,(["'])[A-Za-z0-9+/=]+\3\]''')
    s,count=atlas.subn(lambda m:m[1]+m[2]+palette+m[2]+','+m[3]+(small if compact else web)+m[3]+']',s)
    if count!=1:raise ValueError('Missing native playground artwork')
    gallery='data:image/webp;base64,'+base64.b64encode((ROOT/'gallery.webp').read_bytes()).decode()
    if compact:
        start="(async()=>{'use strict';"
        loader="""
const woodlandGallerySheet=new Image();
woodlandGallerySheet.src='GALLERY_URI';
await woodlandGallerySheet.decode();
const woodlandGalleryFrames=[];
function woodlandGalleryFrame(face){
  if(!woodlandGalleryFrames[face]){
    const frame=document.createElement('canvas');
    frame.width=frame.height=648;
    frame.getContext('2d').drawImage(woodlandGallerySheet,face*648,0,648,648,0,0,648,648);
    woodlandGalleryFrames[face]=frame;
  }
  return woodlandGalleryFrames[face];
}
"""
        s=once(s,start,start+loader.replace('GALLERY_URI',gallery))
        head='function axisSprite(e,t,n=0,o={}){'
        s=once(s,head,head+"if(e==='openGallery')return woodlandGalleryFrame(t);")
    else:
        pattern=r'("openGallery":\[648,")data:image/webp;base64,[a-zA-Z0-9+=/]+("\])'
        s,count=re.subn(pattern,lambda m:m[1]+gallery+m[2],s)
        if count!=1:raise ValueError('Missing gallery master image')
    reg=json.loads((ROOT/'easel.json').read_text())
    for f,old in [(0,'[67.05,59.277,72.429,60.696,64.163,67.204]'),(3,'[59.123,49.297,64.512,53.643,57.146,57.008]')]:
        s=once(s,old,json.dumps(reg[f],separators=(',',':')))
    insert="    if(windowMasks.has(key))return windowMasks.get(key);"
    s=once(s,insert,insert+'\n'+(ROOT/'night-lamp.js').read_text())
    key='function townMapArt(e,t,n,o){' if compact else 'function townMapArt(site,facing,preview,now){'
    impl=(ROOT/'theater-ground.js').read_text().replace('THEATER_FOOT_ROWS',(ROOT/'theater-feet.json').read_text())
    site,face=('e','t') if compact else ('site','facing')
    cond="\n  if(S.type==='theater')return pavedTheater(S,F,townBuildingArt(S.type,S.level||1,F));\n".replace('S',site).replace('F',face)
    s=once(s,key,impl+'\n'+key+cond)
    key="  if(b?.type==='monsterGarden')return gardenRoadAt(b,x,y);"
    return once(s,key,key+"\n  if(b?.type==='theater')return isPath(x,y);")
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path);cli.add_argument('output',type=Path)
    args=cli.parse_args();args.output.write_text(apply(args.source.read_text()))
