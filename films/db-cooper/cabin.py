def cabin_wall():
    # cabin wall (plane y=1) seen from the aisle; windows cut as real holes, clouds outside
    z0,z1=-.2,2.6; W=[-1.54,-.46,.62,1.70]
    def wall():
        wv,wf=[],[]; n=44
        for cx in W:
            hole=rrect(.42,.62,.18,10,cx,1.38); outer=[]
            for px,pz in hole:
                dx,dz=px-(cx),pz-1.38; k=min(.54/max(abs(dx),1e-6),(1.22 if dz>0 else 1.58)/max(abs(dz),1e-6)); outer.append((cx+dx*k,1.38+dz*k))
            b=len(wv); q=len(hole); wv+= [(x,1.0,z) for x,z in outer]+[(x,1.0,z) for x,z in hole]+[(x+ (x-cx)*-.10,1.13,z-(z-1.38)*.10) for x,z in hole]
            wf+=[(b+i,b+(i+1)%q,b+q+(i+1)%q,b+q+i) for i in range(q)]+[(b+q+i,b+q+(i+1)%q,b+2*q+(i+1)%q,b+2*q+i) for i in range(q)]
            tube([(x,.985,z) for x,z in rrect(.50,.70,.22,10,cx,1.38)],.018,MET,True)
        mesh(wv,wf,WALL,False)
    wall()
    for x in (-1.0,.08,1.16): box(x-.0,.995,1.3,.008,.01,2.6,MET,.003)
    box(0,.62,2.14,7,.72,.34,WALL,.12,8); box(0,.42,1.955,7,.05,.02,mat('strip',K['warm'],1,em=1.6 if look!='B' else .5,noise=0),.005)
    box(0,.94,.86,7,.10,.05,MET,.02); box(0,.80,2.62,7,.60,.70,WALL,.04); box(0,1.02,-.05,7,.10,.50,WALL,.01)

def tail_tunnel():
    # tail of the aircraft: ribs, floor, the open rear stair, and the drop
    ring=lambda y,w=2.5,hh=2.55,cz=1.12:[(x,y,z) for x,z in rrect(w,hh,.95,14,0,cz)]
    sh=loft([ring(-3.6),ring(2.0)],WALL)
    for i in range(7): tube(ring(-3.0+i*.82,2.44,2.49),.05,MET,True)
    tube(ring(2.02,2.42,2.47),.10,MET,True)
    box(0,-.8,-.055,1.72,5.6,.09,FLOOR,.02)
    glow=mat('glow',K['warm'] if look!='C' else K['key'],1,em=(5 if look!='B' else 1.2),noise=0)
    for s in (-1,1): 
        for i in range(8): box(s*.72,-3+i*.68,.005,.035,.34,.02,glow,.008)
    n=11
    for i in range(n): box(0,2.22+i*.30,-.16-i*.215,1.15,.31,.045,FLOOR if look!='B' else MET,.012); box(0,2.08+i*.30,-.125-i*.215,1.15,.02,.02,glow,.005)
    for s in (-1,1):
        tube([(s*.63,1.9,.92),(s*.63,2.2,.86),(s*.63,2.2+n*.30,.80-n*.215)],.026,MET); 
        for i in range(0,n,2): tube([(s*.63,2.22+i*.30,-.14-i*.215),(s*.63,2.22+i*.30,.83-i*.215)],.014,MET)
        box(s*.66,2.2+n*.15,-.26-n*.1075,.05,n*.37,.12,MET,.02,4,(-math.atan(.215/.30),0,0))
