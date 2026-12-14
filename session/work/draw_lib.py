
import sys, math, pickle
sys.path.insert(0,'/work')
import ezdxf, numpy as np
from ezdxf import const
from shapely.geometry import Polygon, MultiPolygon, box, LineString
from shapely.ops import unary_union
from nomic_cad import cad_sheets, drafting
import geo
R=pickle.load(open('/work/geo.pkl','rb'))
B=geo.build; els=geo.els
doc=ezdxf.new('R2018'); SCALE='1:50'
std=drafting.setup(doc,units='mm',scale=SCALE)
msp=doc.modelspace()
LY=dict(
 wallcut=std.layer('A-WALL','cut'), poche=std.layer('A-WALL-PCH','cut'), glaz=std.layer('A-GLAZ','medium'), door=std.layer('A-DOOR','medium'),
 stair=std.layer('A-STRS','thin'), furn=std.layer('A-FURN','fine'), hid=std.layer('A-ROOF-HID','hidden'), vis=std.layer('A-WALL-ELEV','medium'),
 roof=std.layer('A-ROOF','medium'), pv=std.layer('E-PV','fine'), gab=std.layer('A-GABION','medium'), hatch=std.layer('A-PATT','hatch'),
 dim=std.layer('A-ANNO-DIMS','dimension'), txt=std.layer('A-ANNO-TEXT','text'), sym=std.layer('A-ANNO-SYMB','thin'), cp=std.layer('A-ANNO-SECT','cutting_plane'),
 slab=std.layer('S-SLAB','cut'), fnd=std.layer('S-FNDN','cut'), gnd=std.layer('C-TOPO','visible'), cen=std.layer('A-ANNO-CNTR','center'))
K=1000.0
def P(u,v,o): return (o[0]+u*K,o[1]+v*K)
def ring(c,o): return [P(x,y,o) for x,y in c]
def polys(g):
    if g is None or g.is_empty: return []
    if isinstance(g,Polygon): return [g]
    return [p for p in getattr(g,'geoms',[]) if isinstance(p,Polygon)]
def outline(poly,o,layer):
    for p in polys(poly):
        p=p.simplify(0.004)
        if p.is_empty or not isinstance(p,Polygon): continue
        msp.add_lwpolyline(ring(list(p.exterior.coords)[:-1],o),close=True,dxfattribs={'layer':layer})
        for i in p.interiors: msp.add_lwpolyline(ring(list(i.coords)[:-1],o),close=True,dxfattribs={'layer':layer})
def fill(poly,o,layer,pat=None,scale=None,angle=0):
    for p in polys(poly):
        if p.area<2e-3: continue
        h=msp.add_hatch(color=256,dxfattribs={'layer':layer})
        if pat is None: h.set_solid_fill(color=256)
        else: h.set_pattern_fill(pat,color=256,scale=scale or std.pattern_scale(pat),angle=angle)
        h.paths.add_polyline_path(ring(list(p.exterior.coords)[:-1],o),is_closed=True)
        for i in p.interiors: h.paths.add_polyline_path(ring(list(i.coords)[:-1],o),is_closed=True)
def text(s,x,y,h=2.5,align='MIDDLE_CENTER',layer=None,rot=0):
    t=msp.add_text(s,height=std.text_height(h),rotation=rot,dxfattribs={'layer':layer or LY['txt']}); t.set_placement((x,y),align=getattr(ezdxf.enums.TextEntityAlignment,align)); return t
def dimh(p1,p2,y,txt=None): msp.add_linear_dim(base=(p1[0],y),p1=p1,p2=p2,angle=0,dimstyle=std.dimstyle,text=txt or '<>',dxfattribs={'layer':LY['dim']}).render()
def dimv(p1,p2,x,txt=None): msp.add_linear_dim(base=(x,p1[1]),p1=p1,p2=p2,angle=90,dimstyle=std.dimstyle,text=txt or '<>',dxfattribs={'layer':LY['dim']}).render()
def title(s,sc,x,y):
    text(s,x,y,5,layer=LY['txt']); text(sc,x,y-std.paper(7),3.5)
def union(items): 
    g=[p for _,p,_ in items if p is not None]; return unary_union(g) if g else None
def level(x,y,label,right=True):
    s=std.paper(2.5); sg=1 if right else -1
    msp.add_lwpolyline([(x,y),(x+s,y+s),(x-s,y+s),(x,y)],dxfattribs={'layer':LY['sym']})
    msp.add_line((x-s*(1 if right else 1)*3.5,y+s),(x+s*3.5,y+s),dxfattribs={'layer':LY['sym']})
def north(x,y,o_ang_deg):
    r=std.paper(9); a=math.radians(o_ang_deg)
    msp.add_circle((x,y),r,dxfattribs={'layer':LY['sym']})
    tip=(x+r*1.5*math.cos(a),y+r*1.5*math.sin(a)); tail=(x-r*math.cos(a),y-r*math.sin(a))
    msp.add_line(tail,tip,dxfattribs={'layer':LY['sym']})
    ln=r*.4; pa=a+math.pi/2
    msp.add_lwpolyline([tip,(x+r*0.5*math.cos(a)+ln*math.cos(pa)*0.5,y+r*0.5*math.sin(a)+ln*math.sin(pa)*0.5),(x+r*0.5*math.cos(a)-ln*math.cos(pa)*0.5,y+r*0.5*math.sin(a)-ln*math.sin(pa)*0.5)],close=True,dxfattribs={'layer':LY['sym']})
    text('N',tip[0]+r*0.5*math.cos(a),tip[1]+r*0.5*math.sin(a)+std.paper(2),3.5)
def scalebar(x,y):
    for k in range(5):
        msp.add_lwpolyline([(x+k*1000,y),(x+k*1000+1000,y),(x+k*1000+1000,y+std.paper(2)),(x+k*1000,y+std.paper(2))],close=True,dxfattribs={'layer':LY['sym']})
        if k%2==0: 
            h=msp.add_hatch(color=256,dxfattribs={'layer':LY['hatch']}); h.set_solid_fill(color=256); h.paths.add_polyline_path([(x+k*1000,y),(x+k*1000+1000,y),(x+k*1000+1000,y+std.paper(2)),(x+k*1000,y+std.paper(2))],is_closed=True)
    for k in (0,1,3,5): text(str(k)+(' m' if k==5 else ''),x+k*1000,y-std.paper(3),2.5)
NOTES=['NOTES','1. RECONSTRUCTED FROM ZEB PROJECT REPORT NO. 33-2017 (FIGS. 2.3-2.5, TABLE 2.1, FIG. A1.4) - NOT SURVEYED; DIMENSIONS +/-0.2-0.3 M.',
 '2. LEVELS: GROUND FLOOR = +81.65 M (FINISHED FLOOR 0.000). WINDOW TAGS PER REPORT FIG. A1.4; V1, V2 NOT PLACED (LOCATION TBC).',
 '3. PARTITIONS, STAIR AND FOUNDATION EXTENTS ARE APPROXIMATE. DATA REQUIRED: CLIENT, PROJECT NO., SURVEYED DIMENSIONS.']
def notes(x,y):
    for i,s in enumerate(NOTES):
        text(s,x,y-i*std.paper(5.5),2.5 if i else 3.5,align='LEFT')
FIELDS=lambda t,n,sc:{'PROJECT':'ZEB PILOT HOUSE','CLIENT':'TBC','PROJECT_NO':'TBC','PROJECT_ADDRESS':'LARVIK, NORWAY','SHEET_TITLE':t,'SHEET_NO':n,'SCALE':sc,'DATE':'2026-12-14','DRAWN':'NOMIC ASSISTANT','STATUS':'NOT FOR','STATUS_2':'CONSTRUCTION'}
def finish(name,ttl,sc,bbox):
    x0,y0,x1,y1=bbox
    sheet=cad_sheets.seed_sheet(doc,name,size='ISO A1',scale=std.viewport_scale,view_center=((x0+x1)/2,(y0+y1)/2),fields=FIELDS(ttl,name,sc))
    return sheet

