"""Apply the same town hooks to the shipped, minified launcher source."""
import re


# The 1.26.3 launcher minified only these outer bindings used by the new module.
BINDINGS = {
    'state': 'Se', 'cachedOverview': 'Qn', 'ctx': 'z', 'B': 'Q',
    'townSceneRules': 'Rf', 'townSceneActs': 'Af'
}


def bind(code):
    return re.sub(r'\b(?:' + '|'.join(BINDINGS) + r')\b', lambda m: BINDINGS[m[0]], code)


def apply(source, catalog):
    hooks = [
        ('for(const[e,t]of Object.entries(Z)){Q[e]=',
         'const quietPlaces='+catalog+';Object.assign(Z,quietPlaces);for(const[e,t]of Object.entries(Z)){Q[e]='),
        ("if(!townBusinessOpen(e))return false;if(e.type==='rainPavilion')",
         "if(!townBusinessOpen(e)||!quietHours(e.type,Se.hour))return false;if(e.type==='rainPavilion')"),
        ("if(n.type==='catLedge'&&J[e.kind]?.large)",
         "if(n.type==='birdRestBranch'&&townMotionAsset(e)?.motion!=='fly')return false;if(n.type==='catLedge'&&J[e.kind]?.large)"),
        ("if(e.site.type==='musicHall'&&!s.monster.length)return[];",
         "if(e.site.type==='saplingKeeperHut'&&(!s.citizen.length||!s.monster.length))return[];if(e.site.type==='musicHall'&&!s.monster.length)return[];"),
        ("let i='visit',s=o.min,l=o.max;", "let i=o.ensemble?'quiet':'visit',s=o.min,l=o.max;"),
        ("return['music','festival','meeting','chase'].includes(e.mode)",
         "return['music','festival','meeting','chase','quiet'].includes(e.mode)"),
        ("if(!townGroupMode(e))return;const n=e.mode", "if(!townGroupMode(e))return;if(e.mode==='quiet'){quietStepGroup(e,t);return}const n=e.mode"),
        ("return e.type==='bubblePot'?ranchSiteRoads124(e):entranceRoads(e)",
         "return e.type==='bubblePot'||quietEdgeVisit(e.type)?ranchSiteRoads124(e):entranceRoads(e)"),
        ("if(!n||!entranceRoads(t).some(([e,t])=>e===n[0]&&t===n[1])",
         "if(!n||!(quietEdgeVisit(t.type)?ranchSiteRoads124(t):entranceRoads(t)).some(([e,t])=>e===n[0]&&t===n[1])"),
        ("if(!o)return false;const i=townSeat(t,e.slot,e.mode);",
         "if(!o)return false;if(quietRules[t.type]){quietEnter(e,o);return true}const i=townSeat(t,e.slot,e.mode);"),
        ("e.stay+=t;e.helpTime=", "if(s==='monsterBellStand'&&e.stay<1.2&&e.stay+t>=1.2)playTown75([[784,880,1046][e.bellIndex]],.024);e.stay+=t;e.helpTime="),
        ("s=o.site.type,l=Math.sin(i*11);if(s==='travelerRestPlaza')",
         "s=o.site.type,l=Math.sin(i*11);if(quietRules[s])return quietPose(e,t,n);if(s==='travelerRestPlaza')"),
        ("if(t.shake){const t=Bf.get(e).stay;",
         "if(t.water)quietDrawWatering(t,n,o,s);if(t.tap>.72){z.fillStyle='#785239';z.fillRect(Math.round(t.bellX)-2,Math.round(t.bellY)-1,5,3);z.fillStyle='#efca8e';z.fillRect(Math.round(t.bellX)-1,Math.round(t.bellY)-1,3,2)}if(t.shake){const t=Bf.get(e).stay;"),
        ("const ne=M?.motion==='fly'?Math.round(m*.12):0;",
         "if(te?.heightScale)R=Math.round(m*te.heightScale);const ne=M?.motion==='fly'?Math.round(m*.12*(1-(te?.grounded||0))):0;"),
        ('oe=M?townMotionArt(e,M):t?', 'oe=M?townMotionArt(e,M,te):t?'),
        ('if(u<.5){z.fillStyle=', 'if(u<.5&&!te?.hideShadow){z.fillStyle='),
        ('function townMotionArt(e,t){const n=townMotionPose(e);',
         'function townMotionArt(e,t,scenic=null){const n=scenic?.facing!==undefined?scenic:townMotionPose(e);'),
        ("return['musicHall','festivalPlaza','rainPavilion','travelerRestPlaza','monsterPlayPlaza'].includes(e.site.type)",
         "return !!quietRules[e.site.type]||['musicHall','festivalPlaza','rainPavilion','travelerRestPlaza','monsterPlayPlaza'].includes(e.site.type)"),
        ('const m=facility?.art || (Z[e.type]?', 'const m=quietArt.map(e,t,o)||facility?.art || (Z[e.type]?'),
        ('if(Z[e.type])townLotEffects(e,f,hc);',
         'if(quietPlaces[e.type])quietArt.effects(e,f);else if(Z[e.type])townLotEffects(e,f,hc);'),
        ("for(const t of o){if(t.type==='onsen130'&&(Se.hour>=17||Se.hour<5))",
         "for(const t of o){if(t.type==='hangingNutLight'){const r=plotImageRect(t),p=quietArtData.lamp[validFacing(t.facing)];place('window',r.x+p[0],r.y+p[1],.30);continue}if(t.type==='onsen130'&&(Se.hour>=17||Se.hour<5))"),
        ('townForeground(y,e,w);', 'quietForeground(y,w);townForeground(y,e,w);')
    ]
    for old, new in hooks:
        if source.count(old) != 1:
            raise ValueError('Unexpected launcher source near '+old[:100])
        source = source.replace(old, new, 1)
    return source
