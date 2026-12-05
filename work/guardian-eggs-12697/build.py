"""Apply the four egg images to the unwrapped 1.26.96 game."""
import sys,base64,json,hashlib
from pathlib import Path
src=Path(__file__).parent
base=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(base).hexdigest()=='8d4dde3a2832bf3d3d6998d30ae65998f574b6c50faaeadcd75e36fe93fcf231'
lines=base.decode().split('\n')
def change(before,after,n=1):
    count=0
    for i,line in enumerate(lines):
        if len(line)<100000 and before in line:
            count+=line.count(before)
            lines[i]=line.replace(before,after)
    assert count==n,(before,count)
change('1.26.96','1.26.97',3)
art=['data:image/png;base64,'+base64.b64encode((src/f'egg{i}.png').read_bytes()).decode() for i in range(4)]
change('function guardianLoot96(relics,seal){',(src/'egg.js').read_text().replace('__EGGS__',json.dumps(art))+'\nfunction guardianLoot96(relics,seal){')
change('.yuguru-loot .yuguru-egg-art{',(src/'egg.css').read_text()+'.yuguru-loot .yuguru-egg-art{')
# Only the second and third raids share this template. The first raid keeps its existing icon.
i=next(i for i,x in enumerate(lines) if x.startswith(' <div data-raid-drop="egg">'))
old='<span class="equipment-pixel12514 yuguru-egg-art" aria-hidden="true"></span>'
assert old in lines[i]
lines[i]=lines[i].replace(old,"${eggBadge97(eggKey97(seal==='regalSeal'?regalCub:crownCub))}")
change("const hatch=hatchStatus138(e),special=e.shiny&&e.name===SPECIAL_EGG_NAME139;", """const hatch=hatchStatus138(e),special=e.shiny&&e.name===SPECIAL_EGG_NAME139;
const shell=eggKey97(e.kind,e.shiny);
if(shell>=0)return `<div class="quest incubator97">${eggBadge97(shell)}<div class="quest-title">${eggName97(shell)}<small>${esc(hatch.title)}</small></div><div class="progress-track"><div class="progress-bar" style="width:${Math.min(100,e.time/e.need*100)}%"></div></div><div class="option-desc">${esc(hatch.detail)}</div><div class="quest-bottom"><span>${Math.min(100,Math.floor(e.time/e.need*100))}%</span><span>${e.shiny?'✨ 色違い確定':'通常色'}</span></div></div>`;""")
# Distinguish raid eggs even in the native select (which only accepts text).
change('const name=egg.shiny && egg.name===SPECIAL_EGG_NAME139', 'const shell=eggKey97(egg.kind,egg.shiny),name=shell>=0?eggName97(shell):egg.shiny && egg.name===SPECIAL_EGG_NAME139')
# Cache by kind and color as well as the count of eggs in the display nest.
change("return {key:'e'+bits,eggs:bits};","const shells=eggs.map(e=>eggKey97(e.kind,e.shiny));return {key:'e'+bits+'/'+shells.join(','),eggs:bits,shells};")
change("subject=exhibit?(item.key||''):'';","subject=(exhibit||type==='eggWatch')?(item.key||''):'';")
change("const ink=g.createRadialGradient(-rx*.35,-ry*.43,.01,0,0,ry*1.18);","""const custom=eggSprite97(item.shells?.[i]);
      if(custom){const hh=Math.min(ry*2.4,rx*2.65);g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';g.drawImage(custom,-hh*.4,ry-hh,hh*.8,hh);g.restore();continue;}
      const ink=g.createRadialGradient(-rx*.35,-ry*.43,.01,0,0,ry*1.18);""")
change("const shiny=!!((item.eggs||0)&1<<i);","""const custom=eggSprite97(item.shells?.[i]);
        if(custom){ctx.drawImage(custom,x-2,y-4,5,6);continue;}
        const shiny=!!((item.eggs||0)&1<<i);""")
# The hatch queue contains shiny eggs only. Repaint the button when its head changes.
change("const hatching = pending()[0]?.kind === 'hatch';","""const hatching = pending()[0]?.kind === 'hatch';
    if(hatching){
      const id=pending()[0].id,icon=card.querySelector('.hatch-icon'),shell=eggKey97(id,true);
      if(icon.dataset.shellId!==String(shell)){
        const brush=icon.getContext('2d');brush.clearRect(0,0,64,80);brush.drawImage(eggshell(id).whole,0,0);
        icon.dataset.shellId=String(shell);
      }
    }""")
change('rareDiscovery.eggshell().whole','rareDiscovery.eggshell(o.kind).whole')
change('art=eggshell(),x=152','art=eggshell(s.id),x=152')
change('let shellArt;', 'const shellsByKind97=new Map();')
change('function eggshell(){','function eggshell(id){')
change('if(shellArt)return shellArt;','const key=eggKey97(id,true);if(shellsByKind97.has(key))return shellsByKind97.get(key);')
change('const whole=pixelSprite(64,80,g=>{','const whole=eggSprite97(key)||pixelSprite(64,80,g=>{')
# Keep the split line and its gold glint within the alpha of each shell, including leaf and horns.
change('const pieces=[-1,1].map(side=>pixelSprite(64,80,g=>{',"""if(key>=0)for(const y of [0,1,2,78,79])cut[y]=y<3?cut[3]:cut[77];
    const pieces=[-1,1].map(side=>pixelSprite(64,80,g=>{""")
idx=next(i for i,l in enumerate(lines) if 'const x=side<0?0:cut[y]' in l)
assert 'for(let y=3;y<=77;y++)' in lines[idx-1]
lines[idx-1]=lines[idx-1].replace('for(let y=3;y<=77;y++)','for(let y=key<0?3:0;y<=(key<0?77:79);y++)')
change("g.drawImage(whole,x,y,w,1,x,y,w,1);","g.drawImage(whole,x,y,w,1,x,y,w,1);if(key>=0)g.globalCompositeOperation='source-atop';")
change("g.fillRect(cut[y]+(side<0?-2:1),y,1,1);","g.fillRect(cut[y]+(side<0?-2:1),y,1,1);if(key>=0)g.globalCompositeOperation='source-over';")
change('shellArt={whole,pieces};','const shellArt={whole,pieces};shellsByKind97.set(key,shellArt);')
change('crack(g,extent,charge);',"""if(eggKey97(s.id,true)<0)crack(g,extent,charge);
      else{
        s.crackLayer??=pixelSprite(64,80,()=>{});
        const cg=s.crackLayer.getContext('2d');
        cg.clearRect(0,0,64,80);crack(cg,extent,charge);
        cg.globalCompositeOperation='destination-in';cg.drawImage(art.whole,0,0);cg.globalCompositeOperation='source-over';
        g.drawImage(s.crackLayer,0,0);
      }""")
game='\n'.join(lines).encode()
Path(sys.argv[2]).write_bytes(game)
print('1.26.97',hashlib.sha256(game).hexdigest(),len(game))
