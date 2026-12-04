pre('function yuguruEvolutionPanel(monster){',P('evolution.js').read_text())
sub('${yuguruEvolutionPanel(m)}','${regalEvolutionPanel(m)}${yuguruEvolutionPanel(m)}')
sub('+yuguruEvolutionPanel(m)+talentCard(m)', '+regalEvolutionPanel(m)+yuguruEvolutionPanel(m)+talentCard(m)')
pre("  if(category==='friend'&&isSeen(i)){","""  if(category==='friend'&&(regalOpen()||isSeen(i))&&(i===regalCub||i===regalKind)){
    const hint=document.createElement('small');hint.className='relic-source192';
    hint.textContent=i===regalKind?'入手：幼体から進化':'入手：レガルのたまご';card.appendChild(hint);
  }""")
pre('    if (owner?.yuguruDebut?.length)', '    if (owner?.regalDebut?.length) return owner.regalDebut;')
pre("    if (owner && 'yuguruDebut' in owner) {","""    if(owner&&'regalDebut' in owner){
      const row=Array.isArray(owner.regalDebut)&&owner.regalDebut[0];
      owner.regalDebut=row?.id==='regal'&&row.kind==='evolution'&&typeof row.shiny==='boolean'&&owner.catalog?.friends?.includes(regalKind)?[row]:[];
    }""")
sub("const title = debut ? 'ユグルが進化した！'", "const title = debut ? (pending()[0].id==='regal'?'レガルが進化した！':'ユグルが進化した！')")
sub("if (card.dataset.kind !== type) {","if (card.dataset.kind !== type || card.querySelector('strong').firstChild.nodeValue!==title) {")
sub("debut ? {name:'ユグルの成体',rarity:'UR'}","debut ? {name:id==='regal'?regal.name:'ユグルの成体',rarity:'UR'}")
pre('  function prepareEvolution(s){',P('reveal.js').read_text())
sub("      prepareEvolution(s);","      if(id==='regal')preparePalace(s);else prepareEvolution(s);")
sub("heading.textContent=debut?'ユグルの進化'","heading.textContent=debut?(id==='regal'?'レガルの進化':'ユグルの進化')")
sub('if(debut)paintEvolution(s,time);',"if(debut&&id==='regal')paintPalace(s,time);else if(debut)paintEvolution(s,time);")
sub('return {record,recordHatch,bindRanch,covered,eggshell,showDebut};','return {record,recordHatch,bindRanch,covered,eggshell,showDebut,refresh:update};')
sub('  rareDiscovery.bindRanch();\n  return result;', '  rareDiscovery.bindRanch();\n  if(state?.regalDebut?.length)rareDiscovery.refresh();\n  return result;')
sub("    if(sand){\n      strokes.push([[-17,-23]", """    if(id==='regalSeal'){
      for(const r of [28,23]){
        strokes.push(Array.from({length:25},(_,i)=>[Math.round(r*Math.cos(i*tau/24)),Math.round(r*Math.sin(i*tau/24))]));
      }
      strokes.push([[-16,-10],[-8,-3],[0,-15],[8,-3],[16,-10],[11,10],[-11,10],[-16,-10]],
        [[-12,6],[12,6]],[[0,-3],[4,1],[0,5],[-4,1],[0,-3]],[[-7,14],[7,14]]);
    }else if(sand){
      strokes.push([[-17,-23]""")
sub('ユグルのたまごはレイドで手に入るよ。',"""${!firstRaidOpen93()?'冒険10-5をクリアすると最初のレイドが解放されるよ。':!regalOpen()?'ユグルのたまごはレイドで手に入るよ。ユグル初討伐と冒険13-5クリアで次のレイドが解放されるよ。':'ユグルとレガルのたまごはレイドで手に入るよ。レガルの幼体はLv.100から仲間の詳細で無料進化できるよ。'}""")
