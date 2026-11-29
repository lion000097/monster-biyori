function treeUnlockGroups91(level) {
  const facilities = [];
  const decorations = [];
  for (const [type, spec] of Object.entries(B)) {
    if (type === 'worldtree' || spec.unlock !== level || facilityCountCap193(type, level) === 0) continue;
    if (facilityRoles.decor.types.includes(type)) decorations.push(type);
    else facilities.push(type);
  }
  return [
    {label: '施設', types: facilities},
    {label: '装飾', types: decorations}
  ].filter(group => group.types.length);
}
