from pathlib import Path
import runpy,hashlib,json,re
D=Path(__file__).resolve().parent
def patch(s):
 def one(a,b=''):
  nonlocal s
  if s.count(a)==1:s=s.replace(a,b,1);return
  pattern=r'\s*\n\s*'.join(re.escape(x.strip()) for x in a.splitlines())
  s,n=re.subn(pattern,lambda _:b,s)
  if n!=1: raise ValueError((n,a))
 one('<title>もんすたー日和 Ver.1.25.99','<title>もんすたー日和 Ver.1.26.0')
 one("GAME_APP_VERSION='1.25.99'","GAME_APP_VERSION='1.26.0'")
 one('Ver.1.25.99 — 街マップの表示整理</footer>','Ver.1.26.0 — おやすみ牧舎と街の表示</footer>')
 one("""const capacityReason='tree',capacityHint=state.restingMonsters.length>=restingLimit()
   ? '牧舎も満員だよ。世界樹を育てて放牧枠を増やそう。'
   : 'おやすみ牧舎に仲間を預けるか、世界樹を育てて配置枠を増やそう。';""","const capacityReason='tree',capacityHint='おやすみ牧舎に仲間を預けるか、世界樹を育てて配置枠を増やそう。';")
 one('世界樹Lv.1では5匹、Lv.5・10・15・20で5匹ずつ増えて最大25匹まで預けられるよ。','最初から預ける数に上限はないよ。')
 one("state.restingMonsters.length+' / '+restingLimit()+'匹<","state.restingMonsters.length+'匹（上限なし）<")
 one("""if (outgoing && !incoming && barn.length>=restingLimit())
    return {ok:false,text:'牧舎は満員だよ。「牧舎」から放牧中の子と入れ替えられるよ。'};""")
 one("""function restingLimit(level=state.villageLv) {
  return 5+5*Math.min(4,Math.floor(Math.max(0,level)/5));
}""")
 one('牧舎は最初5匹、世界樹Lv.5・10・15・20で5匹ずつ広くなるよ。満員のときは「牧舎」から入れ替えよう。','預ける数に上限はないよ。放牧枠が満員のときは「牧舎」から入れ替えよう。')
 one('monsterLimit(), restingLimit(), barn.length','monsterLimit(), barn.length')
 one("'牧舎 '+barn.length+' / '+restingLimit()+'匹'","'牧舎 '+barn.length+'匹（上限なし）'")
 one("action('deposit',id,barn.length>=restingLimit()?'牧舎は満員':'預ける',barn.length>=restingLimit())","action('deposit',id,'預ける')")
 one("if (restingLimit(next)>restingLimit(level)) lines.push('おやすみ牧舎　'+restingLimit(level)+' → '+restingLimit(next)+'匹');")
 one("function drawMapActor(o,monster,now,star=null,origin=null) {", """const insectContour100={
 'wild_振り子グモ':[0xfeec84],
 'wild_花びらアゲハ':[0xfef2de],
 'wild_炭火ガ':[0xfdeac1]
};
function drawMapActor(o,monster,now,star=null,origin=null) {""")
 one('if(o.lv>=10){ctx.fillStyle=',"const clearInsect=!!insectContour100[SPECIES[o.kind]?.id];\n    if(!clearInsect&&o.lv>=10){ctx.fillStyle=")
 one("if(selectedMonster===o.id){ctx.strokeStyle='#fff6d6';ctx.lineWidth=2;ctx.strokeRect(left,top,size,height)}", """if(selectedMonster===o.id){
      if(clearInsect){ctx.fillStyle='#fff6d6';ctx.fillRect(x-5,foot+2,11,2);ctx.fillRect(x-3,foot+4,7,1);}
      else{ctx.strokeStyle='#fff6d6';ctx.lineWidth=2;ctx.strokeRect(left,top,size,height);}
    }""")
 one("if(activity!=='work'&&!(activity==='sleep'&&visit&&usesSleepingRoom(o,visit.site)))","if(activity!=='work'&&!(clearInsect&&activity==='play')&&!(activity==='sleep'&&visit&&usesSleepingRoom(o,visit.site)))")
 # The generic icon fallback is the racket for any phase other than eating or sleeping.
 one("!(clearInsect&&activity==='play')","(!clearInsect||activity==='eat'||activity==='sleep')")
 one("const area = side * side, start = tile * area;", """const area = side * side, start = tile * area;
  const fringe=insectContour100[SPECIES[monster.kind]?.id],data=asset.indices;""")
 one("if (!index) continue;\n      const color = palette[index], at = i * 4;", """if (!index) continue;
      if(fringe?.includes(asset.normal[index])&&(i%side===0||i%side===side-1||i<side||i>=area-side||
         !data[start+i-1]||!data[start+i+1]||!data[start+i-side]||!data[start+i+side]))continue;
      const color = palette[index], at = i * 4;""")
 if 'restingLimit(' in s: raise ValueError('remaining barn capacity')
 return s
if __name__=='__main__':
 base=D.parent/'mb-map-icons'
 codec=runpy.run_path(str(D.parent/'mb-art-12590/work/scene-camera-12581/build.py'))
 manifest=json.loads((base/'live.json').read_text());b=(base/'live-launcher.html').read_bytes()
 assert manifest['version']=='1.25.99' and hashlib.sha256(b).hexdigest()==manifest['sha256']
 out=D/'candidate';out.mkdir(exist_ok=True)
 (out/'game.html').write_text(patch((base/'live-game.html').read_text()))
 raw=patch(codec['unpack_launcher'](b.decode()))
 packed=codec['pack'](raw,binary_assets=True,dictionary=True,zstd_pack=True,wide_words=True,zstd_level=22,embedded_inflater=True)
 assert codec['unpack_launcher'](packed)==raw and len(packed.encode())<=4194304,len(packed.encode())
 (out/'launcher-game.html').write_text(packed)
 print('launcher bytes',len(packed.encode()))
