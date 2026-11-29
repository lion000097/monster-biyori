from pathlib import Path
import sys
def once(s,a,b):
 if s.count(a)!=1:raise ValueError((a[:100],s.count(a)))
 return s.replace(a,b,1)
def patch(s):
 edits=[
 ('postOffice:2,spring:3};','postOffice:2,spring:3,cafe:3,shop:5,clinic:2,gallery212:2};'),
 (''' if(reduced!==null)return Math.min(reduced,countCap211(type,lv));''',''' if(reduced!==null)return Math.min(reduced,countCap211(type,lv));
 if(['cafe','shop','clinic','gallery212'].includes(type))return Math.min(concentratedLimits[type],countCap211(type,lv));'''),
 ('function visitTick(silent){','''// A full town of upgraded copies retains the old maximum combined effect.
function townServicePower(type,nextId=null){
 const lv=state.buildings.filter(b=>b.type===type).map(b=>b.level+Number(b.id===nextId));
 const total=lv.reduce((a,b)=>a+b,0),cap=concentratedLimits[type],ratio=facilityConcentration(type);
 if(ratio<=1||!lv.length)return total;
 const used=Math.min(lv.length,cap),top=lv.sort((a,b)=>b-a).slice(0,cap).reduce((a,b)=>a+b,0);
 return Math.max(total,top*(1+(ratio-1)*used/cap));
}
function destinationShop(shops){
 if(facilityConcentration('shop')<=1||shops.length>concentratedLimits.shop)return rnd(shops);
 const load=new Map(shops.map(b=>[b.id,0]));
 for(const g of state.guests)if(load.has(g.shopId200)&&!g.shopVisited200&&g.phase212!=='leave')load.set(g.shopId200,load.get(g.shopId200)+1);
 const minimum=Math.min(...load.values());
 return rnd(shops.filter(b=>load.get(b.id)===minimum));
}
function visitTick(silent){'''),
 ("3+buildingLevel('inn')*2+buildingLevel('cafe')","3+buildingLevel('inn')*2+Math.floor(townServicePower('cafe'))"),
 ("cafe=buildingLevel('cafe'),tower=landmarkPower","cafe=townServicePower('cafe'),tower=landmarkPower"),
 ("Math.random()>.22)?rnd(shops):null","Math.random()>.22)?destinationShop(shops):null"),
 (" for(const m of state.monsters){m.energy=clamp"," const clinic=townServicePower('clinic');\n for(const m of state.monsters){m.energy=clamp"),
 ("buildingLevel('clinic')*.32","clinic*.32"),
 ("buildingLevel('clinic')*.35","clinic*.35"),
 ("buildingLevel('clinic')*.08","clinic*.08"),
 ("if(buildingLevel('cafe')&&state.food>=1){state.food-=1;gainCoins(buildingLevel('cafe')*4)}","const cafe=townServicePower('cafe');\n if(cafe&&state.food>=1){state.food-=1;gainCoins(Math.round(cafe*4))}"),
 ("gallery=buildingLevel('gallery212'),forest","gallery=townServicePower('gallery212'),forest"),
 ("const inn = buildingLevel('inn'), cafe = buildingLevel('cafe'), landmarks","const inn = buildingLevel('inn'), cafe = townServicePower('cafe'), landmarks"),
 ("const maxGuests=(i,c)=>Math.min(MAX_CONCURRENT_GUESTS,3+2*i+c);","const maxGuests=(i,c)=>Math.min(MAX_CONCURRENT_GUESTS,3+2*i+Math.floor(c));"),
 ("nextCafe=cafe+(type==='cafe'?1:0)","nextCafe=type==='cafe'?townServicePower('cafe',building.id):cafe"),
 ("if(type==='cafe') ranch('観光時のカフェ追加収入',n => n*4,'G');","if(type==='cafe')compare('観光時のカフェ追加収入',Math.round(cafe*4),Math.round(nextCafe*4),'G');"),
 ("""    case 'clinic':
      ranch('仲間の体力回復'+time,n => n*.32);
      ranch('職員の疲労軽減'+time,n => n*.35);
      ranch('職員の士気回復'+time,n => n*.08);
      break;""","""    case 'clinic': {
      const a=townServicePower(type),b=townServicePower(type,building.id);
      compare('仲間の体力回復'+time,a*.32,b*.32);
      compare('職員の疲労軽減'+time,a*.35,b*.35);
      compare('職員の士気回復'+time,a*.08,b*.08);
      break;
    }"""),
 ("ranch('素材博物館の評判'+time,n => fameAward1256(n*.010),'pt');","compare('素材博物館の評判'+time,fameAward1256(townServicePower(type)*.010),fameAward1256(townServicePower(type,building.id)*.010),'pt');")
 ]
 for a,b in edits:s=once(s,a,b)
 return s
if __name__=='__main__':Path(sys.argv[2]).write_text(patch(Path(sys.argv[1]).read_text()))
