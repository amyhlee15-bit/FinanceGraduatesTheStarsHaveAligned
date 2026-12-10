"""Pixel-art launch and landing scenes.

launch_html(pick) : both astronauts wait at the rocket; the chosen one walks aboard and lifts off.
landing_html(pick, county, state): the ship descends, the astronaut steps out and plants a flag,
and a banner welcomes them to the county and state.
All artwork is original and drawn by this code.
"""
import json

TEMPLATE = r"""
<div id="pg" style="position:relative;width:100%;aspect-ratio:170/110;overflow:hidden;border:4px solid #1a1340;font-family:'Press Start 2P',monospace">
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap" rel="stylesheet">
<canvas id="cv" width="170" height="110" style="position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated"></canvas>
<div id="cd" style="position:absolute;top:30%;left:0;right:0;text-align:center;font-size:42px;color:#fff2b0"></div>
<div id="msg" style="position:absolute;top:38%;left:0;right:0;text-align:center;font-size:14px;color:#f5e6c8;line-height:2"></div>
</div>
<script>
const PICK=__PICK__;
function sfx(k){try{const V=window.parent.__voyage;if(V)V.sfx(k)}catch(e){}}
const W=170,H=110,HZ=88;
function rng(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const R=rng(7);const bay=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]];
const sky=['#150f38','#1d1548','#261a58','#33206a','#46287a','#5e2f86','#7b388c','#9a428f','#bb4f8b','#d9607f','#ec7a74','#f6996c','#fbb873','#fdd08a'];
const bg=document.createElement('canvas');bg.width=W;bg.height=H;const b=bg.getContext('2d');
function px(c,x,y,col){c.fillStyle=col;c.fillRect(x,y,1,1)}
for(let y=0;y<H;y++)for(let x=0;x<W;x++){const t=Math.min(y,HZ)/HZ*(sky.length-1);const i=Math.floor(t),f=t-i;px(b,x,y,sky[Math.min(i+(bay[y%4][x%4]/16<f?1:0),sky.length-1)])}
function streak(y0,sl,th,c1,c2,x0,x1){for(let x=x0;x<x1;x+=2){const yc=y0+sl*x+2*Math.sin(x*.12);const t=th+Math.floor(R()*3)-1;for(let y=Math.round(yc-t/2);y<yc+t/2;y++)for(let k=0;k<2;k++){const e=(y<yc-t/2+1.5||y>yc+t/2-1.5);px(b,x+k,y,e&&((x+k+y)%2)?c2:c1)}}}
streak(18,-.06,5,'#3b2c7c','#2a1f62',0,120);streak(30,-.1,4,'#4a3590','#33206a',20,170);streak(46,-.18,7,'#8f3f8f','#6b3388',60,170);streak(62,-.3,9,'#e0707c','#bb4f8b',90,170);streak(74,-.05,4,'#f6996c','#ec7a74',0,70);
for(let i=0;i<70;i++){px(b,Math.floor(R()*W),Math.floor(R()*68),['#fff4d6','#ffd9f0','#cfe9ff'][i%3])}
function orb(cx,cy,r,c){for(let y=-r-3;y<=r+3;y++)for(let x=-r-3;x<=r+3;x++){const d=Math.hypot(x,y);if(d<=r*.45)px(b,cx+x,cy+y,'#fffbe8');else if(d<=r*.75)px(b,cx+x,cy+y,c[0]);else if(d<=r)px(b,cx+x,cy+y,c[1]);else if(d<=r+3&&(x+y)%2==0)px(b,cx+x,cy+y,c[2])}}
orb(70,24,6,['#e8fff6','#7fe0d0','#3fb8af']);orb(22,32,4,['#ffd27a','#ff8a4c','#c8553d']);orb(110,12,3,['#ffd9f0','#ff7fb5','#bb4f8b']);orb(12,64,2,['#ffd9f0','#ff7fb5','#bb4f8b']);orb(138,46,2,['#fff2b0','#f2b544','#c97b2a']);
function comet(x,y,len,cols){for(let i=0;i<len;i++){const c=cols[Math.min(cols.length-1,Math.floor(i/len*cols.length))];if(i<len*.4||i%2==0)px(b,x+i,y-Math.round(i*.45),c)}}
comet(118,66,20,['#fff7c2','#c8f06a','#7fbf4c','#4a7a3c']);comet(158,24,16,['#ffffff','#9fd8ff','#5f7fd0']);comet(40,56,10,['#ffd9f0','#ff7fb5','#a0408a']);comet(96,36,12,['#ffd0b0','#ff7f5c','#a0405a']);
let h=80;for(let x=0;x<W;x++){if(x%2==0)h+=Math.floor(R()*5)-2;h=Math.max(76,Math.min(86,h));for(let y=h;y<H;y++)px(b,x,y,(y==h&&x%3==0)?'#b17ab8':'#8a5f9e')}
h=86;for(let x=0;x<W;x++){if(x%2==0)h+=Math.floor(R()*3)-1;h=Math.max(83,Math.min(89,h));for(let y=h;y<H;y++)px(b,x,y,'#5a3f7e')}
for(let y=91;y<H;y++)for(let x=30;x<140;x++)px(b,x,y,(y%3==0)?'#f6996c':((x+y)%4==0?'#fbb873':'#9a428f'));
const near=[];for(let x=0;x<W;x++){let e=0;if(x<44)e=(44-x)*1.1;if(x>126)e=(x-126)*1.2;if(x>150&&x<162)e+=14-Math.abs(x-156)*1.6;near[x]=Math.round(H-6-e+(R()*3|0))}
for(let x=0;x<W;x++)for(let y=near[x];y<H;y++)px(b,x,y,(y==near[x]||y==near[x]+1)&&x%2?'#3d2b66':'#1c1436');
const PY=97;for(let x=48;x<124;x++){px(b,x,PY,'#8a8aa0');px(b,x,PY+1,'#5c5c75');px(b,x,PY+2,'#3a3a52')}
for(let x=52;x<124;x+=10)for(let y=PY+3;y<H;y++)px(b,x,y,'#3a3a52');
for(let x=50;x<124;x+=6)px(b,x,PY,(x/6)%2?'#f2b544':'#ef7f73');
const AST={nova:["..WWWWWW..",".WHHHHHHW.","WHSSSSSSHW","WSSESSESSW","WSSSSSSSSW","WSSSMMSSSW",".WSSSSSSW.","..WWWWWW..",".OWWWWWWO.","OOWWCCWWOO",".WWWWWWWW."],luna:["..WWWWWW..",".WHHHHHHW.","WHHSSSSHHW","WHSESSESHW","WHSSSSSSHW","WHSSMMSSHW",".WHSSSSHW.","..WWWWWW..",".OWWWWWWO.","OOWWCCWWOO",".WWWWWWWW."]};
const LEGS=[[".WW....WW.",".OO....OO."],["..WW..WW..","..OO..OO.."]];
const PAL={nova:{W:'#f2efe6',H:'#3b2a1a',S:'#d9a27a',E:'#1a1340',M:'#b4503c',O:'#ef7f73',C:'#3fb8af'},luna:{W:'#f2efe6',H:'#7a3e2a',S:'#c98b63',E:'#1a1340',M:'#b4503c',O:'#3fb8af',C:'#ef7f73'}};
const SHIP=[".......R.......","......RRR......",".....RRRRR.....","....RWWWWWR....","....WWWWWWW....","...WWWTTTWWW...","...WWTTTTTWW...","...WWTTTTTWW...","...WWWTTTWWW...","...WWWWWWWWW...","...WWWWWWWWW...","...WRRRRRRRW...","...WWWWWWWWW...","...WWWWWWWWW...","...WWWDDDWWW...","..RWWWDDDWWWR..",".RRWWWDDDWWWRR.","RRRWWWDDDWWWRRR","RRR.WWWWWWW.RRR","RR...GGGGG...RR","R.....GGG.....R"];
const SP={R:'#ef7f73',W:'#f2efe6',T:'#3fb8af',G:'#8a8aa0'};
function spr(c,rows,pal,ox,oy){rows.forEach((r,y)=>[...r].forEach((ch,x)=>{if(ch!='.'&&pal[ch]){c.fillStyle=pal[ch];c.fillRect(ox+x,oy+y,1,1)}}))}
const cv=document.getElementById('cv'),c=cv.getContext('2d');
const SX=78,SY0=PY-SHIP.length;let sy=SY0,vy=0;
let pos={nova:58,luna:102};
let state='idle',f=0,t0=0,alpha=1,door=true,smoke=[],shake=0;
const tw=[];for(let i=0;i<14;i++)tw.push([Math.floor(R()*W),Math.floor(R()*60)]);
const cd=document.getElementById('cd'),msg=document.getElementById('msg');
function drawAst(k){const x=Math.round(pos[k]),walking=(state=='walk'&&k==PICK);const legs=LEGS[walking?(Math.floor(f/6)%2):0];const rows=AST[k].concat(legs);if(k==PICK&&state=='enter'){c.globalAlpha=alpha}spr(c,rows,PAL[k],x,PY-13);c.globalAlpha=1;
 if(state=='idle'&&!PICK){const ay=PY-17+(Math.floor(f/15)%2);c.fillStyle='#fcd38a';c.fillRect(x+3,ay,4,1);c.fillRect(x+4,ay+1,2,1)}}
function draw(){f++;const sh=shake?((f%2)?1:-1):0;c.setTransform(1,0,0,1,sh,0);c.drawImage(bg,0,0);
tw.forEach(([x,y],i)=>{if((f/12+i)%4<1){c.fillStyle='#fff';c.fillRect(x-1,y,3,1);c.fillRect(x,y-1,1,3)}});
const dpal=Object.assign({},SP,{D:door?'#1a1340':'#f2efe6'});
if(state=='idle'&&PICK&&f>40){state='walk'}
if(state=='walk'){if(f%12==0)sfx('step');const d=SX+3-pos[PICK];if(Math.abs(d)<.6){state='enter';t0=f}else pos[PICK]+=Math.sign(d)*.35}
if(state=='enter'){alpha=Math.max(0,1-(f-t0)/30);if(alpha==0){state='close';door=false;t0=f;sfx('door')}}
if(state=='close'&&f-t0>20){state='count';t0=f}
if(state=='count'){const n=3-Math.floor((f-t0)/45);if((f-t0)%45==0&&n>0)sfx('beep');cd.textContent=n>0?n:'';if(n<=0){state='fly';shake=1;cd.textContent='';sfx('go');sfx('launch')}}
if(state=='fly'){vy+=.025;sy-=vy;for(let i=0;i<3;i++)smoke.push({x:SX+5+R()*5,y:Math.min(sy+SHIP.length+3,PY),vx:(R()-.5)*1.6,vy:-R()*.3,l:40+R()*30});if(sy<SY0-20)shake=0;if(sy<-40){state='done';msg.innerHTML='LIFTOFF!<br>SCROLL DOWN TO BEGIN YOUR VOYAGE'}}
smoke=smoke.filter(p=>p.l>0);smoke.forEach(p=>{p.x+=p.vx;p.y+=p.vy;p.l--;c.fillStyle=p.l>40?'#fdd08a':(p.l>20?'#d8c8d8':'#a89ab8');c.fillRect(Math.round(p.x),Math.round(p.y),2,2)});
['nova','luna'].forEach(k=>{if(!(k==PICK&&['close','count','fly','done'].includes(state)))drawAst(k)});
if(state=='fly'){const fl=['#fff2b0','#f2b544','#ef7f73'];for(let i=0;i<4+(f%3);i++){c.fillStyle=fl[Math.min(2,i>>1)];c.fillRect(SX+6+(i%2),sy+SHIP.length+i,3-(i%2),1)}}
spr(c,SHIP,dpal,SX,Math.round(sy));c.setTransform(1,0,0,1,0,0);if(state!='done'||smoke.length)requestAnimationFrame(draw)}
draw();
</script>
"""

LANDING = r"""
<div id="pg" style="position:relative;width:100%;aspect-ratio:170/110;overflow:hidden;border:4px solid #1a1340;font-family:'Press Start 2P',monospace">
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap" rel="stylesheet">
<canvas id="cv" width="170" height="110" style="position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated"></canvas>
<div id="cd" style="position:absolute;top:30%;left:0;right:0;text-align:center;font-size:42px;color:#fff2b0"></div>
<div id="msg" style="position:absolute;top:38%;left:0;right:0;text-align:center;font-size:14px;color:#f5e6c8;line-height:2"></div>
</div>
<script>
const PICK=__PICK__;
function sfx(k){try{const V=window.parent.__voyage;if(V)V.sfx(k)}catch(e){}}
const W=170,H=110,HZ=88;
function rng(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const R=rng(7);const bay=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]];
const sky=['#150f38','#1d1548','#261a58','#33206a','#46287a','#5e2f86','#7b388c','#9a428f','#bb4f8b','#d9607f','#ec7a74','#f6996c','#fbb873','#fdd08a'];
const bg=document.createElement('canvas');bg.width=W;bg.height=H;const b=bg.getContext('2d');
function px(c,x,y,col){c.fillStyle=col;c.fillRect(x,y,1,1)}
for(let y=0;y<H;y++)for(let x=0;x<W;x++){const t=Math.min(y,HZ)/HZ*(sky.length-1);const i=Math.floor(t),f=t-i;px(b,x,y,sky[Math.min(i+(bay[y%4][x%4]/16<f?1:0),sky.length-1)])}
function streak(y0,sl,th,c1,c2,x0,x1){for(let x=x0;x<x1;x+=2){const yc=y0+sl*x+2*Math.sin(x*.12);const t=th+Math.floor(R()*3)-1;for(let y=Math.round(yc-t/2);y<yc+t/2;y++)for(let k=0;k<2;k++){const e=(y<yc-t/2+1.5||y>yc+t/2-1.5);px(b,x+k,y,e&&((x+k+y)%2)?c2:c1)}}}
streak(18,-.06,5,'#3b2c7c','#2a1f62',0,120);streak(30,-.1,4,'#4a3590','#33206a',20,170);streak(46,-.18,7,'#8f3f8f','#6b3388',60,170);streak(62,-.3,9,'#e0707c','#bb4f8b',90,170);streak(74,-.05,4,'#f6996c','#ec7a74',0,70);
for(let i=0;i<70;i++){px(b,Math.floor(R()*W),Math.floor(R()*68),['#fff4d6','#ffd9f0','#cfe9ff'][i%3])}
function orb(cx,cy,r,c){for(let y=-r-3;y<=r+3;y++)for(let x=-r-3;x<=r+3;x++){const d=Math.hypot(x,y);if(d<=r*.45)px(b,cx+x,cy+y,'#fffbe8');else if(d<=r*.75)px(b,cx+x,cy+y,c[0]);else if(d<=r)px(b,cx+x,cy+y,c[1]);else if(d<=r+3&&(x+y)%2==0)px(b,cx+x,cy+y,c[2])}}
orb(70,24,6,['#e8fff6','#7fe0d0','#3fb8af']);orb(22,32,4,['#ffd27a','#ff8a4c','#c8553d']);orb(110,12,3,['#ffd9f0','#ff7fb5','#bb4f8b']);orb(12,64,2,['#ffd9f0','#ff7fb5','#bb4f8b']);orb(138,46,2,['#fff2b0','#f2b544','#c97b2a']);
function comet(x,y,len,cols){for(let i=0;i<len;i++){const c=cols[Math.min(cols.length-1,Math.floor(i/len*cols.length))];if(i<len*.4||i%2==0)px(b,x+i,y-Math.round(i*.45),c)}}
comet(118,66,20,['#fff7c2','#c8f06a','#7fbf4c','#4a7a3c']);comet(158,24,16,['#ffffff','#9fd8ff','#5f7fd0']);comet(40,56,10,['#ffd9f0','#ff7fb5','#a0408a']);comet(96,36,12,['#ffd0b0','#ff7f5c','#a0405a']);
let h=80;for(let x=0;x<W;x++){if(x%2==0)h+=Math.floor(R()*5)-2;h=Math.max(76,Math.min(86,h));for(let y=h;y<H;y++)px(b,x,y,(y==h&&x%3==0)?'#b17ab8':'#8a5f9e')}
h=86;for(let x=0;x<W;x++){if(x%2==0)h+=Math.floor(R()*3)-1;h=Math.max(83,Math.min(89,h));for(let y=h;y<H;y++)px(b,x,y,'#5a3f7e')}
for(let y=91;y<H;y++)for(let x=30;x<140;x++)px(b,x,y,(y%3==0)?'#f6996c':((x+y)%4==0?'#fbb873':'#9a428f'));
const near=[];for(let x=0;x<W;x++){let e=0;if(x<44)e=(44-x)*1.1;if(x>126)e=(x-126)*1.2;if(x>150&&x<162)e+=14-Math.abs(x-156)*1.6;near[x]=Math.round(H-6-e+(R()*3|0))}
for(let x=0;x<W;x++)for(let y=near[x];y<H;y++)px(b,x,y,(y==near[x]||y==near[x]+1)&&x%2?'#3d2b66':'#1c1436');
const PY=97;for(let x=48;x<124;x++){px(b,x,PY,'#8a8aa0');px(b,x,PY+1,'#5c5c75');px(b,x,PY+2,'#3a3a52')}
for(let x=52;x<124;x+=10)for(let y=PY+3;y<H;y++)px(b,x,y,'#3a3a52');
for(let x=50;x<124;x+=6)px(b,x,PY,(x/6)%2?'#f2b544':'#ef7f73');
const AST={nova:["..WWWWWW..",".WHHHHHHW.","WHSSSSSSHW","WSSESSESSW","WSSSSSSSSW","WSSSMMSSSW",".WSSSSSSW.","..WWWWWW..",".OWWWWWWO.","OOWWCCWWOO",".WWWWWWWW."],luna:["..WWWWWW..",".WHHHHHHW.","WHHSSSSHHW","WHSESSESHW","WHSSSSSSHW","WHSSMMSSHW",".WHSSSSHW.","..WWWWWW..",".OWWWWWWO.","OOWWCCWWOO",".WWWWWWWW."]};
const LEGS=[[".WW....WW.",".OO....OO."],["..WW..WW..","..OO..OO.."]];
const PAL={nova:{W:'#f2efe6',H:'#3b2a1a',S:'#d9a27a',E:'#1a1340',M:'#b4503c',O:'#ef7f73',C:'#3fb8af'},luna:{W:'#f2efe6',H:'#7a3e2a',S:'#c98b63',E:'#1a1340',M:'#b4503c',O:'#3fb8af',C:'#ef7f73'}};
const SHIP=[".......R.......","......RRR......",".....RRRRR.....","....RWWWWWR....","....WWWWWWW....","...WWWTTTWWW...","...WWTTTTTWW...","...WWTTTTTWW...","...WWWTTTWWW...","...WWWWWWWWW...","...WWWWWWWWW...","...WRRRRRRRW...","...WWWWWWWWW...","...WWWWWWWWW...","...WWWDDDWWW...","..RWWWDDDWWWR..",".RRWWWDDDWWWRR.","RRRWWWDDDWWWRRR","RRR.WWWWWWW.RRR","RR...GGGGG...RR","R.....GGG.....R"];
const SP={R:'#ef7f73',W:'#f2efe6',T:'#3fb8af',G:'#8a8aa0'};
function spr(c,rows,pal,ox,oy){rows.forEach((r,y)=>[...r].forEach((ch,x)=>{if(ch!='.'&&pal[ch]){c.fillStyle=pal[ch];c.fillRect(ox+x,oy+y,1,1)}}))}
const cv=document.getElementById('cv'),c=cv.getContext('2d');
const DEST=__DEST__;
const SX=78,SYF=PY-SHIP.length;let sy=-30,vy=2.2;
let state='descend',f=0,t0=0,alpha=0,door=false,smoke=[],shake=0,ax=SX+3,flagH=0;
const tw=[];for(let i=0;i<14;i++)tw.push([Math.floor(R()*W),Math.floor(R()*60)]);
const msg=document.getElementById('msg');
const P=PICK||'nova';
sfx('thrust');
function draw(){f++;const sh=shake?((f%2)?1:-1):0;c.setTransform(1,0,0,1,sh,0);c.drawImage(bg,0,0);
tw.forEach(([x,y],i)=>{if((f/12+i)%4<1){c.fillStyle='#fff';c.fillRect(x-1,y,3,1);c.fillRect(x,y-1,1,3)}});
if(state=='descend'){vy=Math.max(.25,vy*.985);sy+=vy;if(f%40==0)sfx('thrust');
  const fl=['#fff2b0','#f2b544','#ef7f73'];for(let i=0;i<4+(f%3);i++){c.fillStyle=fl[Math.min(2,i>>1)];c.fillRect(SX+6+(i%2),sy+SHIP.length+i,3-(i%2),1)}
  if(sy>=SYF){sy=SYF;state='touch';t0=f;shake=1;sfx('thud');for(let i=0;i<40;i++)smoke.push({x:SX+7+(R()-.5)*6,y:PY-1,vx:(R()-.5)*2.4,vy:-R()*.35,l:30+R()*30})}}
if(state=='touch'&&f-t0>25){shake=0;state='open';t0=f;door=true;sfx('door')}
if(state=='open'){alpha=Math.min(1,(f-t0)/30);if(alpha==1){state='walk';t0=f}}
if(state=='walk'){if(f%12==0)sfx('step');ax+=.3;if(ax>=SX+22){state='flag';t0=f}}
if(state=='flag'){flagH=Math.min(12,(f-t0)/4);if(flagH>=12){state='done';sfx('land');msg.innerHTML="<span style='display:inline-block;background:rgba(21,15,56,.8);border:3px solid #fcc47a;padding:10px 14px'>WELCOME TO<br>"+DEST.county.toUpperCase()+'<br>'+DEST.state.toUpperCase()+'</span>';msg.style.display='block'}}
smoke=smoke.filter(p=>p.l>0);smoke.forEach(p=>{p.x+=p.vx;p.y+=p.vy;p.l--;c.fillStyle=p.l>40?'#fdd08a':(p.l>20?'#d8c8d8':'#a89ab8');c.fillRect(Math.round(p.x),Math.round(p.y),2,2)});
const dpal=Object.assign({},SP,{D:door?'#1a1340':'#f2efe6'});
spr(c,SHIP,dpal,SX,Math.round(sy));
if(state=='flag'||state=='done'){const fx=SX+33;c.fillStyle='#d8d8e8';c.fillRect(fx,PY-Math.round(flagH)-1,1,Math.round(flagH)+1);
  if(flagH>=4){const top=PY-Math.round(flagH)-1;c.fillStyle=PAL[P].O;c.fillRect(fx+1,top,6,4);c.fillStyle='#fff2b0';c.fillRect(fx+3,top+1,2,2);}}
if(['open','walk','flag','done'].includes(state)){const walking=state=='walk';const legs=LEGS[walking?(Math.floor(f/6)%2):0];c.globalAlpha=alpha;spr(c,AST[P].concat(legs),PAL[P],Math.round(ax),PY-13);c.globalAlpha=1}
c.setTransform(1,0,0,1,0,0);requestAnimationFrame(draw)}
draw();
</script>
"""


def launch_html(pick=None):
    val = "null" if pick is None else f"'{pick}'"
    return TEMPLATE.replace("__PICK__", val)


def landing_html(pick, county, state):
    dest = json.dumps({"county": county, "state": state}).replace("</", "<\\/")
    return LANDING.replace("__PICK__", f"'{pick or 'nova'}'").replace("__DEST__", dest)
