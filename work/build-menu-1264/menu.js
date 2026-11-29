const openBuildLocks1264 = new Set();
function showBuildLocks1264(panel) {
  const locked = [...panel.querySelectorAll(':scope > .build-option.locked')];
  if (!locked.length) return;
  const role = panel.querySelector('#facilityRoles [aria-pressed="true"]')?.dataset.facilityRole || 'all';
  const fold = document.createElement('details');
  fold.className = 'build-locks1264';
  fold.open = openBuildLocks1264.has(role);
  const cap = document.createElement('summary');
  cap.id = 'buildLocksToggle1264';
  cap.textContent = '🔒 未解放（' + locked.length + '件）';
  fold.append(cap);
  const level = card => Number(card.querySelector('.price')?.textContent.match(/Lv\.(\d+)/)?.[1] ?? Infinity);
  fold.append(...locked.sort((a,b) => level(a) - level(b)));
  panel.append(fold);
  cap.addEventListener('click', () => {
    if (fold.open) openBuildLocks1264.delete(role);
    else openBuildLocks1264.add(role);
  });
}
