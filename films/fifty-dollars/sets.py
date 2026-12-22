import bpy,sys,math,random,os,json; from mathutils import Vector
shot,pc,spp,th=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); HERE=os.path.dirname(os.path.abspath(__file__)); random.seed(3)
exec(open(f"{HERE}/kit.py").read())
ONE=False; EXPO=1.0; BG=[]
def skyramp(stops,lo=-.22,hi=.55,world=.5):
    sky(); t=sc.world.node_tree
    for n in t.nodes:
        if n.type=='VALTORGB':
            e=n.color_ramp.elements
            while len(e)>1: e.remove(e[-1])
            e[0].position=stops[0][0]; e[0].color=h(stops[0][1])
            for p,c in stops[1:]: q=e.new(p); q.color=h(c)
        if n.type=='MAP_RANGE' and n.inputs[1].default_value<0: n.inputs[1].default_value=lo; n.inputs[2].default_value=hi
        elif n.type=='MAP_RANGE': n.inputs[3].default_value=world
SUNSET=[(0,'#e08a4e'),(.26,'#ffb060'),(.36,'#f49a6c'),(.52,'#a7728f'),(.72,'#40598f'),(1,'#142247')]
NIGHT=[(0,'#4a4a63'),(.24,'#b9785a'),(.31,'#7c7288'),(.45,'#3f6496'),(1,'#0b1533')]
def bg(o): BG.append(o); return o
def disc(loc,r,to,c,e): 
    bpy.ops.mesh.primitive_circle_add(vertices=96,radius=r,fill_type='NGON',location=loc); o=bpy.context.object; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('Z','Y').to_euler(); add(o,mat('disc',c,1,em=e,noise=0),False); return bg(o)
def cloudsea(S,z,x0,x1,y0,y1,n,seed=1,em=.06,c='#a9bdd8'):
    random.seed(seed); o=clouds(lambda i:(random.uniform(x0,x1)/S,random.uniform(y0,y1)/S,random.uniform(-.7,.7)+(1.3 if random.random()<.12 else 0)),n,1.1,2.6,.30); o.scale=(S,S,S); o.location=(0,0,z); o.data.materials[0]=mat('cs',c,1,em=em,noise=0); return bg(o)
def par(objs,loc,rot,s=1):
    e=bpy.data.objects.new('e',None); sc.collection.objects.link(e)
    for o in objs: o.parent=e
    e.location=loc; e.rotation_euler=rot; e.scale=(s,)*3; return e
def pine(m1,seed):
    random.seed(seed); v=[];f=[]; n=13; T=9
    for k in range(T):   # drooping skirts of branches, each clear of the next
        z=.7+k*.86; r=2.05*(1-k/(T+.6))**.85; b=len(v); ph=random.uniform(0,6)
        for i in range(n*2): a=math.pi*i/n+ph; q=r*(random.uniform(.92,1.15) if i%2 else random.uniform(.58,.70)); v.append((q*math.cos(a),q*math.sin(a),z-(.42*r/2 if i%2 else -.10)))
        v.append((0,0,z+1.35)); f+=[(b+i,b+(i+1)%(2*n),b+2*n) for i in range(2*n)]
    me=bpy.data.meshes.new('p'); me.from_pydata(v,[],f); me.materials.append(m1); return me
def trees(ms,pts):
    for x,y,z,s in pts: o=bpy.data.objects.new('p',random.choice(ms)); o.location=(x,y,z); o.scale=(s*.9,s*.9,s*random.uniform(.95,1.2)); o.rotation_euler=(0,0,random.uniform(0,6)); sc.collection.objects.link(o)
def imgmat(n,file,em=0,rough=.8):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; x=t.nodes.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(f'{HERE}/out/art/{file}'); t.links.new(x.outputs[0],b.inputs['Base Color'])
    if em: t.links.new(x.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=em
    return m
def quad(p,m):
    o=mesh(p,[(0,1,2,3)],m,False); uv=o.data.uv_layers.new(); [setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; return o
def glassmat():
    m=bpy.data.materials.new('glass'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=.02; b.inputs['IOR'].default_value=1.45; return m

M=lambda n,c,r=.75,**k:mat(n,c,r,**k)
def cyl(p,r,d,m,n=48,rot=(0,0,0),bev=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d,location=p,rotation=rot); o=add(bpy.context.object,m)
    b=o.modifiers.new('b','BEVEL'); b.width=bev or min(r,d)*.08; b.segments=3; b.limit_method='ANGLE'; return o
def ball(p,r,m,s=(1,1,1),sub=3): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r,location=p); o=add(bpy.context.object,m); o.scale=s; return o
def lathe(prof,p,m,n=56): return loft([[(p[0]+r*math.cos(a*2*math.pi/n),p[1]+r*math.sin(a*2*math.pi/n),p[2]+z) for a in range(n)] for r,z in prof],m)
def pendant(x,y,z,top,c='#2b3350',e=16,r=.20):
    tube([(x,y,z+.2),(x,y,top)],.008,M('cord','#15121a',noise=0)); lathe([(.02,.22),(.05,.20),(.07,.14),(r*.8,.04),(r,.0),(r*.97,.0),(r*.76,.05),(.05,.13),(.02,.15)],(x,y,z),M('shade',c,.35,noise=.04,metal=.3)); ball((x,y,z+.03),.055,M('bulb','#ffd59a',1,em=e,noise=0)); light('SPOT',(x,y,z+.02),(x,y,0),60,'#ffc27a',2.3); light('POINT',(x,y,z-.06),(x,y,0),7,'#ffbe74',.08)
def curtain(x0,x1,y,z0,z1,m,n=7,amp=.05):
    K_=n*12; mesh([(x0+(x1-x0)*i/K_,y+amp*math.sin(i/12*2*math.pi)+.015*math.sin(i*.9),z) for z in (z0,(z0+z1)/2,z1) for i in range(K_+1)],[(k*(K_+1)+i,k*(K_+1)+i+1,(k+1)*(K_+1)+i+1,(k+1)*(K_+1)+i) for k in range(2) for i in range(K_)],m)
def table(x,y,z,sx,sy,m): 
    box(x,y,z-.025,sx,sy,.05,m,.018,6); [box(x+a*(sx/2-.07),y+b*(sy/2-.07),(z-.05)/2,.07,.07,z-.05,m,.01) for a in(-1,1) for b in(-1,1)]
def chair(x,y,m,f=1): box(x,y,.46,.44,.44,.05,m,.02); [box(x+a*.19,y+b*.19,.22,.045,.045,.46,m,.01) for a in(-1,1) for b in(-1,1)]; [box(x-f*.2,y,z,.03,.42,.09,m,.012) for z in(.66,.82,.98)]; [box(x-f*.2,y+b*.19,.72,.045,.045,.56,m,.01) for b in(-1,1)]
def bowl(p,s=1): lathe([(.001,.0),(.05*s,.0),(.055*s,.012),(.10*s,.05*s),(.118*s,.085*s),(.113*s,.087*s),(.094*s,.055*s),(.045*s,.018),(.001,.016)],p,M('ceramic','#e9e2d6',.25,noise=.02)); lathe([(.001,.062*s),(.101*s,.062*s)],p,M('soup','#d8782e',.18,noise=.10,scale=30))
def bread(p,rz=0):
    b=set(sc.objects); ball((0,0,.045),.10,M('crust','#c07a3a',.7,noise=.14,scale=14),(1.45,.78,.62),4)
    for i in(-1,0,1): tube([(i*.055-.02,-.045,.103),(i*.055,.0,.110),(i*.055+.02,.045,.103)],.006,M('cut','#f0cf95',.8,noise=0))
    par(list(set(sc.objects)-b),p,(0,0,rz))
def cup(p,h_=.11,r=.036): 
    lathe([(.001,0),(r*.86,0),(r,h_*.9),(r*.92,h_*.9),(r*.82,.010),(.001,.010)],p,M('mug','#e4d8c8',.3,noise=.03)); lathe([(.001,h_*.80),(r*.90,h_*.80)],p,M('tea','#8a4a2a',.1,noise=0))
def hills():
    for d,c,hh,sd in ((95,'#6d6a94',11,1),(70,'#4a4c78',7,5)):
        random.seed(sd); ph=[random.uniform(0,6) for _ in range(4)]; xs=[-90+i*2 for i in range(91)]; f=lambda x:hh*(.42+.22*math.sin(x*.05+ph[0])+.14*math.sin(x*.11+ph[1])+.05*math.sin(x*.23+ph[2])); bg(mesh([(x,d,-8) for x in xs]+[(x,d+4,f(x)) for x in xs],[(i,i+1,92+i,91+i) for i in range(90)],mat('mt',c,1,noise=0,em=.05),False))
def city(y0,y1,n,seed,wmin=5,lit=.42,x=(-60,60),hh=(6,26),em=5):
    random.seed(seed); D=[M('bd'+str(i),c,.8,noise=.05) for i,c in enumerate(('#1c2546','#232c52','#182040'))]; G=[M('wn'+str(i),c,1,em=em,noise=0) for i,c in enumerate(('#ffbf70','#ffd9a0','#ff9a56','#9fc4ff'))]; O=[]; v=[[] for _ in G]
    for _ in range(n):
        X=random.uniform(*x); Y=random.uniform(y0,y1); w=random.uniform(wmin,wmin*1.7); H_=random.uniform(*hh); O.append(box(X,Y,H_/2-2,w,w*.8,H_+4,random.choice(D),.05,2))
        for i in range(int(w/1.1)):
            for k in range(int(H_/1.5)):
                if random.random()<lit: q=random.randrange(4); a,b=X-w/2+.55+i*1.1,.6+k*1.5; v[q].append((a,Y-w*.4-.02,b))
    for q,L in enumerate(v): O.append(mesh([p for a,y,b in L for p in((a-.26,y,b),(a+.26,y,b),(a+.26,y,b+.75),(a-.26,y,b+.75))],[tuple(range(i*4,i*4+4)) for i in range(len(L))],G[q],False))
    return O
def string(a,b,sag,n,m,r=.03,cord=True):
    P_=[tuple(a[j]+(b[j]-a[j])*i/n-(sag*4*(i/n)*(1-i/n) if j==2 else 0) for j in range(3)) for i in range(n+1)]
    if cord: tube(P_,.006,M('cord','#15121a',noise=0))
    b0=[ball((p[0],p[1],p[2]-r*1.4),r,m,sub=2) for p in P_[1:-1]]; return b0
NIGHT2=[(0,'#7a5a78'),(.22,'#c87a5c'),(.32,'#7c6a94'),(.50,'#32518c'),(1,'#0a1330')]

if shot in('homes','homen'):    # the kitchen table under the window: last sun, or one lamp and the moon
    N_=shot=='homen'; WL=M('wl','#8f8494' if not N_ else '#7c7892',.85,noise=.05,scale=2); wd=M('wood','#8a5a3a',.42,noise=.16,scale=5); dk=M('dkw','#4a3230',.5,noise=.10); wh=M('trim','#d9cfc4',.5,noise=.03)
    x0,x1,z0,z1=-.80,.80,.98,2.42; Y=2.6
    for a,b,c,d in ((-4,x0,-.1,3.6),(x1,4,-.1,3.6),(x0,x1,-.1,z0),(x0,x1,z1,3.6)): box((a+b)/2,Y+.1,(c+d)/2,b-a,.2,d-c,WL,.001,1)
    for a,b in((x0,.07),(x1,.07)): box(a,Y-.02,(z0+z1)/2,b,.10,z1-z0+.1,wh,.012)
    for z in(z0,z1): box(0,Y-.03,z,x1-x0+.16,.14,.07,wh,.012)
    box(0,Y+.03,(z0+z1)/2,.035,.04,z1-z0,wh,.006); box(0,Y+.03,1.86,x1-x0,.04,.035,wh,.006)
    cm=M('curt','#b9693f' if not N_ else '#7a4a5a',.9,noise=.06,scale=8); curtain(-1.36,-.74,Y-.14,.55,2.62,cm); curtain(.74,1.36,Y-.14,.55,2.62,cm); tube([(-1.5,Y-.14,2.64),(1.5,Y-.14,2.64)],.018,dk)
    box(0,1,-.05,8,6,.1,M('fl','#5a4038',.4,noise=.12,scale=3),.001); box(0,1,3.25,8,5,.1,WL,.001)
    table(0,.95,.76,1.75,.86,wd); chair(-1.12,1.0,dk); chair(1.12,1.0,dk,-1)
    for x,y,s in((-1.72,2.55,1),(1.72,2.55,1)): box(x,Y-.10,1.52,.62,.2,.035,dk,.008); box(x,Y-.10,1.98,.62,.2,.035,dk,.008)
    random.seed(4)
    for X in(-1.98,1.46):
        for z in(1.54,2.0):
            q=X
            while q<X+.46: w=random.uniform(.028,.05); box(q+w/2,Y-.10,z+.115,w*.92,.14,random.uniform(.17,.24),M('bk'+str(random.randrange(5)),random.choice(('#a8503a','#3f5a80','#c89a5a','#5a6a58','#7a4458')),.7,noise=.05),.004); q+=w
    lathe([(.001,0),(.07,0),(.09,.10),(.082,.10),(.001,.08)],(.52,Y-.06,z0+.035),M('pot','#b8623c',.7)); random.seed(8); lf=M('leaf','#4d7350',.7,noise=.12,em=.02)
    for i in range(18): a=random.uniform(0,6.28); r=random.uniform(.05,.15); e=random.uniform(.12,.30); q=(.52,Y-.06,z0+.12); mesh([(q[0],q[1],q[2]),(q[0]+r*.6*math.cos(a)-.02*math.sin(a),q[1]+r*.6*math.sin(a),q[2]+e*.7),(q[0]+r*math.cos(a),q[1]+r*math.sin(a),q[2]+e),(q[0]+r*.6*math.cos(a)+.02*math.sin(a),q[1]+r*.6*math.sin(a),q[2]+e*.7)],[(0,1,2,3)],lf)
    pendant(0,.95,1.98 if N_ else 2.10,3.2,e=22 if N_ else 0.6,r=.24)
    hills()
    if N_: bowl((-.42,.92,.762)); bowl((.42,.92,.762)); bread((.02,1.02,.762),.3); cup((-.18,1.12,.762)); cup((.22,1.12,.762)); skyramp(NIGHT,-.10,.45,.30); bg(moon((9,60,24),2.3,(0,0,1.4))); light('AREA',(.3,2.35,1.8),(0,.6,.8),14,'#86a4ee',1.3); light('AREA',(-1.4,-2,2.3),(0,1,1.2),16,'#6f8fdc',2.5); EXPO=1.05
    else: skyramp(SUNSET,-.12,.45,.55); disc((.8,60,9.5),1.9,(0,0,1.4),'#ffe2ae',9); light('SUN',(2.4,30,9),(0,0,.8),5.0,'#ffb469',.03); light('AREA',(.0,2.45,1.7),(0,.6,1.0),26,'#ffb878',1.4); light('AREA',(-1.5,-2.4,2.2),(0,1,1.2),40,'#7596e6',2.5); EXPO=1.05
    aim((0,-2.75,1.42),(0,2.0,1.40),42,3.6,2.4)
elif shot=='cinema':
    RD=M('velvet','#a3322e',.8,noise=.08,scale=8); DK=M('dw','#2a2038',.8,noise=.06); GD=M('gold','#c08a42',.35,metal=.6,noise=.04)
    for r in range(7):
        for i in range(-6,7):
            y=.9+r*1.15; z=-.16*r; x=i*.62+(r%2)*.31; o=box(x,y,.66+z,.55,.13,.80,RD,.12,8,(-.12,0,0)); box(x,y+.30,.36+z,.50,.5,.14,RD,.05)
        for i in range(-6,8): box(i*.62-.31+(r%2)*.31,.9+r*1.15+.15,.62-.16*r,.06,.42,.07,M('arm','#3a2430',.5),.02)
    box(0,5,-1.4,16,14,.1,M('carpet','#3a2036',.95),.001)
    SC=(0,12.2,2.9); bg(quad([(-2.7,12.2,1.0),(2.7,12.2,1.0),(2.7,12.2,4.9),(-2.7,12.2,4.9)],M('scr','#e9f0ff',1,em=6,noise=0)))
    for s in(-1,1): curtain(s*2.72,s*4.6,11.9,-1,5.8,M('drape','#8a2430',.85,noise=.05),9,.13); box(s*4.8,6,2.4,.2,13,8,DK,.01)
    curtain(-4.6,4.6,11.7,4.75,6.2,M('drape','#8a2430',.85,noise=.05),22,.13); box(0,6,6.3,10,13,.2,DK,.01)
    for s in(-1,1):
        for y in(3,5.6,8.2,10.6): box(s*4.62,y,2.6,.10,.32,.5,GD,.04); ball((s*4.5,y,2.95),.10,M('sc','#ffb868',1,em=14,noise=0)); light('POINT',(s*4.3,y,3.0),(0,y,0),16,'#ff9f55',.15)
    random.seed(5)
    for i in range(70): ball((random.uniform(-4.4,4.4),random.uniform(3,11.5),6.17),.022,M('star','#ffe0b0',1,em=22,noise=0),sub=1)
    skyramp([(0,'#0a0c18'),(1,'#0a0c18')],world=.6); light('AREA',(0,11.6,3),(0,0,.8),620,'#b8cdff',4.6,3.4); light('AREA',(0,-1.8,3.2),(0,2,.5),30,'#7f86e0',3)
    aim((0,-1.9,1.75),(0,8,1.95),31,3.4,3.2); EXPO=.95
elif shot=='diner':
    WL=M('wl','#3a3352',.8,noise=.06); wd=M('wood','#6d3f2c',.28,noise=.14,scale=5); bt=M('booth','#8a2f34',.5,noise=.06,scale=6); br=M('brass','#d9a552',.25,metal=.8,noise=0); pl=M('plate','#f0ebe2',.2,noise=.02)
    box(0,3.2,.45,8,.16,1.0,WL,.01); box(0,3.2,3.4,8,.16,1.1,WL,.01); [box(x,3.2,1.9,.07,.14,2.4,br,.01) for x in(-2.4,-.8,.8,2.4)]
    box(0,2,-.05,8,8,.1,M('fl','#2c2438',.3),.001); box(0,1,3.6,8,6,.1,WL,.001)
    table(0,.95,.76,2.0,.9,wd); box(0,2.05,.55,2.6,.25,1.1,bt,.09,6)
    for x,y,k in((-.55,.80,0),(.55,.80,1),(.0,1.10,2)):
        lathe([(.001,0),(.10,0),(.155,.018),(.150,.022),(.09,.008),(.001,.008)],(x,y,.762),pl)
        if k==0: lathe([(.001,0),(.07,0),(.078,.02),(.074,.028)],(x,y,.772),M('bun','#c98440',.6)); lathe([(.082,.03),(.085,.042),(.08,.05)],(x,y,.772),M('let','#6a9a4a',.6)); lathe([(.078,.05),(.08,.07),(.076,.074)],(x,y,.772),M('pat','#5a2c20',.6)); lathe([(.08,.074),(.074,.105),(.045,.128),(.001,.134)],(x,y,.772),M('bun','#c98440',.6))
        else: ball((x,y,.80),.075,M('steak'+str(k),'#7a3626' if k==1 else '#c86a34',.4,noise=.14,scale=20),(1.1,.8,.45)); [ball((x+.07*math.cos(a),y+.05+.03*math.sin(a),.80),.022,M('veg'+str(a%2),('#6a9a4a','#d85a34')[a%2],.4)) for a in range(5)]
    for x,y,c in((-.28,.98,'#d8402e'),(.28,.94,'#f09a30'),(-.80,1.12,'#d8402e'),(.82,1.10,'#f09a30')): lathe([(.001,0),(.030,0),(.040,.15),(.036,.15),(.034,.135),(.001,.135)],(x,y,.762),M('dr'+c,c,.12,em=.30,noise=0)); tube([(x-.01,y,.80),(x+.035,y,.965)],.004,pl)
    cyl((0,.86,.80),.034,.07,M('cand','#f3e3c0',.5,em=.4,noise=0)); ball((0,.86,.862),.014,M('fl2','#ffc46a',1,em=60,noise=0),(1,1,2.1)); light('POINT',(0,.80,.92),(0,0,0),3.5,'#ffb25e',.03)
    for x in(-.75,0,.75): pendant(x,1.1,2.04,3.5,'#a8743a',18,.17)
    for o in city(38,60,26,3,em=7): bg(o)
    random.seed(7)
    for i in range(46): bg(ball((random.uniform(-14,14),random.uniform(22,34),random.uniform(-1.5,7)),random.uniform(.10,.2),M('bk'+str(i%4),('#ffb060','#ff7a50','#8fc0ff','#ffd9a0')[i%4],1,em=16,noise=0),sub=2))
    skyramp(NIGHT2,-.1,.45,.3); light('AREA',(-1.4,-2,2.2),(0,1,1.2),34,'#7a8ff0',2.4); aim((0,-2.75,1.42),(0,2.0,1.38),42,3.6,2.0); EXPO=1.0
elif shot=='arcade':
    random.seed(6); box(0,6,-.05,8,18,.1,M('fl','#1a1838',.08,noise=.02),.001); W=M('wl','#1d1a40',.6); [box(s*2.5,6,1.8,.1,18,4,W,.01) for s in(-1,1)]; box(0,6,3.5,6,18,.1,W,.01); box(0,14.6,1.8,6,.1,4,W,.01)
    NC=('#ff4f9a','#38c8ff','#ffb23c','#8a6bff','#4fe0a8')
    for s in(-1,1):
        for i in range(9):
            y=1.0+i*1.4; c=NC[(i*2+(s>0))%5]; c2=NC[(i*3+1+(s>0))%5]; b=set(sc.objects); body_=M('cab'+str((i+(s>0))%3),('#28245a','#3a2050','#1f3260')[(i+(s>0))%3],.35,noise=.03)
            box(0,0,.5,.75,.85,1.0,body_,.03); box(.0,.12,1.5,.75,.62,1.1,body_,.03); box(0,-.02,1.98,.75,.72,.26,body_,.03); box(0,-.392,1.98,.66,.02,.19,M('mq'+c,c,1,em=5,noise=0),.004); box(0,-.20,1.44,.58,.03,.50,M('sc'+c2,c2,1,em=3.2,noise=0),.01,4,(-.22,0,0)); box(0,-.34,1.03,.70,.36,.06,body_,.02,4,(.18,0,0))
            ball((-.16,-.36,1.13),.03,M('jb','#ff4040',.2,em=.6,noise=0)); tube([(-.16,-.36,1.05),(-.16,-.36,1.12)],.008,MET); [ball((.05+k*.09,-.36,1.075),.022,M('bt'+str(k),('#ffd23c','#38c8ff','#ff4f9a')[k],.2,em=1.5,noise=0)) for k in range(3)]
            for q in(-1,1): tube([(q*.385,-.40,.1),(q*.385,-.40,1.0),(q*.385,-.20,1.1),(q*.385,-.20,1.8),(q*.385,-.40,1.86),(q*.385,-.40,2.1)],.010,M('nt'+c,c,1,em=9,noise=0))
            par(list(set(sc.objects)-b),(s*1.98,y,0),(0,0,-s*math.pi/2)); light('POINT',(s*1.35,y,1.45),(0,0,0),7,c2,.2)
    for k,(x,c) in enumerate(((-1.1,'#ff4f9a'),(0,'#38c8ff'),(1.1,'#8a6bff'))): box(x,6.5,3.40,.05,16,.05,M('nn'+c,c,1,em=11,noise=0),.01); light('AREA',(x,5,3.3),(x,5,0),50,c,.3,12)
    bg(box(0,14.5,2.0,2.2,.05,1.5,M('end','#ffd0a0',1,em=5,noise=0),.05)); skyramp([(0,'#0a0c18'),(1,'#0a0c18')],world=.5); light('AREA',(0,-2,2.4),(0,2,1),16,'#8a9cff',2)
    aim((0,-2.4,1.5),(0,6,1.42),36,3.4,2.2); EXPO=1.0
elif shot=='fair':
    G=M('gr','#4a3a48',.9,noise=.12); box(0,20,-.05,80,60,.1,G,.001); BU=M('bul','#ffcf8a',1,em=26,noise=0); B2=M('bul2','#ff9a5a',1,em=18,noise=0); random.seed(4)
    def tent(x,y,w,hh,c):
        n=16; A=M('ta'+c,c,.8,noise=.04); B=M('tb','#f0e2cc',.8,noise=.03)
        for i in range(n):
            a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; m=A if i%2 else B; e=lambda t,r,z:(x+r*math.cos(t),y+r*math.sin(t),z)
            mesh([e(a,w,hh),e(b,w,hh),e(b,w*.45,hh+w*.42),e(a,w*.45,hh+w*.42),e(b,.03,hh+w*1.05),e(a,.03,hh+w*1.05)],[(0,1,2,3),(3,2,4,5)],m,False); mesh([e(a,w,hh),e(b,w,hh),e(b,w*1.0,hh-.42),e((a+b)/2,w,hh-.56),e(a,w*1.0,hh-.42)],[(0,1,2,3,4)],m,False); mesh([e(a,w*.94,0),e(b,w*.94,0),e(b,w*.94,hh),e(a,w*.94,hh)],[(0,1,2,3)],m,False)
        for i in range(24): a=2*math.pi*i/24; ball((x+w*1.02*math.cos(a),y+w*1.02*math.sin(a),hh+.02),.055,BU,sub=1)
        light('POINT',(x,y-w-.4,hh*.8),(0,0,0),60,'#ffb060',.3)
    tent(-4.9,9.5,2.3,2.6,'#b8382e'); tent(5.0,10.5,2.4,2.7,'#2f5a9a'); tent(-7.5,17,3,3.2,'#c8862e'); tent(7.6,19,3,3.2,'#a8324a')
    for s in(-1,1):
        for y in(4.5,9,14): cyl((s*2.5,y,1.9),.045,3.8,M('pole','#2a2438',.5))
        for y in(4.5,9): string((s*2.5,y,3.7),(s*2.5,y+(4.5 if y<9 else 5),3.7),.4,12,BU,.05)
    for y in(4.5,9,14): string((-2.5,y,3.75),(2.5,y,3.75),.55,14,B2 if y==9 else BU,.05)
    skyramp([(0,'#c8784e'),(.24,'#f0965c'),(.33,'#b0708c'),(.50,'#41589c'),(.75,'#18264f'),(1,'#0a1330')],-.10,.55,.42); light('AREA',(0,-1.5,3.2),(0,3,.8),60,'#6f86e8',3); light('AREA',(0,7,4.2),(0,3,1),160,'#ffb469',4)
    aim((0,-3.0,1.45),(0,10,3.3),30,5.2,3.0); EXPO=1.0
elif shot=='street':
    ONE=False; wet=M('road','#20243c',.12,noise=.10,scale=1.2); box(0,30,-.05,7,80,.1,wet,.001); pv=M('pave','#4a4660',.45,noise=.10); [box(s*5.4,30,.03,4,80,.16,pv,.03) for s in(-1,1)]; random.seed(12)
    BD=[M('b'+str(i),c,.85,noise=.07,scale=1) for i,c in enumerate(('#3b3a64','#4a3c5c','#2f3a66','#55455a'))]; WN=[M('w'+str(i),c,1,em=e,noise=0) for i,(c,e) in enumerate((('#ffbf70',6),('#ffd9a0',5),('#ff9a56',5)))]; DW=M('dw','#141a34',.15,noise=0); SG=[M('sg'+str(i),c,1,em=6,noise=0) for i,c in enumerate(('#ff5a6a','#4fb8ff','#ffb23c'))]
    for s in(-1,1):
        y=2
        while y<62:
            w=random.uniform(5,8); H_=random.uniform(9,17); box(s*(7.4+2.5),y+w/2,H_/2,5,w-.1,H_,random.choice(BD),.06,2); box(s*7.32,y+w/2,H_-.1,.4,w,.35,BD[2],.05)
            for k in range(int(H_/2.2)):
                for i in range(int(w/1.5)):
                    if k==0: continue
                    z=1.4+k*2.1; yy=y+1+i*1.5; box(s*7.38,yy,z,.10,.85,1.25,random.choice(WN) if random.random()<.38 else DW,.02,1); box(s*7.32,yy,z-.7,.22,1.05,.08,BD[1],.02,1)
            box(s*7.36,y+w/2,1.35,.10,w*.72,1.9,random.choice(WN),.03); box(s*7.0,y+w/2,2.62,.9,w*.8,.10,random.choice(SG[:]) if random.random()<.45 else BD[0],.02); light('AREA',(s*7.0,y+w/2,1.5),(0,y+w/2,0),46,'#ffb060',1.6,w*.6); y+=w+.15
        for i in range(8): y=5+i*7.5+(s>0)*3; tube([(s*3.75,y,0),(s*3.75,y,4.3),(s*3.6,y,4.75),(s*3.0,y,4.9)],.05,M('lp','#171a2c',.4)); ball((s*2.95,y,4.78),.17,M('lb','#ffd295',1,em=36,noise=0),(1,1,.6)); light('SPOT',(s*2.95,y,4.7),(s*2.6,y,0),300,'#ffc27a',1.7)
    skyramp(NIGHT2,-.06,.5,.35); bg(moon((3.2,90,25),4.6,(0,-4,1.5))); light('AREA',(0,-4,5),(0,4,0),130,'#6f8fe8',5); aim((0,-3.2,1.45),(0,12,2.35),30,5.2,2.8); EXPO=1.05
elif shot=='site':       # the building site, low sun straight down the middle
    DT=M('dirt','#a87850',.95,noise=.14,scale=1.4); n=70; G=lambda x,y:.05*math.sin(x*1.1+y*.6)+.03*math.sin(x*2.7-y*1.9)-.03; mesh([(-24+48*i/n,-3+60*j/n,G(-24+48*i/n,-3+60*j/n)*(0 if 1<-3+60*j/n<5.5 else 1)) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],DT)
    CN=M('conc','#a59a98',.85,noise=.08,scale=1.2); ST=M('steel','#5a6480',.4,metal=.5,noise=.05); PL=M('plank','#b0804e',.8,noise=.16,scale=4); BR=[M('br'+str(i),c,.85,noise=.10,scale=9) for i,c in enumerate(('#b4532f','#c4643a','#9f4630'))]
    for f in range(4):   # concrete frame, left
        box(-6.4,13,f*3.0+3.0,6.2,9,.28,CN,.03)
        for x in(-9.2,-6.4,-3.6):
            for y in(9,13,17): box(x,y,f*3+1.5,.42,.42,3,CN,.03)
    for x in(-9.2,-6.4,-3.6):
        for k in(-.12,.12): tube([(x+k,9,12),(x+k,9,13.2)],.02,ST)
    for ix in range(4):  # scaffold, right
        for y in(8.5,9.9): tube([(3.4+ix*1.7,y,0),(3.4+ix*1.7,y,9.5)],.045,ST)
        for z in(2.1,4.2,6.3,8.4): tube([(3.4+ix*1.7,8.5,z),(3.4+ix*1.7,9.9,z)],.035,ST)
    for z in(2.1,4.2,6.3,8.4):
        for y in(8.5,9.9): tube([(3.2,y,z),(8.7,y,z)],.035,ST); 
        tube([(3.2,8.5,z+.95),(8.7,8.5,z+.95)],.03,ST); [box(5.95,8.75+k*.3,z+.05,5.4,.27,.05,PL,.01) for k in range(4)]
    for ix in range(3): tube([(3.4+ix*1.7,8.45,ix%2*2.1),(5.1+ix*1.7,8.45,(1-ix%2)*2.1+.0)],.03,ST)
    box(6.4,11.6,2.0,5.4,.3,4.0,BR[0],.02)
    def pallet(x,y,a,rows,seed):
        random.seed(seed); b=set(sc.objects); [box(0,-.4+k*.4,.06,1.2,.12,.12,PL,.01) for k in range(3)]
        for r_ in range(rows):
            for i in range(5):
                for j in range(4):
                    if r_==rows-1 and random.random()<.35: continue
                    box(-.48+i*.24+random.uniform(-.006,.006),-.36+j*.24,.19+r_*.115,.225,.225,.105,random.choice(BR),.008,2,(0,0,random.uniform(-.03,.03)))
        par(list(set(sc.objects)-b),(x,y,0),(0,0,a))
    pallet(-1.75,5.9,.25,7,1); pallet(1.9,6.6,-.2,9,2); pallet(-2.9,7.6,-.1,10,3); pallet(1.75,1.0,.4,3,4)
    random.seed(8)
    for i in range(24): x=random.choice((-1,1))*random.uniform(.9,2.6); box(x,random.uniform(1.2,6),.05,.225,.105,.075,random.choice(BR),.008,2,(random.uniform(-.2,.2),random.uniform(-.2,.2),random.uniform(0,3)))
    cn=M('cran','#7a5a5c',.7,noise=0); bx,by=-7.5,52      # tower crane, far
    for k in range(17): tube([(bx-.7,by,k*2),(bx+.7,by,k*2+2)],.13,cn); tube([(bx+.7,by,k*2),(bx-.7,by,k*2+2)],.13,cn)
    [tube([(bx+s*.7,by,0),(bx+s*.7,by,35)],.18,cn) for s in(-1,1)]; tube([(bx-9,by,34),(bx+25,by,34)],.20,cn); tube([(bx-9,by,35.4),(bx+20,by,35.4)],.13,cn); [tube([(bx-9+i*2,by,34),(bx-8+i*2,by,35.4)],.09,cn) for i in range(15)]; tube([(bx,by,40),(bx+18,by,35.4)],.08,cn); tube([(bx,by,40),(bx-9,by,35.4)],.08,cn); tube([(bx,by,34),(bx,by,40)],.25,cn); box(bx-8,by,32.6,2.4,1.4,2.2,cn,.05); tube([(bx+16,by,34),(bx+16,by,24)],.05,cn)
    for d,c,hh,sd in ((130,'#b98a86',12,1),(95,'#96708a',8,5)):
        random.seed(sd); xs=[-110+i*4 for i in range(56)]; H_=[random.uniform(.3,1)*hh for _ in xs]; bg(mesh([p for x,q in zip(xs,H_) for p in((x,d,-3),(x+4,d,-3),(x+4,d,q),(x,d,q))],[tuple(range(i*4,i*4+4)) for i in range(len(xs))],mat('cty',c,1,noise=0,em=.18),False))
    skyramp([(0,'#ffb870'),(.24,'#ffc27a'),(.36,'#f7a878'),(.52,'#c08aa0'),(.74,'#6a86bc'),(1,'#33518f')],-.10,.62,.6); disc((0,300,42),17,(0,0,1),'#fff0c8',11); light('SUN',(0,30,5.2),(0,0,0),5.6,'#ffb870',.02); light('AREA',(-1.5,-3,4),(0,3,.6),150,'#86a2ee',4)
    aim((0,-3.6,1.35),(0,10,2.55),32,6.2,3.2); EXPO=.95
elif shot=='wall':       # the course being laid, sun behind
    ONE=False; BR=[M('br'+str(i),c,.85,noise=.12,scale=9) for i,c in enumerate(('#b4532f','#c4643a','#9f4630','#aa4c34'))]; MO=M('mortar','#b7aaa0',.95,noise=.10,scale=14); random.seed(3)
    for r_ in range(12):
        for i in range(-9,10):
            x=i*.235+(r_%2)*.1175; z=-.0425-r_*.085
            if r_==0 and x>-.10: continue
            box(x+random.uniform(-.002,.002),random.uniform(-.004,.004),z-.0,.222,.105,.073,random.choice(BR),.006,3,(0,0,random.uniform(-.012,.012)))
        box(0,.0,-.085-r_*.085,4.4,.094,.013,MO,.004)
    for i in range(26): ball((-.05+i*.055,random.uniform(-.02,.02),-.080),.036,MO,(1.2,1.1,.42),2)
    CN=M('conc','#a59a98',.85,noise=.05); ST=M('steel','#5a6480',.4,metal=.4)
    for x in(-2.9,-1.7): box(x,7,.5,.22,.22,8,CN,.02)
    for z in(-.7,.75,2.2): box(-2.6,7.6,z,2.6,1.8,.14,CN,.02)
    for x in(1.75,2.5,3.2): tube([(x,6,-4),(x,6,5)],.028,ST)
    for z in(-.6,.55,1.7): tube([(1.6,6,z),(4,6,z)],.022,ST); box(2.9,6.2,z-.05,2.6,.4,.04,M('plank','#b0804e',.8,noise=.1),.01)
    for d,c,hh,sd in ((130,'#b98a86',9,1),(95,'#96708a',4,5)):
        random.seed(sd); xs=[-90+i*4 for i in range(46)]; H_=[random.uniform(.2,1)*hh-9 for _ in xs]; bg(mesh([p for x,q in zip(xs,H_) for p in((x,d,-60),(x+4,d,-60),(x+4,d,q),(x,d,q))],[tuple(range(i*4,i*4+4)) for i in range(len(xs))],mat('cty',c,1,noise=0,em=.18),False))
    skyramp([(0,'#ffb870'),(.24,'#ffc27a'),(.36,'#f7a878'),(.52,'#c08aa0'),(.74,'#6a86bc'),(1,'#33518f')],-.14,.55,.6); disc((26,300,52),19,(0,0,1),'#fff0c8',11); light('SUN',(2.4,30,9),(0,0,0),5.0,'#ffb870',.02); light('AREA',(-.9,-1.4,.9),(0,0,0),13,'#86a2ee',1.2); light('AREA',(.8,-1.2,.7),(0,0,0),9,'#ffb878',.6)
    aim((-.03,-1.32,.34),(.0,.5,.12),44,1.38,3.4); EXPO=.95
elif shot=='table':      # bread, soup, one lamp
    ONE=True; wd=M('wood','#8a5a3a',.40,noise=.0); t=wd.node_tree; b=t.nodes['Principled BSDF']; c=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,14,1); ns=t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Detail'].default_value=7; ns.inputs['Distortion'].default_value=.8; ra=t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position=.32; ra.color_ramp.elements[0].color=h('#5f3626'); ra.color_ramp.elements[1].position=.68; ra.color_ramp.elements[1].color=h('#a06c42'); t.links.new(c.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],ns.inputs['Vector']); t.links.new(ns.outputs[0],ra.inputs[0]); t.links.new(ra.outputs[0],b.inputs['Base Color'])
    [box(0,-.45+k*.21,-.02,2.6,.206,.04,wd,.004) for k in range(8)]
    bowl((-.20,.40,0),1.25); bowl((.24,.46,0),1.25); bread((.03,.66,0),.25); cup((-.36,.62,0),.12,.038); cup((.40,.66,0),.12,.038)
    for s,x in((1,-.01),(1,.42)): tube([(x,.26,.006),(x+.01,.42,.006)],.004,M('spn','#c9ccd6',.25,metal=.8,noise=0)); ball((x+.012,.445,.008),.018,M('spn','#c9ccd6',.25,metal=.8,noise=0),(.8,1.2,.3))
    box(0,3.0,.6,8,.1,4,M('wl','#4a4a72',.9,noise=.05),.001); box(.55,2.94,1.0,.9,.03,1.0,M('wnd','#4f78c8',1,em=.9,noise=0),.01); box(.55,2.92,1.0,.03,.03,1.0,M('trim','#2a2844',.6),.005)
    skyramp([(0,'#1a2040'),(1,'#1a2040')],world=.5); light('SPOT',(.05,.45,1.25),(0,.15,0),42,'#ffbe74',1.5); light('AREA',(.35,.9,.7),(0,.1,0),5,'#ffb060',.3); light('AREA',(-1.0,-.6,1.0),(0,.2,0),8,'#6f8fe8',1.0)
    aim((0,-.66,.56),(0,.24,.03),36,.90,4.2); EXPO=1.0
OV=.90; cam.lens*=OV
r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,pc; r.threads_mode='FIXED'; r.threads=th
cy=sc.cycles; cy.samples=spp; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=8 if shot=='tray' else 5; cy.transmission_bounces=8; cy.transparent_max_bounces=8; cy.sample_clamp_indirect=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.caustics_refractive=False; cy.caustics_reflective=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=EXPO; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16'; r.image_settings.color_mode='RGBA'
O=f'{HERE}/out/plates/{shot}'; bpy.context.view_layer.update()
W_,H_=1080*pc//100,1920*pc//100; json.dump(dict(W=W_,H=H_,f=cam.lens/36*H_,f1=cam.lens/OV/36*1920,R=[list(x) for x in co.matrix_world.to_3x3()],C=list(co.location),one=ONE),open(O+'.json','w'))
geo=[o for o in sc.objects if o.type in('MESH','CURVE')]; bgs=set(BG)
def go(name): r.filepath=O+name; bpy.ops.render.render(write_still=True)
if ONE: go('_set.png')
else:
    for o in geo: o.visible_camera=(o in bgs)
    if 'keepbg' not in sys.argv: go('_bg.png')
    for o in geo: o.visible_camera=(o not in bgs)
    r.film_transparent=True; go('_set.png')
def depth(name,vis):  # distance along the view axis, one clean sample
    m=bpy.data.materials.new('z'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); c=t.nodes.new('ShaderNodeCameraData'); e=t.nodes.new('ShaderNodeEmission'); u=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(c.outputs['View Z Depth'],e.inputs[0]); t.links.new(e.outputs[0],u.inputs[0])
    for o in geo: o.visible_camera=vis(o)
    sc.view_layers[0].material_override=m; r.film_transparent=True; cy.samples=1; cy.use_denoising=False; cy.pixel_filter_type='BOX'; cy.filter_width=.01; cam.dof.use_dof=False; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='32'; go(name)
depth('_z.exr',(lambda o:True) if ONE else (lambda o:o not in bgs))
if not ONE: depth('_bgz.exr',lambda o:o in bgs)
print('DONE',shot)
