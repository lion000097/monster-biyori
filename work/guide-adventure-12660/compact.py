import re
def edits_compact(original, source):
    edits=[]
    def one(old,new):
        old=old.encode()
        assert original.count(old)==1,old[:180]
        at=original.index(old)
        edits.append((at,at+len(old),new.encode()))
    marker=source.split('function drawGuideSapling12660(',1)[1].split('function drawGuideMarker(now)',1)[0]
    marker='function drawGuideSapling12660('+marker
    names={'ctx':'z','VW':'U','T':'P','canvas':'D','zoom':'Be','guideReducedMotion82':'vd'}
    marker=re.sub(r'\b(ctx|VW|T|canvas|zoom|guideReducedMotion82)\b', lambda m:names[m[0]], marker)
    one('function drawGuideMarker(){if(!pd)return;const{tile:e,building:t,type:n}=pd;',
        marker+"function drawGuideMarker(now){if(!pd)return;const{tile:e,building:t,type:n}=pd;if(t?.type==='worldtree'&&Se.starterGuide==='findTree'&&Se.villageLv<5){drawGuideSapling12660(t,now);return;}")
    one('drawGuideMarker();z.restore();positionBuildingMenu();','drawGuideMarker(now);z.restore();positionBuildingMenu();')
    old="hint:'金色の印が目印だよ。木を選んで成長条件を見てみよう。'"
    one(old,"hint:Se.villageLv<5?'金色に光っている小さな木が世界樹だよ。選ぶと成長条件を見られるよ。':'金色の印が目印だよ。木を選んで成長条件を見てみよう。'")
    one("if(n){Vd={ranch:Se,stage:t.stage,loop:hideLoopJourney12554(t),progress:n.progress,phase:'lose',text:'途中で敗北。道中のお宝は持ち帰れなかったよ。'}}",
        "if(n){const result=Vd={ranch:Se,stage:t.stage,loop:hideLoopJourney12554(t),progress:n.progress,phase:'lose',mapUntil:performance.now()+3000,text:'途中で敗北。道中のお宝は持ち帰れなかったよ。'};setTimeout(()=>{if(Vd!==result||Se!==result.ranch||Se.battle)return;Vd=null;renderJourney12554();renderMapJourney12554()},3000)}")
    one("if(!e&&Le==='adventure')renderUI(true);return}}","if(n){renderJourney12554();renderMapJourney12554()}if(!e&&Le==='adventure')renderUI(true);return}}")
    one("let i=$('journeyCard12554');if(!n&&!o)","let i=$('journeyCard12554');if(!n&&(!o||(o.phase==='lose'&&performance.now()>=o.mapUntil)))")
    one("n?.phase==='clear'&&performance.now()>=n.mapUntil","n?.mapUntil!=null&&performance.now()>=n.mapUntil")
    one("n==='adventureStart')startAdventure();","n==='adventureStart')startAdventure({manual:true});")
    one("go=e;startAdventure();return}if(t.dataset.v192==='fight')","go=e;startAdventure({manual:true});return}if(t.dataset.v192==='fight')")
    one("go=e;startAdventure()}else if(t.dataset.v192==='fire')","go=e;startAdventure({manual:true})}else if(t.dataset.v192==='fire')")
    one("const rf=startAdventure;startAdventure=function(){","const rf=startAdventure;startAdventure=function({manual=false}={}){")
    one("if(n.boss&&Se.adventure.auto)journalAutoDepartures.add(n)","if(n.boss&&!manual&&Se.adventure.auto)journalAutoDepartures.add(n)")
    one("Se.adventure.bossLoop === battle.stage || Se.adventure.auto);","Se.adventure.bossLoop === battle.stage);")
    match=re.search(rb"!Se\.adventure\.auto&&!hideLoopJourney12554\(n\)",original)
    assert match
    one(match[0].decode(),"(manual||!Se.adventure.auto)&&!hideLoopJourney12554(n)")
    return edits
