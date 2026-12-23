// 3D -> pixel art. Pass 1: ray-marched G-buffer (or X-ray density integral). Pass 2: palette, dither, ink.
export const W=globalThis.GRID?.[0]||270,H=globalThis.GRID?.[1]||480;
export const M={};
const hex=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
// name, number of levels, colour stops dark -> light (hue shifts toward indigo in shade)
const RAMPS=[
['ink',2,'#160d2e','#160d2e'],
['sky',16,'#2a1b5e','#4a2478','#862f86','#d04a7c','#f77a62','#ffb35c','#ffe08a'],
['snow',7,'#3c2f7d','#5f4aa8','#9a6cc4','#e39ac0','#ffc9b0','#fff0d2','#fffdf0'],
['pine',5,'#1b1440','#28205c','#2f3f78','#3b6f8c','#ffb98a'],
['rock',6,'#1d143f','#352a63','#57467f','#8a6a97','#d99a9a','#ffd9b0'],
['bone',8,'#4b2350','#7c3f63','#b56c70','#dca07c','#f3cd98','#fde8b8','#fff7da','#ffffff'],
['marrow',5,'#4a0d2e','#8c1836','#d2353f','#f7694a','#ffb066'],
['muscle',7,'#2b0a2c','#4d0f35','#7c163c','#ab2342','#d63c47','#f0665a','#ff9d7a'],
['skin',7,'#4c1d45','#7e3150','#b84f55','#e6805c','#fba96f','#ffcf94','#ffeec2'],
['skin2',7,'#24103c','#4a1c42','#7a3140','#a8503f','#cf7a4c','#eda768','#ffd79a'],
['jacket',6,'#5a2352','#a34a3c','#e5872e','#ffbe2e','#ffe14d','#fff7a8'],
['pants',6,'#120d30','#1d1c50','#2b3a7e','#3a63a8','#55a0cc','#a8e4ea'],
['white',6,'#3b2f74','#6a5ba6','#a99ad0','#e0d3ea','#fff5ee','#ffffff'],
['frame',5,'#3f0f4a','#7c1660','#cc2a72','#ff5a83','#ffb3b8'],
['lens',8,'#2a0f5a','#6a1f86','#c43484','#ff6b6b','#ffb45c','#fff0a0'],
['metal',8,'#151438','#25305f','#3b5488','#5b84b0','#8bb8d2','#c3e3ea','#f0ffff','#ffffff'],
['gold',7,'#4a1a3e','#8c3c34','#cf7a26','#f5b52b','#ffe05a','#fff7b8','#ffffff'],
['drape',6,'#0a2347','#0d3d62','#11627e','#1a8d97','#3cbfae','#96ecca'],
['tool',6,'#3a1240','#8a2338','#d94a2e','#ff7f33','#ffb95a','#ffeab0'],
['xray',14,'#04071f','#081a3f','#0c3f6b','#11749a','#2fb4c6','#8ff0e4','#f2ffff'],
['soft',7,'#40205c','#6b3c86','#9f64ab','#cf92c4','#efbdd3','#ffe0e0','#ffffff'],
['blast',6,'#0b2c50','#0f5f6f','#18a088','#4fdc9a','#a9f7b4','#f0ffe0'],
['clast',6,'#25104e','#4a1f86','#7a3cc0','#ab6cea','#d7a8ff','#fbe8ff'],
['hat',5,'#7a1f3a','#d64a2c','#ff8f2e','#ffc94f','#fff2b0'],
['rbc',6,'#4a0a2c','#860f33','#c91a37','#f23a40','#ff7a62','#ffc6a0'],
['fibrin',4,'#8a4a5a','#e09a72','#ffd798','#fff6d0'],
['mask',6,'#2a3a7c','#3f6bb0','#63a6d6','#9cd9ec','#d6f6f6','#ffffff'],
['hair',6,'#3a1038','#7a1f36','#c63f2c','#f2702c','#ffa64a','#ffe09a'],
['dark',4,'#160d2e','#2a0f38','#4d1240','#7c1840'],
['eye',4,'#8d7fb8','#d8cfe6','#ffffff','#ffffff'],
['pupil',3,'#160d2e','#160d2e','#241a50'],
['deep',12,'#14082c','#260b3a','#430f45','#6b1748','#93204a'],
['or',12,'#07132f','#0a2347','#0d3d62','#11627e','#1a8d97'],
['ski',5,'#3f0f4a','#a81c6a','#ff3f7f','#ff86a0','#ffe0d8'],
['tongue',4,'#7c1840','#c93050','#ff6a6a','#ffa08a'],
['fat',5,'#7a2f45','#c9713f','#f7ae4e','#ffd97a','#fff3b8'],
['paint',8,'#10104a','#1c2a8c','#2c50cc','#4384ee','#7cc4ff','#dcf6ff','#ffffff'],
['seat',6,'#160d2e','#2a1850','#44287a','#6a44a4','#9a78cc'],
['sore',7,'#5a0f3c','#99193f','#d62f42','#f7504c','#ff7f66','#ffb48e','#ffe6c0'],
['nail',4,'#c86a62','#ffb39a','#ffe0cc','#ffffff'],
['curl',5,'#1a0d38','#2f1a5c','#4a2f86','#7a5cc0','#b9a0ea'],
['road',5,'#1a1244','#2b1f62','#43317f','#6a4c9a','#a878b4'],
['clot',6,'#5a0a30','#a01638','#e0283f','#ff5a50','#ff9a78','#ffd8b8'],
['dawn',16,'#1b1650','#3a2a86','#6a48b4','#b06cc0','#f09ab0','#ffd0a0','#fff0c0'],
];
RAMPS.forEach((r,i)=>M[r[0]]=i);
const pal=new Uint8Array(17*64*4);
RAMPS.forEach((r,i)=>{const n=r[1],s=r.slice(2).map(hex);for(let k=0;k<16;k++){const u=Math.min(1,k/(n-1))*(s.length-1),a=Math.min(s.length-2,Math.floor(u)),f=u-a;
 for(let c=0;c<3;c++)pal[(i*17+k)*4+c]=Math.round(s[a][c]+(s[a+1][c]-s[a][c])*f);pal[(i*17+k)*4+3]=255;}pal[(i*17+16)*4]=n;pal[(i*17+16)*4+3]=255;});
export const HEAD=`#version 300 es
precision highp float;precision highp int;
uniform vec2 R;uniform float T;uniform vec3 ro,ta,KEY,RIM;uniform float fov,roll;uniform vec4 U[16];uniform vec3 J[24];uniform vec4 Q[18];uniform vec4 XR;
layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;
${RAMPS.map((r,i)=>`#define m_${r[0]} ${i}.`).join('\n')}
float h1(float n){return fract(sin(n*127.1)*43758.5453);}
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float tri(float x){return abs(fract(x)-.5)*4.-1.;}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float smax(float a,float b,float k){return -smin(-a,-b,k);}
vec2 u(vec2 a,vec2 b){return a.x<b.x?a:b;}
float cap(vec3 p,vec3 a,vec3 b,float r){vec3 q=p-a,c=b-a;return length(q-c*clamp(dot(q,c)/dot(c,c),0.,1.))-r;}
float cone(vec3 p,vec3 a,vec3 b,float r,float s){vec3 q=p-a,c=b-a;float h=clamp(dot(q,c)/dot(c,c),0.,1.);return length(q-c*h)-mix(r,s,h);}
float ell(vec3 p,vec3 r){float k=length(p/r),j=length(p/(r*r));return k*(k-1.)/max(j,1e-4);}
float box(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float cyl(vec2 q,float r,float h,float e){vec2 d=abs(q)-vec2(r,h)+e;return min(max(d.x,d.y),0.)+length(max(d,0.))-e;} // q=(radius,axis)
`;
export const TAIL=`
vec3 nrm(vec3 p,float e){vec2 k=vec2(1,-1);return normalize(k.xyy*map(p+k.xyy*e).x+k.yyx*map(p+k.yyx*e).x+k.yxy*map(p+k.yxy*e).x+k.xxx*map(p+k.xxx*e).x);}
void main(){
 vec2 fc=gl_FragCoord.xy,uv=(fc-.5*R)/R.y;uv*=rot(roll);
 vec3 f=normalize(ta-ro),r=normalize(cross(f,vec3(0,1,0))),up=cross(r,f);
 vec3 rd=normalize(f+(uv.x*r+uv.y*up)*2.*tan(fov*.5));
 float sy=1.-fc.y/R.y+(fc.x/R.x-.5)*XR.w; bool xr=XR.x>.5&&sy>XR.y&&sy<XR.z;
#ifdef DENS
 if(xr){float t=XA,s=0.,dt=(XB-XA)/XN;for(float i=0.;i<XN;i++){s+=dens(ro+rd*(t+dt*.5))*dt;t+=dt;}
  float g=1.-exp(-s);g+=(ns(vec3(fc*.7,floor(T*12.)))-.5)*.035;o0=vec4(g,m_xray,1.,40.);o1=vec4(0,0,1,50.);return;}
#endif
 float t=TMIN;vec2 h=vec2(1,0);bool hit=false;
 for(int i=0;i<STEPS;i++){h=map(ro+rd*t);if(h.x<.0012*t){hit=true;break;}t+=h.x*LIP;if(t>TMAX)break;}
 if(!hit&&t<TMAX&&h.x<.004*t)hit=true;
 if(!hit){vec3 b=bg(rd,uv);o0=vec4(b.x,b.y,b.z,0.);o1=vec4(0,0,1,1000.);return;}
 vec3 p=ro+rd*t,n=nrm(p,.0015*t);float mat=h.y;
 float sh=1.;
#ifdef SHADOW
 {float s=.06;for(int i=0;i<22;i++){float d=map(p+n*.03+KEY*s).x;sh=min(sh,9.*d/s);s+=clamp(d,.04,.5);if(sh<.02||s>SHADOW)break;}sh=clamp(sh,0.,1.);}
#endif
 float ao=clamp(.4+.6*map(p+n*.18).x/.18,0.,1.)*clamp(.5+.5*map(p+n*.5).x/.5,0.,1.);
 float df=dot(n,KEY)*.5+.5;df*=df;float lv=.08+.78*df*mix(.42,1.,sh)*mix(.45,1.,ao);
 float fr=pow(1.-max(dot(n,-rd),0.),2.5)*clamp(dot(n,RIM)*1.3+.2,0.,1.);lv+=fr*.45;
 float sp=pow(max(dot(reflect(rd,n),KEY),0.),24.)*sh;
 if(mat==m_metal||mat==m_gold){vec3 q=reflect(rd,n);lv=lv*.55+.5*smoothstep(-.1,.75,sin(q.y*4.+q.x*3.+q.z*2.+1.))*mix(.4,1.,ao)+sp*.8;}
 else if(mat==m_white||mat==m_jacket||mat==m_eye||mat==m_blast||mat==m_clast||mat==m_hat||mat==m_rbc||mat==m_soft||mat==m_frame||mat==m_tool||mat==m_paint||mat==m_nail||mat==m_clot)lv+=sp*.6;
 float fl=0.,id=mat;mats(p,n,rd,lv,mat,id,fl);
 vec3 vn=vec3(dot(n,r),dot(n,up),-dot(n,f));
 o0=vec4(clamp(lv,0.,.999),mat,fl,id);o1=vec4(vn,t);
}`;
const POST=`#version 300 es
precision highp float;uniform sampler2D A,B,P;uniform float dith,inv,cut;uniform vec2 R;out vec4 o;
const float m_s=${M.snow}.;
float bay(ivec2 p){int x=p.x&3,y=p.y&3;int b[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5);return (float(b[y*4+x])+.5)/16.;}
vec3 col(float m,float i){return texelFetch(P,ivec2(int(i),int(m+.5)),0).rgb;}
void main(){ivec2 ip=ivec2(gl_FragCoord.xy);vec4 a=texelFetch(A,ip,0),b=texelFetch(B,ip,0);
 float n=texelFetch(P,ivec2(16,int(a.y+.5)),0).r*255.;float l=a.x;bool ink=false,soft=false;float hi=0.;
 ivec2 D[4]=ivec2[4](ivec2(1,0),ivec2(-1,0),ivec2(0,1),ivec2(0,-1));
 for(int i=0;i<4;i++){ivec2 q=clamp(ip+D[i],ivec2(0),ivec2(R)-1);vec4 c=texelFetch(A,q,0),d=texelFetch(B,q,0);float dz=b.w-d.w;
  bool hs=a.w>=80.&&a.w<90.&&c.w>=80.&&c.w<90.;
  if(hs&&a.w!=c.w){if(a.w>80.&&c.w>80.){if(dz>.05)ink=true;else if(dz>=0.)soft=true;}else if(dz>.16)ink=true;}
  else if(a.w!=c.w){if(dz>.12*(.4+.06*d.w)&&c.w!=40.)ink=true;else if(dz>=0.&&c.w!=40.&&a.w!=40.)soft=true;}
  else if(a.w>0.&&a.w!=40.){if(dz>(abs(a.y-m_s)<.5?3.:.35)+.02*d.w)ink=true;else if(dot(b.xyz,d.xyz)<.72){if(dz>0.)hi-=1.;else hi+=.5;}}
  // second ring makes the outer contour two pixels wide
  ivec2 q2=clamp(ip+D[i]*2,ivec2(0),ivec2(R)-1);vec4 c2=texelFetch(A,q2,0),d2=texelFetch(B,q2,0);
  if(c2.w!=a.w&&c2.w>0.&&c2.w!=40.&&b.w-d2.w>2.2)ink=true;}
 float k=clamp(floor(l*n+(bay(ip)-.5)*dith*(a.z>.5?2.2:1.)+clamp(hi,-1.,1.)),0.,n-1.);
 vec3 c=ink?vec3(.086,.05,.18):soft?col(a.y,max(0.,min(1.,k-2.))):col(a.y,k);
 if(inv>.5&&a.w==40.)c=col(a.y,n-1.-k);
 o=(cut>.5&&a.w==0.&&!ink)?vec4(0.):vec4(c,1.);}`;
export class GL{
 constructor(){const c=this.c=document.createElement('canvas');c.width=W;c.height=H;const g=this.g=c.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true});
  if(!g.getExtension('EXT_color_buffer_float'))throw Error('no float targets');
  this.vs=this.sh(g.VERTEX_SHADER,`#version 300 es
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}`);
  const tx=(w,h,i,f,t,d)=>{const x=g.createTexture();g.bindTexture(g.TEXTURE_2D,x);g.texImage2D(g.TEXTURE_2D,0,i,w,h,0,f,t,d);for(const k of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,k,g.NEAREST);return x;};
  this.A=tx(W,H,g.RGBA16F,g.RGBA,g.HALF_FLOAT,null);this.B=tx(W,H,g.RGBA16F,g.RGBA,g.HALF_FLOAT,null);this.P=tx(17,64,g.RGBA8,g.RGBA,g.UNSIGNED_BYTE,pal);
  this.fb=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,this.fb);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,this.A,0);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT1,g.TEXTURE_2D,this.B,0);
  g.drawBuffers([g.COLOR_ATTACHMENT0,g.COLOR_ATTACHMENT1]);this.post=this.prog(POST);this.cache={};g.viewport(0,0,W,H);}
 sh(t,s){const g=this.g,x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS)){const e=g.getShaderInfoLog(x);const n=+(/ERROR: 0:(\d+)/.exec(e)||[])[1];throw Error(e+'\n'+(s.split('\n')[n-1]||''));}return x;}
 prog(f){const g=this.g,p=g.createProgram();g.attachShader(p,this.vs);g.attachShader(p,this.sh(g.FRAGMENT_SHADER,f));g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));return{p,l:n=>g.getUniformLocation(p,n)};}
 draw(key,src,s){const g=this.g,q=this.cache[key]||(this.cache[key]=this.prog(HEAD+src+TAIL));g.useProgram(q.p);g.bindFramebuffer(g.FRAMEBUFFER,this.fb);
  g.uniform2f(q.l('R'),W,H);g.uniform1f(q.l('T'),s.t||0);for(const k of['ro','ta'])g.uniform3fv(q.l(k),s[k]);
  const nz=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)};g.uniform3fv(q.l('KEY'),nz(s.key||[.5,.8,.6]));g.uniform3fv(q.l('RIM'),nz(s.rim||[-.8,.3,-.5]));
  g.uniform1f(q.l('fov'),(s.fov||35)*Math.PI/180);g.uniform1f(q.l('roll'),s.roll||0);const u=new Float32Array(64);(s.U||[]).forEach((v,i)=>v&&u.set(v,i*4));g.uniform4fv(q.l('U'),u);
  const j=new Float32Array(72);(s.J||[]).forEach((v,i)=>v&&j.set(v,i*3));g.uniform3fv(q.l('J'),j);const qq=new Float32Array(72);if(s.Q)qq.set(s.Q);g.uniform4fv(q.l('Q'),qq);g.uniform4fv(q.l('XR'),s.xr||[0,0,0,0]);
  g.drawArrays(g.TRIANGLES,0,3);const o=this.post;g.useProgram(o.p);g.bindFramebuffer(g.FRAMEBUFFER,null);[this.A,this.B,this.P].forEach((x,i)=>{g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,x);g.uniform1i(o.l('ABP'[i]),i);});
  g.uniform2f(o.l('R'),W,H);g.uniform1f(o.l('dith'),s.dith??.26);g.uniform1f(o.l('inv'),s.inv||0);g.uniform1f(o.l('cut'),s.cut||0);g.drawArrays(g.TRIANGLES,0,3);return this.c;}
}
// world -> pixel, the same camera as the shader
export function project(s,p){const sub=(a,b)=>a.map((x,i)=>x-b[i]),cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],nz=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)};
 const f=nz(sub(s.ta,s.ro)),r=nz(cr(f,[0,1,0])),up=cr(r,f),d=sub(p,s.ro),z=dot(d,f),k=1/(2*Math.tan((s.fov||35)*Math.PI/360)*z);let x=dot(d,r)*k,y=dot(d,up)*k;
 const a=(s.roll||0),c=Math.cos(a),q=Math.sin(a);[x,y]=[x*c+y*q,-x*q+y*c]; // inverse of uv*=rot(roll)
 return[W/2+x*H,H/2-y*H,z,k*H];}
