import math, numpy as np, ifcopenshell, ifcopenshell.api as api
T19=math.tan(math.radians(19)); C19=math.cos(math.radians(19))
RT=0.65
def roof_top(x): return 8.3-T19*x
def roof_und(x): return roof_top(x)-RT/C19
L=15.5; W=11.7; XW=6.75; XE=10.5; YN=5.74; F1=2.92; t=0.45; FL=0.55
els=[]
COL={'blackwood':(.12,.11,.10),'greywood':(.56,.59,.54),'gabion':(.52,.52,.5),'firewood':(.72,.5,.28),'wall':(.93,.93,.9),'glass':(.55,.75,.85,.35),'roof':(.2,.21,.23),'slab':(.7,.7,.7),'brick':(.65,.32,.25),'timber':(.7,.5,.3),'ground':(.45,.55,.4),'pile':(.5,.5,.5),'stair':(.75,.6,.4),'pv':(.1,.15,.3),'collector':(.25,.4,.6),'door':(.45,.3,.2)}
EXT='blackwood'; GRY='greywood'
def add(name,cls,pt,V,F,col): els.append((name,cls,pt,[tuple(map(float,v)) for v in V],F,col))
def hexa(name,cls,pt,v,col):
    F=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
    add(name,cls,pt,v,F,col)
def box(name,cls,pt,x0,x1,y0,y1,z0,z1,col):
    hexa(name,cls,pt,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],col)
def prism(name,cls,pt,poly,axis,c0,c1,col):
    n=len(poly); V=[]
    for (u,z) in poly: V.append((u,c0,z) if axis=='x' else (c0,u,z))
    for (u,z) in poly: V.append((u,c1,z) if axis=='x' else (c1,u,z))
    F=[]
    for i in range(1,n-1): F+=[(0,i+1,i),(n,n+i,n+i+1)]
    for i in range(n):
        j=(i+1)%n; F+=[(i,j,n+j),(i,n+j,n+i)]
    add(name,cls,pt,V,F,col)
def wx(name,x0,x1,y,th,z0,top,col='wall',cls='IfcWall'):
    f=top if callable(top) else (lambda x,v=top:v)
    prism(name,cls,'SOLIDWALL' if cls=='IfcWall' else 'WINDOW',[(x0,z0),(x1,z0),(x1,f(x1)),(x0,f(x0))],'x',y-th/2,y+th/2,col)
def wy(name,y0,y1,x,th,z0,top,col='wall',cls='IfcWall'):
    f=top if callable(top) else (lambda y,v=top:v)
    prism(name,cls,'SOLIDWALL' if cls=='IfcWall' else 'WINDOW',[(y0,z0),(y1,z0),(y1,f(y1)),(y0,f(y0))],'y',x-th/2,x+th/2,col)
# ---------------- terrain (levels from Sec.jpg: floor +81.65, east terrain +81.20)
box('Terrain west','IfcGeographicElement','TERRAIN',-7,-0.3,-6,18,-1.0,-0.02,'ground')
box('Terrain south','IfcGeographicElement','TERRAIN',-0.3,15.1,-6,-0.3,-1.0,-0.02,'ground')
box('Terrain north','IfcGeographicElement','TERRAIN',-0.3,15.1,W+0.3,18,-1.0,-0.02,'ground')
prism('Terrain east (falls to +81.20)','IfcGeographicElement','TERRAIN',[(15.1,-1.0),(22,-1.0),(22,-0.45),(18.0,-0.45),(15.1,-0.02)],'x',-6,18,'ground')
box('Terrain atrium court','IfcGeographicElement','TERRAIN',XW,XE,-0.3,YN,-1.0,-0.02,'ground')
box('Crawl-space ground','IfcGeographicElement','TERRAIN',-0.3,15.4,-0.3,W+0.3,-2.75,-2.65,'ground')
# ---------------- floor + strip foundations (report p.15/17/26; extents ASSUMED, see notes)
for i,(a,b,c,d) in enumerate([(0,XW,0,W),(XW,XE,YN,W),(XE,15.1,0,W)]):
    box(f'Ground floor slab {i+1}','IfcSlab','FLOOR',a,b,c,d,-FL,0.0,'slab')
for k,px in enumerate([0.2,6.55,10.65,15.0],1):
    box(f'Foundation wall {k}','IfcWall','SOLIDWALL',px-.2,px+.2,0,W,-2.1,-FL,'pile')
    box(f'Strip footing {k}','IfcFooting','STRIP_FOOTING',px-.45,px+.45,0,W,-2.65,-2.1,'pile')
box('First floor slab','IfcSlab','FLOOR',0,6.4,0,W,F1-0.3,F1,'slab')
prism('Bay soffit','IfcSlab','ROOF',[(0,3.98),(-1.83,4.46),(-1.83,4.71),(0,4.23)],'x',0,W,'slab')
# ---------------- roof with rooflight opening (TV1 3600x550)
x0r,x1r=-0.48,16.05
def rpiece(nm,xa,xb,ya,yb):
    hexa(nm,'IfcRoof','SHED_ROOF',[(xa,ya,roof_und(xa)),(xb,ya,roof_und(xb)),(xb,yb,roof_und(xb)),(xa,yb,roof_und(xa)),(xa,ya,roof_top(xa)),(xb,ya,roof_top(xb)),(xb,yb,roof_top(xb)),(xa,yb,roof_top(xa))],'roof')
TVx0,TVx1,TVy0,TVy1=6.9,10.3,6.8,7.35
rpiece('Roof S',x0r,x1r,0,TVy0); rpiece('Roof N',x0r,x1r,TVy1,W)
rpiece('Roof mid W',x0r,TVx0,TVy0,TVy1); rpiece('Roof mid E',TVx1,x1r,TVy0,TVy1)
d=0.1
hexa('TV1 rooflight','IfcWindow','SKYLIGHT',[(TVx0,TVy0,roof_top(TVx0)-d),(TVx1,TVy0,roof_top(TVx1)-d),(TVx1,TVy1,roof_top(TVx1)-d),(TVx0,TVy1,roof_top(TVx0)-d),(TVx0,TVy0,roof_top(TVx0)),(TVx1,TVy0,roof_top(TVx1)),(TVx1,TVy1,roof_top(TVx1)),(TVx0,TVy1,roof_top(TVx0))],'glass')
# PV tiled over the roof (aerial photos: panels cover almost the whole roof; report: PV 150 m2, solar collectors 16 m2, roof 172 m2).
# Module grid pitch from the Plan1.jpg roof grid (0.985 x 1.67 m in plan, 7 rows), continued westwards across the roof.
# Excluded: TV1 rooflight and the solar-collector zone over the atrium (position approximate).
COLX=[12.1+k*0.985 for k in range(-12,4)]; ROWY=[0.1+j*1.67 for j in range(7)]
def ovl(a0,a1,b0,b1): return a0<b1 and b0<a1
PVA=0; npv=0
for xa in COLX:
  for j,ya in enumerate(ROWY):
    xb=xa+0.965; yb=ya+1.65
    if ovl(xa,xb,TVx0-0.05,TVx1+0.05) and ovl(ya,yb,TVy0-0.05,TVy1+0.05): continue
    if ovl(xa,xb,6.9,10.5) and ya>=8.3: continue          # collector zone
    npv+=1; PVA+=0.965/C19*1.65
    hexa(f'PV module {npv}','IfcSolarDevice','SOLARPANEL',[(xa,ya,roof_top(xa)),(xb,ya,roof_top(xb)),(xb,yb,roof_top(xb)),(xa,yb,roof_top(xa)),(xa,ya,roof_top(xa)+.05),(xb,ya,roof_top(xb)+.05),(xb,yb,roof_top(xb)+.05),(xa,yb,roof_top(xa)+.05)],'pv')
xa,xb,ya,yb=6.9,10.5,8.3,11.65
hexa('Solar collector zone 16 m2 (position approximate)','IfcSolarDevice','SOLARTHERMAL',[(xa,ya,roof_top(xa)),(xb,ya,roof_top(xb)),(xb,yb,roof_top(xb)),(xa,yb,roof_top(xa)),(xa,ya,roof_top(xa)+.05),(xb,ya,roof_top(xb)+.05),(xb,yb,roof_top(xb)+.05),(xa,yb,roof_top(xa)+.05)],'collector')
print('PV modules',npv,'PV area m2 (slope)',round(PVA,1))
# ---------------- west: gabion wall (Sec.jpg: 0.5 x 2.7 m), grey timber wall, V8 slit
gx0,gx1=-0.725,-0.225
box('Gabion wall S','IfcWall','SOLIDWALL',gx0,gx1,-3.0,1.25,0,2.7,'gabion')
box('Gabion wall slit sill','IfcWall','SOLIDWALL',gx0,gx1,1.25,4.25,0,1.0,'gabion')
box('Gabion wall slit head','IfcWall','SOLIDWALL',gx0,gx1,1.25,4.25,1.55,2.7,'gabion')
box('Gabion wall N','IfcWall','SOLIDWALL',gx0,gx1,4.25,W+1.2,0,2.7,'gabion')
wy('West wall a',0,1.25,0,t,0,3.98,GRY); wy('West wall b sill',1.25,4.25,0,t,0,1.0,GRY)
wy('West wall b head',1.25,4.25,0,t,1.55,3.98,GRY); wy('West wall c',4.25,W,0,t,0,3.98,GRY)
wy('V8 window',1.25,4.25,0,0.12,1.0,1.55,'glass','IfcWindow')
for nm,(c0,c1) in (('south',(0,t)),('north',(W-t,W))):
    prism(f'Bay end wall {nm}','IfcWall','SOLIDWALL',[(0,3.98),(-1.83,4.46),(-0.48,roof_und(-0.48)),(0,roof_und(0))],'x',c0,c1,EXT)
# tilted west bay (perpendicular to roof); V5 1140x3090 centres measured on Plan1.jpg
ux,uz=math.sin(math.radians(19)),math.cos(math.radians(19)); nx,nz=uz,-ux
bx,bz=-1.83,4.46; Ls=(8.47-4.46)/uz
def tilt(name,y0,y1,s0,s1,glass,d=0.45):
    A=(bx+ux*s0,bz+uz*s0); B=(bx+ux*s1,bz+uz*s1)
    V=[(A[0],y0,A[1]),(A[0],y1,A[1]),(B[0],y1,B[1]),(B[0],y0,B[1])]
    dd=0.12 if glass else d
    V2=[(p[0]+nx*dd,p[1],p[2]+nz*dd) for p in V]
    hexa(name,'IfcWindow' if glass else 'IfcWall','WINDOW' if glass else 'SOLIDWALL',V+V2,'glass' if glass else EXT)
cs=[2.93,5.75,7.24,9.42]; segs=[0]
for c in cs: segs+=[c-0.57,c+0.57]
segs.append(W)
for i in range(5): tilt(f'West bay wall {i+1}',segs[2*i],segs[2*i+1],0,Ls,False)
sA,sB=0.5,0.5+3.09
for i,c in enumerate(cs):
    tilt(f'West bay sill {i+1}',c-0.57,c+0.57,0,sA,False); tilt(f'West bay head {i+1}',c-0.57,c+0.57,sB,Ls,False)
    tilt(f'V5 window {i+1}',c-0.57,c+0.57,sA,sB,True)
# ---------------- east wing: wall tilted 19deg, centreline through (L,1.2) (Sec.jpg)
def xe(z): return L+(z-1.2)*T19
def east_piece(name,y0,y1,z0,z1,th,col,cls='IfcWall'):
    hw=th/2/C19
    def ztop(sg):
        z=2.5
        for _ in range(40): z=roof_und(xe(z)+sg*hw)
        return z
    zo,zi=(ztop(1),ztop(-1)) if z1 is None else (z1,z1)
    prism(name,cls,'SOLIDWALL' if cls=='IfcWall' else 'WINDOW',[(xe(z0)-hw,z0),(xe(z0)+hw,z0),(xe(zo)+hw,zo),(xe(zi)-hw,zi)],'x',y0,y1,col)
def east_poly(name,y0,y1,col,cls='IfcWall'):
    z=2.5
    for _ in range(40): z=roof_und(xe(z))
    prism(name,cls,'SOLIDWALL' if cls=='IfcWall' else 'WINDOW',[(XE,0),(xe(0),0),(xe(z),z),(XE,roof_und(XE))],'x',y0,y1,col)
east_piece('East wall S',0,0.5,0,None,t,EXT)
east_piece('East glazing lounge (not in A1.4)',0.5,6.4,0,None,0.15,'glass','IfcWindow')
east_piece('East wall mid',6.4,6.5,0,None,t,EXT)
east_piece('East wall office sill',6.5,9.488,0,0.8,t,EXT); east_piece('East wall office head',6.5,9.488,2.14,None,t,EXT)
east_piece('V6 window',6.5,9.488,0.8,2.14,0.12,'glass','IfcWindow')
east_piece('East wall N',9.488,W,0,None,t,EXT)
east_poly('South wall (east wing)',-t/2,t/2,EXT)
east_poly('North wall (east)',W-t/2,W+t/2,EXT)
# ---------------- south (SW) / north (NE) walls
wx('South wall a',0,5.2,0,t,0,roof_und,GRY); wx('South wall V7 head',5.2,6.54,0,t,2.088,roof_und,GRY); wx('South wall b',6.54,XW,0,t,0,roof_und,GRY)
wx('V7 window',5.2,6.54,0,0.12,0,2.088,'glass','IfcWindow')
wx('North wall a',0,5.2,W,t,0,roof_und,GRY); wx('YD1 head',5.2,6.505,W,t,2.09,roof_und,GRY)
box('YD1 entrance door','IfcDoor','DOOR',5.2,6.505,W-0.06,W+0.06,0,2.09,'door')
wx('North wall b',6.505,7.51,W,t,0,roof_und,GRY); wx('V3 head',7.51,XE,W,t,2.088,roof_und,GRY)
wx('V3 window',7.51,XE,W,0.12,0,2.088,'glass','IfcWindow')
# ---------------- atrium
for nm,xx in (('west',XW),('east',XE)):
    wy(f'V4 atrium {nm}',0.15,4.65,xx,0.12,0,2.59,'glass','IfcWindow')
    wy(f'Atrium {nm} wall above V4',0.15,4.65,xx,t,2.59,roof_und(xx),'firewood' if nm=='east' else GRY)
    wy(f'Atrium {nm} wall rest',4.65,YN,xx,t,0,roof_und(xx),GRY)
wx('Atrium brick wall',XW,XE,YN+0.3,0.4,0,roof_und,'brick')
# ---------------- ground floor partitions (Plan.jpg / fig 2.3, 54.5 px/m)
gx=lambda q:(q-272)/54.5; gy=lambda q:(888-q)/54.5
h=2.62; p=0.12
for nm,a_,c_ in [('Wardrobe/store wall',430,(275,325)),('Entrance W wall a',510,(275,325)),('Entrance W wall b',510,(375,420)),('Bath E wall',510,(480,535)),('Office wall',937,(275,525))]:
    wy(nm,gy(c_[1]),gy(c_[0]),gx(a_),p,0,h)
for nm,xa,xb,ypx in [('Store/wardrobe wall',290,510,378),('Bath N wall',290,510,420),('Bath S wall',290,500,540),('Technical room S wall',290,500,598),('Office S wall',937,1095,538)]:
    wx(nm,gx(xa),gx(xb),gy(ypx),p,0,h)
box('Kitchen island','IfcFurniture',None,gx(400),gx(452),gy(820),gy(658),0,0.92,'timber')
# ---------------- first floor partitions (Plan1.jpg: walls measured at y=3.6, 6.5, 8.68 m)
fx=lambda q:(q-222)/52-1.83; fy=lambda q:(1828-q)/52
for a_,b_ in [(1232,1312),(1362,1450),(1500,1560),(1610,1640)]:
    wy('Bedroom partition',fy(b_),fy(a_),fx(525),p,F1,roof_und(fx(525)))
for yy in (3.6,6.5,8.68):
    wx('Bedroom partition',fx(305),fx(525),yy,p,F1,roof_und)
# ---------------- stair
n=16; rh=F1/n; run=(10.7-6.4)/(n-1)
for i in range(n-1):
    xs=10.7-i*run
    box(f'Stair step {i+1}','IfcStairFlight',None,xs-run,xs,6.65,7.5,0.0,rh*(i+1),'stair')

# ================= IFC
def orient(V,F):
    P=np.array(V); vol=sum(np.dot(P[f[0]],np.cross(P[f[1]],P[f[2]])) for f in F)
    return [(f[0],f[2],f[1]) for f in F] if vol<0 else F
els=[(n_,c,p_,V,orient(V,F),col) for (n_,c,p_,V,F,col) in els]
if __name__=='__main__':
    m=ifcopenshell.file(schema='IFC4')
    proj=api.run('root.create_entity',m,ifc_class='IfcProject',name='ZEB Pilot House Larvik (reconstructed from report 33-2017 + Snohetta drawings)')
    api.run('unit.assign_unit',m)
    ctx=api.run('context.add_context',m,context_type='Model')
    body=api.run('context.add_context',m,context_type='Model',context_identifier='Body',target_view='MODEL_VIEW',parent=ctx)
    site=api.run('root.create_entity',m,ifc_class='IfcSite',name='Larvik'); site.RefElevation=81.65
    bld=api.run('root.create_entity',m,ifc_class='IfcBuilding',name='ZEB Pilot House'); bld.ElevationOfRefHeight=81.65
    s0=api.run('root.create_entity',m,ifc_class='IfcBuildingStorey',name='Ground floor (+81.65)'); s0.Elevation=0.0
    s1=api.run('root.create_entity',m,ifc_class='IfcBuildingStorey',name='First floor'); s1.Elevation=F1
    sp=api.run('root.create_entity',m,ifc_class='IfcBuildingStorey',name='Site / foundations'); sp.Elevation=-2.65
    api.run('aggregate.assign_object',m,products=[site],relating_object=proj)
    api.run('aggregate.assign_object',m,products=[bld],relating_object=site)
    api.run('aggregate.assign_object',m,products=[s0,s1,sp],relating_object=bld)
    ctx.TrueNorth=m.createIfcDirection((-0.7071,0.7071))
    styles={}
    for k,c in COL.items():
        st=api.run('style.add_style',m,name=k)
        api.run('style.add_surface_style',m,style=st,ifc_class='IfcSurfaceStyleRendering',attributes={'SurfaceColour':{'Name':k,'Red':c[0],'Green':c[1],'Blue':c[2]},'Transparency':(1-c[3]) if len(c)>3 else 0.0,'ReflectanceMethod':'NOTDEFINED'})
        styles[k]=st
    SCH={'V3':(2988,2088,'NE (nordøst)','Figure A1.4'),'V5':(1140,3090,'NW (nordvest), x4; y positions from Plan1.jpg','Figure A1.4'),'V7':(1340,2088,'SW (sørvest)','Figure A1.4'),'V6':(2988,1340,'SE (sørøst); sill assumed','Figure A1.4'),'V8':(3000,550,'NW (nordvest); sill assumed','Figure A1.4'),'V4':(4500,2590,'Atrium, x2 (mirrored)','Figure A1.4'),'TV1':(3600,550,'Roof 19 deg over stair; position approximate','Figure A1.4'),'YD1':(1305,2090,'NE (nordøst)','Figure A1.4')}
    for (name,cls,pt,V,F,col) in els:
        z=sum(v[2] for v in V)/len(V)
        e=api.run('root.create_entity',m,ifc_class=cls,name=name)
        if pt:
            try: e.PredefinedType=pt
            except Exception: pass
        fs=m.createIfcTriangulatedFaceSet(m.createIfcCartesianPointList3D([list(v) for v in V]),None,None,[[a+1 for a in f] for f in F],None)
        rep=m.createIfcShapeRepresentation(body,'Body','Tessellation',[fs])
        api.run('geometry.assign_representation',m,product=e,representation=rep)
        api.run('style.assign_representation_styles',m,shape_representation=rep,styles=[styles[col]])
        if name.startswith(('Strip','Foundation','Terrain','Crawl')): st_=sp
        elif z>F1+0.5 and name.startswith(('Bedroom','First','West bay','V5','Bay')): st_=s1
        else: st_=s0
        api.run('spatial.assign_container',m,products=[e],relating_structure=st_)
        k=name.split(' ')[0]
        if k in SCH and cls in ('IfcWindow','IfcDoor'):
            w,hh,f,src=SCH[k]
            ps=api.run('pset.add_pset',m,product=e,name='ZEB_Schedule')
            api.run('pset.edit_pset',m,pset=ps,properties={'Mark':k,'Width_mm':w,'Height_mm':hh,'Facade':f,'Source':src})
    m.write('/out/ZEB_Pilot_House_Larvik.ifc')
    import trimesh
    sc=trimesh.Scene()
    for (name,cls,pt,V,F,col) in els:
        c=COL[col]; rgba=[int(255*x) for x in c]+([255] if len(c)==3 else [])
        mesh=trimesh.Trimesh(np.array(V),np.array(F),process=False); mesh.visual.face_colors=rgba; sc.add_geometry(mesh,node_name=name)
    sc.export('/out/ZEB_Pilot_House_Larvik.glb')
    print(len(els))
