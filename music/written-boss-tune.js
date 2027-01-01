// The boss tune that the game played before BeepBox-Song. To bring it back, put this entry into SONG in
// public/index.html, and remove `boss` from MUSIC there.
 // tense, for the Jelly King: a low pattern that never rests, harsh chords, a theme, then a climb that leads back to the start
 boss(note,hit){const b=60/164,D=38,lows=[D,D,D+1,D, D,D,D-4,D-5, D,D-4,D-7,D-5, D,D-4,D+1,D-5, D,D+1,D+2,D+3, D+4,D+5,D+6,D+7],
   me={8:'D5 . . . F5 . E5 D5',9:'A#4 . . . D5 . . .',10:'G4 . A#4 . D5 . G5 .',11:'C#5 . . . E5 . A5 .',12:'F5 . . E5 D5 . F5 .',13:'A#5 . . A5 F5 . D5 .',14:'G5 . D#5 . A#4 . G4 .',15:'A4 . C#5 . E5 . G5 .'};
  const saw=(n,t,d,v,o)=>{note('sawtooth',n,t,d,v,{...o,det:-9});note('sawtooth',n,t,d,v,{...o,det:9})};
  lows.forEach((n,i)=>{const t=i*4*b,part=i<8?0:i<16?1:2,up=part===2?(i-16)/7:0,major=[D-5,D-4,D+1].includes(n);
   (part===1?[0,0,7,0,0,major?4:3,0,7]:[0,0,1,0,0,3,0,6]).forEach((q,k)=>{const loud=k%3===0;saw(n+q,t+k*b/2,b*.42,(loud?.17:.11)*(part?1:.8)*(1+up*.5),{lp:650+up*1100});note('square',n+q-12,t+k*b/2,b*.4,.07,{lp:300})});
   hit('boom',t,.3+up*.1,62);hit('boom',t+1.5*b,.2+up*.1,62);hit('boom',t+3*b,.22+up*.1,82);
   if(part===0){for(const q of[24,27,30])note('triangle',n+q,t,4.2*b,.035,{a:.5,hold:1});
    if(i>3)for(const q of[24,27,30]){saw(n+q,t,b*.5,.07,{lp:1700});saw(n+q,t+1.5*b,b*.35,.06,{lp:1700})}
    if(i%2)for(let k=0;k<4;k++)note('sine',[86,87,86,80][k],t+k*b,b*.9,.035,{a:.02})}
   if(part===1){const ring=major?[24,28,31]:[24,27,31];for(const q of ring)note('sawtooth',n+q,t,4*b,.026,{lp:2200,trem:16});
    me[i].split(' ').forEach((m,k,all)=>{if(m==='.')return;let len=1;while(all[k+len]==='.')len++;saw(m,t+k*b/2,len*b*.5,.11,{lp:1900,a:.02,hold:1});note('square',m,t+k*b/2,len*b*.48,.045,{lp:1200,hold:1})});
    hit('snare',t+2*b,.13)}
   if(part===2){for(const q of[24,27,30,36])note('sawtooth',n+q,t,4*b,.02+up*.05,{lp:1200+up*3200,trem:16});
    const step=i<20?1:i<23?.5:.25;for(let k=0;k<4;k+=step)hit('snare',t+k*b,.05+up*.16)}
   for(let k=0;k<8;k++)if(part)hit('hat',t+k*b/2,.018)});
  return lows.length*4*b}
