import {clamp,lerp,seg,ss,eio,eo,ei,back,spring,hash,vnoise,env} from '/core/lib.js';
import {GL,W,H,project} from './gl.js';
import {BONE,SLOPE,FACE,MICRO} from './shaders.js';
import {DUR,CUT as K,HIT as X} from './timeline.js';
import * as ui from './ui.js';
const big=document.getElementById('c'),G=big.getContext('2d');const lo=document.createElement('canvas');lo.width=W;lo.height=H;const g=lo.getContext('2d',{willReadFrequently:true});
const bl=document.createElement('canvas');bl.width=W/2;bl.height=H/2;const bg=bl.getContext('2d');
const gl=new GL();const D=(...a)=>a.map(x=>'#define '+x).join('\n');
const add=(a,b)=>a.map((x,i)=>x+b[i]),mul=(a,k)=>a.map(x=>x*k),nz=v=>mul(v,1/Math.hypot(...v)),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const orb=(ta,az,el,d)=>[ta[0]+d*Math.cos(az)*Math.cos(el),ta[1]+d*Math.sin(el),ta[2]+d*Math.sin(az)*Math.cos(el)];
const tw=t=>Math.floor(t*12+1e-4)/12; // twos
let shake=[0,0];const shk=(t,a,d,m)=>{if(t<a||t>a+d)return;const k=m*(1-(t-a)/d),f=Math.floor(t*24);shake=[Math.round((hash(f)-.5)*2*k),Math.round((hash(f+50)-.5)*2*k)];};
// ---- skier ----
const SL=.25;const gnd=(x,z,s)=>{z-=s;return -SL*(z+s)+.22*Math.sin(x*.9+z*.31)*Math.sin(z*.47)+.06*Math.sin(z*1.7+x*2.1)};
function pose(o){const {root,lean=0,cr=.4,flip=0,arms=0,look=0,flail=0,t=0,yaw=0}=o;const c=cr;let P=[];
 const pel=[0,1.15-.38*c,-.06-.14*c],ch=add(pel,[0,.50-.12*c,.16+.18*c]),hd=add(ch,[0,.42,.10]);const f=(k,p)=>flail*Math.sin(t*k+p);
 P[0]=pel;P[1]=ch;P[2]=hd;P[3]=[.18,.66-.12*c,.18+.2*c];P[4]=[.16,.2,0];P[5]=[-.18,.66-.12*c,.18+.2*c];P[6]=[-.16,.2,0];
 P[3][0]+=f(9,0)*.15;P[4]=add(P[4],[f(9,.5)*.3,f(8,1)*.12,f(7,2)*.3]);P[6]=add(P[6],[f(8,2.5)*.3,f(9,3)*.12,f(8,0)*.3]);
 for(const [e,h,s]of[[7,8,1],[9,10,-1]]){P[e]=add(ch,[s*(.40+.05*arms),-.20+.28*arms+f(11,s)*.15,.08+.05*(1-arms)]);P[h]=add(ch,[s*(.46+.22*arms),-.30+.85*arms+f(12,s+1)*.2,.42-.35*arms]);}
 const L=[0,.2,0],piv=[0,.85,0];const rx=(p,a)=>[p[0],p[1]*Math.cos(a)-p[2]*Math.sin(a),p[1]*Math.sin(a)+p[2]*Math.cos(a)],rz=(p,a)=>[p[0]*Math.cos(a)-p[1]*Math.sin(a),p[0]*Math.sin(a)+p[1]*Math.cos(a),p[2]],ry=(p,a)=>[p[0]*Math.cos(a)+p[2]*Math.sin(a),p[1],-p[0]*Math.sin(a)+p[2]*Math.cos(a)];
 const F=nz([0,-SL,1]),V=nz([0,1,SL]);const B=p=>add([p[0],0,0],add(mul(V,p[1]),mul(F,p[2])));const R=(p,v)=>{let q=v?p:add(p,mul(piv,-1));q=rx(q,flip);if(!v)q=add(q,piv);q=rz(q,lean);q=ry(q,yaw);return q;};
 const J=P.map(p=>add(root,B(R(p))));J[11]=B(R([0,0,1],1));J[12]=B(R([0,1,0],1));J[13]=nz(B(R([0,-.8+1.1*arms*.6,-.55],1)));J[14]=nz(B(R([look,.05,1],1)));return J;}
const slope=(t,s)=>gl.draw(s.defs,SLOPE(s.defs),{key:[-.55,.65,.45],rim:[.7,.5,-.7],...s,t:tw(t)});
function snow(g,s,p,t,n,seed,sp=1){for(let i=0;i<n;i++){const a=(t*2.2+hash(i+seed))%1,q=[p[0]+(hash(i*3+seed)-.5)*1.3*a*sp+(p[3]||0)*a,p[1]+.7*a*sp*(.4+hash(i*7+seed))-1.0*a*a,p[2]-1.6*a*(.4+hash(i+9))];const[x,y,z]=project(s,q);if(z<.3)continue;const r=Math.max(1,Math.round((1-a)*22/z));g.fillStyle=i%3?'#fffdf0':i%2?'#ffc9b0':'#e39ac0';g.fillRect(Math.round(x),Math.round(y),r,r);}}
const fl=(c,a)=>{g.globalAlpha=a;g.fillStyle=c;g.fillRect(0,0,W,H);g.globalAlpha=1;};
const blit=()=>g.drawImage(gl.c,0,0);
// dithered wipe in the X-ray colour
const B4=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
function dither(k,c='#f2ffff'){if(k<=0)return;g.fillStyle=c;for(let y=0;y<H;y+=2)for(let x=0;x<W;x+=2)if((B4[(y/2%4)*4+x/2%4]+.5)/16<k)g.fillRect(x,y,2,2);}
// ---- shots ----
function sSlope(t){const s=-t*9,x=.55*Math.sin(t*3.1+.4),root=[x,gnd(x,0,s)+.05,0];const J=pose({root,lean:-.42*Math.cos(t*3.1+.4),cr:.55,yaw:.5*Math.cos(t*3.1+.4),t});
 const S={defs:D('SKI'),J,ro:[1.5-.5*t,-.35+.1*t,6.2-.6*t],ta:[x*.6,.42,0],fov:44,roll:.12-.1*t,U:[[s,SL,0,0],[0,.30,.12],[0]]};slope(t,S);blit();snow(g,S,[x,root[1]+.12,-.1,.8*Math.cos(t*3.1+.4)],t,46,3,1.5);
 ui.lines(g,W/2,190,t,16,'rgba(255,240,210,.55)',185);}
function sGog(t){const u=t-K.goggles,gr=ei(u/2);const S={ro:[.35-.2*u,.18,5.9-.55*u],ta:[.02,-.36,0],fov:40,roll:.05*Math.sin(u*2),key:[-.35,.55,.95],rim:[.9,.3,-.2],U:[[u>1.35?.55*eo((u-1.35)/.2):.02,.35,.17,0],[0,-.2,.2,0],[.03+.25*gr,-.12,-.02,0],[.12*Math.sin(u*1.4)+.05,.03*Math.sin(u*9),Math.sin(u*8)]]};
 gl.draw('face',FACE(''),{...S,t:tw(t)});blit();for(let i=0;i<36;i++){const a=(u*(.9+hash(i))+hash(i*5))%1;g.fillStyle=i%3?'#fffdf0':'#ffc9b0';const r=1+Math.round(a*3*hash(i+3));g.fillRect(Math.round(W*(hash(i*7)*1.5-a*.5)),Math.round(H*(a*1.1-.05)),r,r);}
 if(u>1.35){ui.lines(g,W/2,190,t,18,'rgba(255,255,255,.7)',170);shk(t,3.35,.5,3);}}
function sHit(t){const u=t-K.hit,fly=u;const s=-36-1.3*u;const rz=.75-1.3*u;const h=1.9*u-1.1*u*u,root=[0,gnd(0,0,s)+.15+h,.0+.8*u];
 const J=pose({root,cr:.3,flip:2.5*eo(u*.9),flail:1,arms:.8,t:t*1.1,lean:.35*u});const ta=[0,.75+h*.7,.75+.55*u];
 const S={defs:D('SKI','ROCKY'),J,ro:[6.6-1.6*u,.9+.4*u,2.6],ta,fov:44,roll:-.12+.1*u,key:[.6,.7,.3],rim:[-.7,.4,-.5],U:[[s,SL,rz-.2,1],[0,.12,-1.15],[0,0,1]]};slope(t,S);blit();
 const[x,y]=project(S,[.1,gnd(0,rz,s)+.35,rz-.3]);if(u<.17){ui.burst(g,x,y,95*back(u/.12),'#ffffff','#ffd23e',2);}ui.sparks(g,x,y,u,46,190,['#fffdf0','#ffc9b0','#ffffff','#8a6a97'],4,90,1);
 if(u<.05)fl('#fffdf0',1);shk(t,4,.5,9);dither(seg(u,.75,1));}
function sSnap(t){const u=t-K.snap,br=t-X.snap,cr=seg(t,5.25,6.45);const b=br<0?.42*ei(cr):0,k=br<0?0:eo(br/2.2);
 const az=1.15-.16*u,ta=[-.2,-.6,0];const s={ro:orb(ta,az,.06,15.8-.7*u+(br>0&&br<.2?-.9:0)),ta,fov:40,key:[.75,.6,.6],rim:[-.8,.2,-.4],t};
 const cw=seg(t,X.color,X.color+.85),yb=-.15+1.3*cw;
 s.U=[[.30*k,-.30*k+.18*k,0,.22*k],[-.34*k,.26*k-.12*k,.1*k,-.17*k],[br<0?(cr>.55?.012*(cr-.55)/.45:-.05):.0,b,0,0],[0],0,0,0,0,[.25+k*1.0,br<0?0:1]];s.xr=t<X.color?[1,-1,2,0]:[1,yb,2,.16];
 gl.draw('snap',BONE(D('CHIPS','BGRED','DENS')),s);blit();
 if(br<0){ // hairline cracks crawl before the break
  if(cr>.35)for(let i=0;i<4;i++){const p0=[.42-b,.05,.1];let[x,y]=project(s,[.4+ -b*.0,.18-.1*i,.2]);g.fillStyle='#fff';let n=Math.floor((cr-.35)*26);for(let j=0;j<n;j++){x+=(hash(i*31+j)-.65)*3.2*(i%2?1:.8);y+=(hash(i*17+j*3)-.5)*4;g.fillRect(Math.round(x),Math.round(y),1+(j%3==0),1);}}
 }else{const[x,y]=project(s,[0,.05,0]);if(br<.045)fl('#ffffff',1);else if(br<.09)fl('#ff3f5f',1);ui.sparks(g,x,y,br,70,230,['#fff7da','#f3cd98','#ff3f5f','#ffffff'],7,60,1.1);if(br<.5){const r=back(seg(br,.05,.25))*62;if(br>.08){ui.burst(g,W/2,y,r*1.75,'#ff3f5f','#ffd23e',3,16);if(r>40)ui.text(g,'CRACK!',W/2-ui.tw('CRACK!',3)/2,y-10,3,'w');}}
  shk(t,X.snap,.6,10);}
 if(t>=X.color&&cw<1)ui.beam(g,yb,.16);
 if(t<X.color){g.fillStyle='rgba(143,240,228,.7)';for(const[a,b,c,d]of[[14,90,14,1],[14,90,1,14],[W-28,90,14,1],[W-15,90,1,14],[14,330,14,1],[14,317,1,14],[W-28,330,14,1],[W-15,317,1,14]])g.fillRect(a,b,c,d);}}
function sScream(t){const u=t-K.scream,o=back(u/.18)*(1+.06*Math.sin(tw(t)*60));const S={ro:[.25,-.25,4.7-.35*u],ta:[0,-.32,0],fov:46,roll:-.12+.03*Math.sin(tw(t)*50),key:[-.35,.6,.9],rim:[.9,.3,-.1],U:[[o,1,.66,-.16],[-.2,-.9+.5*Math.sin(t*3),1,0],[0,0,0,1],[.18+.05*Math.sin(tw(t)*45),-.05,Math.sin(tw(t)*30)]]};
 gl.draw('face',FACE(''),{...S,t:tw(t)});blit();shk(t,9,1.3,4);
 for(const s of[-1,1])for(let i=0;i<4;i++){const a=(u*1.8+i/4)%1;const[x,y]=project(S,[s*(.72+.40*a),.22-.1*a+.5*a*a*-1,1.0]);g.fillStyle=ui.INK;g.fillRect(Math.round(x)-2,Math.round(y)-2,8,10);g.fillStyle='#63d6f6';g.fillRect(Math.round(x),Math.round(y),4,6);g.fillStyle='#fff';g.fillRect(Math.round(x),Math.round(y),2,2);}
 const k=back(seg(u,.05,.3));if(k>0){ui.burst(g,W/2,112,82*k,'#ff3f5f','#ffd23e',5,17);if(k>.7)ui.text(g,'MY LEG!',W/2-ui.tw('MY LEG!',3)/2,101,3,'w');}}
function sSurgeon(t){const u=t-K.surgeon;const bk=env(u,.62,.78,.06,.06);const S={ro:[.7-.45*u,.1,5.6-.6*u],ta:[.0,-.28,0],fov:40,key:[-.3,.7,.85],rim:[.9,.2,-.3],U:[[0,0,0,0],[-.35+.35*seg(u,.9,1.05),-.05,-.75+.25*seg(u,1.,1.2),Math.max(bk,.22)],[.62*(1-eo((u-1.0)/.4)),0,0,0],[-.18+.16*u,.04,0]]};
 gl.draw('surg',FACE(D('SURG')),{...S,t:tw(t)});blit();const k=seg(u,1.0,1.4);if(k>0&&k<1){const[x,y]=project(S,[.6-.9*k,.36-.25*k,1.1]);ui.spark(g,x,y,7,'#fff');}dither(1-u/.18,'#0a2347');}
const HID=99;
function sReduce(t){const u=t-K.reduce,cl=eio(seg(t,12.9,X.clampClose)),re=eio(seg(t,X.clampClose,X.seat))*.96+.04*back(seg(t,X.seat-.12,X.seat+.1)),k=1-re;
 const ta=[.1,-.45+.1*u,0];const s={ro:orb(ta,.62-.12*u,.30-.05*u,9.4-.55*u),ta,fov:40,roll:.10-.05*u,key:[.8,.55,.35],rim:[-.2,.5,-.9],t,
 U:[[.10*k,.42*k,.42*k,.20*k],[-.10*k,-.30*k,-.30*k,-.17*k],[.018,0,0,0],[0],0,0,0,[.95*(1-cl)+.05,0]]};gl.draw('reduce',BONE(D('WOUND','CLAMP')),s);blit();
 const a=t-X.seat;if(a>0){const[x,y]=project(s,[.4,.1,0]);ui.sparks(g,x,y,a,26,130,['#fff','#ffe08a','#8ff0e4'],3,10,.5);if(a<.3)ui.spark(g,x,y,Math.round(26*(1-a/.3)),'#fff');shk(t,X.seat,.25,4);}dither(1-u/.18,'#1a8d97');}
function screwsAt(t){const a=Array(8).fill(HID);a[0]=0;[1+3,1,5,2,6,3,7].forEach((i,n)=>{const h=X.runs[n],d=n<3?.42:.24;if(t>h-d)a[i]=2.4*(1-seg(t,h-d,h))**1.0;});return a;}
function sPlate(t){const u=t-K.plate,h=t-X.plate,d=h<0?3.4*(1-ei(seg(t,16,X.plate))):.10*Math.exp(-h*9)*Math.abs(Math.cos(h*22));const ta=[.1,-.45,0];
 const s={ro:orb(ta,-.62+.40*eio(u/2),.22,8.6-.3*u),ta,fov:40,roll:-.06+.05*u,key:[.8,.55,.35],rim:[-.2,.5,-.9],t,U:[[0,0,0,0],[0,0,0,0],[.012,0,0,0],[d]]};gl.draw('plate',BONE(D('WOUND','PLATE')),s);blit();
 if(h>0){for(let i=0;i<8;i++){const[x,y]=project(s,[.55,(i<4?1:-1)*(.8+.4*(i%4)),0]);const a=h-.1-i*.05;if(a>0&&a<.25)ui.spark(g,x,y,Math.round(9*(1-a/.25)),'#fff');}shk(t,X.plate,.3,6);const[x,y]=project(s,[.5,0,0]);ui.sparks(g,x,y,h,30,170,['#fff','#8ff0e4','#ffe08a'],9,40,.45);}}
function sDrill(t){let tip;if(t<X.drillOn)tip=lerp(2.2,.62,eo((t-18)/.25));else if(t<X.wall1)tip=lerp(.5,.2,seg(t,X.drillOn,X.wall1));else if(t<19)tip=lerp(.2,-.2,ei(seg(t,X.wall1,19)));else if(t<X.wall2)tip=lerp(-.2,-.44,seg(t,19,X.wall2));else if(t<X.drillOff-.15)tip=-.62;else tip=lerp(-.62,3.4,ei(seg(t,X.drillOff-.15,X.drillOff+.2)));
 const depth=t<X.wall2?Math.min(.6,Math.max(tip,-9)):-9;const on=t>X.drillOff+.2;const off=on?1.55*(1-seg(t,X.screwOn,X.tight-.12))*1.0:HID;const o2=t>X.tight-.12?0:off;const push=eio(seg(t,18,22.4));
 const ta=[.28-.12*push,.62,0],s={ro:[ta[0]+1.6-1.1*push,.95+.25,6.0-1.35*push],ta,fov:34,key:[.35,.8,.75],rim:[-.8,.3,.1],t};
 const U=[[0,0,0,0],[0,0,0,0],[.012,0,0,0],[0,0,0,0],[o2,HID,HID,HID],[HID,HID,HID,HID],on?[o2+.6,.8,-o2*50/6.283,1]:[tip,.8,t<X.drillOff?t*9:0,0],[0,depth]];if(t>X.tight+.12)U[6][0]=.6+4*ei(seg(t,X.tight+.12,X.tight+.45));s.U=U;
 gl.draw('drill',BONE(D('CUT','PLATE','SCREWS','TOOL')),s);blit();
 if(t>X.drillOn&&t<X.wall2+.1){const f=tw(t),[x,y]=project(s,[.42,.8,.1]);for(let i=0;i<26;i++){const a=(t*3+hash(i))%1;const vx=(hash(i*3)-.1)*70,vy=(hash(i*5)-.8)*70;g.fillStyle=i%4?'#fde8b8':'#fff';g.fillRect(Math.round(x+vx*a),Math.round(y+vy*a+70*a*a),a<.5?2:1,a<.5?2:1);}if(t<X.wall1||t>19)shake=[Math.round((hash(Math.floor(t*24))-.5)*3),0];}
 const a=t-X.tight;if(a>0){const[x,y]=project(s,[.62,.8,.1]);if(a<.3){ui.spark(g,x,y,Math.round(24*(1-a/.3)),'#fff');}ui.sparks(g,x,y,a,18,110,['#ffe05a','#fff'],5,20,.4);shk(t,X.tight,.2,4);}
 for(const[h,d]of[[X.wall1,-1],[X.wall2,-1]]){const a=t-h;if(a>0&&a<.2)shk(t,h,.2,4);}}
function sScrews(t){const u=t-K.screws,a=screwsAt(t),hold=t-X.lock;const cy=t<X.lock?lerp(-.1,-.35,u/2.5):-.45;const ta=[.1,cy,0];const e=eio(u/3.5);const s={ro:orb(ta,.75-.75*e,.12+.12*e,lerp(6.6,9.2,eio(seg(t,23.6,25.4)))),ta,fov:40,roll:.14-.14*e,key:[.8,.55,.45],rim:[-.2,.5,-.9],t,U:[[0,0,0,0],[0,0,0,0],[.008,0,0,0],[0],a.slice(0,4),a.slice(4)]};
 gl.draw('screws',BONE(D('WOUND','PLATE','SCREWS')),s);blit();
 [4,1,5,2,6,3,7].forEach((i,n)=>{const h=t-X.runs[n];if(h>=0&&h<.35){const[x,y]=project(s,[.7,(i<4?1:-1)*(.8+.4*(i%4)),0]);if(h<.2)ui.spark(g,x,y,Math.round(20*(1-h/.2)),'#fff');ui.sparks(g,x,y,h,16,120,['#ffe05a','#fff','#f5b52b'],i,30,.35);shk(t,X.runs[n],.12,3);}});
 if(hold>0){for(let i=0;i<8;i++){const[x,y]=project(s,[.7,(i<4?1:-1)*(.8+.4*(i%4)),0]);const b=hold-i*.03;if(b>0&&b<.4)ui.spark(g,x,y,Math.round(12*(1-b/.4)),i%2?'#fff':'#8ff0e4');}shk(t,X.lock,.3,5);if(hold<.05)fl('#fff',.8);}}
function sCheck(t){const u=t-K.check,z=ei(seg(t,27.35,28)),k=seg(t,X.scan,X.scanEnd),yb=-.1+1.2*k;const ta=[lerp(-.1,-.02,z),lerp(-.5,-.05,z),0];const s={ro:orb(ta,.0+1.2*eio(u/1.6),.10*(1-z),lerp(12.2,3.3,z)),ta,fov:40,key:[.8,.55,.45],rim:[-.6,.4,-.4],t,U:[[0,0,0,0],[0,0,0,0],[.012,0,0,0],[0],[0,0,0,0],[0,0,0,0]],xr:[1,-1,yb,.16]};
 gl.draw('check',BONE(D('PLATE','SCREWS','DENS')),s);blit();if(k<1)ui.beam(g,yb,.16);const c=t-26.95;if(c>0&&t<27.5){const k=back(seg(c,0,.2)),q=Math.round(k);const px=[[0,5],[1,6],[2,7],[3,8],[4,7],[5,6],[6,5],[7,4],[8,3],[9,2],[10,1]];if(q){for(const[st,cc]of[[4,ui.INK],[0,'#4fdc9a']])for(const[x,y]of px){g.fillStyle=cc;g.fillRect(200+x*3-st/2,120+y*3-st/2,5+st,8+st);}}}
 dither(seg(t,27.8,28),'#ff7a62');}
// osteoblast crew: [startX, z, phase]
const OB=[[-1.7,-.05],[-.75,.12],[.35,.1],[1.45,-.02],[2.2,.05]];
function sMicro(t){const st=t<K.soft?0:t<K.brick?1:2;const u=t-[K.clot,K.soft,K.brick][st];let s,U;
 if(st==0){s={ro:[-1.2+.45*u,.25,lerp(3.4,6.4,eo(u/1.2))],ta:[.15,-.35,-.2]};const f=k=>[eo(seg(u,.05+k*.12,.9+k*.12)),0,0,0];U=[[seg(u,.7,1.9),0,0,0],f(0),f(1),f(2)];}
 if(st==1){s={ro:[-.6+.6*u,.5-.15*u,6.4-.2*u],ta:[.15,-.35,-.2]};U=[[1,eo(u/1.7),0,0]];}
 if(st==2){const pr=.72*seg(u,.1,2.65);const e=eio(u/3);s={ro:[1.3-1.7*e,lerp(-.35,.9,e),lerp(5.0,7.0,e)],ta:[.1,lerp(-.75,-.25,e),-.2]};U=[[0,0,pr,0]];
  const cy=((pr*1.12-.09)/.82-.5)/.075*.36;OB.forEach(([x,z],i)=>{const ph=(tw(t)*2+i*.4)%1,hop=Math.sin(Math.PI*clamp(ph*1.6)),sq=ph>.62?.8*(1-(ph-.62)/.38):-.3*hop;const top=Math.min(.75,Math.max(-1.35,cy))+.45;U.push([x+.18*Math.sin(tw(t)*2.1+i*2),Math.min(top+.42*hop,1.35),z+.25,sq]);});}
 s={fov:42,key:[-.45,.75,.65],rim:[.8,.2,.1],...s,U,t};gl.draw('micro'+st,MICRO(D(['CLOT','SOFT','BRICK'][st])),s);blit();
 if(st==2){for(let i=1;i<=5;i++){const c=U[i],q=(dx,dy)=>project(s,[c[0]+dx,c[1]+dy,c[2]+.23]);const bk=Math.floor(tw(t)*6+i*5)%17==0;for(const d of[-.095,.095]){const[x,y]=q(d,-.02);g.fillStyle=ui.INK;g.fillRect(Math.round(x)-1,Math.round(y)-(bk?0:2),3,bk?1:5);if(!bk){g.fillStyle='#fff';g.fillRect(Math.round(x),Math.round(y)-2,1,2);}}const[x,y]=q(0,-.10);g.fillStyle=ui.INK;g.fillRect(Math.round(x)-2,Math.round(y),4,1);g.fillRect(Math.round(x)-1,Math.round(y)+1,2,1);
   for(const d of[-.17,.17]){const[a,b]=q(d,-.09);g.fillStyle='#ff9ab0';g.fillRect(Math.round(a)-1,Math.round(b),3,2);}
   const ph=(tw(t)*2+(i-1)*.4)%1;if(ph>.62&&ph<.85)ui.sparks(g,...project(s,[c[0],c[1]-.35,c[2]+.2]).slice(0,2),(ph-.62)*1.2,9,90,['#fff7da','#ffe05a'],i,30,.5);}}
 for(let i=0;i<14;i++){const y=(hash(i*3)*H-u*12*(1+hash(i)))%H;g.fillStyle='rgba(255,180,160,.55)';const r=1+i%2;g.fillRect(Math.round(hash(i*7)*W+4*Math.sin(t+i)),Math.round((y+H)%H),r,r);}
 dither(1-u/.16,['#ff7a62','#efbdd3','#fde8b8'][st]);dither(seg(t,35.35,35.5),'#fff7da');}
function sCarve(t){const u=t-K.carve,e=eio(u/2.5),cb=1-.92*eio(seg(u,.25,2.2));const ta=[lerp(0,-.15,e),lerp(-.1,-.5,e),0];const az=1.9-1.25*e;const cl=[0,1,2].map(i=>{const a=1.5+i*1.15+u*1.7,r=.52+.34*cb;const y=.75*Math.sin(u*2.2+i*2.1);const ex=seg(u,1.9+i*.1,2.35+i*.1);return[-Math.abs(Math.sin(a*.8+i))*r-.08-ex*3,y+ex*1.5,Math.cos(a)*r*.9+.15+ex,0];});
 const s={ro:orb(ta,az,.06,lerp(4.6,12.4,e)),ta,fov:40,key:[.55,.6,.75],rim:[-.8,.3,-.4],t,U:[[0,0,0,0],[0,0,0,0],[lerp(.0,-.08,seg(u,0,.6)),0,cb,1],[0],[0,0,0,0],[0,0,0,0],0,0,0,...cl,[.5+.5*Math.sin(u*7.5-1.2)]]};gl.draw('carve',BONE(D('PLATE','SCREWS','CLASTS','BGDAWN','NOSH')),s);blit();
 cl.forEach((c,i)=>{const q=(dx,dy)=>project(s,[c[0]+dx*Math.sin(az)-0,c[1]+dy,c[2]-dx*Math.cos(az)]);const[x,y,z,k]=q(0,.02),r=Math.max(1,k*.05);{const ax=project(s,[0,c[1],0]);if(z>ax[2]-.02&&Math.abs(x-ax[0])<(.4+.36*cb)*k)return;}const ch=Math.floor(tw(t)*8+i)%2;g.fillStyle='#fff';for(const d of[-1,1]){g.fillRect(Math.round(x+d*r*2-r),Math.round(y-r*2),Math.ceil(r*2),Math.ceil(r*2));}g.fillStyle=ui.INK;for(const d of[-1,1])g.fillRect(Math.round(x+d*r*2-r*.4),Math.round(y-r*1.4),Math.ceil(r),Math.ceil(r));g.fillRect(Math.round(x-r*1.6),Math.round(y+r*.8),Math.ceil(r*3.2),Math.ceil(r*(ch?1.6:.5)));
  if(u<2)for(let j=0;j<4;j++){const a=(u*3+j/4+i*.2)%1;g.fillStyle='#fde8b8';g.fillRect(Math.round(x+(hash(j+i*4)-.5)*50*a),Math.round(y+30*a*a+4),a<.5?2:1,a<.5?2:1);}});
 dither(1-u/.16,'#fff7da');if(u>2.0)for(let i=0;i<7;i++){const a=u-2-i*.05;if(a>0&&a<.4){const[x,y]=project(s,[.3-.5*hash(i),2.4-i*.75,.4]);ui.spark(g,x,y,Math.round(9*Math.sin(a/.4*3.1)),'#fff');}}}
const length3=a=>Math.hypot(...a);
function sAgain(t){const u=t-K.again;let q=u; // film time -> action time, frozen at the apex under the beam
 const a=X.apex-38,b=X.xray[1]-38;const f=x=>x<a?x:x<b?a+(x-a)*.10:a+(b-a)*.10+(x-b);q=f(u);const T0=.95,s=-20-q*7;const rock=(1.62-q)*7;
 const air=clamp((q-T0)/1.15),up=air>0&&air<1?4*air*(1-air)*1.55:0;const cr=q<T0?.35+.5*ss((q-.3)/.6)*(1-ss((q-T0+.06)/.08)):lerp(.25,.75,seg(air,.7,1))+(air>=1?.2*Math.exp(-(q-T0-1.15)*6):0);
 const root=[0,gnd(0,0,s)+up,0];const arms=q<T0?0:air>=1?1.15*back(seg(t,41.42,41.7)):clamp(Math.sin(Math.PI*clamp(air))*1.4);const J=pose({root,cr,arms,flip:-.18*Math.sin(Math.PI*air),lean:.10*Math.sin(Math.PI*air),yaw:.35*Math.sin(Math.PI*air),t:t});
 const z=eio(seg(t,X.apex-.15,X.apex+.5))*(1-eio(seg(t,X.xray[1]+.0,X.xray[1]+.5)));const ta=[0,lerp(.30+up*.62,root[1]+.72,z),lerp(.1,.32,z)];
 const xb=t<X.apex?-1:lerp(-.05,1.05,seg(t,X.apex,X.apex+.35)),xt=lerp(-.05,1.1,seg(t,X.xray[1]-.35,X.xray[1]));
 const S={defs:D('SKI','DENS'),J,ro:[lerp(7.3,3.35,z),lerp(.55,ta[1]+.1,z),lerp(2.5,1.4,z)],ta,fov:46,roll:lerp(-.14,.06,q/2),key:[.6,.65,.45],rim:[-.7,.4,-.5],U:[[s,SL,rock,1],[0,.12,-1.2],[0,0,1]],xr:[t>X.apex&&t<X.xray[1]?1:0,xt,xb,.16]};
 slope(t,S);blit();if(up<=0)snow(g,S,[0,root[1]+.12,-.3,.4],t,34,8,1.3);if(air>=1){const h=q-T0-1.15;const[x,y]=project(S,[0,root[1]+.1,.2]);ui.sparks(g,x,y,h,50,170,['#fffdf0','#ffc9b0','#fff'],6,70,.8);shk(t,X.land,.25,4);}
 if(t>X.apex&&t<X.xray[1]){if(xb<1)ui.beam(g,xb,.16);if(xt>-.04)ui.beam(g,xt,.16);if(z>.8){const k=seg(t,X.apex+.45,X.apex+.6);const L=J;const p=mul(add(add(J[0],mul(nz(cross(J[12],J[11])),.13)),J[3]),.5);const[x,y]=project(S,p);const r=Math.round(lerp(60,30,eo(k)));g.fillStyle='#ffe05a';for(const[a,b]of[[-1,-1],[1,-1],[-1,1],[1,1]]){g.fillRect(Math.round(x+a*r)-(a>0?9:0),Math.round(y+b*r),10,2);g.fillRect(Math.round(x+a*r)-(a>0?1:0),Math.round(y+b*r)-(b>0?8:0),2,10);}}}
 dither(1-u/.16,'#ffd0a0');}
const SH=[['slope',sSlope],['goggles',sGog],['hit',sHit],['snap',sSnap],['scream',sScream],['surgeon',sSurgeon],['reduce',sReduce],['plate',sPlate],['drill',sDrill],['screws',sScrews],['check',sCheck],['clot',sMicro],['carve',sCarve],['again',sAgain]];
function hud(t){let pct=1,snap=0,sc=0,pl=0;if(t>=X.snap){snap=back(seg(t,X.snap,X.snap+.2))||.01;pct=lerp(1,.06,eo((t-X.snap)/.6));}
 if(t>=X.seat){snap=1-eo((t-X.seat)/.12);if(snap<.02)snap=0;pct=.10+.05*eo((t-X.seat)/.4);}if(t>=X.plate)pl=1;if(t>=X.tight)sc=1;if(t>=X.runs[0])sc=1+X.runs.filter(h=>t>=h).length;if(t>=X.tight)pct=.15+.02*sc;
 if(t>=K.clot)pct=lerp(.31,.42,seg(t,28,30.5));if(t>=K.soft)pct=lerp(.42,.55,seg(t,30.5,32.4));if(t>=K.brick)pct=lerp(.55,.88,seg(t,32.6,35.3));if(t>=K.carve)pct=lerp(.88,1,seg(t,35.7,37.8));ui.gauge(g,t,pct,snap,sc,pl);}
window.render=t=>{if(location.search.includes('textonly'))return;t=Math.min(t,DUR-1e-3);shake=[0,0];g.globalAlpha=1;let i=SH.length-1;while(t<K[SH[i][0]]-1e-6)i--;SH[i][1](t);
 if(shake[0]||shake[1]){const c=document.createElement('canvas');c.width=W;c.height=H;c.getContext('2d').drawImage(lo,0,0);g.drawImage(c,shake[0],shake[1],W,H);}
 if(!window.CLEAN){hud(t);ui.chip(g,t);ui.captions(g,t);}
 G.imageSmoothingEnabled=false;G.globalCompositeOperation='source-over';G.globalAlpha=1;G.drawImage(lo,0,0,1080,1920);
 // light is analogue: only the brightest pixels bleed, softly, over the hard grid
 bg.filter='brightness(.62) contrast(3.2)';bg.drawImage(lo,0,0,W/2,H/2);bg.filter='none';G.imageSmoothingEnabled=true;G.imageSmoothingQuality='high';G.globalCompositeOperation='screen';G.globalAlpha=.20;G.filter='blur(18px)';G.drawImage(bl,0,0,1080,1920);G.filter='none';G.globalAlpha=1;G.globalCompositeOperation='source-over';};
window.DUR=DUR;window.TEXTS=ui.TEXTS;window.READY=true;
