"""Facility role disclosure for the browser and decoded launcher."""
def edits(raw):
    s=raw
    out=[]
    def change(before,after):
        a=before.encode(); b=after.encode()
        assert s.count(a)==1, (before[:150],s.count(a))
        i=s.index(a); out.append((i,i+len(a),b))
    compact=b"function facilityRolePicker(){const e=" in s
    picked="M[_]" if compact else "facilityRoles[facilityRole]"
    buttons="e" if compact else "buttons"
    change('<fieldset id="facilityRoles"><legend>施設の役割</legend>'+ "'+"+buttons+".join('')+'</fieldset>'",
           '<section id="facilityRoles" aria-label="施設の役割"><button type="button" id="facilityRolesToggle12669" aria-controls="facilityRoleChoices12669" aria-expanded="'+"'+(!facilityRolesCollapsed12669)+'"+'"><span>施設の役割</span><span class="facility-role-current12669">'+
           "'+"+picked+".name+'"+'</span><span class="facility-role-chevron12669" aria-hidden="true">⌄</span></button><div id="facilityRoleChoices12669"'+
           "'+(facilityRolesCollapsed12669?' hidden':'')+'"+'>'+ "'+"+buttons+".join('')+'</div></section>'")
    change("function facilityRolePicker()", "let facilityRolesCollapsed12669=false;\nfunction facilityRolePicker()")
    listener="document.addEventListener('click',e=>{const t=e.target.closest('[data-facility-role]')" if compact else "document.addEventListener('click',event=>{\n  const role=event.target.closest('[data-facility-role]')"
    change(listener, """document.addEventListener('click',event=>{
  const toggle=event.target.closest('#facilityRolesToggle12669');
  if(!toggle)return;
  facilityRolesCollapsed12669=!facilityRolesCollapsed12669;
  toggle.setAttribute('aria-expanded',String(!facilityRolesCollapsed12669));
  document.getElementById('facilityRoleChoices12669').hidden=facilityRolesCollapsed12669;
  renderStarterGuide();
});
"""+listener)
    rule="#facilityRoles{display:flex;flex-wrap:wrap;gap:5px;border:1px solid #bdd0bd;border-radius:10px;margin:0 0 12px;padding:8px 10px 11px;background:#f5f7ed}"
    change(rule,"""#facilityRoles{border:1px solid #bdd0bd;border-radius:10px;margin:0 0 12px;padding:3px 7px;background:#f5f7ed}
#facilityRoleChoices12669{display:flex;flex-wrap:wrap;gap:5px;padding:3px 2px 5px}
#facilityRoleChoices12669[hidden]{display:none}""")
    import re
    for rule in [r'#facilityRoles legend\{[^}]+\}']:
        found=re.findall(rule.encode(),s)
        assert len(found)==2, found
        for css in found: change(css.decode(),"")
    css='#facilityRoles button:focus-visible'
    change(css,"""#facilityRoles #facilityRolesToggle12669{display:flex;align-items:center;gap:8px;text-align:left;width:100%;background:transparent;border-color:transparent;padding:3px 4px;min-height:34px;color:#395d50;font-weight:800}
#facilityRoles #facilityRolesToggle12669:hover{background:#e9efe3}
#facilityRoles .facility-role-current12669{margin-left:auto;padding:2px 7px;border-radius:6px;background:#e6eee2;font-size:.75rem;white-space:nowrap}
#facilityRoles .facility-role-chevron12669{font-size:1rem;line-height:1;display:inline-block}
#facilityRolesToggle12669[aria-expanded="true"] .facility-role-chevron12669{transform:rotate(180deg)}
@media(pointer:coarse){#facilityRoles #facilityRolesToggle12669{min-height:44px}}
"""+css)
    anchor="Rc(e);if(o&&" if compact else "refreshBeforeBarn(full);\n  if (chosenRole &&"
    change(anchor, anchor.replace("if(o&&" if compact else "if (chosenRole &&",
        "if(t?.id==='facilityRolesToggle12669'&&!t.isConnected)$('facilityRolesToggle12669')?.focus({preventScroll:true});if(o&&" if compact else
        "if (focus?.id === 'facilityRolesToggle12669' && !focus.isConnected) $('facilityRolesToggle12669')?.focus({preventScroll:true});\n  if (chosenRole &&"))
    anchor="if(_==='all'||!roleIncludes(e))return{key:t,target:" if compact else "if(facilityRole==='all'||!roleIncludes(type))\n      return {key:role,target:"
    pre=anchor.split("return",1)[0]
    change(anchor, pre+"""if(facilityRolesCollapsed12669)return {key:'open-facility-roles12669',target:$('facilityRolesToggle12669'),title:'「施設の役割」を開こう',hint:'開くと施設の種類を選べるよ。'};
    """+anchor)
    # Place the terrain controls after the role picker so that the sticky picker stays above the list.
    anchor="body.insertAdjacentHTML('afterbegin',tools)"
    change(anchor,"body.querySelector('#facilityRoles')?.insertAdjacentHTML('afterend',tools)")
    return sorted(out)
