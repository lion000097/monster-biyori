"""Add facility shortcuts from the World Tree's missing-items notices."""
from pathlib import Path
import sys

def patch(s):
    def once(old,new):
        nonlocal s
        assert s.count(old)==1, old[:120]
        s=s.replace(old,new,1)
    anchor='.tree-growth-notice1257 li,.tree-growth-facilities1257 li{margin-top:2px}'
    once(anchor,anchor+"""
.tree-gap-jump12662{display:flex;align-items:center;justify-content:space-between;gap:7px;
  width:100%;min-height:34px;padding:4px 6px;border:1px solid #e3ce95;border-radius:6px;
  background:#fffdf0;color:#554019;font:inherit;text-align:left;cursor:pointer}
.tree-gap-jump12662 strong{display:block;color:inherit}
.tree-gap-jump12662:hover{background:#f8ecc1}
.tree-gap-jump12662:focus-visible{outline:2px solid #186a68;outline-offset:1px}
[data-tree-gap-detail12662],#treeTargets [data-tree-target]{scroll-margin-block:6px}
[data-tree-gap-detail12662]:focus,#treeTargets [data-tree-target]:focus{outline:2px solid #186a68;outline-offset:-2px;background:#e8f3e8;border-radius:5px}
@media(pointer:coarse){.tree-gap-jump12662{min-height:44px}}
""")
    once("""    g.magic?'キラキラ：あと '+n(g.magic):'',
    g.build?'施設の建設：あと '+n(g.build)+'軒':'',
    g.upgrade?'施設の強化：あと '+n(g.upgrade)+'軒':''
  ].filter(Boolean);
  return '<section class="tree-growth-notice1257" data-ready="false"><strong>あと何が足りない？</strong><ul>'+
    lines.map(line=>'<li>'+line+'</li>').join('')+'</ul></section>';""","""    g.magic?'キラキラ：あと '+n(g.magic):''
  ].filter(Boolean);
  const shortcuts=progress.requirements.filter(r=>!r.ok).map(r=>
    '<li><button type="button" class="tree-gap-jump12662" data-tree-gap-jump12662="'+esc(r.type)+'" aria-label="'+
    esc(B[r.type].name)+'：'+treeGrowthFacilityGap1257(r)+'。下の成長条件を見る"><span><strong>'+
    esc(B[r.type].name)+'：あと '+n(r.need-r.value)+'軒</strong>'+treeGrowthFacilityGap1257(r)+
    '</span><span aria-hidden="true">↓</span></button></li>').join('');
  return '<section class="tree-growth-notice1257" data-ready="false"><strong>あと何が足りない？</strong><ul>'+
    lines.map(line=>'<li>'+line+'</li>').join('')+shortcuts+'</ul></section>';""")
    once("""    return '<li'+(r.ok?'':' class="tree-growth-open1257"')+'>'+(r.ok?'✓ ':'')+esc(r.label)+""",
         """    return '<li data-tree-gap-detail12662="'+esc(r.type)+'" tabindex="-1"'+(r.ok?'':' class="tree-growth-open1257"')+'>'+(r.ok?'✓ ':'')+esc(r.label)+""")
    anchor="function treeGrowthTotals1257({needed,cost,capped}){"
    once(anchor,"""document.addEventListener('click',event=>{
  const trigger=event.target.closest?.('[data-tree-gap-jump12662]');
  if(!trigger)return;
  const type=trigger.dataset.treeGapJump12662;
  let list,attribute='data-tree-gap-detail12662';
  if(trigger.closest('#mapTreeGrowthNotice1257')){
    const effects=$('buildingEffects');
    effects.open=true;
    renderBuildingMenu(facingSelection());
    list=$('buildingEffectsBody');
  }else if(trigger.closest('#treeGrowthNotice1257')){
    list=$('treeTargets');attribute='data-tree-target';
  }else{
    list=trigger.closest('#managementTreeGrowth');
  }
  const target=list&&[...list.querySelectorAll('['+attribute+']')].find(el=>el.getAttribute(attribute)===type);
  if(!target)return;
  target.focus({preventScroll:true});
  target.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
});
"""+anchor)
    once("element.querySelectorAll('button,select')","element.querySelectorAll('button,select,[data-tree-gap-detail12662]')")
    return s
if __name__=='__main__':
    a,b=map(Path,sys.argv[1:3]);b.write_text(patch(a.read_text()))
