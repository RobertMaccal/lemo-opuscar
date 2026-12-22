// Thumbnail, drawn with the film's own renderer. ?v=1..3 picks the wording.
import {GL,W,H,project} from './gl.js';import {BONE,FACE} from './shaders.js';import * as ui from './ui.js';import {hash} from '/core/lib.js';
ui.G['8']='011110 110011 110011 011110 110011 110011 011110'.split(' '); // wider counters at poster size
const wide=W>H,c=document.getElementById('c');c.width=W*4;c.height=H*4;const G=c.getContext('2d'),lo=document.createElement('canvas');lo.width=W;lo.height=H;const g=lo.getContext('2d');const gl=new GL();
const D=(...a)=>a.map(x=>'#define '+x).join('\n');const orb=(ta,az,el,d)=>[ta[0]+d*Math.cos(az)*Math.cos(el),ta[1]+d*Math.sin(el),ta[2]+d*Math.sin(az)*Math.cos(el)];
const v=+(new URLSearchParams(location.search).get('v')||1);
function big(s,x,y,k,a,b,o=8){const t=document.createElement('canvas');t.width=W;t.height=H;const q=t.getContext('2d');ui.text(q,s,x,y,k,'#fff',false);const put=(col,dx,dy)=>{const m=document.createElement('canvas');m.width=W;m.height=H;const z=m.getContext('2d');z.drawImage(t,0,0);z.globalCompositeOperation='source-in';z.fillStyle=col;z.fillRect(0,0,W,H);g.drawImage(m,dx,dy);};
 for(let i=-o;i<=o;i++)for(let j=-o;j<=o+5;j++)if(Math.abs(i)+Math.max(0,Math.abs(j-2)-3)<=o+1)put(ui.INK,i,j);for(let j=1;j<=3;j++)put(b[1],0,j);const gr=q;gr.globalCompositeOperation='source-in';const h=7*k;const f=gr.createLinearGradient(0,y,0,y+h);f.addColorStop(0,a[0]);f.addColorStop(.42,a[0]);f.addColorStop(.42,a[1]);f.addColorStop(1,a[1]);gr.fillStyle=f;gr.fillRect(0,0,W,H);g.drawImage(t,0,0);}
window.render=()=>{
 const F=wide?{ro:[1.55,-.35,5.1],ta:[1.30,-.52,0],fov:46,roll:-.06}:{ro:[.15,.12,5.5],ta:[0,-.40,0],fov:50,roll:-.08};
 gl.draw('f',FACE(''),{...F,t:.4,key:[-.35,.6,.9],rim:[.9,.3,-.1],U:[[1.05,1,.66,-.14],wide?[.75,-.55,1,0]:[.0,-1,1,0],wide?[0,.42,.13,1]:[0,-.08,-.20,1],[.14,-.05,.4]]});g.drawImage(gl.c,0,0);
 // the bone, cut out and laid over the face
 const ta=wide?[-1.75,.1,1.25]:[1.42,.0,-1.02];const B={ro:orb(ta,.62,.10,wide?7.6:7.9),ta,fov:40,roll:wide?-.42:-1.28,cut:1,key:[.75,.6,.6],rim:[-.8,.3,-.2],t:0,dith:.2,U:[[.10,.30,.0,.10],[-.06,-.26,0,-.10],[.0,0,0,0],[.0],[0,0,0,0],[.0,0,0,0]]};
 window.BB=B;
 gl.draw('b',BONE(D('PLATE','SCREWS','CHIPS')),{...B,U:[...B.U.slice(0,3),[.62],[1.25,1.0,1.35,1.1],[1.05,1.3,1.0,1.2],0,0,[.42,1]]});
 const[x,y]=project(B,[0,0,0]);ui.burst(g,x,y,wide?100:110,'#fff3b0','#ff3f5f',3,18);g.drawImage(gl.c,0,0);
 const L={1:['8 SCREWS','IN MY LEG!'],2:['SNAPPED','IN HALF!'],3:['BROKEN','FEMUR!']}[v];
 const k1=wide?5:5,k2=wide?4:4,X=(s,k)=>wide?18:Math.round((W-ui.tw(s,k))/2);const y1=wide?170:56;
 big(L[0],X(L[0],k1),y1,k1,['#fff6a8','#ffbe2e'],['','#c9532a']);const y2=y1+(wide?50:50),w=ui.tw(L[1],k2);const x2=X(L[1],k2);
 g.fillStyle=ui.INK;g.fillRect(x2-10,y2-8,w+20,48);g.fillStyle='#a81c4a';g.fillRect(x2-7,y2-5,w+14,42);g.fillStyle='#ff3f5f';g.fillRect(x2-7,y2-5,w+14,38);ui.text(g,L[1],x2,y2,k2,'#fff',false);
 G.imageSmoothingEnabled=false;G.drawImage(lo,0,0,W*4,H*4);};
window.DUR=1;window.READY=true;
