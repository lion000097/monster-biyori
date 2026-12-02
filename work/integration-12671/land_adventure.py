"""Adventure milestones for purchasing new plots, shared by browser and launcher."""
def edits(s):
    changes=[]
    compact=b"function zoneRequiredLevel(e){const t=" in s
    st="Se" if compact else "state"
    key="e" if compact else "id"
    def change(before,after):
        a,b=before.encode(),after.encode()
        assert s.count(a)==1,(before,s.count(a))
        i=s.index(a)
        changes.append((i,i+len(a),b))
    change('function zoneIsAdjacent(', f"""// Compare with the next stage, not the number of wins (which includes farming).
function landStageAtLevel12669(level) {{
  return level<4?0:level<8?5:level<12?15:level<16?25:level<19?35:50;
}}
function zoneRequiredStage12669(id) {{
  const level=zoneRequiredLevel(id);
  return Number.isFinite(level)?landStageAtLevel12669(level):Infinity;
}}
function zoneAdventureMet12669(id) {{
  const stage=zoneRequiredStage12669(id);
  return stage===0||Number({st}.adventure?.stage)>stage;
}}
function zoneStageLabel12669(id) {{
  const stage=zoneRequiredStage12669(id);
  return stage?'冒険 '+stageLabel(stage)+' クリア':'';
}}
function zoneIsAdjacent(""")
    a=f'zoneRequiredLevel({key})'+('&&' if compact else ' && ')+f'zoneIsAdjacent({key})'
    change(a,a+f'&&zoneAdventureMet12669({key})')
    a='if(Se.coins<n)return\'開拓には' if compact else 'if (state.coins<price) return \'開拓には'
    change(a,f"if(!zoneAdventureMet12669({key}))return 'この区画は「'+zoneStageLabel12669({key})+'」で開拓できるよ。';"+('' if compact else '\n  ')+a)
    a='if(confirm(n))unlockZone(e)' if compact else 'if (confirm(details)) unlockZone(id);'
    stage=f'zoneStageLabel12669({key})'
    b='n' if compact else 'details'
    change(a,f"if (confirm({b}+({stage}?'\\n条件：'+{stage}:''))) unlockZone({key});")
    change('隣の区画は表示の世界樹Lv・おかねで開拓','隣の区画をタップして開拓条件を確認')
    if compact:
        import re
        m=re.search(rb"\.fillText\(xe\[([^\]]+)\],([^,]+),([^,]+)\+13\);",s)
        assert m
        var,x,y=map(bytes.decode,m.groups())
        before=f".fillText(xe[{var}],{x},{y}+13);"
        # Include canvas variable to safely add the optional second line.
        pos=m.start()
        canvas=re.search(rb'[\w$]+$',s[pos-12:pos]).group().decode()
        change(canvas+before,canvas+before+f'if(zoneRequiredStage12669({var}))'+canvas+f'.fillText(zoneStageLabel12669({var}),{x},{y}+29);')
        a="if(s)i.push('開拓できる区画　新たに'+s+'か所（隣接する土地から購入）');"
        n='t'; count='s'; lines='i'
    else:
        a="if (parcels) lines.push('開拓できる区画　新たに'+parcels+'か所（隣接する土地から購入）');"
        n='next'; count='parcels'; lines='lines'
        b="g.fillText(landSigns[i],c.x,c.y+13);"
        change(b,b+"if(zoneRequiredStage12669(i))g.fillText(zoneStageLabel12669(i),c.x,c.y+29);")
    change(a,f"""if ({count}) {{
    const neededAdventure=landStageAtLevel12669({n});
    {lines}.push('開拓候補　'+{count}+'か所（隣接'+(neededAdventure?'・冒険 '+stageLabel(neededAdventure)+' クリア':'')+'）');
  }}""")
    return sorted(changes)
