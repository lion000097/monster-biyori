const gardenCatalog = {
  dewLeaf: {name:'朝露の葉っぱ受け',icon:'💧',unlock:21,w:1,h:1,cost:580,desc:'苔の上の二枚葉。朝は葉先から雫が落ち、散歩中の仲間がそっとのぞくよ。'},
  nutRun: {name:'木の実ころがし台',icon:'🌰',unlock:23,w:2,h:1,cost:780,desc:'丸太の溝を小さな実がころころ。仲間がそっと押して、受け皿まで目で追うよ。'},
  sunTiles: {name:'木漏れ日の絵合わせ台',icon:'🍄',unlock:26,w:2,h:1,cost:860,desc:'葉・どんぐり・きのこの木札。通りかかった仲間が一枚だけめくるよ。'},
  palaceFootlight: {name:'宮殿の足元灯',icon:'🕯️',unlock:22,w:1,h:1,cost:650,desc:'藍と真鍮の小さな灯り。夜は足元の床を暖かく照らすよ。'},
  shiroMosaic: {name:'まもののモザイク飾り',icon:'🦁',unlock:24,w:1,h:1,cost:720,desc:'藍・金・白の石で描いたしろガオ。仲間がときどき足を止めてのぞくよ。'},
  silhouetteBox: {name:'まものの影絵箱',icon:'🎭',unlock:28,w:2,h:1,cost:980,desc:'昼の小窓にはうっすら切り絵。夜は箱の中を影が横切り、二匹が並んで眺めることもあるよ。'},
  monsterGarden: {name:'まものの庭園',icon:'🌼',unlock:25,w:4,h:4,cost:500000,role:'care',limit:1,maxLevel:1,desc:'花の香りと、ひなたの芝生を楽しむ任意の庭園。整備は各一度だけ。世界樹の成長条件には含まれません。'}
};
for (const [id, spec] of Object.entries(gardenCatalog)) {
  townCatalog[id] = id === 'monsterGarden' ? spec : {...spec,role:'decor',roadFloor:true};
}
