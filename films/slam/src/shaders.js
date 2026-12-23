// GLSL scenes of SLAM. map(p)->(dist,mat), bg(rd,uv)->(level,mat,flag), mats(...), optional dens(p) for the X-ray beam.
// ---------- the hand: J0-15 fingers (index..pinky: mcp,pip,dip,tip), J16-19 thumb, J20 wrist, J21 elbow, J22 thumb side, J23 thumb dorsal
// U14 swell, bound radius, nail bruise, scale ; U15 fracture offset xyz, plate on
export const HAND=`
float fr(int f){return f==3?.145:.172;}
float fing(vec3 p,int f){int k=f*4;float s=U[14].w,r=fr(f)*s,g=f==0?1.+U[14].x:1.;vec3 S=J[22];
 float d=cone(p,J[k],J[k+1],r*1.06,r*mix(1.,g,.9));d=smin(d,cone(p,J[k+1],J[k+2],r*mix(1.,g,.9),r*.92*g),.05*s);d=smin(d,cone(p,J[k+2],J[k+3],r*.92*g,r*.84*g),.04*s);return d;}
float palm(vec3 p){float s=U[14].w,d=1e3;for(int f=0;f<4;f++)d=smin(d,cone(p,J[20]+J[22]*(.16-.10*float(f))*s,J[f*4],.20*s,.195*s),.16*s);d=smin(d,cone(p,J[20],J[21],.25*s,.33*s),.2*s);return smin(d,cone(p,J[16],J[17],.24*s,.185*s),.22*s);}
float thumb(vec3 p){float s=U[14].w;return smin(cone(p,J[17],J[18],.185*s,.17*s),cone(p,J[18],J[19],.17*s,.135*s),.04*s);}
vec2 hand(vec3 p){float b=length(p-J[5])-U[14].y;if(b>.5)return vec2(b,m_skin);
 float s=U[14].w,pa=palm(p),d=smin(pa,thumb(p),.07*s);float fm=1e3;for(int f=0;f<4;f++)fm=min(fm,fing(p,f));d=smin(d,fm,.09*s);vec2 o=vec2(d,m_skin);
 for(int f=0;f<5;f++){vec3 T1=J[f*4+3],a=normalize(T1-J[f*4+2]),D=f==4?J[23]:normalize(cross(a,J[22]));vec3 S=cross(D,a);float g=f==0?1.+U[14].x:1.,r=(f==4?.145:fr(f)*.86)*s*g;
  vec3 q=p-T1-D*r*.70+a*r*.10;q=vec3(dot(q,a),dot(q,S),dot(q,D));if(length(q)<.5*s){float e=box(q+vec3(0,0,q.y*q.y*2./s),vec3(r*.82,r*.66,r*.34),r*.28);if(e<o.x)o=vec2(e,f==0&&U[14].z>.5?m_clast:m_nail);}}
 {vec3 a=J[21]-J[20];float L=length(a);a/=L;float y=dot(p-J[20],a),r=length(p-J[20]-a*y);float c=cyl(vec2(r,y-L*.5-.42*s),.40*s,L*.5,.07*s);o=u(o,vec2(c,m_jacket));o=u(o,vec2(cyl(vec2(r,y-.50*s),.43*s,.09*s,.05*s),m_jacket));}
 return o;}
void handMat(vec3 p,inout float lv,inout float mat,inout float id){
 if(mat==m_skin){float s=U[14].w,m=min(palm(p),thumb(p));id=80.;int bf=-1;float bd=1e3;for(int f=0;f<4;f++){float d=fing(p,f);if(d<bd){bd=d;bf=f;}}
  vec3 a=J[bf*4+1]-J[bf*4];float al=dot(p-J[bf*4],a)/dot(a,a);if(bd<thumb(p)&&al>.18)id=81.+float(bf);
  lv+=.09;if(al<-.02||bd>.03*s)lv-=.0;
  // creases over the joints
  if(bf>=0&&bd<.03*s){for(int k=1;k<3;k++){vec3 q=p-J[bf*4+k];vec3 ax=normalize(J[bf*4+k+1]-J[bf*4+k-1]);float c=abs(dot(q,ax));if(c<.014*s||abs(c-.05*s)<.010*s)lv-=.09;}}
  float h=U[14].x;if(h>.02){float w=bf==0&&bd<.04*s?al:-1.;if(w>.25+.12*ns(p*9.)){mat=m_sore;lv+=.02;}else if(bf>0&&U[13].w>.5&&al>1.){mat=m_sore;lv+=.08;}}}
 if(mat==m_nail){lv=max(lv,.3);id=90.;}
 if(mat==m_clast&&U[14].z>.5){id=90.;lv*=.62;}
}
float bn(vec3 p,vec3 a,vec3 b,float r){vec3 v=b-a;float L=length(v);v/=L;float y=dot(p-a,v)/L;if(y<.03||y>.97)return 0.;float R=r*(.60+.62*pow(abs(2.*y-1.),2.6));float d=length(p-a-v*y*L);return d<R?mix(1.5,5.2,smoothstep(.45,.95,d/R)):0.;}
float handDens(vec3 p){float s=U[14].w,o=0.;if(length(p-J[5])>U[14].y)return 0.;if(hand(p).x<0.)o+=.55/s;float k=1.35/s;
 for(int f=0;f<4;f++){int i=f*4;float r=fr(f)*s*.68;
  if(f==0){vec3 a=J[0],b=J[1],v=normalize(b-a);float L=length(b-a),y=dot(p-a,v)/L;float j=.5+.05*tri(dot(p,J[22])*9./s)+.03*tri(p.y*17./s);vec3 q=p;if(length(U[15].xyz)>.001){vec3 e=p-U[15].xyz;float y2=dot(e-a,v)/L;float o1=y<j?bn(p,a,b,r):0.,o2=y2>j+.02?bn(e,a,b,r):0.;o+=max(o1,o2)*k;}else o+=bn(p,a,b,r)*k;
   if(U[15].w>.5){vec3 D=normalize(cross(v,J[22]));vec3 c=p-(a+b)*.5;float cy=dot(c,v),cx=dot(c,D),cz=dot(c,J[22]);cx-=r*.72;float h=L*.40;if(abs(cy)<h&&abs(cx)<.022*s&&abs(cz)<.055*s)o+=60./s;
    float n=(floor(abs(cy)/(L*.115)-.3)+.8)*L*.115;if(abs(cy)<h&&abs(cy)>L*.08&&length(vec2(abs(cy)-n,cz))<.022*s&&cx<.05*s&&cx>-r*1.75)o+=60./s;}}
  else o+=bn(p,J[i],J[i+1],r)*k;
  o+=(bn(p,J[i+1],J[i+2],r*.86)+bn(p,J[i+2],J[i+3]+normalize(J[i+3]-J[i+2])*.05*s,r*.70)+bn(p,J[20]+J[22]*(.20-.13*float(f))*s+(J[i]-J[20])*.20,J[i],r*1.0))*k;}
 o+=(bn(p,J[16],J[17],.125*s)+bn(p,J[17],J[18],.115*s)+bn(p,J[18],J[19],.095*s))*k;
 {vec3 a=normalize(J[21]-J[20]);for(int i=0;i<6;i++){float t=float(i);vec3 c=J[20]-a*(.10+.17*mod(t,2.))*s+J[22]*(-.19+.19*floor(t/2.))*s;if(length(p-c)<.105*s)o+=3.4*k;}
  o+=(bn(p,J[20]+J[22]*.14*s+a*.05*s,J[21]+J[22]*.12*s,.15*s)+bn(p,J[20]-J[22]*.16*s+a*.05*s,J[21]-J[22]*.16*s,.12*s))*k;}
 return o;}
`;
const SKYB=`
vec3 dusk(vec3 rd){float a=atan(rd.x,-rd.z),e=rd.y/length(rd.xz);float l=.86-.95*e;l+=.10*step(.62,ns(vec3(a*3.,e*16.,3.)))*step(.1,e);
 for(int i=0;i<2;i++){float k=float(i),x=a*(9.-3.*k)+k*3.7,c=floor(x);float h=(.10+.30*h1(c+k*17.))*(1.-.35*k);if(e<h){l=.40-.14*k;vec2 w=fract(vec2(x*4.,e*(30.-8.*k)));if(w.x>.35&&w.x<.8&&w.y>.4&&w.y<.8&&h3(vec3(floor(x*4.),floor(e*(30.-8.*k)),k))>.55)l=.92;}}
 return vec3(clamp(l,.03,.97),m_sky,1);}`;
// ---------- macro: pillar, door edge, hand ----------
// U0 door angle, ajar gap, beam?, - ; U13.w fingers sore
export const DOOR=f=>`${f}
#define STEPS 120
#define LIP .8
#define TMIN .6
#define TMAX 26.
#define XA (length(ro-ta)-2.2)
#define XB (length(ro-ta)+2.2)
#define XN 90.
#define SHADOW 3.
${HAND}${SKYB}
vec3 dl(vec3 p){p-=vec3(-.1,0,7.2);float c=cos(U[0].x),s=sin(U[0].x);p=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);return p+vec3(-.0-U[0].y,0,7.2);}
float doorD(vec3 q){float d=box(q-vec3(-.02,-1.2,3.75),vec3(.15,3.0,3.5),.07);d=max(d,-box(q-vec3(.17,.30,3.75),vec3(.05,.035,9.),.03));return d;}
vec2 map(vec3 p){
 vec2 o=vec2(box(p-vec3(-.9,-1.2,-3.85),vec3(.9,3.0,4.05),.06),m_paint);
 o.x=max(o.x,-(box(p-vec3(.02,-1.,-2.6),vec3(.05,4.,.025),.02)));o.x=max(o.x,-box(p-vec3(.02,.30,-3.),vec3(.05,.035,9.),.03));
 o=u(o,vec2(box(p-vec3(-.72,-1.2,.5),vec3(.47,3.0,.42),.05),m_seat));
 o=u(o,vec2(box(p-vec3(-.65,3.2,-.1),vec3(.52,1.5,.62),.08),m_seat));
 o=u(o,vec2(box(p-vec3(-.75,3.2,-3.9),vec3(.5,1.5,3.1),.05),m_lens));
 {vec3 q=p-vec3(-.2,-1.55,.52);float l=length(vec2(length(vec2(max(abs(q.y)-.16,0.),q.x))-.16,q.z))-.045;o=u(o,vec2(l,m_metal));o=u(o,vec2(box(q-vec3(-.03,0,0),vec3(.03,.40,.20),.02),m_metal));}
 o=u(o,vec2(box(p-vec3(-4.2,0,3.),vec3(.4,8.,8.),.1),m_seat));
 o=u(o,vec2(ell(p-vec3(-2.3,-.6,2.6),vec3(.8,2.6,.7)),m_seat));
 o=u(o,vec2(box(p-vec3(-2.,-4.3,2.5),vec3(2.,.3,8.),.1),m_seat));
 o=u(o,vec2(p.y+4.6,m_road));
 {vec3 q=dl(p);float d=doorD(q);float in_=q.x+.10;o=u(o,vec2(d,in_>0.?m_paint:m_seat));
  o=u(o,vec2(box(q-vec3(-.19,-1.2,.42),vec3(.045,2.9,.07),.04),m_ink));
  o=u(o,vec2(box(q-vec3(-.02,3.3,3.75),vec3(.12,1.6,3.5),.05),m_lens));o=u(o,vec2(box(q-vec3(-.02,3.3,.42),vec3(.14,1.6,.18),.05),m_seat));
  o=u(o,vec2(box(q-vec3(.20,-.25,1.35),vec3(.07,.10,.55),.06),m_metal));}
#ifndef NOHAND
 o=u(o,hand(p));
#endif
 return o;}
float dens(vec3 p){float s=handDens(p)*(p.x<-.42?.10:1.);{vec3 q=dl(p);if(doorD(q)<0.)s+=q.z<.36?1.7:.55;}if(box(p-vec3(-.72,-1.2,.5),vec3(.47,3.0,.42),.05)<0.||box(p-vec3(-.9,-1.2,-3.85),vec3(.9,3.0,4.05),.06)<0.)s+=.10;
 vec3 q=p-vec3(-.2,-1.55,.52);if(length(vec2(length(vec2(max(abs(q.y)-.16,0.),q.x))-.16,q.z))<.045)s+=20.;return s;}
vec3 bg(vec3 rd,vec2 uv){return dusk(rd);}
void mats(vec3 p,vec3 n,vec3 rd,inout float lv,inout float mat,inout float id,inout float fl){
 vec3 q=dl(p);bool dr=abs(doorD(q))<.03;
 if(mat==m_paint){vec3 r=reflect(rd,n);float s=dusk(vec3(r.x,abs(r.y)*.7+.02,r.z)).x;lv=lv*.62+.22*s+.10*step(.0,sin(p.y*3.+p.z*.6))*.6;id=dr?71.:70.;if(dr&&abs(q.z-.25)<.1&&n.y<.5)lv+=.10;}
 if(mat==m_seat){id=dr?73.:72.;lv+=.02;if(!dr&&p.x>-.4&&p.z>.0&&p.z<1.)lv+=.14;}
 if(mat==m_lens){vec3 r=reflect(rd,n);vec3 k=dusk(vec3(r.x,abs(r.y),r.z));lv=k.x*.75;mat=m_sky;id=74.;if(abs(sin(p.y*2.+p.z))<.06)lv+=.15;}
 if(mat==m_road)lv+=.1*(ns(p*2.)-.5);
 handMat(p,lv,mat,id);
}
`;
// ---------- wide: car, driver, friend ----------
// U0 door angle, scoot, push, phone bob ; U1 wheel -
export const WIDE=f=>`${f}
#define STEPS 130
#define LIP .8
#define TMIN 1.
#define TMAX 30.
#define SHADOW 4.
${SKYB}
vec3 dl(vec3 p){p-=vec3(-.06,0,1.0);float c=cos(U[0].x),s=sin(U[0].x);return vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);}
vec2 fig(vec3 p){vec2 o; // friend outside, looking at the phone
 float k=U[0].z;vec3 c=vec3(1.45-.25*k,0,1.50-.35*k);p-=c;float b=length(p-vec3(0,1.,0))-1.35;if(b>.4)return vec2(b,m_frame);
 vec3 h=vec3(0,.95,0),ch=vec3(-.10*k-.02,1.42,-.12*k);
 float d=min(cone(p,h+vec3(.11,0,0),vec3(.16,.06,.10+.2*k),.14,.09),cone(p,h-vec3(.11,0,0),vec3(-.12,.06,-.10-.1*k),.14,.09));o=vec2(d,m_pants);
 o=u(o,vec2(min(box(p-vec3(.18,.06,.03+.2*k),vec3(.09,.07,.16),.05),box(p-vec3(-.12,.06,-.16-.1*k),vec3(.09,.07,.16),.05)),m_white));
 d=smin(cone(p,h,ch,.19,.22),length(p-ch)-.23,.1);vec3 e1=ch+vec3(-.12,-.12,-.30),w1=mix(ch+vec3(-.28,-.22,-.42),ch+vec3(-.40,-.12,-.75),k);
 d=min(d,min(cone(p,ch+vec3(-.16,.06,0),e1,.10,.08),cone(p,e1,w1,.08,.07)));
 vec3 e2=ch+vec3(.34,-.24,-.06),w2=ch+vec3(.14,.02+.02*U[0].w,-.34);d=min(d,min(cone(p,ch+vec3(.16,.06,0),e2,.10,.08),cone(p,e2,w2,.08,.07)));o=u(o,vec2(d,m_frame));
 o=u(o,vec2(min(length(p-w1)-.095,length(p-w2)-.085),m_skin));o=u(o,vec2(box(p-w2-vec3(-.02,.10,-.03),vec3(.07,.13,.018),.015),m_ink));
 vec3 hd=ch+vec3(.02,.43,-.06);vec3 q=p-hd;q.xy*=rot(.12);q.yz*=rot(-.35);o=u(o,vec2(ell(q,vec3(.20,.235,.21)),m_skin));
 float hr=max(length(q-vec3(0,.05,.05))-.265,-max(.02-q.z-.10,-(q.y-.17)-0.)*1.);hr=max(length(q-vec3(0,.04,.05))-.262,-(max(q.z+.06,q.y-.13)<0.?.1:-.1));hr=max(length(q-vec3(0,.04,.05))-.262,min(-q.z-.09,.12-q.y));
 hr=smin(hr,cone(q,vec3(0,.10,.26),vec3(.02,-.45,.34),.11,.04),.08);o=u(o,vec2(hr*.9,m_hair));return o;}
vec2 driver(vec3 p){float s=U[0].y;vec3 h=vec3(-.62+.05*s,.62+.04*abs(s),-.12),ch=vec3(-.56+.10*s,1.12+.03*abs(s),-.26),hd=ch+vec3(.03+.05*s,.42,.05);
 float b=length(p-vec3(-.6,1.,0))-1.2;if(b>.4)return vec2(b,m_jacket);
 vec2 o=vec2(min(cone(p,h+vec3(.12,0,0),vec3(-.44,.78,.48),.15,.12),cone(p,vec3(-.44,.78,.48),vec3(-.44,.36,.72),.12,.10)),m_pants);
 float d=smin(cone(p,h,ch,.21,.24),length(p-ch)-.25,.1);vec3 sh=ch+vec3(.20,.06,0),el=vec3(-.10+.03*s,.98,-.10),w=vec3(-.02,1.06,-.52);
 d=min(d,min(cone(p,sh,el,.115,.095),cone(p,el,w,.095,.08)));d=smin(d,length(p-ch-vec3(0,.20,.0))-.17,.06);o=u(o,vec2(d,m_jacket));
 d=length(p-w-vec3(0,.0,-.07))-.085;for(int i=0;i<4;i++)d=min(d,cap(p,w+vec3(.02,.09-.06*float(i),-.07),w+vec3(.075,.09-.06*float(i),-.30),.030));o=u(o,vec2(d,m_skin));
 vec3 q=p-hd;q.xz*=rot(-.5+.2*s);o=u(o,vec2(min(ell(q,vec3(.20,.235,.21)),length(q-vec3(.0,-.03,.21))-.05),m_skin));
 float a=.03*sin(q.x*26.)*sin(q.y*26.)*sin(q.z*26.);float hr=max(length(q-vec3(0,.10,-.05))-.265-a,min(q.z-.06,.10-q.y));o=u(o,vec2(hr*.8,m_curl));return o;}
vec2 map(vec3 p){
 vec2 o=vec2(p.y,m_road);
 float bd=length(max(abs(p-vec3(-.9,1.,-.1))-vec3(1.,1.1,3.6),0.));
 if(bd>.6)o=u(o,vec2(bd-.2,m_paint));else{
 float d=box(p-vec3(-.95,.72,-.1),vec3(.95,.46,3.4),.22);d=smin(d,box(p-vec3(-.95,1.5,-.55),vec3(.80,.48,1.75),.26),.12);
 float hole=box(p-vec3(.0,1.08,.14),vec3(1.25,.80,.86),.10);d=max(d,-hole);
 vec3 w=vec3(p.x,p.y-.38,abs(p.z+.1)-2.25);d=max(d,-cyl(vec2(length(w.yz),w.x),.50,.35,.02));
 o=u(o,vec2(d,m_paint));
 o=u(o,vec2(box(p-vec3(-1.25,1.0,.1),vec3(.10,.8,1.),.05),m_seat));o=u(o,vec2(box(p-vec3(-.62,.33,.14),vec3(.62,.08,.85),.04),m_seat));
 o=u(o,vec2(cyl(vec2(length(w.yz),w.x+.14),.42,.15,.06),m_ink));o=u(o,vec2(cyl(vec2(length(w.yz),w.x+.10),.24,.14,.03),m_metal));
 vec3 g=p-vec3(-.14,1.60,-1.55);o=u(o,vec2(box(g,vec3(.03,.25,.55),.03)-.02,m_lens));
 o=u(o,vec2(min(box(p-vec3(-.6,.50,-.15),vec3(.33,.14,.42),.10),box(p-vec3(-.62,1.05,-.56),vec3(.32,.55,.12),.10)),m_seat));o=u(o,vec2(box(p-vec3(-.62,1.68,-.58),vec3(.18,.13,.08),.06),m_seat));
 o=u(o,vec2(length(vec2(length(p.xy-vec2(-.6,1.05))-.24,p.z-.78))-.035,m_ink));}
 {vec3 q=dl(p);float d=box(q-vec3(0,.74,-.86),vec3(.055,.46,.84),.05);float fm=box(q-vec3(-.03,1.50,-.90),vec3(.035,.36,.78),.05);fm=max(fm,-box(q-vec3(0,1.50,-.90),vec3(.2,.29,.70),.05));d=min(d,fm);o=u(o,vec2(d*.9,q.x<-.03&&q.y<1.16?m_seat:m_paint));
  o=u(o,vec2(box(q-vec3(.07,.95,-1.45),vec3(.03,.03,.13),.02),m_metal));o=u(o,vec2(box(q-vec3(.12,1.22,-.10),vec3(.10,.08,.05),.04),m_paint));}
 o=u(o,fig(p));o=u(o,driver(p));return o;}
vec3 bg(vec3 rd,vec2 uv){return dusk(rd);}
void mats(vec3 p,vec3 n,vec3 rd,inout float lv,inout float mat,inout float id,inout float fl){
 if(mat==m_paint){vec3 r=reflect(rd,n);lv=lv*.72+.22*dusk(vec3(r.x,abs(r.y),r.z)).x;vec3 q=dl(p);id=q.x>-.1&&q.x<.1&&q.z<0.&&q.z>-1.75?71.:70.;}
 if(mat==m_lens){vec3 r=reflect(rd,n);lv=dusk(vec3(r.x,abs(r.y),r.z)).x*.8;mat=m_sky;id=74.;}
 if(mat==m_road){lv+=.05;if(abs(p.x-2.6)<.07)lv=.9;lv+=.06*(ns(p*5.)-.5);fl=1.;}
 if(mat==m_seat)lv+=.05;if(mat==m_skin)lv+=.08;
}
`;
// ---------- big head ----------
// U0 mouthOpen, wide, smile ; U1 look x,y, brow, blink ; U2 -,cx,cy,burst ; U3 turn, nod
export const FACE=f=>`${f}
#define STEPS 100
#define LIP .78
#define TMIN 1.
#define TMAX 14.
#define SHADOW 2.
${SKYB}
vec2 map(vec3 p0){vec3 p=p0;p.xz*=rot(U[3].x);p.yz*=rot(U[3].y);float o_=U[0].x;
 float s=ell(p-vec3(0,.10,-.05),vec3(.88,1.0,.9));s=smin(s,ell(p-vec3(0,-.55-.16*o_,.12),vec3(.66,.52,.62)),.35);
 s=smin(s,length(vec3(abs(p.x)-.46,p.y+.22,p.z-.50))-.27,.18);s=smin(s,ell(p-vec3(0,-.10,.95),vec3(.20,.17,.20)),.08);s=smin(s,ell(vec3(abs(p.x)-.92,p.y-.02,p.z+.05),vec3(.10,.22,.15)),.04);
 {vec3 q=p-vec3(0,-.55-.10*o_,.72);q.y-=U[0].z*q.x*q.x*1.1;float m=ell(q,vec3(.16+.22*U[0].y,.03+.30*o_,.5));s=smax(s,-m,.05);}
 vec2 o=vec2(s,m_skin);
 if(o_>.04){vec3 q=p-vec3(0,-.55-.10*o_,.60);q.y-=U[0].z*q.x*q.x*1.1;o=u(o,vec2(ell(q,vec3(.18+.25*U[0].y,.06+.30*o_,.12)),m_dark));if(o_>.3)o=u(o,vec2(box(q-vec3(0,.215*o_,.10),vec3(.10+.11*U[0].y,.05,.04),.03),m_eye));o=u(o,vec2(ell(q-vec3(0,-.24*o_,.10),vec3(.17,.09,.13)),m_tongue));}
 {vec3 q=p-vec3(0,.42,-.20);float a=.085*sin(p.x*8.+1.)*sin(p.y*8.)*sin(p.z*8.+.5);float h=ell(q,vec3(1.10,.98,1.02))-a;h=max(h,min(p.z-.02+.0*p.x,.60-p.y+.10*sin(p.x*9.)));o=u(o,vec2(h*.72,m_curl));
  float c=ell(p-vec3(.15,1.05,.62),vec3(.55,.32,.34))-a*.9;o=u(o,vec2(c*.72,m_curl));}
 {vec3 q=vec3(abs(p.x)-.35,p.y-.17,p.z-.68);float e=ell(q,vec3(.215,.225*(1.-.85*U[1].w),.20));o=u(o,vec2(e,m_eye));
  float bw=cone(vec3(abs(p.x),p.yz),vec3(.17,.46+U[1].z*.10,.86),vec3(.58,.49-U[1].z*.12,.70),.06,.04);o=u(o,vec2(bw,m_curl));}
 {float d=cyl(vec2(length(p0.xz),p0.y+1.2),.46,.5,.1);o=u(o,vec2(d,m_skin));d=ell(p0-vec3(0,-2.62,-.3),vec3(1.9,1.3,.95));d=smin(d,length(vec2(length(p0.xz*vec2(1.,1.05)-vec2(0,-.12))-.74,p0.y+1.36+.25*p0.z))-.24,.12);o=u(o,vec2(d,m_jacket));
  for(int i=0;i<2;i++){float x=i==0?.22:-.22;o=u(o,vec2(cap(p0,vec3(x,-1.62,.80),vec3(x*1.15,-2.3+.1*x,.78),.045),m_white));}}
#ifdef CAR
 o=u(o,vec2(box(p0-vec3(.1,.1,-2.0),vec3(.95,.62,.25),.2),m_seat));o=u(o,vec2(box(p0-vec3(.1,-2.3,-2.1),vec3(1.7,1.5,.3),.25),m_seat));
#endif
 return o;}
vec3 bg(vec3 rd,vec2 uv){
 if(U[2].w>.5){float a=atan(uv.y-U[2].z,uv.x-U[2].y);float s=step(.0,sin(a*20.+floor(T*12.)*1.7));return vec3(.22+.26*s+.35*length(uv),m_clot,1);}
 float x=uv.x-.05*uv.y;if(x>-.28&&x<.02+.0||x>.12)if(uv.y>-.12+.02*x&&uv.y<.36){vec3 r=vec3(rd.x*1.2+.3,rd.y+.10,rd.z);return dusk(r);}
 return vec3(.35+.2*uv.y,m_seat,0);}
void mats(vec3 p,vec3 n,vec3 rd,inout float lv,inout float mat,inout float id,inout float fl){vec3 q=p;q.xz*=rot(U[3].x);q.yz*=rot(U[3].y);
 if(mat==m_skin){lv+=.10;if(U[2].x>0.){lv+=.04;if(q.y>-.55&&ns(q*3.)<U[2].x)mat=m_sore;}}
 if(mat==m_curl){lv+=.05;id=65.;}
 if(mat==m_eye&&q.y>-.12){vec2 c=vec2(q.x-sign(q.x)*.35-U[1].x*.09,q.y-.17-U[1].y*.09);float d=length(c);if(d<.105-.03*U[3].z){mat=m_pupil;id=62.;lv=.1;if(length(c-vec2(.035,.04))<.03){mat=m_eye;lv=.9;}}else lv=max(lv,.6);}
}
`;
// ---------- theatre: the finger, opened along its back (+x), axis y ----------
// U0 upper xyz,rot U1 lower xyz,rot U2 gap U3 plateOff U4/U5 screw offsets(3+3) U7 clamp
export const OP=f=>`${f}
#define STEPS 120
#define LIP .8
#define TMIN 1.
#define TMAX 26.
#define SHADOW 3.
float phal(vec3 p){float b=length(p-vec3(0,clamp(p.y,-2.,2.),0))-1.3;if(b>.6)return b;float y=p.y;float r=.43+.20*smoothstep(-.9,-2.2,y)+.10*smoothstep(1.,2.,y);
 float d=max(length(p.xz*vec2(1.,.92))-r,abs(y)-2.15);d=smin(d,ell(p-vec3(0,-2.15,0),vec3(.60,.34,.72)),.25);d=smin(d,length(vec3(p.x,y-2.12,abs(p.z)-.30))-.38,.15);return d;}
float frac(vec3 p){return p.y-.30*p.z-.12*tri(p.z*1.4+.2)-.07*tri(p.x*2.7+p.z*1.9)-.03*tri(p.z*6.+p.x*3.);}
vec3 pu(vec3 p){p-=U[0].xyz;p.zy*=rot(U[0].w);return p;}
vec3 pl(vec3 p){p-=U[1].xyz;p.zy*=rot(U[1].w);return p;}
vec2 half_(vec3 q,float s){float f=frac(q)*s,d=max(phal(q),-(f-U[2].x));float c=max(length(q.xz)-.20,abs(q.y)-1.6);return u(vec2(max(d,-c),m_bone),vec2(max(max(d,c),-(f-U[2].x-.05)),m_marrow));}
#define SY(i) (.55+.46*(i))
float scI(float y){return clamp(floor((abs(y)-.55)/.46+.5),0.,2.);}
float screw(vec3 p,float off,float L){float x=p.x-off,r=length(p.yz),a=atan(p.z,p.y)/6.28318;float taper=smoothstep(-L,-L+.16,x);
 float d=max(r-(.068+.055*(.5+.5*tri(p.x*8.+a))*step(x,.42))*mix(.35,1.,taper),max(x-.5,-L-x));float h=cyl(vec2(r,x-.60),.165,.085,.02);float ph=a*6.28318+off*50.;h=max(h,-max(r-.085-.02*cos(ph*6.),.62-x));return min(d*.75,h);}
vec2 map(vec3 p){vec2 o=u(half_(pu(p),1.),half_(pl(p),-1.));
#ifdef PLATE
 {vec3 q=p;q.x-=U[3].x;float i=scI(q.y),y=abs(q.y)-SY(i);float w=.23+.05*cos((abs(q.y)-.55)/.46*6.28318);if(abs(q.y)<.32)w=.18;vec3 e=vec3(q.x-.49+q.z*q.z*.3,q.y,q.z);float d=box(e,vec3(.075,1.72,w),.045);d=max(d,-(length(vec2(y,q.z))-.125));o=u(o,vec2(d,m_metal));}
#endif
#ifdef SCREWS
 {float i=scI(p.y),s=sign(p.y),off=s>0.?U[4][int(i)]:U[5][int(i)];if(off<20.)o=u(o,vec2(screw(vec3(p.x,p.y-s*SY(i),p.z),off,.60),m_gold));}
#endif
#ifdef CLAMP
 for(int i=0;i<2;i++){float s=i==0?1.:-1.;vec3 q=p-vec3((s>0.?U[0].x:U[1].x),s*1.15+(s>0.?U[0].y:U[1].y),(s>0.?U[0].z:U[1].z));if(length(q-vec3(1.9,0,0))<3.2){float w=U[7].x,z=abs(q.z);vec3 e=vec3(q.x,q.y,z);vec3 A=vec3(-.05,0,.40+w),B_=vec3(.62,.0,.78+w*.9),C=vec3(1.75,0,.03),D=vec3(3.7,0,.42+w*.5);
  float d=min(cone(e,A,B_,.02,.085),min(cone(e,B_,C,.085,.12),min(cone(e,C,D,.11,.085),length(vec2(length(e.xz-vec2(3.95,.55+w*.5))-.24,e.y))-.075)));d=min(d,cyl(vec2(length(q.xz-vec2(1.75,0)),q.y),.16,.17,.03));o=u(o,vec2(d,m_metal));}else o.x=min(o.x,length(q-vec3(1.9,0,0))-3.);}
#endif
 // the finger itself, with its nail; drape around it
 {float yy=clamp(p.y,-6.,3.75);float R=1.30-.10*smoothstep(1.5,3.6,p.y)+.10*exp(-pow((p.y-2.35)*1.6,2.));float f=length((p-vec3(-.15,yy,0))*vec3(1.05,1.,1.))-R;f+=.03*sin(p.y*26.)*exp(-pow((p.y-2.45)*3.5,2.))*step(.3,p.x);
  float e=length(vec2(p.y/2.55,p.z/1.02))+.02*sin(p.y*9.);float cut=max(e-1.,-(p.x+.35+.05*sin(p.y*5.)*sin(p.z*7.)));cut=max(e-1.,-p.x-.42);float d=max(f,-cut*.8);float dp=-f;
  float m=e<1.04&&p.x<.86?(p.x>.45?m_fat:m_muscle):m_sore;if(e>=1.04)m=e>1.35+.2*sin(p.y*3.)?m_skin:m_sore;o=u(o,vec2(d*.75,m));
  vec3 q=p-vec3(.98,3.85,0);float n=box(vec3(q.x+q.z*q.z*.35+max(q.y,0.)*.25,q.y,q.z),vec3(.10,.62,.66),.09);o=u(o,vec2(n*.8,m_clast));
  float dr=p.x+.75+.10*sin(p.z*2.+p.y)+.06*sin(p.y*3.1-p.z*2.);dr=min(dr,length(vec2(length((p.xz-vec2(-.15,0.)))-1.45,(p.y+3.3)*.8))-.28);o=u(o,vec2(dr*.7,m_drape));}
 return o;}
vec3 bg(vec3 rd,vec2 uv){return vec3(.4,m_or,1);}
void mats(vec3 p,vec3 n,vec3 rd,inout float lv,inout float mat,inout float id,inout float fl){
 if(mat==m_bone){lv+=.07*(ns(p*vec3(7.,1.6,7.))-.5)*2.+.06;}
 if(mat==m_marrow)lv+=.3*(ns(p*16.)-.4);
 if(mat==m_muscle){lv+=.22*(ns(vec3(p.x*7.,p.y*.8,p.z*7.))-.5);lv=max(lv,.12);}
 if(mat==m_fat)lv+=.2*(ns(p*9.)-.5);if(mat==m_drape){lv+=.08*sin(p.z*3.+p.y*1.3)-.03;id=60.;}
 if(mat==m_skin||mat==m_sore){id=61.;lv+=.05;}if(mat==m_clast)lv*=.62;
}
`;
// ---------- the fracture gap as a falling-block level ----------
// Q0-11 = 6x8 cells (0 empty,1 clot,2 soft,3 bone, fraction = flash); Q12,Q13 falling cells (x,y)*4, U0 fallKind, bounce ; U1-3 crew xyz,squash
export const WELL=f=>`${f}
#define STEPS 150
#define LIP .8
#define TMIN 1.
#define TMAX 24.
#define SHADOW 3.
#define S .5
float cell(int x,int y){if(x<0||x>5||y<0||y>7)return 0.;int i=y*6+x;return Q[i/4][i%4];}
float blk(vec3 q,float w){return box(q,vec3(.235+w*.02),.06);}
vec2 map(vec3 p){vec2 o=vec2(1e3,0);
 // bone walls left and right, with jagged faces; marrow core shows as pores
 {float x=abs(p.x)-1.56-.10*abs(tri(floor(p.y/.5)*.37+(p.x>0.?.3:0.)))-.05*ns(p*3.);float top=p.y-2.30-.10*sin(p.x*2.2)-.08*ns(p*2.);float d=max(max(-x,top),max(p.z-.42-.08*ns(p*2.5),-p.z-1.2));
  vec2 g=vec2(mod(p.x,.9)-.45,mod(p.y+.4*floor(p.x/.9),.8)-.4);d=max(d,-(length(vec3(g,(p.z-.45)*.8))-.17));o=vec2(d*.75,m_bone);
  float fl=max(p.y+2.03+.05*ns(p*3.),max(p.z-.42,-p.z-1.2));o=u(o,vec2(fl,m_bone));}
 // plate behind the gap, with two screws
 {float d=box(p-vec3(0,.2,-1.15),vec3(6.,1.5,.14),.08);o=u(o,vec2(d,m_metal));}
 {vec3 q=vec3(abs(p.x)-2.75,p.y-1.05,p.z-.50);float d=cyl(vec2(length(q.xy),q.z),.42,.10,.04);d=max(d,-max(max(abs(q.x)-.24,abs(q.y)-.06)*1.,.03-q.z));d=max(d,-max(max(abs(q.y)-.24,abs(q.x)-.06),.03-q.z));o=u(o,vec2(d,m_gold));}
 // settled cells
 {vec3 q=p-vec3(-1.5,-2.,0.);vec2 c=floor(q.xy/S);vec3 e=vec3(q.xy-(c+.5)*S,p.z);float lim=box(p,vec3(1.52,2.02,.27),0.);
  if(lim>.3)o.x=min(o.x,lim);else{float bst=1e3,bm=0.;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){float v=cell(int(c.x)+i,int(c.y)+j);if(v<.5)continue;float k=floor(v+.01);vec3 r=e-vec3(float(i)*S,float(j)*S,0);if(k==2.)r*=1.-.05*sin(T*9.+c.x+float(i)+2.*(c.y+float(j)));float d=k==1.?length(max(abs(r)-.10,0.))-.145:k==2.?length(max(abs(r)-.13,0.))-.115:blk(r,0.);if(d<bst){bst=d;bm=k;}}
   if(bst<1e2)o=u(o,vec2(bst,bm==1.?m_clot:bm==2.?m_soft:m_bone));}}
 if(U[0].x>.5)for(int i=0;i<4;i++){vec2 c=i<2?(i==0?Q[12].xy:Q[12].zw):(i==2?Q[13].xy:Q[13].zw);vec3 r=p-vec3(-1.5+(c.x+.5)*S,-2.+(c.y+.5)*S,0);o=u(o,vec2(length(max(abs(r)-.10,0.))-.145,m_clot));}
 // crew
 for(int i=0;i<3;i++){vec4 c=U[1+i];vec3 q=p-c.xyz;if(length(q)<.95){vec3 e=q/vec3(1.+.35*c.w,1.-.35*c.w,1.+.35*c.w);float d=box(e,vec3(.27,.25,.22),.17);d=min(d,length(vec3(abs(e.x)-.13,e.y+.28,e.z-.05))-.08);o=u(o,vec2(d*.8,m_blast));
   o=u(o,vec2(cyl(vec2(length(e.xz)-.0,e.y-.12),.285,.035,.02),m_frame));
   float s=i==1?-1.:1.;vec3 h=e-vec3(s*.30,.02,.16);float a=U[0].y*1.3+.2;h.xy*=rot(s*a);d=length(h)-.075;o=u(o,vec2(d,m_blast));o=u(o,vec2(cap(h,vec3(0,-.03,0),vec3(0,.36,0),.028),m_tool));o=u(o,vec2(box(h-vec3(0,.38,0),vec3(.14,.07,.07),.02),m_metal));}else o.x=min(o.x,length(q)-.6);}
 return o;}
vec3 bg(vec3 rd,vec2 uv){float v=.74-.7*length(uv-vec2(0.,.05));v+=.10*step(.5,fract(uv.y*9.-T*.5))*step(.5,fract(uv.x*9.));return vec3(v,m_deep,1);}
void mats(vec3 p,vec3 n,vec3 rd,inout float lv,inout float mat,inout float id,inout float fl){
 vec3 q=p-vec3(-1.5,-2.,0.);vec2 c=floor((q.xy-n.xy*.03)/S);bool in_=abs(p.x)<1.53&&p.y<2.05&&p.y>-2.03&&p.z>-.29&&p.z<.29;
 if(mat==m_clot||mat==m_soft||(mat==m_bone&&in_&&cell(int(c.x),int(c.y))>2.5)){float v=cell(int(c.x),int(c.y));lv=lv*.85+.15+fract(v+.005);id=100.+mod(c.x+c.y*7.,97.);if(mat==m_bone)lv+=.10*(h3(vec3(c,2.))-.5);vec2 e=abs(fract(q.xy/S)-.5);if(n.z>.8&&mat!=m_clot&&max(e.x,e.y)<.27&&max(e.x,e.y)>.21)lv-=.13;}
 else if(mat==m_bone)lv+=.13*(ns(p*3.)-.5)-.10;
 if(mat==m_metal){lv=lv*.55;if(p.z<-.9)lv*=.8;}
 if(mat==m_blast)lv=lv*.75+.28;
}
`;
// ---------- the hand on its own ----------
export const SHOW=f=>`${f}
#define STEPS 110
#define LIP .8
#define TMIN 1.
#define TMAX 14.
#define SHADOW 2.5
#define XA (length(ro-ta)-1.8)
#define XB (length(ro-ta)+1.8)
#define XN 80.
${HAND}${SKYB}
vec2 map(vec3 p){return hand(p);}
float dens(vec3 p){return handDens(p);}
vec3 bg(vec3 rd,vec2 uv){
#ifdef RAYS
 float a=atan(uv.y-U[0].y,uv.x-U[0].x);float s=step(0.,sin(a*18.+floor(T*12.)*.0+T*1.2));return vec3(.16+.16*s+.30*length(uv)+U[0].z*.25,m_clot,1);
#else
 float a=atan(uv.y-U[0].y,uv.x-U[0].x);float s=step(0.,sin(a*14.+T*.8));return vec3(clamp(.60-uv.y*.6+.07*s,.0,.97),U[0].w>.5?m_sky:m_dawn,1);
#endif
}
void mats(vec3 p,vec3 n,vec3 rd,inout float lv,inout float mat,inout float id,inout float fl){handMat(p,lv,mat,id);
#ifdef SCAR
 if(mat==m_skin&&id==81.){vec3 v=J[1]-J[0];float y=dot(p-J[0],v)/dot(v,v);vec3 D=normalize(cross(v,J[22]));float z=dot(p-J[0],J[22]);if(y>.2&&y<.85&&dot(n,D)>.3&&(abs(z-dot(J[1]-J[0],J[22])*y)<.018*U[14].w||(fract(y*9.)<.22&&abs(z-dot(J[1]-J[0],J[22])*y)<.06*U[14].w))){mat=m_sore;lv=.55;}}
#endif
}
`;
