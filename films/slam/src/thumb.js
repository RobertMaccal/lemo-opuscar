// Cover: the shut door, four red fingertips, his face. Portrait and landscape.
import {GL,W,H,project} from './gl.js';import {DOOR,FACE} from './shaders.js';import * as ui from './ui.js';import {hash} from '/core/lib.js';
const wide=W>H,c=document.getElementById('c');c.width=W*4;c.height=H*4;const G=c.getContext('2d'),lo=document.createElement('canvas');lo.width=W;lo.height=H;const g=lo.getContext('2d');const gl=new GL();
function big(s,x,y,k,a,b,o=7){const t=document.createElement('canvas');t.width=W;t.height=H;const q=t.getContext('2d');ui.text(q,s,x,y,k,'#fff',false);const put=(col,dx,dy)=>{const m=document.createElement('canvas');m.width=W;m.height=H;const z=m.getContext('2d');z.drawImage(t,0,0);z.globalCompositeOperation='source-in';z.fillStyle=col;z.fillRect(0,0,W,H);g.drawImage(m,dx,dy);};
 for(let i=-o-1;i<=o+1;i++)for(let j=-o;j<=o+4;j++)if(Math.abs(i)+Math.max(0,Math.abs(j-2)-3)<=o+3)put(ui.INK,i,j);for(let j=1;j<=3;j++)put(b,0,j);q.globalCompositeOperation='source-in';const f=q.createLinearGradient(0,y,0,y+7*k);[[0,0],[.42,0],[.42,1],[1,1]].forEach(([u,i])=>f.addColorStop(u,a[i]));q.fillStyle=f;q.fillRect(0,0,W,H);g.drawImage(t,0,0);}
function fingers(){const J=[],y0=[.53,.18,-.17,-.51];for(let i=0;i<4;i++){const k=i==3?.84:i==1?1.06:1,y=y0[i],n=(y>0?1:-1)*.02;J[i*4]=[-.07,y,1];J[i*4+1]=[-.10,y+n,.27];J[i*4+2]=[.17,y+n*1.5,.27-.5*k];J[i*4+3]=[.17,y+n*2+(i==0?.07:i==3?-.05:0),.27-.9*k];}
 J[16]=[-.75,.45,1.5];J[17]=[-.62,.8,1.25];J[18]=[-.72,.95,.95];J[19]=[-.85,.95,.7];J[20]=[-1.05,-.05,1.85];J[21]=[-2.1,-.75,3.2];J[22]=[0,1,0];J[23]=[0,1,0];return J;}
window.render=()=>{
 const J=fingers();
 const s={ro:[2.75,.8,-2.95],ta:wide?[.04,-.52,.62]:[.08,-.10,.02],fov:wide?46:55,roll:.04,key:[.75,.6,-.35],rim:[-.2,.5,.9],t:.4,J,U:[[0,.13]]};s.U[13]=[0,0,0,1];s.U[14]=[.34,2.7,0,1];
 gl.draw('d',DOOR('#define DENS'),s);g.drawImage(gl.c,0,0);
 // face, cut out, over the door
 const F={ro:[.25,-.15,wide?5.6:7.6],ta:wide?[.0,-.45,0]:[0,.0,0],fov:46,roll:-.10,cut:1,t:.4,key:[-.35,.6,.9],rim:[.9,.3,-.1],U:[[1.15,1.05,-.2],[wide?.7:-.1,-.9,1.1,0],[.30,0,0,1],[wide?-.22:.10,-.04,1]]};
 const m=document.createElement('canvas');m.width=W;m.height=H;m.getContext('2d').drawImage(gl.draw('f',FACE(''),F),0,0);
 if(wide)g.drawImage(m,-128,0);else{g.drawImage(m,-48,168);}
 const X=(s,k)=>wide?Math.round(338-ui.tw(s,k)/2):Math.round((W-ui.tw(s,k))/2),k1=5,k2=4,y1=wide?172:30,A='SLAMMED',B='MY HAND!';
 big(A,X(A,k1),y1,k1,['#fff6a8','#ffbe2e'],'#c9532a');const y2=y1+50,w=ui.tw(B,k2),x2=X(B,k2),h=7*k2+10;
 g.fillStyle=ui.INK;g.fillRect(x2-10,y2-8,w+20,h+10);g.fillStyle='#a81c4a';g.fillRect(x2-7,y2-5,w+14,h+4);g.fillStyle='#ff3f5f';g.fillRect(x2-7,y2-5,w+14,h);ui.text(g,B,x2,y2,k2,'#fff',false);
 G.imageSmoothingEnabled=false;G.drawImage(lo,0,0,W*4,H*4);
};
window.DUR=1;window.READY=true;
