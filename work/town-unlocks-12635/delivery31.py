"""もんすたー日和 v1.26.30 に、しろガオのお届け演出（確認版）を組み込む。
ブラウザ版本体、または展開後のランチャー用HTML（--compact）に適用する。
"""
import argparse
from pathlib import Path

BASELINE = '["farm","home","school","shop","park","lab","spring","tower","cafe","inn","workshop","clinic","eggWatch","luggage","starDial","starChart","toolRack","herbPlot","birdClock","acornLamp","jarHut","handCart","heightPost","hideLog","toyRepair","guestBoard","bookBind","bookReturn","stoneStudy","crystalHanger","butterflyPool","footBath","seedSwap","returnBell","shoeRepair","windSock","specimenHut","openGallery","paintSink","pawStamp","rainHarp","umbrellaHut","leafGutter","nightHide","spiritChime","townBulletin","teaRoom","meetStump","breadMarket","grainMill","breadShelf","starLine","pantryDiner","scarecrow","pickingBaskets","postcards","routeMap","travelStamp","musicMaker","birdScore","handOrgan","freight","traderTent","rugShop","fishKeeper","pondWindow","maskStall","drumTower","costumes","playBill","backStage","starTerrace","moonBasin","ranchMemorial","jobOffice","forestClock","monsterPlayPlaza","travelerRestPlaza","snackDepot","forestSign","forestArchive","requestOffice","relicPolisher","crystalBowl","travelOutfitter","stargazerScope","treeGuesthouse","bubblePot","artHut","rainPavilion","glowMushrooms","townHall","bakery","starLodge","kitchenGarden","guideOffice","musicHall","tradePost","festivalPlaza","theater","restaurant","knottedMushroomBed","birdRestBranch","rootNapGarden","saplingKeeperHut","hangingNutLight","palacePawBanner","littleShieldKnight","royalAudienceRoom","monsterBellStand","palaceDanceCourt","dewLeaf","nutRun","sunTiles","palaceFootlight","shiroMosaic","silhouetteBox","monsterGarden","palace","hut","stall","worldtree","ranch","woodFence","stoneWall","flowerGrassBlock","picnic257","birdbath250","mushroom250","acorn250","onsen130","shirovane130","flowerbed211","campfire124","bench211","lamp211","fountain211","guild212","greenhouse212","gallery212","sanctuary212","treasureMuseum213","expeditionOffice","relicStand","postOffice"]'

DELIVERY = r'''// IDs that predate the first update delivery. A newly added catalog entry is considered
// once per ranch, including when several game versions were skipped.
const buildingsBeforeUpdateDelivery = new Set(__PREVIOUS_TYPES__);
let cancelDeliveryWait = null;
let updateDeliveryDialog = null;

function updateCatalogEntries() {
  return Object.keys(__BUILDINGS__).filter(type =>
    !buildingsBeforeUpdateDelivery.has(type) && Number.isInteger(__BUILDINGS__[type].unlock) &&
    __BUILDINGS__[type].unlock > 0 && facilityCountCap193(type, __BUILDINGS__[type].unlock) > 0);
}
function startFreshDeliveryRecord(ranch) {
  ranch.buildingUpdateDelivery = {known: updateCatalogEntries(), pending: []};
}
function stopWaitingForDelivery() {
  if (cancelDeliveryWait) cancelDeliveryWait();
  if (updateDeliveryDialog?.open) updateDeliveryDialog.close();
  updateDeliveryDialog = null;
}
function collectUpdateDelivery(ranch) {
  if (__STATE__ !== ranch || ranch.unreadableProtect214 || !maySave12556()) return;
  stopWaitingForDelivery();
  const current = updateCatalogEntries();
  const saved = ranch.buildingUpdateDelivery;
  const known = new Set(Array.isArray(saved?.known) ? saved.known : []);
  const newTypes = current.filter(type => !known.has(type));
  const level = ranch.worldTreeLevel || ranch.villageLv;
  const outstanding = Array.isArray(saved?.pending) ? saved.pending : [];
  if (!newTypes.length && Array.isArray(saved?.known) && Array.isArray(saved.pending) && !outstanding.length) return;
  const eligible = type => current.includes(type) && __BUILDINGS__[type].unlock <= level;
  // Some saves have already played on the first public ornament release, which
  // predates this ledger. Use only positive evidence of a previous introduction.
  const placed = new Set(ranch.buildings.map(lot => lot.type));
  const previousUnlockNames = new Set();
  if (!saved && newTypes.length) {
    for (const event of ranch.log || []) {
      const match = /^🌳 世界樹がLv\.\d+に成長！ (.+)解放！$/u.exec(event?.msg || '');
      if (match) match[1].split('、').forEach(name => previousUnlockNames.add(name));
    }
  }
  const unseen = newTypes.filter(type =>
    !placed.has(type) && !previousUnlockNames.has(__BUILDINGS__[type].name));
  const pending = [...new Set([...outstanding, ...unseen])].filter(eligible)
    .sort((a, b) => __BUILDINGS__[a].unlock - __BUILDINGS__[b].unlock);
  if (!saved || newTypes.length || !Array.isArray(saved.pending) ||
      pending.length !== outstanding.length || !Array.isArray(saved.known)) {
    ranch.buildingUpdateDelivery = {known: [...known, ...newTypes], pending};
    if (!save(true)) {
      if (saved) ranch.buildingUpdateDelivery = saved;
      else delete ranch.buildingUpdateDelivery;
      return;
    }
  }
  if (!pending.length) return;
  const delivery = {ranch, types: pending.slice()};
  const modal = document.getElementById('modal');
  const observer = new MutationObserver(whenAvailable);
  function cleanup() {
    document.removeEventListener('close', whenAvailable, true);
    observer.disconnect();
    document.removeEventListener('visibilitychange', whenAvailable);
    cancelDeliveryWait = null;
  }
  function whenAvailable() {
    if (__STATE__ !== ranch || !maySave12556()) { cleanup(); return; }
    if (document.hidden || modal?.classList.contains('show') || document.querySelector('dialog[open]')) return;
    cleanup();
    celebrateFacilities91(level, delivery);
  }
  // Only listen for dialog changes while a delivery is actually waiting to be shown.
  if (modal) observer.observe(modal, {attributes: true, attributeFilter: ['class']});
  document.querySelectorAll('dialog[open]').forEach(el =>
    observer.observe(el, {attributes: true, attributeFilter: ['open']}));
  document.addEventListener('visibilitychange', whenAvailable);
  document.addEventListener('close', whenAvailable, true);
  cancelDeliveryWait = cleanup;
  whenAvailable();
}
function acknowledgeUpdateDelivery(delivery, type, dialog) {
  const ranch = delivery.ranch;
  if (__STATE__ !== ranch || !maySave12556()) return false;
  const record = ranch.buildingUpdateDelivery;
  if (!record?.pending.includes(type)) return true;
  const previous = record.pending;
  record.pending = previous.filter(entry => entry !== type);
  if (save(true)) return true;
  record.pending = previous;
  const message = dialog.querySelector('.description91');
  message.setAttribute('role', 'alert');
  message.textContent = '受け取りを保存できなかったよ。もう一度ボタンを押してね。';
  return false;
}
function passUpdateParcel(dialog, advance) {
  const parcel = dialog.querySelector('.delivery-parcel');
  if (dialog.dataset.parcelOpened || !parcel?.animate || matchMedia('(prefers-reduced-motion: reduce)').matches) return false;
  if (dialog.dataset.passingParcel) return true;
  dialog.dataset.passingParcel = 'true';
  const button = dialog.querySelector('button');
  const from = parcel.getBoundingClientRect(), to = button.getBoundingClientRect();
  const dx = to.left + to.width / 2 - from.left - from.width / 2;
  const dy = to.top - from.top - from.height / 2;
  button.setAttribute('aria-busy', 'true');
  const move = parcel.animate([
    {transform: 'translate(0, 0)'},
    {transform: 'translate(' + dx * .47 + 'px,' + (dy * .47 - 19) + 'px) scale(1.12)', offset: .47},
    {transform: 'translate(' + dx + 'px,' + dy + 'px) scale(.7)', opacity: .3}
  ], {duration: 540, easing: 'ease-in-out', fill: 'forwards'});
  move.finished.then(() => {
    if (!dialog.open) return;
    dialog.dataset.parcelOpened = 'true';
    button.removeAttribute('aria-busy');
    advance();
  }, () => {});
  return true;
}
function introduceUpdateDelivery(dialog, level, types) {
  updateDeliveryDialog = dialog;
  dialog.classList.add('update-delivery');
  dialog.addEventListener('close', () => {
    if (updateDeliveryDialog === dialog) updateDeliveryDialog = null;
  }, {once: true});
  const greeting = dialog.querySelector('.greeting91');
  const portrait = greeting.querySelector('img');
  const messenger = document.createElement('span');
  messenger.className = 'delivery-messenger';
  portrait.replaceWith(messenger);
  messenger.append(portrait);
  const parcel = document.createElement('canvas');
  parcel.width = 13; parcel.height = 11;
  parcel.className = 'delivery-parcel'; parcel.setAttribute('aria-hidden', 'true');
  const ctx = parcel.getContext('2d');
  ctx.fillStyle = '#59463e'; ctx.fillRect(1,4,11,7);ctx.fillRect(3,1,3,3);ctx.fillRect(7,0,3,4);
  ctx.fillStyle = '#c29468'; ctx.fillRect(2,5,9,5);
  ctx.fillStyle = '#f1d5a2'; ctx.fillRect(4,2,1,1);ctx.fillRect(8,1,1,2);
  ctx.fillRect(6,4,2,6);ctx.fillRect(2,6,9,1);
  messenger.append(parcel);
  dialog.querySelector('header').textContent = 'しろガオからのお届けもの';
  greeting.querySelector('p').textContent = 'アップデートで追加された施設を送るね！';
  const counts = new Map();
  for (const type of types) {
    const label = treeUnlockGroups91(__BUILDINGS__[type].unlock).find(group => group.types.includes(type))?.label;
    if (label) counts.set(label, (counts.get(label) || 0) + 1);
  }
  const detail = document.createElement('span');
  detail.className = 'delivery-detail';
  detail.textContent = '世界樹 Lv.' + level + '　' +
    [...counts].map(([label, count]) => label + ' ' + count + '種').join('・');
  greeting.querySelector('div').append(detail);
  dialog.querySelector('button').textContent = '包みを開ける';
}
const loadBeforeUpdateDelivery = load;
load = function() {
  const loaded = loadBeforeUpdateDelivery();
  if (loaded) {
    const ranch = __STATE__;
    queueMicrotask(() => collectUpdateDelivery(ranch));
  }
  return loaded;
};
'''

STYLE = r'''.update-delivery .greeting91{padding:20px 18px;gap:18px}
.update-delivery .delivery-messenger{display:inline-flex;position:relative;flex:0 0 84px;align-items:center;justify-content:center;align-self:center}
.update-delivery .delivery-messenger img{width:76px;max-width:100%;display:block}
.update-delivery .delivery-parcel{position:absolute;z-index:2;width:26px;height:22px;bottom:0;right:0;image-rendering:pixelated;transform-origin:20% 90%;animation:offer-parcel .95s ease-out .15s both}
.update-delivery .greeting91 small{font-size:14px}
.update-delivery .greeting91 p{font-size:clamp(16px,3.3vw,19px);font-weight:700;line-height:1.6;margin:3px 0 6px}
.update-delivery .delivery-detail{display:block;font-size:13px;color:#685538}
.update-delivery .description91:empty{display:none}
.update-delivery footer{padding-bottom:7px}
@keyframes offer-parcel{0%,18%{transform:translate(-12px,-4px)}60%{transform:translate(-2px,-9px)}100%{transform:translate(0,0)}}
@media(max-width:390px){.update-delivery .greeting91{gap:11px;padding:16px 7px}.update-delivery .delivery-messenger{flex-basis:65px}}
@media(prefers-reduced-motion:reduce){.update-delivery .delivery-parcel{animation:none}}
'''

def replace(source, before, after, expected=1):
    actual = source.count(before)
    if actual != expected:
        raise ValueError(f'Expected {expected} occurrences, found {actual}: {before[:90]}')
    return source.replace(before, after)

def integrate(source, compact=False):
    state, catalog = ('Se', 'Q') if compact else ('state', 'B')
    level, types, dialog, index = ('e', 't', 'n', 'u') if compact else ('level', 'types', 'dialog', 'index')
    baseline = BASELINE
    delivery = DELIVERY.replace('__PREVIOUS_TYPES__',baseline).replace('__STATE__',state).replace('__BUILDINGS__',catalog)
    css = STYLE
    begin = source.index('function celebrateFacilities91(')
    end = source.index('function growWorldTree193()', begin)
    ceremony = source[begin:end]
    for before, after in [
        (f'function celebrateFacilities91({level})', f'function celebrateFacilities91({level},delivery=null)'),
        ('groups.flatMap(group=>group.types)', 'delivery ? delivery.types : groups.flatMap(group=>group.types)'),
        (f'document.body.append({dialog});', f'if(delivery)introduceUpdateDelivery({dialog},{level},{types});document.body.append({dialog});'),
        (f'if(++{index}>=', f"if(delivery && {index}<0 && passUpdateParcel({dialog},()=>{dialog}.querySelector('button').click()))return;\n    " + f'if(delivery && {index}>=0 && !acknowledgeUpdateDelivery(delivery,{types}[{index}],{dialog}))return;\n    if(++{index}>='),
    ]:
        ceremony = replace(ceremony, before, after)
    source = source[:begin] + ceremony + source[end:]
    source = replace(source, '</head>', '<style>\n'+css+'</style>\n</head>')
    source = replace(source, f'{state}=initial();settleResidents();',f'{state}=initial();stopWaitingForDelivery();startFreshDeliveryRecord({state});settleResidents();', 2)
    start = 'claimSave12556();const Tu=load();' if compact else 'claimSave12556();\nconst didLoad=load();'
    source = replace(source, start, delivery + '\n' + start)
    return replace(source,'1.26.30','1.26.31 確認版',3)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--compact', action='store_true')
    args=parser.parse_args()
    args.destination.write_text(integrate(args.source.read_text(),args.compact))
