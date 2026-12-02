window.runAnalysis=function(){
 const results=[];
 function test(msg,ok){if(!ok)throw Error(msg);results.push(msg);}
 const gameSave=save;
 startTreeGrowth255=()=>{};celebrateFacilities91=()=>{};toast=()=>{};
 const tree=()=>state.buildings.find(b=>b.type==='worldtree');
 test('starting gold and allowance',state.coins===1410&&state.decorationGrantLevel===1);
 test('next level shows amount',treeGrowthBenefits(1).includes(num(700)));
 test('terminal benefits',treeGrowthBenefits(30)==='');
 for(const level of [1,7,17,29,30]){
   state.villageLv=state.worldTreeLevel=tree().level=level;
   const wallet=state.coins,points=state.metrics.coins,earnings=state.economy.income;
   delete state.decorationGrantLevel;
   state.villageXp=8754.25;
   test('historical save fixture '+level,save(true));
   test('historical load '+level,load());
   const funds=treeDecorationFunds(level);
   test('one credit '+level,state.coins===wallet+funds&&state.villageXp===8754.25&&state.decorationGrantLevel===level&&state.metrics.coins===points+funds&&state.economy.income===earnings+funds);
   test('save/reload '+level,save(true)&&load()&&state.coins===wallet+funds&&state.villageXp===8754.25&&state.decorationGrantLevel===level);
 }
 state.villageLv=state.worldTreeLevel=tree().level=29;state.decorationGrantLevel=29;
 for(const r of treeRequirementStatus193(30)){
   const group=state.buildings.filter(b=>b.type===r.type);
   for(const b of group)b.level=r.minLevel;
   while(group.length<r.need){
     const b={id:state.nextId++,type:r.type,level:r.minLevel,x:1,y:1,facing:0};
     group.push(b);state.buildings.push(b);
   }
 }
 const level=29,xp=villageThreshold(level),cost=treeCost193(level);
 state.villageXp=xp;state.magic=cost.magic;state.coins=cost.coins;
 function ledger(){return JSON.stringify([state.villageLv,tree().level,state.decorationGrantLevel,state.coins,state.villageXp,state.magic,state.metrics.coins,state.economy.expense,state.economy.income,state.log,state.achievements]);}
 for(const [key,bound] of [['villageXp',xp],['magic',cost.magic],['coins',cost.coins]]){
   state[key]=bound-1;const before=ledger();growWorldTree193();test('reject insufficient '+key,before===ledger());state[key]=bound;
 }
 const before=ledger();save=()=>false;growWorldTree193();
 test('failed save rolls back growth and all grant accounting',ledger()===before);
 save=gameSave;growWorldTree193();
 test('final level has spendable gold',state.villageLv===30&&state.coins===treeDecorationFunds(30)&&state.decorationGrantLevel===30&&state.magic===0&&state.villageXp===0);
 const after=ledger();growWorldTree193();test('cannot collect twice at cap',after===ledger());
 test('normal reload after level-up',load()&&state.coins===6300&&state.decorationGrantLevel===30);
 return results;
};
