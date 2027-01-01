// Plays short scenes in a real browser and checks the rules. Run: node tools/test.js (needs Playwright)
const path=require('path');let pw;try{pw=require('playwright')}catch(e){pw=require('/opt/node22/lib/node_modules/playwright')}
(async()=>{const b=await pw.chromium.launch(),p=await b.newPage({viewport:{width:1100,height:620}}),errors=[];
p.on('pageerror',e=>errors.push(e.message+' '+(e.stack||'').split('\n').slice(1,3).join(' ').replace(/file:[^ )]*html/g,'')));
await p.goto('file://'+path.resolve(__dirname,'../public/index.html'));await p.waitForFunction(()=>document.querySelector('#load').hidden,null,{timeout:10000});
const out=await p.evaluate(async()=>{const res=[],ok=(n,v,x='')=>res.push((v?'ok   ':'FAIL ')+n+(v?'':' '+x)),step=s=>{for(let i=0;i<s*60;i++)update(1/60)};
 const room=()=>{const c=W>>1,r=50;for(let x=-16;x<=16;x++)for(let y=-12;y<=3;y++){set(c+x,r+y,y>0||x===-16||x===16||y===-12?STONE:AIR);wall[(r+y)*W+c+x]=1}P.x=c*T+3;P.y=(r+1)*T-P.h-.1;P.vx=P.vy=0;P.fallY=P.y;P.hp=100;P.inv=0;P.cool=0;mobs=[];drops=[];spawnT=1e9;M.l=false;for(const k in K)K[k]=false;return[c,r]};
 const aim=(c,r)=>{const d=S;M.x=(c*T+8-cam.x)*d+cv.width/2;M.y=(r*T+8-cam.y)*d+cv.height/2},settle=()=>{for(let i=0;i<40;i++){cam.x=P.x+4;cam.y=P.y+2}};
 const use=(k,c,r,s=.05)=>{inv[0]={k,n:I[k].max};sel=0;P.cool=0;M.l=true;M.mode='';for(let i=0;i<Math.max(1,s*60);i++){settle();aim(c,r);update(1/60)}M.l=false;update(1/60)};
 // worlds
 const need=['hook','magnet','cloudboots','icewand','feather','mirror','scarab','clover','firestaff','amulet','minerhelm'];
 for(let i=0;i<40;i++){newGame('normal');const l=Object.values(chests);const miss=need.filter(k=>!l.some(d=>d.x===k));ok('world '+i+' has every rare item',!miss.length,miss.join());const bad=Object.keys(chests).filter(i=>tile[i]!==CHEST||!solid(i%W,Math.floor(i/W)+1));ok('world '+i+' chests stand on the floor',!bad.length,bad.length);ok('world '+i+' areas have what they need',[FROST,AMBER,EMBER,ICE,CACTUS,PINE,OBSIDIAN].every(t=>tile.filter(v=>v===t).length>25),[FROST,AMBER,EMBER,ICE,CACTUS,PINE,OBSIDIAN].map(t=>tile.filter(v=>v===t).length).join());
  const m=mineAt;let y=surf[m],deep=0;while(at(m,y)===LADDER){y++;deep++}ok('world '+i+' mine entrance is open',deep>10&&!solid(m,surf[m]-1),deep)}
 for(const r of REC)ok('recipe '+r[0],I[r[0]]&&Object.keys(r[2]).every(k=>I[k])&&(!r[3]||ST[r[3]]));for(const k in LOOT)for(const l of LOOT[k].slice(2))if(!I[l[0]])ok('loot '+l[0],false);for(const k in I)if(!A[I[k].icon])ok('picture '+k,false);for(const q of B)if(q.art&&!A[q.art]&&!A[q.art+'0'])ok('block '+q.art,false);
 // E and chests
 let[c,r]=room();cr=null;set(c+1,r,BENCH);ok('E opens the workbench',interact()&&open&&view==='w'&&$('#rtitle').textContent==='Workbench');toggleBag(false);set(c+1,r,AIR);ok('E with nothing near does nothing',!interact());
 use('chest',c+1,r);ok('chest placed',at(c+1,r)===CHEST);interact();chests[view].s[0]={k:'diamond',n:5};inv=Array(36).fill(null);clickChest(0,false,true);ok('shift-click takes from a chest',count('diamond')===5);clickSlot(0,false,true);ok('shift-click puts in a chest',count('diamond')===0&&chests[view].s.some(s=>s&&s.k==='diamond'));clickChest(chests[view].s.findIndex(Boolean),false,false);ok('click picks up from a chest',held&&held.k==='diamond');clickChest(3,false,false);ok('click places in a chest',!held&&chests[view].s[3].n===5);toggleBag(false);
 save();const before=JSON.stringify(chests);load();ok('chests survive saving',JSON.stringify(chests)===before);cr=null;spawnT=1e9;drops=[];breakTile(c+1,r);ok('broken chest drops its contents',drops.some(d=>d.k==='diamond'&&d.n===5)&&drops.some(d=>d.k==='chest')&&!chests[r*W+c+1]);
 // furniture
 [c,r]=room();use('door',c+2,r);ok('door is 2 high',at(c+2,r)===DOOR&&at(c+2,r-1)===DOOR2);interact();ok('door opens',at(c+2,r)===OPEN&&at(c+2,r-1)===OPEN2);interact();ok('door closes',at(c+2,r)===DOOR);drops=[];breakTile(c+2,r-1);ok('door breaks whole and drops one',at(c+2,r)===AIR&&drops.filter(d=>d.k==='door').length===1);
 use('bed',c+1,r);ok('bed is 2 wide',at(c+1,r)===BEDL&&at(c+2,r)===BEDR);time=.7;interact();ok('bed skips the night',time<.1);ok('bed is home',Math.abs(spawnPoint()[0]-(c+1)*T)<9);breakTile(c+1,r+1);ok('bed falls without floor',at(c+1,r)===AIR&&at(c+2,r)===AIR);ok('home is forgotten',Math.abs(spawnPoint()[1]-r*T)>20||!home);
 // TNT
 [c,r]=room();use('tnt',c+3,r);const e0=tile[(r+2)*W+c+3];P.x+=20;interact();step(3);ok('TNT explodes',at(c+3,r)===AIR&&at(c+3,r+2)===AIR&&e0!==AIR,at(c+3,r));
 // moving
 [c,r]=room();gear.feet='cloudboots';const y0=P.y;let top=P.y;K.KeyW=true;for(let i=0;i<20;i++){update(1/60);top=Math.min(top,P.y)}K.KeyW=false;update(1/60);K.KeyW=true;for(let i=0;i<40;i++){update(1/60);top=Math.min(top,P.y)}K.KeyW=false;ok('double jump goes higher',(y0-top)/T>4.5,(y0-top)/T);gear.feet=null;
 [c,r]=room();step(.2);use('hook',c+6,r-12);ok('hook attaches',!!P.hook);const hy=P.y;step(.35);ok('hook pulls up',hy-P.y>60,hy-P.y);step(2);ok('hook lets go',!P.hook);
 [c,r]=room();for(let x=-15;x<16;x++)set(c+x,r+1,ICE);step(.1);K.KeyD=true;step(.8);K.KeyD=false;const ix=P.x;step(.5);ok('ice is slippery',P.x-ix>14,P.x-ix);
 [c,r]=room();set(c,r+1,PAD);P.y-=60;let hi=1e9;step(.3);for(let i=0;i<60;i++){update(1/60);hi=Math.min(hi,P.y)}ok('jelly pad throws you up',r*T-hi>80,r*T-hi);ok('jelly pad does not hurt',P.hp===100,P.hp);
 [c,r]=room();set(c,r,CACTUS);step(.1);ok('cactus hurts',P.hp<100);
 [c,r]=room();gear.c1='feather';P.y-=150;P.fallY=P.y-200;step(1);ok('feather stops fall damage',P.hp===100,P.hp);gear.c1=null;
 [c,r]=room();set(c,r,LAVA);buffs.fire=5;step(.5);ok('fireproof potion works',P.hp===100,P.hp);delete buffs.fire;step(.3);ok('lava hurts again',P.hp<100);
 // gear
 [c,r]=room();armor='armor5';for(const[w,k]of[['head','helm5'],['feet','boots5']])gear[w]=k;ok('defense adds up',defense()===30,defense());inv[3]={k:'helm2',n:1};clickSlot(3,false,true);ok('shift-click wears a helmet',gear.head==='helm2'&&inv[3].k==='helm5');armor=null;gear.head=gear.feet=null;inv[3]=null;
 // wands, monsters
 for(const k of['frosty','yeti','mummy','scorp','imp','slime','zombie','skeleton','bat']){[c,r]=room();P.inv=99;addMob(k,(c+4)*T,(r-1)*T);step(1.5);render();const m=mobs[0];ok(k+' lives',!!m&&isFinite(m.x));drops=[];if(m){m.hurtT=0;hitMob(m,999,1);step(.1)}ok(k+' dies',!mobs.length)}
 [c,r]=room();P.inv=0;addMob('imp',(c+6)*T,(r-3)*T);step(5);ok('imp shoots you',P.hp<100);
 [c,r]=room();P.inv=99;addMob('mummy',(c+6)*T,(r-.4)*T);mobs[0].y=(r+1)*T-21.1;use('icewand',c+6,r,.1);step(.4);ok('ice wand hits and slows',mobs[0]&&mobs[0].hp<mobs[0].max&&mobs[0].slow>0);
 P.inv=0;buffs.speed=3;step(3.2);ok('potions run out',!buffs.speed);use('swift',c,r-4);ok('potion gives speed',buffs.speed>80);
 for(const q of['snow','sand'])for(const n of[.12,.7]){time=n;mobs=[];P.x=(q===zone.l?zone.a>>1:(zone.b+W)>>1)*T;P.y=surf[Math.floor(P.x/T)]*T-22;for(let i=0;i<60&&!mobs.length;i++)spawn();ok('monsters come in '+q,mobs.length>0);step(.5);render()}
 // reach: only nearby blocks that you can see
 const mined=(x,y,s=.6)=>{const[c,r]=room();return[c,r,()=>{const t=at(c+x,r+y);use('pick6',c+x,r+y,s);return t!==AIR&&at(c+x,r+y)===AIR}]};
 for(const[n,x,y,want]of[['the block underfoot',0,1,1],['the block two below',0,2,0],['the block three below',0,3,0],['a floor block in front',2,1,1],['a block under the floor in front',2,2,0]]){const[,,go]=mined(x,y);ok((want?'can mine ':'can not mine ')+n,go()===!!want)}
 {let[c,r,go]=mined(3,0);for(let y=-11;y<=0;y++)set(c+2,r+y,STONE),set(c+3,r+y,STONE);ok('can not mine behind a wall',!go());set(c+2,r,AIR);P.cool=0;use('pick6',c+3,r,.6);ok('can mine it once the way is open',at(c+3,r)===AIR);
 [c,r]=room();set(c+4,r,STONE);use('pick6',c+4,r,.6);ok('can mine four blocks away',at(c+4,r)===AIR);set(c+5,r,STONE);use('pick6',c+5,r,.6);ok('can not mine five blocks away',at(c+5,r)===STONE);set(c+5,r,AIR);use('stone',c+5,r,.1);ok('can not build five blocks away',at(c+5,r)===AIR);
 const hit=(k,gap)=>{[c,r]=room();P.inv=9;addMob('zombie',P.x+P.w+gap*T,(r+1)*T-KIND.zombie.h-.1);const m=mobs[0],h=m.hp;inv[0]=k?{k,n:1}:null;sel=k?0:-1;settle();aim(Math.floor((m.x+5)/T),r);P.cool=0;M.l=true;M.mode='';useHeld(1/60);M.l=false;return m.hp<h};
 ok('sword hits up close',hit('sword6',.6));ok('sword misses from 1.6 blocks',!hit('sword6',1.6));ok('hand hits up close',hit(null,.3));ok('hand misses from a block away',!hit(null,1));}
 // empty hands
 sel=3;pick(3);ok('same number again empties the hands',sel===-1);render();drawBar();pick(3);ok('the number takes it back',sel===3);pick(4);ok('another number switches',sel===4);pick(4);save();load();ok('empty hands survive saving',sel===-1,sel);sel=0;
 // the wall behind
 {newGame('normal');let wrong=0,none=0;for(let i=0;i<W*H;i++){if(wall[i]&&wall[i]<BACK)none++;if(GROUND.includes(tile[i])&&wall[i]>=BACK&&wall[i]!==BACK+tile[i]&&![OLDBRICK,ICEBRICK,SANDBRICK,FIREBRICK].includes(wall[i]-BACK))wrong++}ok('every back wall has a material',!none,none);ok('ground has its own material behind it',!wrong,wrong);
 const c=W>>1,r=surf[c]+2,i=r*W+c;tile[i]=DIRT;wall[i]=1;backWalls();breakTile(c,r);ok('digging dirt shows dirt behind',at(c,r)===AIR&&wall[i]===BACK+DIRT);use('pick6',c,r,1);ok('the wall behind can not be mined',wall[i]===BACK+DIRT);const w0=rle(wall);save();load();begin();ok('back walls survive saving',rle(wall)===w0);
 tile[i]=STONE;wall.forEach((w,j)=>{if(w)wall[j]=1});save();load();begin();ok('an older save gets back walls',wall[i]===BACK+STONE&&!wall.some(w=>w&&w<BACK))}
 // old saves: a narrow world without areas
 setSize(320);zone=null;tile.fill(STONE);surf.fill(20);for(let i=0;i<20*320;i++)tile[i]=AIR;const old={t:rle(tile),w:rle(wall),s:[...surf],inv:Array(36).fill(0),armor:'armor2',sel:0,made:{log:1},time:.2,diff:'easy',crowned:false,deaths:0,p:[800,200,90]};newGame('normal');state='title';localStorage.setItem(KEY,JSON.stringify(old));ok('an old save opens',load());begin();step(1);render();ok('old save keeps its size and gear',W===320&&armor==='armor2'&&!gear.head&&biome(5)==='green');save();ok('old save saves again',load()&&W===320);
 return res});
// dragging in the inventory with a real mouse
const chk=(n,v,x='')=>out.push((v?'ok   ':'FAIL ')+n+(v?'':' '+x));
await p.evaluate(()=>{newGame('normal');spawnT=1e9;inv=Array(36).fill(null);inv[0]={k:'stone',n:20};inv[1]={k:'helm2',n:1};inv[2]={k:'planks',n:9};held=null;armor=null;gear.head=null;toggleBag(true)});
const mid=async q=>{const r=await p.locator(q).first().boundingBox();return[r.x+r.width/2,r.y+r.height/2]},drag=async(a,z,wait=0)=>{const f=await mid(a),t=typeof z==='string'?await mid(z):z;await p.mouse.move(...f);await p.mouse.down();await p.mouse.move((f[0]+t[0])/2,(f[1]+t[1])/2);if(wait)await p.waitForTimeout(wait);await p.mouse.move(...t);await p.mouse.up()},see=()=>p.evaluate(()=>({i:inv.map(s=>s&&s.k+s.n),h:held&&held.k,head:gear.head})),S=i=>`#bag .slot[data-i="${i}"]`;
await drag(S(0),S(20));let v=await see();chk('drag moves an item to an empty place',v.i[20]==='stone20'&&!v.i[0]&&!v.h,JSON.stringify(v));
await drag(S(20),S(2));v=await see();chk('drag onto another item swaps them',v.i[2]==='stone20'&&v.i[20]==='planks9'&&!v.h,JSON.stringify(v));
await drag(S(2),[20,400]);v=await see();chk('letting go outside puts it back',v.i[2]==='stone20'&&!v.h,JSON.stringify(v));
await drag(S(2),S(2),350);v=await see();chk('letting go in the same place puts it back',v.i[2]==='stone20'&&!v.h,JSON.stringify(v));
await drag(S(1),'#bag .slot[data-w="head"]');v=await see();chk('drag onto the helmet place wears it',v.head==='helm2'&&!v.i[1]&&!v.h,JSON.stringify(v));
await drag(S(2),'#bag .slot[data-w="head"]');v=await see();chk('a stone can not be worn',v.head==='helm2'&&v.i[2]==='stone20'&&!v.h,JSON.stringify(v));
await p.locator(S(2)).click();v=await see();chk('a short click still picks up',v.h==='stone',JSON.stringify(v));await p.locator(S(9)).click();v=await see();chk('a second click puts down',v.i[9]==='stone20'&&!v.h,JSON.stringify(v));
await p.keyboard.press('Tab');await p.evaluate(()=>{sel=0});await p.keyboard.press('3');const s1=await p.evaluate(()=>sel);await p.keyboard.press('3');chk('number keys: pick, then empty hands',s1===2&&await p.evaluate(()=>sel)===-1);
const bad=out.filter(l=>l.startsWith('FAIL'));console.log(bad.join('\n'));console.log(out.length-bad.length+' of '+out.length+' checks passed');for(const e of new Set(errors))console.log('PAGE ERROR',e);await b.close();process.exit(bad.length||errors.length?1:0)})();
