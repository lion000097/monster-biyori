// A short-lived presentation of the encounter that the game already selected.
const bossJournalBooks = [__FIELD_ART__, __SANCTUM_ART__].map(url => {
  const image = new Image();
  image.src = url;
  return image;
});
const journalAutoDepartures = new WeakSet();
let bossJournalView = null;
let bossJournalScene = null;

function journalCanvas(width, height) {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  return canvas;
}
function journalProgress(t, start, end) {
  const k = Math.max(0, Math.min(1, (t - start) / (end - start)));
  return k * k * (3 - 2 * k);
}
function journalLoop(battle) {
  if (battle.raid) return !!(battle.repeatRaid || battle.raidRun12551);
  return !!(battle.bossRun12552 || __LOOP_BATTLES__.has(battle) || journalAutoDepartures.has(battle) ||
    __STATE__.adventure.bossLoop === battle.stage || __STATE__.adventure.auto);
}
function ensureBossJournal() {
  if (bossJournalView) return bossJournalView;
  const root = document.createElement('dialog');
  root.id = 'bossJournal';
  root.hidden = true;
  root.setAttribute('aria-modal', 'true');
  const spread = document.createElement('div');
  spread.className = 'journal-spread';
  const canvas = journalCanvas(1280, 640);
  canvas.setAttribute('aria-hidden', 'true');
  const controls = document.createElement('div');
  controls.className = 'journal-controls';
  const skip = document.createElement('button');
  skip.type = 'button';
  skip.textContent = 'スキップ';
  controls.append(skip);
  spread.append(canvas, controls);
  root.append(spread);
  document.body.append(root);
  skip.addEventListener('click', endBossJournal);
  root.addEventListener('close', () => { if (!root.open) endBossJournal(); });
  root.addEventListener('cancel', e => { e.preventDefault(); endBossJournal(); });
  root.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      e.preventDefault();
      e.stopPropagation();
      endBossJournal();
    } else if (e.key === 'Tab') {
      e.preventDefault();
      skip.focus({preventScroll: true});
    }
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden) endBossJournal(); });
  window.addEventListener('pagehide', endBossJournal);
  bossJournalView = {root, spread, skip, canvas, g: canvas.getContext('2d')};
  return bossJournalView;
}
function endBossJournal() {
  const scene = bossJournalScene;
  if (!scene) return;
  bossJournalScene = null;
  cancelAnimationFrame(scene.frame);
  const {root, skip} = bossJournalView;
  const restore = document.activeElement === skip && !document.hidden;
  if (root.open) root.close();
  root.hidden = true;
  if (restore && scene.focus?.isConnected) scene.focus.focus({preventScroll: true});
}
function holdsBossJournal() {
  const scene = bossJournalScene;
  if (!scene) return false;
  if (scene.battle !== __STATE__?.battle || document.hidden || backgroundStepping12651 ||
      journalLoop(scene.battle) || performance.now() - scene.start >= scene.duration) {
    endBossJournal();
    return false;
  }
  return true;
}
function journalPortrait(foe, raid) {
  const sprite = enemy17(foe.index);
  const width = sprite.width, height = sprite.height;
  const image = journalCanvas(width, height);
  const g = image.getContext('2d');
  g.drawImage(sprite, 0, 0);
  const data = g.getImageData(0, 0, width, height).data;
  let left = width, top = height, right = 0, bottom = 0;
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      if (data[4 * (y * width + x) + 3] < 28) continue;
      left = Math.min(left, x);
      right = Math.max(right, x);
      top = Math.min(top, y);
      bottom = Math.max(bottom, y);
    }
  }
  if (right < left) return {image, shade: image, crop: [0, 0, width, height]};
  const shade = journalCanvas(width, height);
  const ink = shade.getContext('2d');
  ink.drawImage(image, 0, 0);
  ink.globalCompositeOperation = 'source-in';
  ink.fillStyle = raid ? '#132f3b' : '#334237';
  ink.fillRect(0, 0, width, height);
  return {image, shade, crop: [left, top, right - left + 1, bottom - top + 1]};
}
function journalLandscape(battle) {
  const pano = journalCanvas(400, 106);
  drawAdventureBackground(pano.getContext('2d'), battle.stage || 1, 79, !!battle.raid);
  const plate = journalCanvas(256, 220), g = plate.getContext('2d');
  g.imageSmoothingEnabled = false;
  g.drawImage(pano, 139, 0, 124, 106, 0, 0, 256, 220);
  // Feather the edge of the printed landscape into the grain of the page.
  g.globalCompositeOperation = 'destination-in';
  for (const vertical of [false, true]) {
    const gradient = g.createLinearGradient(0, 0, vertical ? 0 : 256, vertical ? 220 : 0);
    for (const [at, alpha] of [[0,0],[.05,.38],[.15,.94],[.3,1],[.72,1],[.88,.91],[.97,.27],[1,0]]) {
      gradient.addColorStop(at, 'rgba(0,0,0,' + alpha + ')');
    }
    g.fillStyle = gradient;
    g.fillRect(0, 0, 256, 220);
  }
  return plate;
}
function beginBossJournal(battle) {
  if (!battle?.boss || battle !== __STATE__?.battle || !battle.foes?.length ||
      journalLoop(battle) || document.hidden || backgroundStepping12651) return;
  if (bossJournalScene?.battle === battle) return;
  endBossJournal();
  const view = ensureBossJournal();
  const foe = battle.foes[0], raid = !!battle.raid;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const words = raid ? foe.name.split(/[ 　]+/) : [foe.name];
  const scene = {
    battle, raid, reduced, name: words.pop(), rank: words.join(' ') || (raid ? 'レイドボス' : 'エリアボス'),
    area: __ENEMIES__[foe.index]?.biome || '', stage: raid ? '' : stageLabel(battle.stage),
    portrait: journalPortrait(foe, raid), landscape: journalLandscape(battle),
    duration: reduced ? 1400 : raid ? 3550 : 3250, focus: document.activeElement,
    start: performance.now(), frame: 0, last: -Infinity
  };
  bossJournalScene = scene;
  view.root.setAttribute('aria-label', (raid ? 'レイドボス登場　' : 'ボス登場　') + foe.name);
  view.root.hidden = false;
  view.root.showModal();
  view.skip.focus({preventScroll: true});
  function advance(now) {
    if (bossJournalScene !== scene || !holdsBossJournal()) return;
    if (now - scene.last >= 1000 / 33 || scene.last === -Infinity) {
      scene.last = now;
      paintBossJournal(scene, Math.max(0, now - scene.start));
    }
    scene.frame = requestAnimationFrame(advance);
  }
  advance(scene.start);
}

function journalSpark(g, x, y, arm, color) {
  g.fillStyle = color;
  g.fillRect(Math.round(x) - arm, Math.round(y), arm * 2 + 1, 1);
  g.fillRect(Math.round(x), Math.round(y) - arm, 1, arm * 2 + 1);
}
function drawJournalEmblem(g, x, y, raid, color) {
  g.save();
  g.translate(x, y);
  g.lineWidth = 1.3;
  g.strokeStyle = color;
  g.beginPath();
  if (raid) {
    g.moveTo(0,-8); g.lineTo(2,-2); g.lineTo(8,0); g.lineTo(2,2);
    g.lineTo(0,8); g.lineTo(-2,2); g.lineTo(-8,0); g.lineTo(-2,-2); g.closePath();
    g.moveTo(-6,-6); g.lineTo(-4,-4); g.moveTo(4,4); g.lineTo(6,6);
  } else {
    g.moveTo(-6,7); g.quadraticCurveTo(0,2,5,-7);
    g.moveTo(-4,4); g.quadraticCurveTo(-9,-4,7,-8); g.quadraticCurveTo(7,3,-4,4);
  }
  g.stroke();
  g.restore();
}
function drawJournalPortrait(g, scene, t) {
  const {raid, reduced, portrait} = scene;
  const left = 39, top = raid ? 35 : 40;
  const reveal = reduced ? 1 : journalProgress(t, 670, raid ? 1670 : 1470);
  const appear = reduced ? 1 : journalProgress(t, 85, 390);
  g.save();
  g.globalAlpha = (raid ? .73 : .84) * appear;
  g.drawImage(scene.landscape, left, top);
  g.globalAlpha = appear;
  const [sx, sy, sw, sh] = portrait.crop;
  const scale = Math.min((raid ? 222 : 199) / sw, (raid ? 181 : 159) / sh);
  const w = Math.round(sw * scale), h = Math.round(sh * scale);
  const x = Math.round(167 - w / 2), y = Math.round((raid ? 143 : 153) - h / 2 + (1 - appear) * 7);
  g.fillStyle = raid ? '#26364645' : '#33433241';
  g.beginPath();
  g.ellipse(167, y + h - 2, w * .36, 5, 0, 0, Math.PI * 2);
  g.fill();
  g.imageSmoothingEnabled = false;
  g.drawImage(portrait.shade, sx, sy, sw, sh, x, y, w, h);
  let boundary;
  if (reveal > 0) {
    g.save();
    if (reveal < 1) {
      boundary = y + h + 6 - (h + 12) * reveal;
      g.beginPath(); g.moveTo(x - 2, y + h + 2);
      for (let dx = -2; dx <= w + 3; dx += 3) {
        g.lineTo(x + dx, Math.round(boundary + Math.sin(dx / 19) * 3 + Math.cos(dx / 8) * 1.5));
      }
      g.lineTo(x + w + 3, y + h + 2); g.closePath(); g.clip();
    }
    g.drawImage(portrait.image, sx, sy, sw, sh, x, y, w, h);
    g.restore();
  }
  if (boundary !== undefined) {
    for (let i = 0; i < 8; i++) {
      const px = x + w * (.1 + .8 * ((i * .618 + reveal * .3) % 1));
      journalSpark(g, px, boundary + Math.sin(i * 5 + reveal * 6) * 7, i % 3 === 0 ? 2 : 1, '#fff0ae');
    }
  }
  if (!reduced && t > 880) {
    const drift = (t - 880) / 1100;
    for (let i = 0; i < (raid ? 9 : 6); i++) {
      const k = (drift * .49 + i * .381) % 1;
      g.globalAlpha = .83 * Math.sin(k * Math.PI) * journalProgress(t,880,1350);
      const px = 59 + (i * 47) % 210 + Math.sin(k * 3 + i) * 6;
      const py = 218 - k * 125 - i % 3 * 13;
      if (raid) journalSpark(g, px, py, i % 3 === 0 ? 2 : 1, '#ffe4a6');
      else {
        g.fillStyle = i % 2 ? '#e9c46f' : '#d0d59b';
        g.fillRect(Math.round(px), Math.round(py), 4, 2);
        g.fillRect(Math.round(px) + 2, Math.round(py) - 1, 3, 1);
      }
    }
  }
  g.restore();
}
const journalSerif = '"Hiragino Mincho ProN","Yu Mincho","Noto Serif CJK JP",serif';
const journalSans = '"Hiragino Kaku Gothic ProN","Yu Gothic","Noto Sans CJK JP",sans-serif';
function journalName(g, name, x, solid) {
  const max = 243;
  let size = 42;
  while (size > 29) {
    g.font = '700 ' + size + 'px ' + journalSerif;
    if (g.measureText(name).width <= max) break;
    size--;
  }
  g.fillStyle = solid;
  g.font = '700 ' + size + 'px ' + journalSerif;
  if (g.measureText(name).width <= max) {
    g.fillText(name, x, 174);
    return;
  }
  const chars = Array.from(name);
  const particle = chars.lastIndexOf('の');
  const at = particle > 0 && particle < chars.length - 2 ? particle + 1 : Math.ceil(chars.length / 2);
  g.fillText(chars.slice(0, at).join(''), x, 153, max);
  g.fillText(chars.slice(at).join(''), x, 188, max);
}
function drawJournalType(g, scene, t) {
  const {raid, reduced} = scene;
  const solid = raid ? '#fff1ce' : '#2b3e32', secondary = raid ? '#dfd8ac' : '#595235';
  const gold = raid ? '#dcba78' : '#8c683d', x = 348, end = 598;
  const head = reduced ? 1 : journalProgress(t, 160, 620);
  g.save();
  g.globalAlpha = head;
  drawJournalEmblem(g, x + 7, 58, raid, gold);
  g.fillStyle = secondary; g.font = '600 14px ' + journalSerif;
  g.fillText(raid ? 'レイド手帳' : '冒険手帳', x + 23, 63);
  if (scene.stage) {
    g.textAlign = 'right';
    g.fillStyle = secondary; g.font = '600 14px Georgia,serif';
    g.fillText(scene.stage, end, 63); g.textAlign = 'left';
  }
  g.fillStyle = gold; g.globalAlpha = head * .57;
  g.fillRect(x, 75, (end - x) * head, 1);
  const typeIn = reduced ? 1 : journalProgress(t, 585, 1000);
  g.globalAlpha = typeIn;
  g.fillStyle = secondary; g.font = '600 15px ' + journalSans;
  g.fillText(scene.rank, x, 119);
  const titleIn = reduced ? 1 : journalProgress(t, 900, raid ? 1700 : 1500);
  g.globalAlpha = titleIn;
  g.save();
  g.translate(0, reduced ? 0 : (1 - titleIn) * 5);
  journalName(g, scene.name, x - 1, solid);
  g.restore();
  const locationIn = reduced ? 1 : journalProgress(t, 1290, 1850);
  g.globalAlpha = locationIn;
  g.fillStyle = gold; g.fillRect(x, 202, 25, 1);
  g.save(); g.translate(x + 30, 202.5); g.rotate(Math.PI / 4); g.fillRect(-1.5,-1.5,3,3); g.restore();
  g.fillStyle = secondary; g.font = '500 16px ' + journalSerif;
  g.fillText(scene.area, x, 229, 225);
  g.restore();
}
function paintBossJournal(scene, t) {
  const {root, spread, g} = bossJournalView;
  const {raid, reduced, duration} = scene;
  const enter = reduced ? 1 : journalProgress(t, 0, 360);
  const leave = reduced ? 0 : journalProgress(t, duration - 310, duration);
  root.style.opacity = reduced ? '1' : String((.18 + .82 * enter) * (1 - leave));
  spread.style.transform = reduced ? 'none' :
    'translateY(' + ((1 - enter) * 12 - leave * 3).toFixed(2) + 'px) scale(' +
    (.965 + enter * .035 - leave * .009).toFixed(4) + ')';
  g.setTransform(2, 0, 0, 2, 0, 0);
  g.clearRect(0, 0, 640, 320);
  const book = bossJournalBooks[raid ? 1 : 0];
  if (book.naturalWidth) {
    g.imageSmoothingEnabled = true;
    g.drawImage(book, 0, 0, 640, 320);
  } else {
    g.fillStyle = raid ? '#17383c' : '#f3dca9';
    g.fillRect(0, 0, 640, 320);
    g.fillStyle = raid ? '#0d272d' : '#9e805b';
    g.fillRect(318, 0, 4, 320);
  }
  drawJournalPortrait(g, scene, t);
  drawJournalType(g, scene, t);
}
