"""The film's 3D sets, path-traced once per layer as over-wide plates; comp.py then flies the camera through them.
sets.py <set> <scale%> <samples> <threads>  ->  out/plates/<set>_{bg,set}.png, _z.exr, .json"""
import bpy,sys,math,random,os,json; from mathutils import Vector
shot,pc,spp,th=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); HERE=os.path.dirname(os.path.abspath(__file__)); random.seed(3)
exec(open(f'{HERE}/kit.py').read()); exec(open(f'{HERE}/cabin.py').read())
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
def slab(pts,th,m,ax='z'):
    """tapered wing: pts=(x,y,z,thickness) root to tip, front/back edges"""
    v=[];
    for (x0,x1,y,z,t) in pts:
        c=x1-x0
        for fx,ft in ((0,0),(.12,.6),(.4,1),(.75,.55),(1,.03),(.75,-.35),(.4,-.6),(.12,-.45)):
            p=(x1-fx*c,y,z+ft*t/2); v.append(p if ax=='z' else (p[0],p[2]-z,p[1]+z))
    n=8; f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(pts)-1) for j in range(n)]+[tuple(range((len(pts)-1)*n,len(pts)*n)),tuple(range(n))]; return mesh(v,f,m)
def body(st,m,n=40): return loft([[(x,r*math.cos(a*2*math.pi/n),z+r*k*math.sin(a*2*math.pi/n)) for a in range(n)] for x,r,z,k in st],m)
def liner(loc,rot,stair=False,s=1):
    b=set(sc.objects); W=mat('hull','#c3c9d4',.32,noise=.02,metal=.15); B=mat('belly','#6e7a90',.3,noise=.03,metal=.5); R=mat('red','#a8342a',.35,noise=.03); G=mat('win','#ffc37a',1,em=9,noise=0); D=mat('dk','#10131c',.15,noise=0)
    body([(20.2,.05,-.55,1),(19.8,.55,-.5,.9),(18.9,1.05,-.32,.95),(17.6,1.5,-.12,1),(15.8,1.8,0,1),(13,1.88,0,1),(-9,1.88,0,1),(-13,1.65,.18,1),(-16.5,1.1,.6,1),(-19,.55,1.0,1),(-20.2,.2,1.2,1)],W)
    for i in range(34):
        for sd in (-1,1): 
            if i%9!=7: box(13.6-i*.68,sd*1.845,.42,.27,.06,.40,G if random.random()<.8 else D,.03)
    for sd in (-1,1): box(17.55,sd*.95,.86,.7,.75,.34,D,.05,3,(0,.5,sd*.5))
    for sd in (-1,1):
        slab([(-3.4,6.4,sd*1.3,-1.15,1.0),(-6.4,.0,sd*8,-.75,.55),(-9.8,-7.3,sd*16.4,-.05,.2)],0,B); slab([(-21.6,-18.8,sd*.05,7.0,.32),(-22.8,-21.3,sd*5.2,6.85,.12)],0,W)
        q0=set(sc.objects); body([(-9.0,.05,1.0,1),(-9.1,.72,1.0,1),(-9.4,.78,1.0,1),(-12,.8,1.05,1),(-14.4,.52,1.1,1),(-14.6,.4,1.1,1)],W); 
        for o in set(sc.objects)-q0: o.location.y=sd*2.55
        box(-12,sd*1.9,.95,2.6,.9,.22,W,.08)
        body([(-14.6,.36,1.1,1),(-14.66,.30,1.1,1),(-14.68,.01,1.1,1)],mat('jet','#ff9c50',1,em=1.6,noise=0))
        for o in set(sc.objects)-q0:
            if o.data.materials and o.data.materials[0].name.startswith('jet'): o.location.y=sd*2.55
    slab([(-18.2,-10.4,1.4,0,.55),(-20.0,-14.8,3.2,0,.42),(-21.8,-18.4,7.0,0,.3)],0,R,'y')
    body([(-9.2,.05,2.25,1),(-9.3,.66,2.25,1),(-12,.75,2.2,1),(-16,.6,1.6,1),(-20.6,.42,1.25,1)],W)
    body([(-20.6,.36,1.25,1),(-20.66,.30,1.25,1),(-20.68,.01,1.25,1)],mat('jet','#ff9c50',1,em=1.6,noise=0))
    if stair:
        box(-16.9,0,-1.0,4.6,.95,.10,D,.03,3,(0,-.50,0)); box(-15.2,0,.0,2.6,.9,.05,mat('st','#ffb66e',1,em=14,noise=0),.01,2,(0,-.35,0))
        for i in range(7): box(-15.2-i*.55,0,-.02-i*.29,.10,.8,.05,mat('st','#ffb66e',1,em=5,noise=0),.01)
    return par(list(set(sc.objects)-b),loc,rot,s)
def fighter(loc,rot,s=1):
    b=set(sc.objects); M=mat('f106','#3d485c',.5,noise=.03,metal=.2); D=mat('dk','#0c0f18',.1,noise=0)
    body([(11,.03,0,1),(8.5,.42,0,1),(5.5,.75,.05,1.1),(2,.8,.1,1.1),(-3,.7,.1,1),(-8.6,.72,.1,1),(-9.6,.62,.1,1)],M); body([(7.4,.05,.75,1),(6.3,.36,.85,1),(4.6,.42,.88,1),(3,.1,.85,1)],D)
    for sd in (-1,1): slab([(-8.4,4.2,sd*.5,-.05,.35),(-8.8,-7.4,sd*5.8,-.1,.06)],0,M); body([(3.6,.42,.1,1.3),(3.4,.5,.1,1.3),(-2,.4,.1,1.2),(-4,.2,.1,1)],M); list(set(sc.objects)-b)[-1].location.y=sd*.75
    slab([(-9.2,-3.4,.7,0,.3),(-10,-7.6,4.2,0,.1)],0,M,'y')
    for r_,x,e,c in ((.5,-9.65,22,'#ffb469'),): body([(x,.02,.1,1),(x-.02,r_,.1,1),(x-1.6,r_*.55,.1,1),(x-3.2,.02,.1,1)],mat('ab',c,1,em=e,noise=0))
    return par(list(set(sc.objects)-b),loc,rot,s)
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

if shot=='wide':       # the open rear door at night, exactly as approved, plus a last band of light on the horizon
    tail_tunnel(); random.seed(3)
    bg(clouds(lambda i:((random.uniform(-26,26)),(yy:=random.uniform(12,60)),-9.5+random.uniform(-1.5,1.6)+(yy-12)*.03+abs(random.gauss(0,1))*(1.4 if random.random()<.25 else .2)),210,2.2,4.6,.55)); skyramp(NIGHT,-.10,.42,.32); bg(moon((9.2,75,9.4),4.2,(0,-4,1.5)))
    light('SUN',(5,40,18),(0,0,0),3.0*K['kP'],K['key'],.02); light('AREA',(0,6.5,2.6),(0,0,1.0),60*K['kP'],K['key'],2.6); light('AREA',(0,-2.4,2.25),(0,.5,0),14*K['wP'],K['warm'],1.2)
    aim((-.28,-3.35,1.28),(.05,2.0,.86),30,5.45,2.8); EXPO=.9
elif shot in('port','duo'): # cabin at sunset
    cabin_wall(); box(0,.5,-.25,7,1.4,.1,FLOOR,.01)
    if shot=='port':
        seat(1.22,.46,SEAT); box(-.44,.56,.56,.24,.54,1.90,SEAT,.10,6,(0,-.10,0)); box(-.49,.54,1.52,.20,.38,.26,SEAT2,.06,6,(0,-.14,0))
    random.seed(3); bg(clouds(lambda i:(random.uniform(-7,9),random.uniform(6,16),random.uniform(-2.2,.12)),60,.9,1.9,.22)).data.materials[0]=mat('cs','#e8b9a0',1,em=.16,noise=0); skyramp(SUNSET,-.12,.45,.45)
    disc((2.75,19,2.1) if shot=='port' else (1.02,19,1.75),.62,(0,0,1.4),'#ffe2ae',9)
    light('SUN',(6,9,4.0),(0,0,1.2),4.0,'#ffb469',.03); light('AREA',(1.6,.75,1.5),(0,.1,1.2),9,'#ffb878',.5,.6); light('SPOT',(-.35,.35,1.93),(.35,.05,.8),34,K['warm'],1.15); light('AREA',(-1.5,-2.4,2.2),(0,.6,1.2),46,'#7596e6',2.5)
    aim((.16,-3.05,1.30),(.16,.4,1.22),50,3.27,2.0) if shot=='port' else aim((.62,-2.6,1.36),(.62,.4,1.34),50,2.75,1.6); EXPO=1.15
elif shot=='tray':      # bourbon and the note, sun straight through the glass
    ONE=True; cabin_wall(); T=mat('tray','#5a4a48',.28,noise=.05); box(.62,.34,.80,.95,.62,.03,T,.014,6); box(.62,.34,.812,.86,.53,.012,mat('tray2','#4b3f44',.22,noise=.04),.004)
    gm=glassmat(); gm.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.12; R=lambda r,z,n=64:[(.80+r*math.cos(a*2*math.pi/n),.40+r*math.sin(a*2*math.pi/n),z) for a in range(n)]
    loft([R(.001,.822),R(.046,.822),R(.050,.826),R(.056,.955),R(.0535,.957),R(.0475,.842),R(.001,.840)],gm)
    lq=mat('bourbon','#a8500e',.03,noise=0); b=lq.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=.35; b.inputs['IOR'].default_value=1.1; b.inputs['Emission Color'].default_value=h('#d8600a'); b.inputs['Emission Strength'].default_value=.42
    loft([R(.001,.8415),R(.0470,.8425),R(.0505,.900),R(.001,.900)],lq)
    for p,q in (((.785,.405,.905),(.3,.2,.4)),((.815,.385,.898),(.9,.5,.1))): box(*p,.036,.036,.036,gm,.006,4,q)
    random.seed(3); bg(clouds(lambda i:(random.uniform(-7,9),random.uniform(6,16),random.uniform(-2.2,.12)),60,.9,1.9,.22)).data.materials[0]=mat('cs','#e8b9a0',1,em=.16,noise=0); skyramp(SUNSET,-.12,.45,.45); disc((1.0,19,2.5),.75,(0,0,1.4),'#ffe2ae',9)
    light('SUN',(1.6,9,4.6),(.6,0,.8),6,'#ffb469',.02); light('AREA',(.75,.9,1.35),(.75,.3,.82),5,'#ffb878',.4,.5); light('AREA',(-.6,-1.4,1.9),(.6,.4,.8),9,'#7f9fe0',1.4)
    aim((.66,-.52,1.10),(.72,.42,.95),40,.95,2.0); EXPO=1.0
elif shot=='case':      # the bomb
    ONE=True; L=mat('leather','#33231f',.38,noise=.06); I=mat('lining','#5a4a55',.7,noise=.05); brass=mat('brass','#d9a552',.22,noise=0,metal=.9); red=mat('dyn','#c22c22',.42,noise=.05)
    box(0,0,.0,.50,.36,.02,L,.008); box(0,0,.012,.47,.33,.006,I,.002)
    for sx,sy,px,py in ((.50,.018,0,-.171),(.50,.018,0,.171),(.018,.36,-.241,0),(.018,.36,.241,0)): box(px,py,.045,sx,sy,.09,L,.006)
    box(0,.262,.262,.50,.03,.36,L,.012,5,(-.38,0,0)); box(0,.243,.262,.46,.012,.32,I,.004,4,(-.38,0,0))
    for sx in (-.14,.14): box(sx,-.184,.06,.045,.012,.035,brass,.004)
    tube([(-.05,-.185,.05),(-.05,-.215,.05),(.05,-.215,.05),(.05,-.185,.05)],.007,L)
    for r_ in range(2):
        for i in range(4):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.0185,depth=.21,location=(-.085,-.085+i*.042+r_*.004,.036+r_*.036),rotation=(0,math.pi/2,0)); o=add(bpy.context.object,red); m_=o.modifiers.new('b','BEVEL'); m_.width=.003; m_.segments=3
    for x in (-.14,-.03): box(x,-.02,.058,.018,.18,.082,mat('tape','#1b1a20',.5,noise=0),.008)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.036,depth=.17,location=(.155,-.02,.052),rotation=(math.pi/2,0,0)); add(bpy.context.object,mat('bat','#3b4a63',.3,noise=.04)); 
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.0365,depth=.035,location=(.155,.055,.052),rotation=(math.pi/2,0,0)); add(bpy.context.object,brass)
    for k,c in enumerate(('#d8a13c','#c9452f','#4f79b8','#d8a13c')):
        a0=(.022,-.085+k*.042,.074); pts=[]
        for i in range(25): u=i/24; q=1-u; w=(.07+.02*k,-.16+.09*k,.15+.012*k); e_=(.155,.075,.06+.01*k); pts.append(tuple(q*q*a0[j]+2*u*q*w[j]+u*u*e_[j] for j in range(3)))
        tube(pts,.0028,mat('wire',c,.35,noise=0))
    box(0,.05,-.03,1.6,1.2,.04,mat('seatcloth','#2c4268',.9,noise=.12,scale=9),.02); box(-.1,.62,.3,1.9,.12,.9,SEAT,.05)
    skyramp(SUNSET,-.2,.5,.25); light('AREA',(.75,.35,.55),(0,0,.05),7,'#ffb060',.22,.5); light('AREA',(-.8,-.5,.8),(0,0,.05),7,'#6f94e6',.6); light('SPOT',(.1,-.3,1.1),(0,0,.05),14,'#ffd2a0',.5)
    aim((.09,-.66,.66),(.012,.045,.10),36,.86,4.5); EXPO=1.0
elif shot=='money':     # ten thousand twenties and four parachutes
    ONE=True; paper=mat('edge','#b9b392',.8,noise=.12,scale=30); bill=imgmat('bill','bill.png',.12); band=mat('band','#e9dcc0',.7,noise=0); wd=mat('floor2','#3a3a48',.35,noise=.10)
    box(0,.6,-.03,4,4,.05,wd,.01)
    def bundle(x,y,z,a):
        b0=set(sc.objects); box(0,0,.0075,.156,.066,.015,paper,.0015,2); quad([(-.078,-.033,.0152),(.078,-.033,.0152),(.078,.033,.0152),(-.078,.033,.0152)],bill); box(0,0,.0078,.022,.0668,.0162,band,.0008,2); par(list(set(sc.objects)-b0),(x,y,z),(0,0,a))
    for ix in range(4):
        for iy in range(5):
            H=[9,12,8,5][ix]-abs(iy-1)*2+random.choice((0,1))
            for k in range(max(1,H)): bundle(-.26+ix*.168+random.gauss(0,.0025),-.05+iy*.075+random.gauss(0,.002),k*.0163,random.gauss(0,.02))
    for x,y,a in ((-.12,-.17,.5),(.16,-.20,-.3),(.30,-.12,1.1)): bundle(x,y,0,a)
    ol,ol2=mat('canvas','#6d6a48',.85,noise=.10,scale=8),mat('strap','#c6b98a',.7,noise=.05)
    for i,(x,y,s_) in enumerate(((-.42,.78,1),(.02,.92,1.05),(.44,.80,.92),(.80,1.0,1))):
        o=box(x,y,.25*s_,.36*s_,.22,.48*s_,ol,.09,8,(-.16,0,.1*(i-1.5))); 
        for dx in (-.09,.09): box(x+dx*s_,y-.128,.25*s_,.035,.02,.47*s_,ol2,.008,3,(-.16,0,.1*(i-1.5)))
        box(x,y-.135,.27*s_,.34*s_,.018,.03,ol2,.006,3,(-.16,0,.1*(i-1.5)))
    skyramp(NIGHT,-.2,.5,.30); light('AREA',(1.1,1.3,.9),(0,.1,.1),30,'#ffb060',.3,.8); light('AREA',(-1.2,-.4,1.1),(0,.2,.1),11,'#6f94e6',.8); light('SPOT',(-.2,-.5,1.5),(0,.15,.1),26,'#ffd2a0',.55)
    aim((.02,-.74,.40),(.03,.20,.115),40,.84,6.5); EXPO=.9
elif shot=='sunsetjet':
    liner((0,0,0),(math.radians(-7),math.radians(-3),math.radians(-128)),s=1); cloudsea(7,-27,-90,90,-60,330,190,2,.10,'#e6b6a4'); skyramp(SUNSET,-.10,.46,.55); disc((34,420,16),17,(0,0,0),'#ffe2ae',10)
    light('SUN',(3.6,20,3.4),(0,0,0),6.5,'#ffb066',.02); light('SUN',(-6,-10,8),(0,0,0),1.1,'#7fa2ea',.3)
    aim((-3,-84,11),(-1,0,.5),46,84,30); EXPO=.72
elif shot=='nightjet':  # climbing out, stair open, two fighters behind
    liner((2.5,62,7),(0,math.radians(-3),math.radians(83)),True); fighter((-8.5,14,-1.5),(math.radians(9),math.radians(-2),math.radians(84)),1); fighter((6.4,6,-6.0),(math.radians(5),math.radians(-2),math.radians(86)),1)
    cloudsea(7,-32,-90,100,-20,330,150,4,.05); skyramp(NIGHT,-.08,.46,.55); bg(moon((62,420,78),27,(0,-40,0)))
    light('SUN',(4,20,7),(0,0,0),3.8,'#bcd2ee',.02); light('SUN',(-5,-12,6),(0,0,0),.55,'#ffae72',.3)
    aim((0,-42,2.5),(0,30,.5),44,60,40); EXPO=1.0
elif shot=='fall':      # above the clouds, looking along the drop
    ONE=True; o=cloudsea(7,-46,-110,110,-50,330,190,5,.05); skyramp(NIGHT,-.30,.46,.55); moon((40,420,52),36,(0,0,0)); light('SUN',(3,20,6),(0,0,0),4.0,'#bcd2ee',.02); light('SUN',(5,16,1.2),(0,0,0),1.6,'#ff9c5a',.03)
    aim((0,-30,0),(0,60,-9),30,90,60); EXPO=.95
elif shot=='forest':
    ONE=True; g=mat('gr','#1d2c2f',1,noise=.2,scale=.2); ms=[pine(mat('pn'+str(i),c,.95,noise=0),i) for i,c in enumerate(('#5a6f68','#465a58','#728479'))]
    H=lambda x,y:6*math.sin(x*.035+1)+5*math.sin(y*.045+x*.02)+.0016*max(0,y-40)**1.72+2*math.sin(x*.11)*math.cos(y*.09); n=70; v=[(-150+300*i/n,-30+330*j/n,H(-150+300*i/n,-30+330*j/n)) for j in range(n+1) for i in range(n+1)]; mesh(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],g)
    random.seed(8); P_=[]
    while len(P_)<1150:
        y=300*random.random()**1.25-12; x=random.uniform(-1,1)*(26+y*.42); P_.append((x,y,H(x,y)-.4,random.uniform(1.0,2.0)))
    trees(ms,P_); skyramp(NIGHT,-.05,.40,.6); moon((62,480,150),23,(0,0,20)); light('SUN',(12,5,9),(0,0,0),7,'#a9c6f0',.02); light('SUN',(-6,-9,6),(0,0,0),2.2,'#6f94e6',.4)
    aim((0,-34,44),(0,70,17),36,120,60); EXPO=1.05
elif shot=='river':     # February 1980, sunrise
    ONE=True; sand=mat('sand','#c79a72',.95,noise=.10,scale=2.2); n=90
    SH=lambda x,y:-.02-.075*max(0,y-3.0)+.018*math.sin(x*5+y*3)+.012*math.sin(x*11-y*7)+.05*math.sin(x*.9+1)*.4; v=[(-7+14*i/n,-2+9*j/n,SH(-7+14*i/n,-2+9*j/n)) for j in range(n+1) for i in range(n+1)]; mesh(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],sand)
    wm=mat('water','#2b4a70',.06,noise=0); t=wm.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=1; cn=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.8,3.4,1); ns=t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.6; ns.inputs['Detail'].default_value=4; bp_=t.nodes.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value=.22; t.links.new(cn.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],ns.inputs['Vector']); t.links.new(ns.outputs[0],bp_.inputs['Height']); t.links.new(bp_.outputs[0],b.inputs['Normal'])
    box(0,150,-.22,600,300,.02,wm,.001)
    for d,c,hh,sd in ((190,'#54668f',22,1),(150,'#3b4a70',12,5)):
        random.seed(sd); ph=[random.uniform(0,6) for _ in range(5)]; f=lambda x:hh*(.42+.22*math.sin(x*.02+ph[0])+.14*math.sin(x*.047+ph[1])+.05*math.sin(x*.13+ph[2])); xs=[-150+i*3 for i in range(101)]; mesh([(x,d,-1) for x in xs]+[(x,d+6,f(x)) for x in xs],[(i,i+1,102+i,101+i) for i in range(100)],mat('mt',c,1,noise=0),False)
    ms=[pine(mat('pn'+str(i),c,.95,noise=0),i) for i,c in enumerate(('#26343f','#1d2a38'))]; random.seed(2); trees(ms,[(random.uniform(-60,60),random.uniform(112,124),-.6,random.uniform(.55,1.25)) for _ in range(420)])
    paper=mat('edge','#a39a74',.9,noise=.12,scale=30); bill=imgmat('bill','bill.png',.05)
    for x,y,a,tl in ((-.36,.60,.35,.30),(-.18,.52,-.5,-.18),(-.27,.74,1.2,.22)):
        b0=set(sc.objects); box(0,0,.0125,.156,.066,.025,paper,.004,3); quad([(-.076,-.032,.0252),(.076,-.032,.0252),(.076,.032,.0252),(-.076,.032,.0252)],bill); box(0,0,.0128,.005,.069,.028,mat('rub','#7a3b2c',.7,noise=0),.001); par(list(set(sc.objects)-b0),(x,y,SH(x,y)-.004),(tl,.12,a),1.25)
    random.seed(5); 
    for i in range(26): 
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=random.uniform(.012,.05),location=((x:=random.uniform(-1.6,1.6)),(y:=random.uniform(.2,3.4)),SH(x,y))); o=add(bpy.context.object,mat('st'+str(i%3),('#8a7568','#6d6673','#a3866c')[i%3],.8)); o.scale=(1.3,1,.6)
    skyramp(SUNSET,-.05,.42,.6); disc((26,300,17),13,(0,0,0),'#ffe6bb',11); light('SUN',(1.6,20,3.0),(0,0,0),5.6,'#ffb066',.02); light('SUN',(-6,-8,8),(0,0,0),.7,'#7fa2ea',.4)
    aim((-.05,-1.25,.62),(.05,2.4,.52),32,2.6,5.6); EXPO=.75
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
