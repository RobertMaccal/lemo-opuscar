// GLSL scenes. Every scene defines: map(p)->(dist,mat), bg(rd,uv)->(level,mat,flag), mats(...), and optionally dens(p) for the X-ray beam.
const FEMUR=`
float shaftR(float y){return .40+.24*smoothstep(-1.9,-3.7,y)+.10*smoothstep(2.0,3.2,y);}
float femur(vec3 p){
 float b=length(p-vec3(-.2,clamp(p.y,-3.6,3.6),0))-1.5;if(b>.6)return b;
 p.z+=.18*smoothstep(1.8,4.2,abs(p.y));
 float d=max(length(p.xz)-shaftR(p.y),abs(p.y)-3.45);
 if(p.y>1.5){d=smin(d,cone(p,vec3(0,2.9,0),vec3(-.95,3.62,.05),.36,.27),.35);d=smin(d,length(p-vec3(-1.12,3.78,.08))-.5,.08);
  d=smin(d,ell(p-vec3(.2,3.42,-.05),vec3(.42,.52,.42)),.3);d=smin(d,length(p-vec3(-.36,2.45,-.2))-.16,.3);}
 if(p.y<-1.5){d=smin(d,ell(p-vec3(-.45,-3.72,-.08),vec3(.46,.52,.62)),.22);d=smin(d,ell(p-vec3(.45,-3.72,-.08),vec3(.46,.48,.62)),.22);}
 return d;}
float frac(vec3 p){return p.y-.38*p.x-.13*tri(p.z*1.3+.2)-.07*tri(p.x*2.7+p.z*1.9)-.03*tri(p.z*6.+p.x*3.);}
`;
// U0 upper xyz,rot  U1 lower xyz,rot  U2 gap,bend,callus,callusHard  U3 plateOff,-,cutZ,-  U4/U5 screw offsets  U6 tool x,y,spin,kind  U7 clamp open,-  U8 chips,time U9..U11 clasts
export const BONE=f=>`${f}
#define STEPS 110
#define LIP .8
#define TMIN 1.
#define TMAX 26.
#define XA (length(ro-ta)-3.)
#define XB (length(ro-ta)+3.)
#define XN 56.
#ifndef NOSH
#define SHADOW 3.
#endif
${FEMUR}
vec3 bend(vec3 p){p.x+=U[2].y*(1.-smoothstep(0.,3.6,abs(p.y)));return p;}
vec3 pu(vec3 p){p=bend(p)-U[0].xyz;p.xy*=rot(U[0].w);return p;}
vec3 pl(vec3 p){p=bend(p)-U[1].xyz;p.xy*=rot(U[1].w);return p;}
float cav(vec3 q){return max(length(q.xz)-.21,abs(q.y)-2.7);}
vec2 half_(vec3 q,float s){float f=frac(q)*s,d=max(femur(q),-(f-U[2].x));float c=cav(q);return u(vec2(max(d,-c),m_bone),vec2(max(max(d,c),-(f-U[2].x-.05)),m_marrow));}
float scI(float y){return clamp(floor((abs(y)-.8)/.4+.5),0.,3.);}
float scOff(float i,float up){return up>0.?U[4][int(i)]:U[5][int(i)];}
float screw(vec3 p,float off,float L){float x=p.x-off,r=length(p.yz),a=atan(p.z,p.y)/6.28318;float taper=smoothstep(-L,-L+.16,x);
 float d=max(r-(.062+.05*(.5+.5*tri(p.x*8.+a))*step(x,.42))*mix(.35,1.,taper),max(x-.5,-L-x));
 float h=cyl(vec2(r,x-.58),.145,.08,.02);float ph=a*6.28318+off*50.;h=max(h,-max(r-.075-.018*cos(ph*6.),.6-x));return min(d*.75,h);}
vec2 metal(vec3 p){vec2 o=vec2(1e3,0);
#ifdef PLATE
 vec3 q=p;q.x-=U[3].x;float b=box(q-vec3(.5,0,0),vec3(.3,2.6,.5),0.);if(b>.4)o=vec2(b,m_metal);else{
 float i=scI(q.y),y=abs(q.y)-(.8+.4*i);float w=.24+.035*cos((abs(q.y)-.8)/.4*6.28318);
 vec3 e=vec3(q.x-.47+q.z*q.z*.35,q.y,q.z);float d=box(e,vec3(.07,2.32,w),.045);d=max(d,-(length(vec2(y,q.z))-.115));
#ifdef CUT
 d=max(d,p.z-U[3].z);
#endif
 o=vec2(d,m_metal);}
#endif
#ifdef SCREWS
 {float i=scI(p.y),s=sign(p.y),off=scOff(i,s);if(off<20.)o=u(o,vec2(screw(vec3(p.x,p.y-s*(.8+.4*i),p.z),off,.60),m_gold));else o.x=min(o.x,.5+abs(length(p.yz-vec2(s*(.8+.4*i),0.))));}
#endif
 return o;}
float callus(vec3 p){float g=U[2].z;if(g<.01)return 1e3;vec3 q=p-vec3(-.06,0,0);float d=ell(q,vec3(.36+.36*g,.5+.55*g,.36+.36*g));if(d<.3)d+=.05*g*sin(p.x*9.+1.)*sin(p.y*8.)*sin(p.z*9.);return max(d,p.x-.40);}
vec2 map(vec3 p){
 vec2 o=u(half_(pu(p),1.),half_(pl(p),-1.));
 {float c=callus(p);o=u(o,vec2(c,U[2].w>.5?m_bone:m_soft));}
#ifdef CUT
 o.x=max(o.x,-max(length(p.yz-vec2(.8,0.))-.075,U[7].y-p.x));o.x=max(o.x,p.z-U[3].z);
#endif
#ifdef TWO
 o.x=min(o.x,1e3);
#endif
 o=u(o,metal(p));
#ifdef CHIPS
 if(U[8].y>.5)for(int i=0;i<7;i++){float k=float(i),s=U[8].x;vec3 v=normalize(vec3(h1(k)-.5,h1(k+9.)-.5,h1(k+5.)-.2));vec3 q=p-U[0].xyz*.5-v*(.35+s*(1.+h1(k+3.)));q.xy*=rot(k+s*3.);q.yz*=rot(k*2.+s*2.);o=u(o,vec2(box(q,vec3(.05,.11,.07)*(1.+h1(k+2.)),.01),m_bone));}
#endif
#ifdef TOOL
 {vec3 q=p-vec3(U[6].x,U[6].y,0);float r=length(q.yz),a=atan(q.z,q.y)/6.28318;
  if(U[6].w<.5){float d=max(r-.075-.022*tri(q.x*3.+a+U[6].z),-q.x)*.8;d=max(d,q.x-1.5);d=max(d,r-q.x*.9-.005);o=u(o,vec2(d,m_metal));}
  else o=u(o,vec2(cyl(vec2(r+.012*cos((a*6.28+U[6].z*6.28)*6.),q.x-.75),.065,.75,.01),m_metal));
  float c=cyl(vec2(r+.02*step(.5,fract(a*3.+U[6].z)),q.x-1.62),.17,.18,.03);o=u(o,vec2(c,m_metal));o=u(o,vec2(cyl(vec2(r,q.x-2.6),.34,.8,.1),m_tool));o=u(o,vec2(cyl(vec2(r,q.x-2.05),.36,.06,.02),m_ink));}
#endif
#ifdef CLAMP
 for(int i=0;i<2;i++){float s=i==0?1.:-1.;vec3 q=p-vec3(0,s*.95+(s>0.?U[0].y:U[1].y),0);q.x-=(s>0.?U[0].x:U[1].x);float w=U[7].x;
  if(length(q-vec3(1.9,0,0))<3.2){float z=abs(q.z);vec3 e=vec3(q.x,q.y,z);vec3 A=vec3(-.05,0,.36+w),B=vec3(.62,.0,.74+w*.9),C=vec3(1.75,0,.03),D=vec3(3.7,0,.42+w*.5);
  float d=min(cone(e,A,B,.02,.085),min(cone(e,B,C,.085,.12),min(cone(e,C,D,.11,.085),length(vec2(length(e.xz-vec2(3.95,.55+w*.5))-.24,e.y))-.075)));d=min(d,cyl(vec2(length(q.xz-vec2(1.75,0)),q.y),.16,.17,.03));o=u(o,vec2(d,m_metal));}else o.x=min(o.x,length(q-vec3(1.9,0,0))-3.);}
#endif
#ifdef WOUND
 {float e=length(vec2(p.y/3.3,p.z/1.45));float w=.045*sin(p.y*7.+sin(p.x*5.)*1.5);float hole=(e-mix(.62,1.,smoothstep(-.9,1.1,p.x)))*1.15+w*.5;
  float top=p.x-1.05-.12*smoothstep(1.35,1.0,e);float d=max(top,-hole);d=min(d,p.x+.62+.08*sin(p.y*3.)*sin(p.z*5.));
  float m=e>1.42?m_drape:e>1.0&&p.x>1.0?m_skin:p.x>.72?m_fat:m_muscle;o=u(o,vec2(d*.72,m));}
#endif
#ifdef CLASTS
 for(int i=0;i<3;i++){vec3 q=p-U[9+i].xyz;if(length(q)<.8){float a=atan(q.y,q.x);float d=length(q*vec3(1,1.15+.1*sin(T*14.+float(i)),1))-.27-.03*sin(a*7.+T*6.)*sin(q.z*18.);o=u(o,vec2(d*.8,m_clast));}else o.x=min(o.x,length(q)-.5);}
#endif
 return o;}
float dens(vec3 p){float s=0.;vec3 a=pu(p),b=pl(p);
 for(int i=0;i<2;i++){vec3 q=i==0?a:b;float f=frac(q)*(i==0?1.:-1.)-U[2].x;if(f>0.){float d=femur(q);if(d<0.)s+=cav(q)<0.?.35:.4+1.9*smoothstep(-.28,-.02,d);}}
 float th=length(p.xz-vec2(-.25,-.1))-(1.75-.10*p.y*-1.+.08*sin(p.y*1.3));s+=th<0.?.075+.05*ns(vec3(p.x*5.,p.y*.9,p.z*5.)):0.;
 if(callus(p)<0.)s+=.3;
#if defined(PLATE)||defined(SCREWS)
 float m=metal(p).x;if(m<.02)s+=9.;
#endif
 return s;}
vec3 bg(vec3 rd,vec2 uv){
#ifdef BGDAWN
 float d=U[12].x;float v=clamp(.62-uv.y*.75+d*.35,0.,.99);float st=step(.997,ns(vec3(floor(uv*240.),1.))+.0);return vec3(v*.9,m_dawn,1);
#else
#ifdef BGRED
 float v=.62-.55*length(uv*vec2(1.2,.8))+.1*sin(uv.y*14.+uv.x*9.);return vec3(v,m_deep,1);
#else
 float v=.75-.75*length(uv-vec2(.05,.1));v+=.12*step(.0,sin((uv.x+uv.y*.6)*26.))*step(uv.x+uv.y*.6,.6);return vec3(v,m_or,1);
#endif
#endif
}
void mats(vec3 p,vec3 n,vec3 rd,inout float lv,inout float mat,inout float id,inout float fl){
 if(mat==m_bone||mat==m_marrow){
#ifdef CUT
  if(p.z>U[3].z-.012){float d=femur(pu(p));if(mat==m_bone){lv=.74+.1*step(.55,ns(p*vec3(14.,5.,1.)))-.25*step(-.045,d);fl=1.;}else{lv=.35+.4*step(.52,ns(p*13.));}
   id=mat;}
  else
#endif
  {if(mat==m_bone){lv+=.07*(ns(p*vec3(7.,1.6,7.))-.5)*2.;lv+=.06;if(callus(p)<.03){lv-=.07+.08*step(.6,ns(p*9.));}}
   else lv+=.3*(ns(p*16.)-.4);}
  if(mat==m_bone&&U[2].x>-.02&&min(abs(frac(pu(p))),abs(frac(pl(p))))<.05+max(U[2].x,0.)&&femur(pu(p))>-.03)lv-=.0;
 }
 if(mat==m_muscle){lv+=.22*(ns(vec3(p.x*7.,p.y*.8,p.z*7.))-.5);lv=max(lv,.12);}
 if(mat==m_fat)lv+=.2*(ns(p*9.)-.5);
 if(mat==m_drape){float g=length(vec2(p.y/3.3,p.z/1.45));lv+=.08*sin(p.z*3.+p.y*1.3)-.03;if(g<1.52)lv+=.2;id=60.;}
 if(mat==m_skin)id=61.;
 if(mat==m_soft)lv+=.12*(ns(p*8.)-.5);
 if(mat==m_clast)lv=lv*.8+.2;
}
`;
// ---------- skier on the mountain ----------
export const SLOPE=f=>`${f}
#define STEPS 190
#define LIP .75
#define TMIN .5
#define TMAX 60.
#define XA (length(ro-J[0])-2.2)
#define XB (length(ro-J[0])+2.2)
#define XN 170.
#define SHADOW 5.
// U0 scroll, slope, rockZ, rockOn ; U1 sunY ; U2 metal
float gnd(vec2 q){float z=q.y-U[0].x;return -U[0].y*q.y+.22*sin(q.x*.9+z*.31)*sin(z*.47)+.06*sin(z*1.7+q.x*2.1);}
vec2 map(vec3 p){
 float g=p.y-gnd(p.xz);vec2 o=vec2(g*.8,m_snow);
 {vec2 c=vec2(4.6,5.2),q=vec2(p.x,p.z-U[0].x),i=floor(q/c);vec2 k=vec2(h1(i.x*7.1+i.y*3.3),h1(i.x*1.7+i.y*9.2));vec2 w=(i+.3+.4*k)*c;float side=U[2].z>.5?step(3.4,-w.x):step(3.4,abs(w.x));
  float cell=min(min(fract(q.x/c.x),1.-fract(q.x/c.x))*c.x,min(fract(q.y/c.y),1.-fract(q.y/c.y))*c.y)+.45;
  if(p.y-gnd(p.xz)>4.2)o.x=min(o.x,p.y-gnd(p.xz)-3.9);else if(side>.5){vec3 e=vec3(p.x-w.x,p.y-gnd(vec2(w.x,w.y+U[0].x)),q.y-w.y);float hh=2.2+1.6*k.x,y=e.y/hh;float r=length(e.xz);float t=fract(y*4.);float d=max((r-(1.02-y)*.8*(1.-.45*t))*.55,max(-e.y+.2,e.y-hh));
   d=min(d,max(r-.12,abs(e.y)-.6));if(d<cell)o=u(o,vec2(d,m_pine));else o.x=min(o.x,cell);}else o.x=min(o.x,cell);}
 if(U[0].w>.5){vec3 q=p-vec3(0,gnd(vec2(0,U[0].z)),U[0].z);float d=length(q)-1.3;if(d<.5){vec3 a=abs(q*vec3(1.,1.15,1.1));d=max(max(a.x,a.y),a.z)-.42;d=max(d,dot(a,normalize(vec3(1,1.1,.9)))-.58);d=max(d,dot(a,normalize(vec3(.2,1.,.9)))-.52);}o=u(o,vec2(d,m_rock));}
#ifndef NOSKI
 float b=length(p-J[0])-1.9;if(b>.8)return u(o,vec2(b,m_jacket));
 vec3 sd=normalize(cross(J[12],J[11]));
 vec3 hL=J[0]+sd*.13,hR=J[0]-sd*.13,ch=J[1];
 float d=smin(cone(p,hL,J[3],.17,.13),cone(p,J[3],J[4],.13,.11),.05);d=min(d,smin(cone(p,hR,J[5],.17,.13),cone(p,J[5],J[6],.13,.11),.05));o=u(o,vec2(d,m_pants));
 vec3 sl=ch+sd*.2,sr=ch-sd*.2;d=cone(p,J[0],ch,.22,.27);d=smin(d,length(p-mix(sl,sr,.5))-.26,.1);o=u(o,vec2(d,m_jacket));
 d=min(smin(cone(p,sl,J[7],.125,.105),cone(p,J[7],J[8],.105,.085),.04),smin(cone(p,sr,J[9],.125,.105),cone(p,J[9],J[10],.105,.085),.04));o=u(o,vec2(d,m_jacket));
 d=min(length(p-J[8]),length(p-J[10]))-.11;o=u(o,vec2(d,m_frame));
 {vec3 F=J[14],V=normalize(J[2]-ch),S=normalize(cross(V,F));F=cross(S,V);vec3 q=p-J[2];q=vec3(dot(q,S),dot(q,V),dot(q,F));
  o=u(o,vec2(length(q-vec3(0,-.03,.04))-.235,m_skin));o=u(o,vec2(max(length(q-vec3(0,.05,-.02))-.275,-(max(.0+q.y-.14,.05-q.z))),m_white));
  float a=atan(q.x,q.z),r=length(q.xz);o=u(o,vec2(box(vec3(a*.24,q.y-.03,r-.24),vec3(.24,.085,.05),.03),m_frame));o=u(o,vec2(box(vec3(a*.24,q.y-.035,r-.255),vec3(.19,.062,.05),.03),m_lens));
  vec3 bL=vec3(.18,-.2,.0);d=min(cone(q,vec3(.17,-.15,-.05),vec3(.27,-.46,-.12+.05*sin(T*7.)),.075,.045),cone(q,vec3(-.17,-.15,-.05),vec3(-.27,-.46,-.12+.05*sin(T*7.+1.)),.075,.045));o=u(o,vec2(d,m_hair));}
 for(int i=0;i<2;i++){vec3 c=i==0?J[4]:J[6];vec3 q=p-c;vec3 e=vec3(dot(q,sd),dot(q,J[12]),dot(q,J[11]));o=u(o,vec2(box(e-vec3(0,-.02,.05),vec3(.1,.13,.19),.05),m_frame));
  e.y-=.16*smoothstep(.75,1.15,e.z);o=u(o,vec2(box(e-vec3(0,-.17,.12),vec3(.075,.028,1.05),.02),m_ski));
  vec3 h=i==0?J[8]:J[10];o=u(o,vec2(cap(p,h+J[13]*-.12,h+J[13]*.95,.02),m_ink));}
#endif
 return o;}
#ifdef DENS
float B(vec3 p,vec3 a,vec3 b,float r){float d=cap(p,a,b,r);d=min(d,min(length(p-a),length(p-b))-r*1.7);return d<0.?6.:0.;}
float dens(vec3 p){float s=0.,m=map(p).x;vec3 sd=normalize(cross(J[12],J[11]));vec3 hL=J[0]+sd*.13,hR=J[0]-sd*.13;
 if(m<0.)s+=length(p-J[0])<1.6?.8:.3;
 s+=B(p,hL,J[3],.04)+B(p,hR,J[5],.04)+B(p,J[3],J[4],.033)+B(p,J[5],J[6],.033)+B(p,J[0],J[1],.05)+B(p,J[7],J[8],.026)+B(p,J[9],J[10],.026)+B(p,J[1]+sd*.2,J[7],.03)+B(p,J[1]-sd*.2,J[9],.03)+B(p,hL,hR,.06);
 {vec3 q=p-J[2];float d=length(q)-.2;s+=abs(d)<.03?2.:0.;vec3 v=normalize(J[1]-J[0]);float y=dot(p-J[0],v);vec3 c=p-J[0]-v*y;float r=length(c);if(y>.25&&y<.62&&abs(r-.17)<.02&&fract(y*9.)<.45)s+=2.6;}
 {vec3 a=hL,b=J[3],v=normalize(b-a);float L=length(b-a);vec3 o=normalize(cross(v,cross(vec3(0,0,1),v)));vec3 q=p-a;float y=dot(q,v)-L*.5;vec3 c=q-v*(y+L*.5);vec3 sdv=normalize(sd-v*dot(sd,v));float x=dot(c,sdv),z=dot(c,cross(v,sdv));
  if(max(abs(y)-.2,max(abs(x-.075)-.012,abs(z)-.045))<0.)s+=40.;float k=(floor((y+.2)/.0667)+.5)*.0667-.2;if(abs(y)<.2&&length(vec2(y-k,z))<.013&&x>-.085&&x<.13)s+=40.;}
 return s;}
#endif
vec3 bg(vec3 rd,vec2 uv){float a=atan(rd.x,-rd.z),e=rd.y/length(rd.xz);
 float l=.93-1.15*(e-U[1].y);l-=.10*abs(a)*.5;
 vec2 sp=vec2(a-U[1].z,e-U[1].y-.09);float sd=length(sp);if(sd<.115)return vec3(.97,m_dawn,0);l+=.12*smoothstep(.45,.1,sd);
 float cl=ns(vec3(a*3.+T*.02,e*16.,3.));if(cl>.62&&e>.12)l+=.1;
 float m=.0;for(int i=0;i<3;i++){float k=float(i);float r=U[1].y+.20-.09*k+.12*abs(tri(a*(.55+.3*k)+k*.37))*.9+.05*abs(tri(a*(2.1+k)+k))+.015*tri(a*9.+k*3.);if(e<r){float cap_=step(r-.05-.05*abs(tri(a*7.+k)),e);l=mix(.52-.14*k,.80-.17*k,cap_*step(.3,fract(a*(2.1+k)+k)));l+=.05*step(fract(a*(2.1+k)+k+e*1.2),.5);}}
 return vec3(clamp(l,0.02,.98),m_sky,1);}
void mats(vec3 p,vec3 n,vec3 rd,inout float lv,inout float mat,inout float id,inout float fl){
 if(mat==m_snow){lv=lv*1.05+.04;float z=p.z-U[0].x;float tr=abs(p.x-U[2].w-.0);lv-=.10*step(.55,ns(vec3(p.x*.8,z*3.,2.)))*.6;fl=1.;}
 if(mat==m_pine){if(n.y>.25&&ns(p*3.+vec3(0,0,-U[0].x*3.))>.38){mat=m_snow;lv=.35+.5*lv;}}
 if(mat==m_rock){if(n.y>.6){mat=m_snow;lv+=.1;}lv+=.05;}
 if(mat==m_jacket){lv+=.03;vec3 q=p-J[1];float y=dot(q,normalize(J[1]-J[0]));if(abs(y+.12)<.05){mat=m_frame;lv+=.1;}}
 if(mat==m_lens){vec3 r=reflect(rd,n);lv=.55+.45*r.y+.35*step(.75,sin((p.x+p.y)*22.));fl=1.;}
}
`;
// ---------- big head: skier or surgeon ----------
export const FACE=f=>`${f}
#ifdef SURG
#define SKN m_skin2
#define BRW m_dark
#else
#define SKN m_skin
#define BRW m_hair
#endif
#define STEPS 90
#define LIP .8
#define TMIN 1.
#define TMAX 14.
#define SHADOW 2.
// U0 mouthOpen, mouthWide, goggleY, goggleTilt ; U1 look x,y, brow, blink ; U2 rock size, x,y ; U3 headshake
float gog(vec3 p,float hw,float hh,float dz){p.y-=U[0].z;p.xy*=rot(U[0].w);float a=atan(p.x,p.z),r=length(p.xz);vec3 q=vec3(a*.98,p.y,r-.98-dz);q.y+=.10*exp(-a*a*30.)*step(q.y,0.);return box(q,vec3(hw,hh,.10),.08);}
vec2 map(vec3 p0){vec3 p=p0;p.xz*=rot(U[3].x);p.yz*=rot(U[3].y);
 float o_=U[0].x;
 float s=ell(p-vec3(0,.12,-.05),vec3(.86,1.0,.9));s=smin(s,ell(p-vec3(0,-.52-.16*o_,.12),vec3(.60,.52,.62)),.35);
 s=smin(s,length(vec3(abs(p.x)-.44,p.y+.22,p.z-.52))-.26,.18);
 s=smin(s,cone(p,vec3(0,.12,.84),vec3(0,-.17,1.0),.07,.125),.1);
#ifdef SURG
 vec2 o=vec2(s,SKN);
 {float m=smin(ell(p-vec3(0,-.30,.12),vec3(.80,.72,.86)),ell(p-vec3(0,-.25,.5),vec3(.42,.42,.56)),.3)-.02;m=min(m,s-.03);m=max(m,p.y+.08+.10*smoothstep(.0,.5,abs(p.x))-.12*exp(-p.x*p.x*20.));m=max(m,-p.z-.0);m+=.014*sin(p.y*34.+p.x*p.x*3.)*step(p.y,-.22)*step(-.66,p.y);o=u(o,vec2(m*.8,m_mask));
  float c=ell(p-vec3(0,.28,-.12),vec3(.97,.98,1.02));c=max(c,-(p.y-.60+.12*p.z*0.));o=u(o,vec2(c,m_drape));
  o=u(o,vec2(ell(vec3(abs(p.x)-.93,p.y-.02,p.z+.05),vec3(.10,.24,.16)),SKN));
  vec3 q=vec3(abs(p.x)-.36,p.y-.17,p.z-.99+.12*abs(p.x));float r=length(q.xy*vec2(1.,1.12));float fr=cyl(vec2(r,q.z),.31,.035,.02);fr=max(fr,-(r-.255));o=u(o,vec2(fr,m_ink));
  float le=cyl(vec2(r,q.z),.255,.012,.005);if(U[2].x>.02)o=u(o,vec2(le+ (q.x+q.y*.8>.32-U[2].x?0.:.5),m_lens));
  o=u(o,vec2(cap(p,vec3(-.1,.2,.98),vec3(.1,.2,.98),.03),m_ink));o=u(o,vec2(cap(vec3(abs(p.x),p.yz),vec3(.64,.2,.9),vec3(.93,.15,.0),.03),m_ink));}
#else
 {vec3 q=p-vec3(0,-.52-.10*o_,.72);float m=ell(q,vec3(.13+.22*U[0].y,.03+.30*o_,.5));s=smax(s,-m,.05);}
 vec2 o=vec2(s,SKN);
 if(o_>.04){vec3 q=p-vec3(0,-.52-.10*o_,.60);o=u(o,vec2(ell(q,vec3(.16+.24*U[0].y,.06+.30*o_,.12)),m_dark));o=u(o,vec2(box(q-vec3(0,.215*o_,.10),vec3(.085+.09*U[0].y,.05,.04),.03),m_eye));o=u(o,vec2(ell(q-vec3(0,-.24*o_,.10),vec3(.17,.09,.13)),m_tongue));}
 {float h=length(p-vec3(0,.26,-.12))-1.09;h=max(h,-max(p.y-.50,-p.z+.12));o=u(o,vec2(h,m_white));
  float v=box(vec3(p.x,p.y-.52,length(p.xz)-1.03),vec3(1.2,.05,.1),.04);if(p.z>0.)o=u(o,vec2(v,m_frame));}
 o=u(o,vec2(gog(p,.86,.33,.0),m_frame));o=u(o,vec2(gog(p,.74,.24,.045),m_lens));
 for(int i=0;i<4;i++){float k=float(i);vec3 q=vec3(abs(p.x)-.86-.05*k,p.y+.48+.27*k,p.z-.02);float sw=U[3].z*k*.05;q.x-=sw;o=u(o,vec2(ell(q,vec3(.17-.012*k,.18,.17-.012*k)),m_hair));}
 o=u(o,vec2(length(vec3(abs(p.x)-1.06-U[3].z*.2,p.y+1.5,p.z-.02))-.12,m_blast));
#endif
 {vec3 q=vec3(abs(p.x)-.35,p.y-.17,p.z-.68);float e=ell(q,vec3(.21,.215*(1.-.85*U[1].w),.20));o=u(o,vec2(e,m_eye));
  float bw=cone(vec3(abs(p.x),p.yz),vec3(.17,.43+U[1].z*.10,.86),vec3(.56,.47-U[1].z*.12,.72),.045,.03);o=u(o,vec2(bw,BRW));}
 {vec3 q=p0-vec3(0,-1.75,-.2);float d=cyl(vec2(length(p0.xz),p0.y+1.2),.45,.5,.1);o=u(o,vec2(d,SKN));
#ifdef SURG
  d=ell(p0-vec3(0,-2.62,-.25),vec3(1.9,1.55,.95));o=u(o,vec2(d,m_drape));
#else
  d=ell(p0-vec3(0,-2.6,-.3),vec3(1.8,1.3,.95));o=u(o,vec2(d,m_jacket));d=length(vec2(length(p0.xz*vec2(1.,1.05))-.62,p0.y+1.32))-.22;o=u(o,vec2(d,m_jacket));
#endif
 }
 return o;}
vec3 sky(vec3 r){float l=.9-.8*r.y;float a=atan(r.x,r.z);float m=.02+.10*abs(tri(a*.55+.2));if(r.y<m)l=.42;if(r.y<-.10)return vec3(.78+.5*r.y,m_snow,1);if(length(vec2(a-.5,r.y-.18))<.13)return vec3(.99,m_dawn,0);return vec3(clamp(l,.05,.98),m_sky,1);}
vec3 bg(vec3 rd,vec2 uv){
#ifdef SURG
 float v=.35+.35*uv.y;vec2 q=uv-vec2(0.,.40);float c=1e3;for(int i=0;i<6;i++){float a=float(i)*1.047;c=min(c,length((q-.12*vec2(cos(a),sin(a)*.5))*vec2(1.,1.8))-.05);}c=min(c,length(q*vec2(1.,1.8))-.05);
 if(c<0.)return vec3(.99,m_mask,0);if(length(q*vec2(1.,1.8))<.235)return vec3(.35,m_metal,0);v+=.35*smoothstep(.35,0.,c);return vec3(v,m_or,1);
#else
 if(U[2].w>.5){float a=atan(uv.y+.02-U[2].z,uv.x-U[2].y);float s=step(.0,sin(a*22.+floor(T*12.)*1.7));return vec3(.30+.22*s+.3*length(uv),m_sky,1);}
 vec3 r=rd;r.z=-r.z;float e=rd.y;float l=.80-.9*e;float a=atan(rd.x,-rd.z);float m=-.05+.35*abs(tri(a*.8+.1));if(e<m)l=.45-.1*step(fract(a*.8+.1),.5);if(e<-.22)return vec3(.6+e*.6,m_snow,1);return vec3(clamp(l,0.,.98),m_sky,1);
#endif
}
void mats(vec3 p,vec3 n,vec3 rd,inout float lv,inout float mat,inout float id,inout float fl){vec3 q=p;q.xz*=rot(U[3].x);q.yz*=rot(U[3].y);
 if(mat==SKN){lv+=.10;vec2 c=vec2(abs(q.x)-.5,q.y+.24);if(length(c*vec2(1.,1.5))<.13&&q.z>.3){lv-=.05;}
#ifndef SURG
  vec2 f=vec2(abs(q.x)-.42,q.y+.18);float fk=min(length(f),min(length(f-vec2(.1,-.05)),length(f-vec2(-.09,-.07))));if(fk<.018&&q.z>.4)lv-=.25;
#endif
 }
 if(mat==m_eye&&q.y>-.12){vec2 c=vec2(q.x-sign(q.x)*.35-U[1].x*.09,q.y-.17-U[1].y*.09);float d=length(c);if(d<.105){mat=m_pupil;id=62.;lv=.1;if(length(c-vec2(.035,.04))<.03){mat=m_eye;lv=.9;}}else lv=max(lv,.6);}
 if(mat==m_lens){vec3 r=reflect(rd,n);
#ifdef SURG
  vec2 c=vec2(abs(q.x)-.36,q.y-.17);mat=m_xray;id=63.;lv=.18;vec2 b=vec2(q.x-sign(q.x)*.36,q.y-.17);float up=step(0.,b.y-.3*b.x);float x=b.x-(up>.5?.03:-.05);x+= .12*b.y*(up*2.-1.);
  if(abs(x)<.045+.05*smoothstep(.1,.22,abs(b.y))&&abs(b.y-.3*b.x)>.012)lv=.85-.25*step(abs(x),.014);if(abs(x)<.13&&lv<.5)lv=.32;fl=0.;
#else
  vec3 s=sky(vec3(r.x*1.3,r.y*1.1-.02,r.z));lv=s.x;mat=s.y;fl=s.z;id=64.;
  vec2 k=vec2(q.x-U[2].y,q.y-U[2].z-U[2].x*.55)/max(U[2].x,.001);vec2 a=abs(k*vec2(1.,1.1));float d=max(max(a.x,a.y),dot(a,vec2(.75,.8)));if(U[2].x>.004&&d<1.&&k.y>-.8){mat=m_rock;lv=k.x>.15+.3*k.y?.12:.40+.12*step(.1,k.y-k.x*.6);if(k.y>.62-.25*abs(k.x)+.08*sin(k.x*9.)){mat=m_snow;lv=.85;}}
  float g=q.x*.8+q.y;if(abs(g-.36)<.035||abs(g-.26)<.015)lv=min(.98,lv+.28);
#endif
 }
 if(mat==m_white){if(abs(q.x)<.10&&q.y>.5){mat=m_frame;lv+=.1;}else if(abs(abs(q.x)-.17)<.03&&q.y>.5){mat=m_blast;}}
}
`;
// ---------- inside the fracture gap ----------
// U0 stage params: clot, soft, brick progress, camY ; U1..U6 osteoblast xyz,squash ; U7 rbc drift
export const MICRO=f=>`${f}
#define STEPS 170
#define LIP .75
#define TMIN .5
#define TMAX 18.
#define SHADOW 3.
float rough(vec3 p){return .16*ns(p*1.6)+.07*ns(p*4.3);}
vec2 wall(vec3 p){float top=1.55+.32*tri(p.x*.23+.1)+.10*tri(p.x*.8+p.z*.3),bot=-1.55+.30*tri(p.x*.21-.2)+.10*tri(p.x*.9+p.z*.4+.3);
 float d=min(top-p.y,p.y-bot);float por=length(vec2(mod(p.x+.35*floor(p.y/.9),1.1)-.55,mod(p.y,.9)-.45))-.17-.06*sin(floor(p.x/1.1+p.y*7.)*5.);
 d=max(max(-(-d),p.z-.55),-1e3);d=d-rough(p)+.1;d=max(d,-max(por,-(p.z-.2)));return vec2(d*.8,m_bone);}
float order(vec3 c){return (c.y*.075+.5)*.82+.18*h3(c*1.37+3.1)+.02*abs(c.x);}
vec2 bricks(vec3 p){float s=.36;vec3 c=floor(p/s),q=p-(c+.5)*s;float cell=s*.5-max(max(abs(q.x),abs(q.y)),abs(q.z))+.03;q.z-=.07*(h3(c*2.1+5.)-.5);
 float lim=max(abs(p.y)-2.2,max(p.z-.42,-p.z-.75));if(lim>.1)return vec2(lim,m_bone);
 float o=order(c);float k=(U[0].z*1.12-o)*9.;if(k<=0.||c.z>0.||c.z<-2.)return vec2(cell,-1.);
 float e=k<1.?1.+2.2*(1.-k)*0.:1.;float gr=clamp(k*1.6,0.,1.);float d=box(q,vec3(s*.5-.012)*mix(.3,1.,gr),.035);return vec2(min(d,cell+.03),d<cell+.03?m_bone:-1.);}
vec2 map(vec3 p){vec2 o=wall(p);
 {float d=box(p-vec3(2.75,0,-.4),vec3(.45,5.,1.4),.08);o=u(o,vec2(d,m_metal));
  float r=length(p.yz-vec2(2.75,-.1));float a=atan(p.z+.1,p.y-2.75)/6.28318;float s=max(r-.42-.13*tri(p.x*1.7+a),abs(p.x)-3.);o=u(o,vec2(s*.6,m_gold));}
#ifdef CLOT
 for(int i=0;i<13;i++){float k=float(i);vec3 c=vec3(-1.9+3.9*h1(k)+.15*sin(T+k),-1.0+2.*h1(k+20.)+.12*sin(T*1.3+k*2.),-.5+.9*h1(k+40.));c=mix(c+vec3(-3.4+k*.1,.4*sin(k),1.2),c,U[1+int(mod(k,3.))].x);vec3 q=p-c;if(length(q)<.7){q.xy*=rot(k+T*.6);q.yz*=rot(k*1.7+T*.4);float r=length(q.xz);float d=length(vec2(max(r-.24,0.),q.y))-.10;d=smin(d,length(vec2(r-.25,q.y))-.115,.05);d+=.05*smoothstep(.2,0.,r);o=u(o,vec2(d*.8,m_rbc));}else o.x=min(o.x,length(q)-.4);}
 {vec3 w=p;w.x+=.22*sin(p.y*2.1+p.z*3.)+.06*sin(p.y*7.);for(int i=0;i<18;i++){float k=float(i),g=clamp(U[0].x*20.-k,0.,1.);if(g<=0.)continue;vec3 a=vec3(-2.1+4.2*h1(k+3.),i%2==0?-1.5:1.6,-.35+.9*h1(k+7.)),b=vec3(-2.1+4.2*h1(k+13.),i%2==0?1.6:-1.5,-.35+.9*h1(k+17.));o=u(o,vec2(cap(w,a,mix(a,b,g),.021)*.8,m_fibrin));}}
#endif
#ifdef SOFT
 {float g=U[0].y;float d=1e3;for(int i=0;i<16;i++){float k=float(i);vec3 c=vec3(-2.0+4.2*fract(k*.7549+.3),-1.5+3.0*fract(k*.5698+.1),-.6+.65*h1(k+50.));float r=clamp(g*1.7-h1(k+70.)*.6,0.,1.);d=smin(d,length((p-c)*vec3(1.,1.05,1.))-.60*r,.22);}d+=.012*sin(p.x*9.)*sin(p.y*9.)*sin(p.z*9.);if(g>.01)o=u(o,vec2(d*.85,m_soft));}
#endif
#ifdef BRICK
 {vec2 b=bricks(p);if(b.y<0.)o.x=min(o.x,b.x);else o=u(o,b);}
 for(int i=0;i<5;i++){vec4 c=U[1+i];vec3 q=p-c.xyz;if(length(q)<.8){vec3 e=q/vec3(1.+.35*c.w,1.-.35*c.w,1.+.35*c.w);float d=box(e,vec3(.25,.23,.22),.16);o=u(o,vec2(d*.8,m_blast));
   float h=max(length(e-vec3(0,.12,0))-.265,-(e.y-.13));h=min(h,cyl(vec2(length(e.xz-vec2(0,.06)),e.y-.15),.31,.022,.015));o=u(o,vec2(h*.8,m_hat));
   d=min(length(vec3(abs(e.x)-.12,e.y+.26,e.z-.05))-.075,length(vec3(abs(e.x)-.30,e.y+.04-.10*c.w,e.z-.08))-.07);o=u(o,vec2(d,m_blast));}else o.x=min(o.x,length(q)-.5);}
#endif
 return o;}
vec3 bg(vec3 rd,vec2 uv){float v=.72-.7*length(uv-vec2(-.05,0.));v+=.16*(ns(vec3(uv*5.,T*.15))-.5);return vec3(v,m_deep,1);}
void mats(vec3 p,vec3 n,vec3 rd,inout float lv,inout float mat,inout float id,inout float fl){
 if(mat==m_bone){vec2 w=wall(p);
#ifdef BRICK
  if(w.x>.045){vec3 c=floor((p-n*.03)/.36);lv+=.30*(h3(c+2.)-.5)+.03;id=70.+mod(c.x+c.y*3.+c.z*5.,9.);float k=(U[0].z*1.12-order(c))*9.;if(k<2.)lv+=.22*(1.-k*.5);}
  else
#endif
  lv+=.13*(ns(p*3.)-.5);}
 if(mat==m_metal)lv=lv*.8;
 if(mat==m_blast||mat==m_hat)lv=lv*.75+.30;
 if(mat==m_soft){vec3 q=p*3.1+vec3(.4*sin(p.y*3.),.4*sin(p.x*3.),0);vec3 c=fract(q)-.5+.35*(vec3(h3(floor(q)),h3(floor(q)+7.),h3(floor(q)+13.))-.5);float d=length(c);if(d<.14)lv-=.38;else if(d<.27)lv+=.12;else lv-=.06;}
}
`;
