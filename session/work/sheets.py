
from draw_lib import *
def selp(e):
    if e[1]=='IfcWall' and not e[0].startswith('Foundation'): return 'wall'
    if e[1] in('IfcWindow','IfcDoor'): return 'open'
    return None
FZ=5.2
R['f']=geo.cut('z',FZ,selp)
def tagname(n):
    for k in ('V8','V7','V6','V5','V3','V4','YD1','TV1'):
        if n.startswith(k): return k
RG=[(1,'ENTRANCE',572,345),(2,'WARDROBE',467,345),(3,'STORE',360,345),(4,'MULTI-MEDIA',738,345),(5,'OFFICE',966,345),(6,'BATHROOM',360,457),(7,'TECHNICAL',360,568),(8,'KITCHEN',360,718),(9,'DINING',572,718),(10,'ATRIUM',742,718),(11,'FIRE SHELF',742,600),(12,'LOUNGE',961,718)]
RF=[(1,'GALLERY',577,1294),(2,'BEDROOM',382,1294),(3,'BATHROOM',382,1462),(4,'BEDROOM',382,1560),(5,'BEDROOM',382,1722),(6,'HALL / AIR SPACE',771,1294)]
gx=lambda px:(px-272)/54.5; gy=lambda py:(888-py)/54.5
fx=lambda px:(px-222)/52-1.83; fy=lambda py:(1828-py)/52
def sec_marks(o):
    d=std.paper(4)
    for lab,y in (('A',3.0),('B',7.1)):
        for x,sg in ((-3.4,1),(19.0,-1)):
            a=P(x,y,o); b=P(x+sg*0.45,y,o)
            msp.add_line(a,b,dxfattribs={'layer':LY['cp']})
            msp.add_line(a,(a[0],a[1]+d*1.8),dxfattribs={'layer':LY['cp']})
            msp.add_lwpolyline([(a[0],a[1]+d*2.6),(a[0]-d*.45,a[1]+d*1.6),(a[0]+d*.45,a[1]+d*1.6)],close=True,dxfattribs={'layer':LY['cp']})
            text(lab,a[0],a[1]-d*0.9,3.5)
def plan(o,data,rooms,fxx,fyy,ground):
    W=union([i for i in data['wall'] if not i[0].startswith('Gabion')])
    outline(W,o,LY['wallcut']); fill(W,o,LY['poche'])
    for n,p,_ in data['wall']:
        if n.startswith('Gabion'): outline(p,o,LY['gab']); fill(p,o,LY['hatch'],'GRAVEL')
    for n,p,_ in data.get('open',[]):
        if p is None: continue
        outline(p,o,LY['door'] if n.startswith('YD') else LY['glaz'])
        b=p.bounds; cx=(b[0]+b[2])/2; cy=(b[1]+b[3])/2; horiz=(b[2]-b[0])>(b[3]-b[1])
        msp.add_line(P(b[0],cy,o),P(b[2],cy,o),dxfattribs={'layer':LY['glaz']}) if horiz else msp.add_line(P(cx,b[1],o),P(cx,b[3],o),dxfattribs={'layer':LY['glaz']})
        tg=tagname(n)
        if tg:
            if horiz: tx,ty=cx,(b[3]+0.8 if cy>5.85 else b[1]-0.8)
            else: tx,ty=(b[2]+0.8 if cx>7.75 else b[0]-0.8),cy
            text(tg,*P(tx,ty,o),3.0)
    if ground:
        for e in els:
            if e[1] in('IfcStairFlight','IfcFurniture'):
                V=np.array(e[3]); outline(box(V[:,0].min(),V[:,1].min(),V[:,0].max(),V[:,1].max()),o,LY['stair'] if e[1]=='IfcStairFlight' else LY['furn'])
        msp.add_line(P(10.5,7.07,o),P(6.8,7.07,o),dxfattribs={'layer':LY['sym']})
        msp.add_lwpolyline([P(6.4,7.07,o),P(6.85,7.25,o),P(6.85,6.89,o)],close=True,dxfattribs={'layer':LY['sym']})
        text('UP',*P(9.6,7.85,o),2.5)
        from shapely.geometry import MultiPoint
        pts=np.vstack([np.array(e[3])[:,:2] for e in els if e[1]=='IfcRoof' or e[0].startswith('Bay soffit')])
        outline(MultiPoint([tuple(q) for q in pts]).convex_hull,o,LY['hid'])
        text('ROOF / UPPER BAY ABOVE (HIDDEN)',*P(12.8,-0.9,o),2.5)
    else:
        text('EAST WING: SINGLE STOREY (ROOF ABOVE)',*P(12.8,3.0,o),2.5)
    for n,l,px,py in rooms:
        x,y=fxx(px),fyy(py); text(f'{n}',*P(x,y+0.22,o),3.5); text(l,*P(x,y-0.18,o),2.5)
    x0,x1=(-0.225 if ground else -1.83),15.74
    y0,y1=-0.225,11.925
    dimh(P(0,y1,o),P(6.75,y1,o),P(0,y1+1.0,o)[1]); dimh(P(6.75,y1,o),P(10.5,y1,o),P(0,y1+1.0,o)[1]); dimh(P(10.5,y1,o),P(15.5,y1,o),P(0,y1+1.0,o)[1])
    dimh(P(x0,y1,o),P(x1,y1,o),P(0,y1+1.9,o)[1])
    dimv(P(15.74,y0,o),P(15.74,5.74,o),P(16.6,0,o)[0]); dimv(P(15.74,5.74,o),P(15.74,y1,o),P(16.6,0,o)[0])
    dimv(P(15.74,y0,o),P(15.74,y1,o),P(17.6,0,o)[0])
def sheet_plan(idx,name,ttl,data,rooms,fxx,fyy,ground):
    o=(idx*80000.0,0.0); plan(o,data,rooms,fxx,fyy,ground)
    if ground: sec_marks(o)
    a=P(-3.0,13.6,o); north(a[0],a[1],135.0)
    s=P(-3.5,-4.2,o); scalebar(s[0],s[1])
    t=P(6.5,-5.6,o); title(ttl,'1:50',t[0],t[1])
    n=P(-5.5,-7.2,o); notes(n[0],n[1])
    return name,ttl,[P(-6.0,-8.8,o)[0],P(-6.0,-8.8,o)[1],P(21.0,15.2,o)[0],P(21.0,15.2,o)[1]]
def sec(o,data,ttl):
    G={}
    for g,l in data.items():
        if g in('ground',): continue
        G[g]=union(l)
    pat={'slab':('AR-CONC',None),'found':('AR-CONC',None),'wall':('ANSI31',None),'brick':('BRICK',None),'roof':('ANSI37',None),'gabion':('GRAVEL',None)}
    allb=[]
    for g,u in G.items():
        if u is None: continue
        if g=='open': outline(u,o,LY['glaz']); continue
        if g=='stair': outline(u,o,LY['stair']); continue
        lay=LY['slab'] if g in('slab','found') else (LY['roof'] if g=='roof' else (LY['gab'] if g=='gabion' else LY['wallcut']))
        outline(u,o,lay)
        try: fill(u,o,LY['hatch'],pat[g][0])
        except Exception: fill(u,o,LY['hatch'],'ANSI31')
        allb.append(u)
    for n,p,ml in data['ground']:
        if p is None: continue
        for q in polys(p):
            pts=sorted({(round(a[0],3),round(a[1],3)) for a in q.exterior.coords if a[1]>-0.6})
            if len(pts)>1: msp.add_lwpolyline([P(a,b,o) for a,b in pts],dxfattribs={'layer':LY['gnd']})
    U=unary_union(allb); b=U.bounds
    sr=P(b[2]+0.6,0,o)[0]
    for z,lab in ((0,'+0.000 (+81.65) GROUND FLOOR'),(B.F1,'+2.920 FIRST FLOOR'),(b[3],'+%.3f (+%.2f) ROOF HIGH POINT'%(b[3],81.65+b[3]))):
        p=P(b[2]+0.7,z,o); level(p[0],p[1],lab); text(lab,p[0]+std.paper(10),p[1]+std.paper(2.5),2.5,align='LEFT')
    dimv(P(b[0],0,o),P(b[0],B.F1,o),P(b[0]-1.2,0,o)[0]); dimv(P(b[0],B.F1,o),P(b[0],b[3],o),P(b[0]-1.2,0,o)[0])
    dimv(P(b[0],0,o),P(b[0],b[3],o),P(b[0]-2.3,0,o)[0])
    zb=-3.4
    for a,c in ((0,6.75),(6.75,10.5),(10.5,15.5)): dimh(P(a,-2.7,o),P(c,-2.7,o),P(0,zb,o)[1])
    dimh(P(b[0],-2.7,o),P(b[2],-2.7,o),P(0,zb-0.9,o)[1])
    t=P((b[0]+b[2])/2,zb-2.4,o); title(ttl,'1:50',t[0],t[1])
    return b
def sheet_sec(idx,name,ttl,data,y0label):
    o=(idx*80000.0,0.0); b=sec(o,data,ttl)
    n=P(b[0]-1.0,-8.4,o); notes(n[0],n[1])
    text(y0label,*P(b[0]+1.5,-3.0,o)[:2],2.5) if False else None
    return name,ttl,[P(b[0]-3.5,-10.0,o)[0],P(b[0]-3.5,-10.0,o)[1],P(b[2]+10.5,10.0,o)[0],P(b[2]+10.5,10.0,o)[1]]
def elev(o,key,ttl,uoff):
    dat=R['E'][key]; us=[];zs=[]
    for i,p in dat:
        b=p.bounds; us+= [b[0],b[2]]; zs+=[b[1],b[3]]
    u0,u1,zmax=min(us),max(us),max(zs)
    u1-=u0; u0=0.0
    dat=[(i,__import__('shapely.affinity',fromlist=['x']).translate(p,xoff=-min(us))) for i,p in dat]
    msp.add_line(P(u0-1.5,0,o),P(u1+1.5,0,o),dxfattribs={'layer':LY['gnd']})
    # draw far-to-near not needed: visible parts are disjoint
    for i,p in dat:
        e=els[i]; ck=e[5]; n=e[0]
        if n.startswith('PV'): lay=LY['pv']
        elif ck=='glass' : lay=LY['glaz']
        elif ck=='door': lay=LY['door']
        elif ck=='roof': lay=LY['roof']
        elif ck=='gabion': lay=LY['gab']
        else: lay=LY['vis']
        outline(p,o,lay)
        if ck=='blackwood': fill(p,o,LY['hatch'],'ANSI31',scale=std.pattern_scale('ANSI31')*1.6)
        elif ck=='brick':
            try: fill(p,o,LY['hatch'],'BRICK')
            except Exception: pass
        elif ck=='gabion': fill(p,o,LY['hatch'],'GRAVEL')
        elif ck=='glass':
            for q in polys(p.buffer(-0.07,join_style=2)): outline(q,o,LY['glaz'])
            tg=tagname(n)
            if tg and p.area>0.35:
                rp=p.representative_point(); text(tg,*P(rp.x,rp.y,o),3.0)
    for z,lab in ((0,'+0.000 (+81.65)'),(B.F1,'+2.920')):
        p=P(u1+1.9,z,o); level(p[0],p[1],lab); text(lab,p[0]+std.paper(10),p[1]+std.paper(2.5),2.5,align='LEFT')
    dimv(P(u0,0,o),P(u0,zmax,o),P(u0-1.3,0,o)[0]); dimh(P(u0,0,o),P(u1,0,o),P(0,-1.3,o)[1])
    t=P((u0+u1)/2,-2.9,o); title(ttl,'1:50',t[0],t[1])
    return u0,u1,zmax
def sheet_elev(idx,name,ttl,k1,t1,k2,t2):
    o=(idx*80000.0,0.0); a=elev((o[0],o[1]+12000.0),k1,t1,0)
    b=elev(o,k2,t2,0)
    ux1=max(a[1],b[1]); zm=a[2]
    n=P(-2.0,-5.2,o); notes(n[0],n[1])
    return name,ttl,[P(-4.0,-8.0,o)[0],P(-4.0,-8.0,o)[1],P(ux1+7.0,12.0+zm+1.6,o)[0],P(ux1+7.0,12.0+zm+1.6,o)[1]]

