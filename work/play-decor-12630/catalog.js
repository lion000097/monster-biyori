const playDecor = {
  acornMeadow: {name:'木の実ころがしの原っぱ', icon:'🌰', unlock:9, cost:480, w:4, h:4, desc:'草地に置くと、仲間が大きな木の実をころころ。近くにもう一匹いれば、追いかけて押し返すよ。'},
  starWalk: {name:'星灯りの回廊', icon:'🌟', unlock:20, cost:540, w:1, h:3, roadFloor:true, desc:'道の脇に寄せた三つの灯り。夜に仲間が通ると、進むほうへ順にやさしく灯るよ。道にも重ねて置けるよ。'},
  leafBoatBank: {name:'水辺の葉っぱ舟', icon:'🍃', unlock:14, cost:320, w:2, h:2, waterSide:true, desc:'矢印を池に向けて岸辺に置こう。仲間が葉っぱ舟を浮かべ、向こう岸の子が舟について歩くよ。'},
  hideStump: {name:'かくれんぼ切り株', icon:'🪵', unlock:4, cost:180, w:2, h:2, desc:'苔の裏に耳がちらり。探している仲間が通り過ぎたら、反対からひょっこり。'},
  puffStand: {name:'たんぽぽの綿毛台', icon:'🌼', unlock:7, cost:140, w:1, h:1, desc:'仲間が綿毛をふっと吹くよ。近くに飛べる子がいれば、風のあとをひと飛び。'},
  pebbleShore: {name:'ぽちゃん石の岸辺', icon:'🪨', unlock:12, cost:260, w:2, h:1, waterSide:true, desc:'矢印を池に向けて置こう。小石がぽちゃんと落ちると、水の中の魚が顔を出すことも。'},
  nutTable: {name:'木の実の手渡し台', icon:'🌰', unlock:17, cost:240, w:1, h:1, desc:'置いていった木の実に、次の子が気づく。まだ近くにいたら、置いた子も振り返るよ。'},
  echoStage: {name:'まねっこ舞台', icon:'🎭', unlock:23, cost:680, w:3, h:2, desc:'お辞儀をして、くるり。見ていた子が少し遅れてまねをするよ。'},
  shadowScreen: {name:'影絵のついたて', icon:'🏮', unlock:26, cost:480, w:2, h:1, desc:'夜の小さな影絵あそび。灯りの前に並ぶと、仲間の耳やしっぽが幕に映るよ。'}
};
for (const [id,spec] of Object.entries(playDecor)) townCatalog[id]={...spec,role:'decor',maxLevel:1};
