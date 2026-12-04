    if(kind==='huff19'){
      cheeks(17);
      const red='#cb4551';
      stroke('M8.5 9.5 L15 12.4 M21 12 L27 8.5',ink,2);
      stroke('M11 14 L14 14.5 M22 14 L25 13.1',ink,1.8);
      if(animated)oval(18.6,19.5,2.6,2.1,'#953c50');
      else stroke('M15 20 Q18 16.5 22 19.3',ink,1.65);
      stroke('M7 16 l-1 2 M10 16 l-1 2 M27 15 l-1 2 M30 15 l-1 2','#ed8c75',1.2);
      g.restore();
      stroke('M26 4 Q29 4 29 1 M32 1 Q32 4 35 4 M35 7 Q32 7 32 10 M29 10 Q29 7 26 7','#fff9e9',3.3);
      stroke('M26 4 Q29 4 29 1 M32 1 Q32 4 35 4 M35 7 Q32 7 32 10 M29 10 Q29 7 26 7',red,1.8);
      return;
    }
