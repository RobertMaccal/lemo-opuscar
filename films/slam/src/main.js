import {clamp,lerp,seg,ss,eio,eo,ei,back,hash,env} from '/core/lib.js';
import {GL,W,H,project} from './gl.js';
import {DOOR,WIDE,FACE,OP,WELL,SHOW} from './shaders.js';
import {DUR,CUT as K,HIT as X,B} from './timeline.js';
import * as ui from './ui.js';
const big=document.getElementById('c'),G=big.getContext('2d');const lo=document.createElement('canvas');lo.width=W;lo.height=H;const g=lo.getContext('2d',{willReadFrequently:true});
const bl=document.createElement('canvas');bl.width=W/2;bl.height=H/2;const bg=bl.getContext('2d');
const gl=new GL();const D=(...a)=>a.map(x=>'#define '+x).join('\n');
const add=(...v)=>v[0].map((_,i)=>v.reduce((a,b)=>a+b[i],0)),mul=(a,k)=>a.map(x=>x*k),nz=v=>mul(v,1/Math.hypot(...v)),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],mix=(a,b,k)=>a.map((x,i)=>lerp(x,b[i],k));
const orb=(ta,az,el,d)=>[ta[0]+d*Math.cos(az)*Math.cos(el),ta[1]+d*Math.sin(el),ta[2]+d*Math.sin(az)*Math.cos(el)];
const tw=t=>Math.floor(t*12+1e-4)/12;
let shake=[0,0];const shk=(t,a,d,m)=>{if(t<a||t>a+d)return;const k=m*(1-(t-a)/d),f=Math.floor(t*24);shake=[Math.round((hash(f)-.5)*2*k),Math.round((hash(f+50)-.5)*2*k)];};
const fl=(c,a=1)=>{g.globalAlpha=a;g.fillStyle=c;g.fillRect(0,0,W,H);g.globalAlpha=1;};
const blit=()=>g.drawImage(gl.c,0,0);
const B4=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
function dither(k,c='#f2ffff'){if(k<=0)return;g.fillStyle=c;for(let y=0;y<H;y+=2)for(let x=0;x<W;x+=2)if((B4[(y/2%4)*4+x/2%4]+.5)/16<k)g.fillRect(x,y,2,2);}
// ---- hand poses ----
const LEN=[[.78,.48,.36],[.86,.54,.38],[.80,.50,.37],[.62,.38,.33]],MY=[1.28,1.34,1.28,1.14];
export function hand({W:w,F,S,s=1,curl,spread=.08,thumb=[0,0],arm}){F=nz(F);S=nz(add(S,mul(F,-(S[0]*F[0]+S[1]*F[1]+S[2]*F[2]))));const Dn=cross(F,S),J=[];
 const at=(o,f,sd,d)=>add(o,mul(F,f*s),mul(S,sd*s),mul(Dn,d*s));
 for(let i=0;i<4;i++){let p=at(w,MY[i],(1.5-i)*.335,(i===0||i===3)?-.04:0);J[i*4]=p;let a=0;const sp=(1.5-i)*spread;for(let k=0;k<3;k++){a+=curl[i][k];p=at(p,LEN[i][k]*Math.cos(a)*Math.cos(sp),LEN[i][k]*Math.sin(sp),-LEN[i][k]*Math.sin(a));J[i*4+k+1]=p;}}
 const[o,c]=thumb;let p=at(w,.32,.30,-.10);J[16]=p;p=at(p,.48,.38*(1-c*.4)+.12*o,-.12-.25*c);J[17]=p;p=at(p,.40+.12*o,.28*(1-c*1.8)+.1*o,-.05-.22*c);J[18]=p;p=at(p,.36+.02*o,.06-.42*c,-.02-.05*c);J[19]=p;
 J[20]=w;J[21]=arm||at(w,-1.7,0,0);J[22]=S;J[23]=nz(add(mul(Dn,.75),mul(S,.65)));return J;}
const CURL0=[[.12,.12,.08],[.05,.10,.08],[.08,.12,.08],[.14,.14,.1]];
// fingers over the pillar edge. lift[i] 0..1, off = whole-hand offset, jerk
function doorHand(lift=[0,0,0,0],off=[0,0,0],curlk=0,squeeze=0){const J=[],y0=[.53,.18,-.17,-.51];const rot=(p,c,a)=>{const x=p[0]-c[0],z=p[2]-c[2];return[c[0]+x*Math.cos(a)-z*Math.sin(a),p[1],c[2]+x*Math.sin(a)+z*Math.cos(a)];};
 for(let i=0;i<4;i++){const k=i==3?.84:i==1?1.06:1,y=y0[i];const m=[-.07,y,1.0],fan=(y>0?1:-1)*.02;let q=[[.03-.13*squeeze,y+fan,.27],[.19-.02*squeeze,y+fan*1.5,.27-.46*k],[.19-.02*squeeze,y+fan*2+squeeze*(i==0?.07:i==3?-.05:0),.27-.83*k]];const a=-lift[i]*.75+0;q=q.map(p=>rot(p,m,a));q[2]=rot(q[2],q[1],lift[i]*.5);
  if(curlk){q=q.map((p,n)=>rot(p,m,-curlk*1.0));q[1]=rot(q[1],q[0],curlk*1.6);q[2]=rot(q[2],q[0],curlk*1.6);q[2]=rot(q[2],q[1],curlk*1.0);}
  J[i*4]=m;J[i*4+1]=q[0];J[i*4+2]=q[1];J[i*4+3]=q[2];}
 J[16]=[-.75,.45,1.5];J[17]=[-.62,.80,1.25];J[18]=[-.72,.95,.95];J[19]=[-.85,.95,.7];J[20]=[-1.05,-.05,1.85];J[21]=[-2.1,-.75,3.2];
 for(let i=0;i<22;i++)J[i]=add(J[i],off);J[22]=[0,1,0];J[23]=[0,1,0];return J;}
const U14=(sw,r,nail=0,s=1)=>[sw,r,nail,s],door=(t,s)=>gl.draw('door'+(s.defs||''),DOOR(D('DENS',...(s.defs?[s.defs]:[]))),{key:[.75,.6,-.35],rim:[-.2,.5,.9],fov:40,...s,t});
const pop=(s,x,y,r,k,c='#ff3f5f',e='#ffd23e',seed=3)=>{if(k<=0)return;ui.burst(g,x,y,r*k,c,e,seed,16);if(k>.7)ui.text(g,s,x-ui.tw(s,3)/2,y-10,3,'w');};
const count=t=>{const n=5-Math.floor(t+1e-4);if(n>0)ui.clock(g,n,seg(t%1,0,.25));};
// ---- shots ----
function sHook(t){const lift=X.fing.map((h,i)=>t<h?1-ei(seg(t,h-.16,h)):Math.max(0,.5*Math.sin(Math.PI*seg(t,h+.9-.0*i,h+1.08))));
 const u=t/K.wide,s={ro:[3.5-.35*u,.75,-3.75+.3*u],ta:[.05,-.10,.12],roll:.05-.03*u,J:doorHand(lift,[0,0,(1-eo(t/.18))*.25]),U:[]};s.U[0]=[.36-.05*u,.0];s.U[14]=U14(0,2.7);door(t,s);blit();
 X.fing.forEach((h,i)=>{const a=t-h;if(a>=0&&a<.22){const[x,y]=project(s,s.J[i*4+3]);ui.spark(g,x+4,y,Math.round(13*(1-a/.22)),'#fff');}});
 // arrow
 if(t>.25){const[x,y]=project(s,[.2,.9,-.2]);const o=Math.round(4*Math.abs(Math.sin(t*7.5)));for(const[c,e]of[[ui.INK,2],['#ffd23e',0]]){g.fillStyle=c;g.fillRect(Math.round(x)-4-e,Math.round(y)-40-o-e,9+2*e,20+2*e);for(let i=0;i<10;i++)g.fillRect(Math.round(x)-10+i-e,Math.round(y)-20-o+i-(i?0:e),21-2*i+2*e,1+e);}}}
function sWide(t){const u=t-K.wide,sc=u<.95?Math.sin(tw(t)*15)*.9*(1-seg(u,.7,.95)):0,p=eio(seg(t,X.push-.28,X.push+.12));const a=1.08-.55*ei(seg(t,X.push-.02,K.wait+.1));const z=eio(u/1.7);
 const s={ro:[6.9-.3*z,1.95,-5.0+.4*z],ta:[.50,1.0,.44],fov:lerp(40,36.5,z),roll:.02,key:[.6,.7,-.45],rim:[-.3,.4,.8],U:[[a,sc,p,Math.sin(tw(t)*14)]]};gl.draw('wide',WIDE(''),{...s,t});blit();
 if(t>X.push-.05){const[x,y]=project(s,[1.0,1.3,.55]);const k=t-X.push;if(k>=0&&k<.3){ui.spark(g,x,y,Math.round(22*(1-k/.3)),'#fff');}shk(t,X.push,.2,3);}
 {const[x,y]=project(s,[.05,1.06,-.72]);const r=Math.round(lerp(34,15,eo(u/.35)));if(Math.floor(t*8)%4<3){g.fillStyle='#ff3f5f';for(const[a,b]of[[-1,-1],[1,-1],[-1,1],[1,1]]){g.fillRect(Math.round(x+a*r)-(a>0?6:0),Math.round(y+b*r),7,2);g.fillRect(Math.round(x+a*r)-(a>0?1:0),Math.round(y+b*r)-(b>0?5:0),2,7);}}}}
function sWait(t){const u=t-K.wait,r=t-X.see,k=back(seg(r,0,.14));const s={ro:[.35,.05,5.7-1.1*ei(seg(r,0,.45))],ta:[0,-.36,0],fov:40,roll:.05-.10*Math.max(0,k),key:[-.4,.6,.9],rim:[.9,.3,-.2],U:[[r<0?.05:.18+.35*k,r<0?.9:.1,r<0?1.0:-.3],[lerp(0,1.0,eio(seg(u,.18,.36))),lerp(.1,-.5,eio(seg(u,.18,.36))),r<0?0:.9*k,env(u,.05,.16,.04,.04)],[0,0,0,0],[.12-.22*seg(u,.2,.4),.02,k>.5?1:0]]};
 gl.draw('facecar',FACE(D('CAR')),{...s,t:tw(t)});blit();if(r>0){ui.lines(g,W/2,180,t,18,'rgba(255,255,255,.7)',165);if(r<.05)fl('#fff',.7);shk(t,X.see,.25,4);const[x,y]=project(s,[.98,.75,.6]);g.fillStyle=ui.INK;g.fillRect(Math.round(x)-2,Math.round(y)-2,9,12);g.fillStyle='#63d6f6';g.fillRect(Math.round(x),Math.round(y),5,8);g.fillStyle='#fff';g.fillRect(Math.round(x),Math.round(y),2,3);}}
const camS=(k=0)=>({ro:[3.15-.5*k,.95-.2*k,-3.45+.55*k],ta:[.08,-.08,.05]});
function sSlow(t){const u=(t-K.slow)/(X.slam-K.slow);const th=lerp(.30,.045,1-Math.pow(1-u,1.35))*(u<.9?1:1-ei((u-.9)/.1)*.6);const s={...camS(u*.7),roll:.02+.06*u,J:doorHand([0,0,0,0].map((_,i)=>.10*Math.abs(Math.sin(tw(t)*40+i)))),U:[[th,0]]};s.U[14]=U14(0,2.7);door(t,s);blit();ui.lines(g,W/2+10,200,t,14,'rgba(255,240,210,.55)',175);}
function slamState(t,t0){const h=t-t0;const boing=.10*Math.exp(-h*9)*Math.abs(Math.cos(h*24));return boing;}
function sSlam(t){const h=t-X.slam,thr=.5+.5*Math.sin(h*15),sw=.25*back(seg(h,.05,.3))+.16*thr*seg(h,.2,.5);const s={...camS(.7+.45*eo(h/.25)+.2*h),ta:[.10,.16,-.05],roll:.08-.06*eo(h),J:doorHand([0,0,0,0].map((_,i)=>h<.5?.25*(1-seg(h,0,.5))*Math.abs(Math.sin(h*50+i*2)):.12*Math.abs(Math.sin(tw(t)*30+i*1.7))),[0,0,0],0,1),U:[[slamState(t,X.slam)*.2,.13]]};s.U[14]=U14(sw,2.7);s.U[13]=[0,0,0,h>.15?1:0];door(t,s);blit();
 const[x,y]=project(s,[.2,0,.2]);if(h<.045)fl('#fff');else if(h<.09)fl('#ff3f5f');ui.sparks(g,x,y,h,60,260,['#fff','#ffe05a','#ff3f5f','#7cc4ff'],5,120,.8);
 const k=back(seg(h,.08,.26))*(1-ei(seg(h,.95,1.15)));pop('SLAM!',W/2-34,90,98,k);shk(t,X.slam,.7,13);
 if(h>.5)for(let i=0;i<4;i++){const[a,b]=project(s,s.J[i*4+3]);const q=(h*2.4+i*.25)%1;g.fillStyle='#fff';const d=6+q*13;if(q<.8)for(const v of[-.5,0,.5])g.fillRect(Math.round(a+Math.cos(v)*d+6),Math.round(b+Math.sin(v)*d),2+(1-q)*3|0,2);}}
function sScream(t){const u=t-K.scream,o=back(u/.16)*(1+.06*Math.sin(tw(t)*60));const z=ei(seg(u,.75,1.25));const s={ro:[.2-.2*z,lerp(-.2,-.62,z),lerp(5.0,2.0,z)],ta:[0,lerp(-.34,-.70,z),0],fov:46,roll:-.10+.03*Math.sin(tw(t)*50),key:[-.35,.6,.9],rim:[.9,.3,-.1],U:[[o*1.15,1.1,-.25],[0,.4,1.1,.55+.4*Math.sin(tw(t)*31)],[.42*seg(u,0,.6),0,.0,1],[.16*Math.sin(tw(t)*26),-.10,1]]};
 gl.draw('face',FACE(''),{...s,t:tw(t)});blit();shk(t,K.scream,1.25,6);
 for(const q of[-1,1])for(let i=0;i<6;i++){const a=(u*2.2+i/6)%1;const[x,y]=project(s,[q*(.62+.75*a),.05+.55*a-1.5*a*a,1.0]);g.fillStyle=ui.INK;g.fillRect(Math.round(x)-2,Math.round(y)-2,8,10);g.fillStyle='#63d6f6';g.fillRect(Math.round(x),Math.round(y),4,6);g.fillStyle='#fff';g.fillRect(Math.round(x),Math.round(y),2,2);}
 if(z<.1){const k=back(seg(u,.05,.25));pop('AAAAAH!',W/2,92,96,k,'#ff3f5f','#ffd23e',5);}if(z>.75)dither((z-.75)*4,'#04071f');}
function sReplay(t){const u=t-K.replay,br=t-X.snap,yb=lerp(-.12,1.15,seg(t,X.scan[0],X.scan[1]));const close=br<0?ei(seg(t,X.scan[1]-.1,X.snap)):1;const k=br<0?0:eo(br/.5);
 const s={...camS(1.2+.25*u),roll:.05-.03*u,J:doorHand([0,0,0,0],[0,0,0],0,br<0?0:.35+.22*Math.exp(-((br/B)%1)*5)),U:[[lerp(.17,0,close)+(br>0?.02*Math.exp(-br*9)*Math.abs(Math.cos(br*24)):0),br<0?0:.10]],xr:[1,-1,yb,.16]};{const q=br<0?0:eo(br/.35);s.ta=mix([.05,.17,.42],[.05,.62,.42],q);s.ro=mix(s.ro,[2.35,1.15,-1.55],q);const z=.30*eio(seg(br,.45,1.7));s.ta=mix(s.ta,[.02,.60,.18],z*2);s.ro=mix(s.ro,s.ta,z);}s.U[14]=U14(br<0?0:.10*k,2.7);s.U[15]=[.05*k,.17*k,-.07*k,0];s.U[13]=[0,0,0,0];
 // the break shows best with the phalanx clear of the edge
 door(t,s);blit();if(yb<1.12)ui.beam(g,yb,.16);const[x,y]=project(s,mix(s.J[0],s.J[1],.5));
 if(br>0){if(br<.045)fl('#fff');else if(br<.09)fl('#ff3f5f');ui.sparks(g,x,y,br,50,210,['#fff','#8ff0e4','#ff3f5f'],7,50,.8);shk(t,X.snap,.5,9);pop('CRACK!',W/2+34,104,78,back(seg(br,.04,.16))*(1-ei(seg(br,.42,.52))));
  if(br>.3){const r=Math.round(lerp(50,24,eo((br-.3)/.2)));g.fillStyle=Math.floor(t*8)%2?'#ffe05a':'#ff3f5f';for(const[a,b]of[[-1,-1],[1,-1],[-1,1],[1,1]]){g.fillRect(Math.round(x+a*r)-(a>0?9:0),Math.round(y+b*r),10,2);g.fillRect(Math.round(x+a*r)-(a>0?1:0),Math.round(y+b*r)-(b>0?8:0),2,10);}}}
 else if(t>X.scan[1]){g.fillStyle='#fff';ui.text(g,'0.25X',W-60,52,1,'y');}}
const showCam=(o={})=>({ro:[0,.1,8.2],ta:[0,-.62,0],fov:40,key:[.5,.65,.75],rim:[-.8,.4,-.3],...o});
const show=(t,s,...d)=>gl.draw('show'+d.join(),SHOW(D('DENS',...d)),{...s,t});
function sThrob(t){const u=t-K.throb,ph=(u/B)%1,beat=Math.exp(-ph*5),en=back(u/.22);const sw=.38+.34*beat;
 const J=hand({W:[-.28,-1.55+(1-en)*-2.5,0],F:[.08,1,.0],S:[-1,0,.25],curl:[[.0,.05,.03],[.75,1.0,.5],[.85,1.1,.6],[.8,1.1,.6]],thumb:[.6,0],spread:.12});
 const s=showCam({ro:[.4-.3*u,.3,7.9-.5*u-.35*beat],ta:[-.42,-.18,0],J,U:[[-.05,.12,beat,0]],roll:-.04});s.U[14]=U14(sw,4,1);show(t,s,'RAYS');blit();
 const[x,y]=project(s,mix(J[2],J[3],.5));for(let i=0;i<2;i++){const r=(ph+i*.0)*70+20*i;if(ph<.7){g.strokeStyle=i?'#ffd23e':'#fff';g.lineWidth=2;g.beginPath();for(let q=0;q<24;q++){const a=q/24*6.283,R=r+16+(q%2)*5;g.lineTo(Math.round(x+Math.cos(a)*R),Math.round(y+Math.sin(a)*R));}g.closePath();g.stroke();}}
 for(let i=0;i<5;i++){const a=u*4+i*1.257,X_=x+Math.cos(a)*44,Y_=y-6+Math.sin(a)*13;if(Math.sin(a)>-.2||1)ui.spark(g,X_,Y_,4+(i%2),i%2?'#ffd23e':'#fff');}
 shake=[0,Math.round(-2*beat)];dither(seg(t,K.reduce-.13,K.reduce),'#1a8d97');}
const HID=99;
function sReduce(t){const u=t-K.reduce,cl=eio(seg(t,K.reduce+.12,K.reduce+.42)),re=eio(seg(t,K.reduce+.42,X.seat))*.96+.04*back(seg(t,X.seat-.08,X.seat+.08)),k=1-re;const ta=[.1,.75,0];
 const s={ro:orb(ta,.60-.15*u,.42-.08*u,11.6-.9*u),ta,fov:40,roll:.12-.06*u,key:[.8,.55,.35],rim:[-.2,.5,-.9],U:[[.16*k,.30*k,.17*k,.10*k],[-.05*k,-.22*k,-.20*k,-.10*k],[.018,0,0,0],[0],0,0,0,[.95*(1-cl)+.05]]};gl.draw('reduce',OP(D('CLAMP')),{...s,t});blit();
 const a=t-X.seat;if(a>0){const[x,y]=project(s,[.5,0,0]);ui.sparks(g,x,y,a,30,150,['#fff','#ffe08a','#8ff0e4'],3,10,.45);if(a<.3)ui.spark(g,x,y,Math.round(30*(1-a/.3)),'#fff');shk(t,X.seat,.25,5);}dither(1-u/.14,'#1a8d97');}
function sPlate(t){const u=t-K.plate,h=t-X.plate,d=h<0?3.2*(1-ei(seg(t,K.plate,X.plate))):.10*Math.exp(-h*11)*Math.abs(Math.cos(h*24));const ta=[.1,.1,0];
 const s={ro:orb(ta,-.60+.40*eio(u/.83),.25,8.8-.5*u),ta,fov:40,roll:-.08+.08*u,key:[.8,.55,.35],rim:[-.2,.5,-.9],U:[[0],[0],[.012],[d]]};gl.draw('plate',OP(D('PLATE')),{...s,t});blit();
 if(h>0){for(let i=0;i<6;i++){const[x,y]=project(s,[.6,(i<3?1:-1)*(.55+.46*(i%3)),0]);const a=h-.04-i*.03;if(a>0&&a<.22)ui.spark(g,x,y,Math.round(10*(1-a/.22)),'#fff');}shk(t,X.plate,.3,7);const[x,y]=project(s,[.5,0,0]);ui.sparks(g,x,y,h,34,190,['#fff','#8ff0e4','#ffe08a'],9,40,.4);}}
const ORD=[0,3,1,4,2,5];
function sScrews(t){const u=t-K.screws,a=Array(6).fill(HID);ORD.forEach((i,n)=>{const h=X.runs[n],d=n?.19:.2;if(t>h-d)a[i]=2.6*(1-seg(t,h-d,h));});const hold=t-X.lock,e=eio(u/1.6),ta=[.1,.1+.15*e,0];const n=X.runs.filter(h=>t>=h).length;const kick=n?Math.exp(-(t-X.runs[n-1])*12):0;
 const s={ro:orb(ta,.70-.85*e,.16+.16*e,lerp(6.4,9.2,e)-.35*kick),ta,fov:40,roll:.16-.16*e,key:[.8,.55,.45],rim:[-.2,.5,-.9],U:[[0],[0],[.008],[0],a.slice(0,3),a.slice(3)]};gl.draw('screws',OP(D('PLATE','SCREWS')),{...s,t});blit();
 ORD.forEach((i,n)=>{const h=t-X.runs[n];if(h>=0&&h<.35){const[x,y]=project(s,[.72,(i<3?1:-1)*(.55+.46*(i%3)),0]);if(h<.2)ui.spark(g,x,y,Math.round(26*(1-h/.2)),'#fff');ui.sparks(g,x,y,h,20,150,['#ffe05a','#fff','#f5b52b'],i,30,.35);shk(t,X.runs[n],.12,4);if(h<.2)ui.text(g,'X'+(n+1),Math.round(x+24),Math.round(y-26-h*40),2,'y');}});
 if(hold>0){for(let i=0;i<6;i++){const[x,y]=project(s,[.72,(i<3?1:-1)*(.55+.46*(i%3)),0]);const b=hold-i*.025;if(b>0&&b<.3)ui.spark(g,x,y,Math.round(13*(1-b/.3)),i%2?'#fff':'#8ff0e4');}shk(t,X.lock,.25,5);if(hold<.045)fl('#fff',.8);}}
function tick(k){const px=[[0,5],[1,6],[2,7],[3,8],[4,7],[5,6],[6,5],[7,4],[8,3],[9,2],[10,1]];if(k>.3)for(const[st,cc]of[[4,ui.INK],[0,'#4fdc9a']])for(const[x,y]of px){g.fillStyle=cc;g.fillRect(208+x*3-st/2,84+y*3-st/2,5+st,8+st);}}
function sCheck(t){const u=t-K.check,k=seg(t,X.scan2[0],X.scan2[1]),yb=-.1+1.25*k,z=ei(seg(t,K.well-.22,K.well));const J=hand({W:[.15,-1.45,0],F:[0,1,0],S:[-1,0,0],curl:CURL0,thumb:[.5,0],spread:.14});const mid=mix(J[0],J[1],.5);
 const ta=[lerp(0,mid[0],z),lerp(-.55,mid[1],z),0];const az=.10-1.0*eio(seg(t,X.scan2[1]-.1,X.ok+.1));const s=showCam({ro:[ta[0]+Math.sin(az)*lerp(7.8,1.9,z),ta[1]+.3*(1-z),ta[2]+Math.cos(az)*lerp(7.8,1.9,z)],ta,J,U:[[0,0,0,1]],xr:[1,-1,yb,.16]});s.U[14]=U14(.10,4);s.U[15]=[0,0,0,1];show(t,s);blit();if(k<1)ui.beam(g,yb,.16);
 if(t>X.scan2[1]&&z<=0){const[x,y]=project(s,mid),q=eo((t-X.scan2[1])/.2),r=Math.round(lerp(60,27,q));g.fillStyle='#ffe05a';for(const[a,b]of[[-1,-1],[1,-1],[-1,1],[1,1]]){g.fillRect(Math.round(x+a*r)-(a>0?9:0),Math.round(y+b*r),10,2);g.fillRect(Math.round(x+a*r)-(a>0?1:0),Math.round(y+b*r)-(b>0?8:0),2,10);}}
 if(t>X.ok&&z<.5)tick(back(seg(t,X.ok,X.ok+.15)));dither(seg(t,K.well-.10,K.well),'#ff5a50');}
// ---- falling-block level: 6 x 8 solved once, dropped in a legal order ----
const SH4=[[[0,0],[1,0],[2,0],[3,0]],[[0,0],[1,0],[0,1],[1,1]],[[0,0],[1,0],[2,0],[1,1]],[[0,0],[1,0],[1,1],[2,1]],[[1,0],[2,0],[0,1],[1,1]],[[0,0],[1,0],[2,0],[0,1]],[[0,0],[1,0],[2,0],[2,1]]];
const FORMS=SH4.flatMap((p,id)=>{const o=[],seen=new Set();let q=p;for(let r=0;r<4;r++){const mx=Math.min(...q.map(c=>c[0])),my=Math.min(...q.map(c=>c[1]));const n=q.map(c=>[c[0]-mx,c[1]-my]).sort((a,b)=>a[1]-b[1]||a[0]-b[0]);const k=JSON.stringify(n);if(!seen.has(k)){seen.add(k);o.push({id,c:n});}q=q.map(([x,y])=>[-y,x]);}return o;});
const PIECES=(()=>{const g6=Array(48).fill(0),out=[];let seed=5,n=0;const go=()=>{if(++n>400000)return false;const i=g6.indexOf(0);if(i<0)return true;const x=i%6,y=i/6|0;const fs=FORMS.map((f,j)=>[hash(j+out.length*31+seed)+(out.filter(p=>p.id===f.id).length*.5),f]).sort((a,b)=>a[0]-b[0]).map(a=>a[1]);
 for(const f of fs){const cs=f.c.map(([a,b])=>[a-f.c[0][0]+x,b+y]);if(cs.some(([a,b])=>a<0||a>5||b>7||g6[b*6+a]))continue;let ok=true;for(const[a,b]of cs)for(let h=b+1;h<8;h++)if(g6[h*6+a])ok=false;if(!ok)continue;cs.forEach(([a,b])=>g6[b*6+a]=1);out.push({id:f.id,cs});if(go())return true;out.pop();cs.forEach(([a,b])=>g6[b*6+a]=0);}return false;};go();return out;})();
window.PIECES=PIECES;
const LAND=PIECES.map((_,i)=>lerp(X.drop0+.26,X.dropN,Math.pow(i/(PIECES.length-1),.86)));window.LAND=LAND;
function sWell(t){const u=t-K.well,Q=new Array(72).fill(0);let fall=-1;PIECES.forEach((p,i)=>{if(t>=LAND[i])p.cs.forEach(([x,y])=>Q[y*6+x]=1+.45*(1-seg(t,LAND[i],LAND[i]+.15)));else if(fall<0)fall=i;});
 for(let y=0;y<8;y++){const a=t-(X.soft+y*B/2);if(a>0)for(let x=0;x<6;x++)Q[y*6+x]=2+.6*(1-seg(a,0,.3));const b=t-X.bone[y];if(b>0)for(let x=0;x<6;x++){const c=b-Math.abs(x-2.5)*.02;if(c>0)Q[y*6+x]=3+.6*(1-seg(c,0,.32));}if(t>X.clear)for(let x=0;x<6;x++)Q[y*6+x]=3+.55*Math.max(0,1-(t-X.clear)*5);}
 if(fall>=0){const p=PIECES[fall],a=fall?LAND[fall-1]:X.drop0,k=seg(t,a,LAND[fall]);const my=Math.min(...p.cs.map(c=>c[1]));const dy=Math.max(0,Math.ceil((8.6-my)*(1-k*k*.4-k*.6)*2)/2);p.cs.forEach(([x,y],i)=>{Q[48+i*2]=x;Q[49+i*2]=y+dy;});}
 const bt=(t/B)%1,hop=Math.abs(Math.sin(Math.PI*bt)),win=t>X.clear?1:0;const land=LAND.filter(l=>t>=l&&t<l+.1).length;const c3=t<X.soft-.0?9:lerp(6,0,eo(seg(t,X.soft,X.soft+.3)));
 const e=eio(u/5.4);const s={ro:[.9*Math.cos(u*.55),1.0-.6*e,12.9-.5*e],ta:[0,.0,0],fov:40,roll:.03*Math.sin(u*.9),key:[-.45,.75,.65],rim:[.8,.2,.1],Q,U:[[fall>=0?1:0,Math.sin(tw(t)*30)*.5]]};
 [[-1.98,0],[1.98,.5],[0,.25]].forEach(([x,p],i)=>{const h=Math.abs(Math.sin(Math.PI*((t/B+p)%1)))*(.16+.12*win);s.U[1+i]=[x,2.72+h+(i==2?c3-.42:0),.12,h<.06?.5:-.15];});gl.draw('well',WELL(''),{...s,t});blit();
 s.U.slice(1,4).forEach((c,i)=>{if(c[1]>5)return;const q=(dx,dy)=>project(s,[c[0]+dx,c[1]+dy,c[2]+.24]);for(const d of[-.10,.10]){const[x,y]=q(d,-.01);g.fillStyle=ui.INK;g.fillRect(Math.round(x)-1,Math.round(y)-2,3,5);g.fillStyle='#fff';g.fillRect(Math.round(x),Math.round(y)-2,1,2);}const[x,y]=q(0,-.11);g.fillStyle=ui.INK;g.fillRect(Math.round(x)-2,Math.round(y),5,win?3:1);});
 const P=(x,y)=>project(s,[-1.5+(x+.5)*.5,-2+(y+.5)*.5,.3]);
 PIECES.forEach((p,i)=>{const a=t-LAND[i];if(a>=0&&a<.4)p.cs.forEach(([x,y],j)=>{const[a_,b_]=P(x,y);ui.sparks(g,a_,b_+8,a,5,80,['#fff','#ff9a78','#ffd23e'],i*4+j,60,.4);});});if(land)shake=[0,2];
 X.bone.forEach((h,y)=>{const a=t-h;if(a>=0&&a<.4){const[x0,yy]=P(0,y),[x1]=P(5,y);if(a<.12){g.fillStyle='#fff';g.fillRect(Math.round(x0)-14,Math.round(yy)-13,Math.round(x1-x0)+28,25);}for(let j=0;j<6;j++)ui.sparks(g,...P(j,y).slice(0,2),a,6,120,['#fff7da','#ffe05a','#4fdc9a'],y*7+j,30,.4);if(y<7)ui.text(g,'+'+(y+1)+'00',Math.round(x1+8),Math.round(yy-8-a*40),1,'y');shake=[0,Math.round(3*(1-a/.4))];}});
 if(win){const a=t-X.clear;for(let i=0;i<7;i++)ui.sparks(g,30+i*35,60+40*hash(i),a-.03*i,18,150,['#ffd23e','#4fdc9a','#ff3f5f','#fff'],i*20,140,.8);if(a<.05)fl('#fff');}
 dither(1-u/.12,'#ff5a50');}
const FIST=[[1.25,1.45,.9],[1.3,1.5,.9],[1.3,1.5,.9],[1.25,1.45,.9]];
function sBend(t){const u=t-K.bend;let k=0;X.fists.forEach((h,i)=>{if(t>h-.16){const v=eio(seg(t,h-.16,h+.04));k=i%2?1-v:v;}});const n=X.fists.filter(h=>t>=h).length,last=n?t-X.fists[n-1]:9,sw=.12*(1-n/4);
 const curl=CURL0.map((c,i)=>c.map((a,j)=>lerp(a,FIST[i][j],k*(i==0?.9:1))));const J=hand({W:[.12,-1.5,0],F:[.04,1,0],S:[-.8,0,.75],curl,thumb:[.3*(1-k),k*.8],spread:.12*(1-k)});
 const s=showCam({ro:[1.5-.4*u,.5,7.4-.3*Math.exp(-last*9)],ta:[-.02,-.60,0],J,U:[[0,.1,0,0]],roll:.03*(n%2?1:-1)});s.U[14]=U14(sw,4);show(t,s,'SCAR');blit();
 if(last<.3&&n){const[x,y]=project(s,J[1]);ui.sparks(g,x,y,last,16,130,['#fff','#ffd23e','#4fdc9a'],n,20,.3);ui.text(g,String(n),30,150-Math.round(last*30),6,'y');shk(t,X.fists[n-1],.12,3);}else if(n)ui.text(g,String(n),30,141,6,'y');dither(1-u/.10,'#fff');}
function sAgain(t){const u=t-K.again,la=X.land,ya=seg(t,X.yank-.02,X.yank+.12),h=t-X.slam2;const th=h<0?lerp(.36,.012,ei(seg(t,X.swing,X.slam2))*.75+.25*seg(t,X.swing,X.slam2)):.012*Math.exp(-h*9)*Math.abs(Math.cos(h*24));
 const lift=[0,1,2,3].map(i=>1-ei(seg(t,la+i*.1-.16,la+i*.1)));const s={...camS(.1+.5*eio(u/2)),roll:.03,J:doorHand(lift,ya>0?[-1.4*eo(ya),.15*ya,1.7*eo(ya)]:[0,0,(1-eo(u/.2))*.3],0),U:[[th,0]]};s.U[14]=U14(0,2.7);door(t,s);blit();
 [0,1,2,3].forEach(i=>{const a=t-la-i*.1;if(a>=0&&a<.2){const[x,y]=project(s,s.J[i*4+3]);ui.spark(g,x+4,y,Math.round(11*(1-a/.2)),'#fff');}});
 if(ya>0&&h<0){for(let i=0;i<4;i++){const[x,y]=project(s,[.2,.5-.35*i,-.3]);g.fillStyle='#fff';for(let j=0;j<3;j++)g.fillRect(Math.round(x-j*18*ya-10),Math.round(y)+j,14-3*j,2);}}
 if(h>=0){const[x,y]=project(s,[.1,0,.2]);if(h<.04)fl('#fff');ui.sparks(g,x,y,h,40,220,['#fff','#7cc4ff','#ffe05a'],5,80,.6);shk(t,X.slam2,.4,8);pop('MISSED!',W/2,106,112,back(seg(h,.06,.2)),'#18a088','#d8ffe0',4);}
 if(t<X.slam2){const n=Math.max(1,3-Math.floor((t-X.land)/((X.slam2-X.land)/3)));if(t>X.land)ui.clock(g,n,seg(((t-X.land)/((X.slam2-X.land)/3))%1,0,.3),W-54,70);}}
function sProof(t){const u=t-K.proof,yb=t<X.beam?-1:lerp(-.08,1.12,seg(t,X.beam,X.beam+.5)),yt=lerp(-.08,1.12,seg(t,X.beamEnd-.45,X.beamEnd));const en=back(u/.25);const wv=[0,1,2,3].map(i=>{const p=t/B/2-i*.16;return Math.pow(.5+.5*Math.sin(p*6.283),2)*(t<X.beamEnd?1:0);});
 const up=eio(seg(t,X.beamEnd,X.beamEnd+.25));const curl=CURL0.map((c,i)=>c.map((a,j)=>lerp(a+[.55,.75,.45][j]*wv[i],i==0?[0,.03,.02][j]:FIST[i][j]*.95,up)));
 const z0=eio(seg(t,X.beam+.55,X.beam+1.15))*(1-eio(seg(t,X.beamEnd-.5,X.beamEnd-.05)));const wag=up*Math.sin((t-X.beamEnd)/B*Math.PI)*.22*(t>X.beamEnd+.2?1:0);const J=hand({W:[.12-.25*up,-1.5+(1-en)*-2.5,0],F:[.05+wag,1,0],S:[-1,0,.15+1.0*z0],curl,thumb:[.5*(1-up),up*.75],spread:.14*(1-up)});
 const z=eio(seg(t,X.beam+.4,X.beam+1.0))*(1-eio(seg(t,X.beamEnd-.4,X.beamEnd))),m=mix(J[0],J[1],.4);const ta=[lerp(-.12,m[0]*.5,z)-.22*up,lerp(-.45,m[1]-.15,z),0];const s=showCam({ro:[ta[0]+.7-.5*eio(u/3),ta[1]+.5,lerp(8.0,6.0,z)],ta,J,U:[[0,.1,0,1]],xr:[t>X.beam&&t<X.beamEnd?1:0,yt,yb,.16]});s.U[14]=U14(0,4);s.U[15]=[0,0,0,1];show(t,s,'SCAR');blit();
 if(t>X.beam&&t<X.beamEnd){if(yb<1.1)ui.beam(g,yb,.16);if(yt>-.07)ui.beam(g,yt,.16);if(z>.9){const[x,y]=project(s,mix(J[0],J[1],.5));const r=30;g.fillStyle='#ffe05a';for(const[a,b]of[[-1,-1],[1,-1],[-1,1],[1,1]]){g.fillRect(Math.round(x+a*r)-(a>0?9:0),Math.round(y+b*r),10,2);g.fillRect(Math.round(x+a*r)-(a>0?1:0),Math.round(y+b*r)-(b>0?8:0),2,10);}}}
 dither(1-u/.10,'#fff');const e=t-X.end;if(e>0){const[x,y]=project(s,J[3]);if(e<.4)ui.spark(g,x,y-4,Math.round(20*(1-e/.4)),'#fff');}}
const SHOTS=[['hook',sHook],['wide',sWide],['wait',sWait],['slow',sSlow],['slam',sSlam],['scream',sScream],['replay',sReplay],['throb',sThrob],['reduce',sReduce],['plate',sPlate],['screws',sScrews],['check',sCheck],['well',sWell],['bend',sBend],['again',sAgain],['proof',sProof]];
function hud(t){let p=1,sn=0,pl=0;if(t>=X.slam){sn=1;p=lerp(1,.12,eo((t-X.slam)/.5));}if(t>=X.seat)sn=0;if(t>=X.plate)pl=.5;const n=X.runs.filter(h=>t>=h).length;if(t>=X.seat)p=.15+.03*n;if(n)pl=n;if(t>=K.well)p=lerp(.33,.45,seg(t,K.well,X.dropN));if(t>=X.soft)p=lerp(.45,.58,seg(t,X.soft,X.bone[0]));if(t>=X.bone[0])p=.58+.035*X.bone.filter(h=>t>=h).length;if(t>=K.bend)p=.86+.035*X.fists.filter(h=>t>=h).length;if(t>=K.again)p=1;
 ui.gauge(g,t,p,sn,pl,sn>0);if(t<X.slam&&t<X.hush+.3)count(t);}
window.render=t=>{if(location.search.includes('textonly'))return;t=Math.min(t,DUR-1e-3);shake=[0,0];g.globalAlpha=1;let i=SHOTS.length-1;while(t<K[SHOTS[i][0]]-1e-6)i--;SHOTS[i][1](t);
 if(shake[0]||shake[1]){const c=document.createElement('canvas');c.width=W;c.height=H;c.getContext('2d').drawImage(lo,0,0);g.drawImage(c,shake[0],shake[1],W,H);}
 if(!window.CLEAN){hud(t);ui.chip(g,t);ui.captions(g,t);}
 G.imageSmoothingEnabled=false;G.globalCompositeOperation='source-over';G.globalAlpha=1;G.drawImage(lo,0,0,1080,1920);
 bg.filter='brightness(.62) contrast(3.2)';bg.drawImage(lo,0,0,W/2,H/2);bg.filter='none';G.imageSmoothingEnabled=true;G.imageSmoothingQuality='high';G.globalCompositeOperation='screen';G.globalAlpha=.20;G.filter='blur(18px)';G.drawImage(bl,0,0,1080,1920);G.filter='none';G.globalAlpha=1;G.globalCompositeOperation='source-over';};
window.DUR=DUR;window.TEXTS=ui.TEXTS;window.READY=true;
