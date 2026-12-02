"""Read-only redesign of the three World Tree requirement views."""
import re

def edits(s):
    changes=[]
    c=b'esc(Q[r.type].name)' in s
    state="Se" if c else "state"
    buildings="Q" if c else "B"
    def change(a,b):
        a,b=a.encode(),b.encode()
        assert s.count(a)==1,(a[:100],s.count(a))
        i=s.index(a);changes.append((i,i+len(a),b))
    def region(a,b,replacement):
        start=s.index(a.encode())
        end=s.index(b.encode(),start)
        changes.append((start,end,replacement.encode()))
    region('function treeGrowthNotice1257(progress)',"document.addEventListener('click',event=>{\n  const trigger=event.target.closest?.('[data-tree-gap-jump12662]');",'''
function treeGrowthResources12669(progress){
  const {gaps,cost,needed}=progress;
  return [
    ['成長XP','XP',ST.villageXp,needed,gaps.xp],
    ['おかね','G',ST.coins,cost.coins,gaps.coins],
    ['キラキラ','',ST.magic,cost.magic,gaps.magic]
  ];
}
function treeGrowthActions12669(r){
  const n=treeGrowthNumber1257;
  return '<span class="tree-actions12669">'+
    (r.buildMissing?'<span class="tree-build12669">建てる '+n(r.buildMissing)+'軒</span>':'')+
    (r.upgradesMissing?'<span class="tree-upgrade12669">強化 '+n(r.upgradesMissing)+'軒</span>':'')+'</span>';
}
function treeGrowthNotice1257(progress){
  if(progress.capped)return '<section class="tree-growth-notice1257" data-ready="true"><strong>🌳 世界樹 Lv.'+progress.level+'：成長上限</strong>現在の最高Lvに到達したよ。</section>';
  const {ready,hasTree}=progress,n=treeGrowthNumber1257;
  if(ready)return '<section class="tree-growth-notice1257" data-ready="true"><strong>✓ 成長できるよ</strong><span>条件がすべてそろったよ。</span></section>';
  const resources=treeGrowthResources12669(progress).filter(row=>row[4]);
  const facilities=progress.requirements.filter(r=>!r.ok);
  const shortcuts=facilities.map(r=>{
    const name=esc(CATALOG[r.type].name), count=n(Math.min(r.need,r.value))+' / '+n(r.need)+'軒';
    return '<li><button type="button" class="tree-gap-jump12662" data-tree-gap-jump12662="'+esc(r.type)+'" aria-label="'+
      name+'。Lv.'+r.minLevel+'以上 '+count+'。'+treeGrowthFacilityGap1257(r)+'。詳しい条件を見る">'+
      '<span class="tree-gap-content12669"><span class="tree-gap-title12669"><strong>'+name+'</strong><span class="tree-count12669">'+count+'</span></span>'+
      '<small>Lv.'+r.minLevel+'以上の軒数</small>'+treeGrowthActions12669(r)+'</span><span class="tree-gap-arrow12669" aria-hidden="true">↓</span></button></li>';
  }).join('');
  return '<section class="tree-growth-notice1257 tree-checklist12669" data-ready="false"><strong>あと何が足りない？</strong>'+
    (hasTree?'':'<p class="tree-help12669">まだ世界樹が設置されていないよ。</p>')+
    (resources.length?'<h5>成長XP・費用</h5><ul class="tree-resources12669">'+resources.map(([label,unit,have,need,gap])=>
      '<li><span>'+label+'</span><b>あと '+n(gap)+(unit?' '+unit:'')+'</b><small>現在 '+n(Math.floor(have))+' / 必要 '+n(need)+'</small></li>').join('')+'</ul>':'')+
    (facilities.length?'<h5>施設をそろえる</h5><ul class="tree-shortcuts12669">'+shortcuts+'</ul>':'')+'</section>';
}
'''.replace('ST.',state+'.').replace('CATALOG[',buildings+'['))
    change("<h4 id=\"treeNextLevel\"></h4><div id=\"treeGrowthNotice1257\"></div><ul id=\"treeTargets\"></ul>",
           '<h4 id="treeNextLevel"></h4><div id="treeGrowthNotice1257"></div><details id="treeFacilityDetails12669"><summary id="treeFacilitySummary12669">施設の成長条件</summary><ul id="treeTargets"></ul></details>')
    change("    list=$('treeTargets');attribute='data-tree-target';",
           "    $('treeFacilityDetails12669').open=true;\n    list=$('treeTargets');attribute='data-tree-target';")
    a="const f=i.map(treeTargetRow).join('');if($('treeTargets').innerHTML!==f)$('treeTargets').innerHTML=f;" if c else "const list = requirements.map(treeTargetRow).join('');\n  if ($('treeTargets').innerHTML !== list) $('treeTargets').innerHTML = list;"
    arr="i" if c else "requirements"
    change(a,f"""updateMenuHTML($('treeTargets'),{arr}.map(treeTargetRow).join(''));
  $('treeFacilityDetails12669').hidden=!{arr}.length;
  const facilityHeading12669='施設の成長条件（'+{arr}.filter(r=>r.ok).length+' / '+{arr}.length+'種類達成）';
  if($('treeFacilitySummary12669').textContent!==facilityHeading12669)$('treeFacilitySummary12669').textContent=facilityHeading12669;
  """)
    region('function treeTargetRow(', 'function followTreeTarget',"""
function treeTargetRow(r){
  const name=esc(CATALOG[r.type].name), count=Math.min(r.need,r.value)+' / '+r.need+'軒';
  const label='<span><b>'+name+'</b><small>Lv.'+r.minLevel+'以上</small>'+
    (r.ok?'':treeGrowthActions12669(r))+'</span>';
  if(r.ok)return '<li>'+label+'<strong><span class="tree-met">達成</span> '+count+'</strong></li>';
  const action=closestUpgradeForRequirement(r)?'強化先を見る':'建設先を見る';
  return '<li class="tree-action-row"><button type="button" data-tree-target="'+esc(r.type)+'" aria-label="'+name+' Lv.'+r.minLevel+'以上 '+count+'。'+action+'">'+
    label+'<span class="tree-action-info"><strong>'+count+'</strong><small>'+action+'</small></span></button></li>';
}
""".replace('CATALOG[',buildings+'['))
    region('function treeGrowthTotals1257(', 'function treeGrowthFacilities1257(','''
function treeGrowthTotals1257(progress){
  if(progress.capped)return '';
  return '<ul class="tree-resources12669 tree-cost-overview12669" aria-label="成長XPと費用の状況">'+
    treeGrowthResources12669(progress).map(([label,unit,have,need,gap])=>
      '<li><span>'+label+'</span><b>'+treeGrowthNumber1257(Math.floor(have))+' / '+treeGrowthNumber1257(need)+(unit?' '+unit:'')+'</b><small>'+ (gap?'未達成':'✓ 達成')+'</small></li>').join('')+'</ul>';
}
''')
    a='建設済みの全棟を現在の強化上限まで育てよう。条件がそろったら世界樹で成長できます。'
    change(a,'必要な軒数を、表示されたLv以上にしよう。条件がそろったら世界樹で成長できるよ。')
    region('function treeGrowthFacilities1257(', 'let No;' if c else 'let lastSidebarTreeArt;', '''
function treeGrowthFacilities1257(progress){
  if(!progress.requirements.length)return '';
  return '<div class="tree-facility-section12669"><h5>施設の成長条件</h5><ul class="tree-growth-facilities1257">'+progress.requirements.map(r=>{
    return '<li data-tree-gap-detail12662="'+esc(r.type)+'" tabindex="-1"><span class="tree-gap-title12669"><b>'+esc(CATALOG[r.type].name)+
      '</b><span class="tree-count12669">'+Math.min(r.value,r.need)+' / '+r.need+'軒</span></span>'+
      '<small>Lv.'+r.minLevel+'以上'+(r.ok?' ・ ✓ 達成':'')+'</small>'+(r.ok?'':treeGrowthActions12669(r))+'</li>';
  }).join('')+'</ul></div>';
}
'''.replace('CATALOG[',buildings+'['))
    a='.tree-growth-notice1257>strong{display:block;margin-bottom:2px}'
    change(a,a+'''
.tree-checklist12669>strong{font-size:.95rem;color:#45391c;margin:0}
.tree-checklist12669 h5,.tree-facility-section12669 h5{font-size:.77rem;color:#586044;margin:7px 0 3px;font-weight:800}
.tree-checklist12669 .tree-resources12669,.tree-cost-overview12669{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,100px),1fr));gap:4px;list-style:none;padding:0}
.tree-resources12669 li{background:#fffdf6;border:1px solid #eadcb2;border-radius:6px;padding:4px 6px;margin:0;line-height:1.3;color:#504327}
.tree-resources12669 b,.tree-resources12669 small{display:block;font-variant-numeric:tabular-nums}
.tree-resources12669 small{color:#685b42;font-size:.68rem}
.tree-shortcuts12669 .tree-gap-jump12662{padding:5px 7px;margin:0;min-height:44px}
.tree-shortcuts12669 li+li{margin-top:4px}
.tree-gap-content12669{flex:1;min-width:0}
.tree-gap-title12669{display:flex;justify-content:space-between;align-items:baseline;gap:5px}
.tree-gap-title12669 strong,.tree-gap-title12669 b{min-width:0}
.tree-count12669{font-variant-numeric:tabular-nums;font-weight:800;white-space:nowrap}
.tree-gap-content12669>small{display:block;color:#685b42;font-size:.68rem;line-height:1.25}
.tree-gap-arrow12669{color:#705c34}
.tree-actions12669{display:flex;flex-wrap:wrap;gap:3px 5px;margin-top:3px}
.tree-actions12669>span{display:inline-block;padding:1px 5px;border-radius:4px;font-weight:750;font-size:.68rem;line-height:1.3;white-space:nowrap}
.tree-build12669{background:#f5e6c4;color:#60440e}
.tree-upgrade12669{background:#e2ece0;color:#2e573d}
#treeFacilityDetails12669{margin:7px 0;border:1px solid #c8dac5;border-radius:8px;background:#f5faef;padding:0 6px}
#treeFacilityDetails12669 summary{padding:7px 2px;color:#355746;cursor:pointer;font-weight:750;font-size:.75rem}
#treeFacilityDetails12669 summary:focus-visible{outline:2px solid #186a68;outline-offset:1px;border-radius:4px}
.tree-facility-section12669 li{margin:4px 0;padding:4px 6px;border:1px solid #d6e3d2;border-radius:6px;background:#f7fbf2}
.tree-cost-overview12669{font-size:.75rem;margin:7px 0}
''')
    return sorted(changes)
