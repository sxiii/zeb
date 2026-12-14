
import sys, math, pickle
sys.path.insert(0,'/work')
import numpy as np, trimesh, build
from shapely.geometry import Polygon, MultiLineString, LineString, MultiPolygon, box
from shapely.ops import unary_union, polygonize
from shapely.strtree import STRtree
els=build.els
SKIP_ELEV=('Terrain','Crawl','Foundation','Strip','Solar collector')
def tm(e):
    return trimesh.Trimesh(np.array(e[3]),np.array(e[4]),process=False)
def cut(axis,val,sel):
    out={}
    nrm=[0,0,1] if axis=='z' else [0,1,0]
    org=[0,0,val] if axis=='z' else [0,val,0]
    for i,e in enumerate(els):
        g=sel(e)
        if g is None: continue
        seg=trimesh.intersections.mesh_plane(tm(e),nrm,org)
        if len(seg)==0: continue
        s2=[((round(a[0],5),round(a[1] if axis=='z' else a[2],5)),(round(b[0],5),round(b[1] if axis=='z' else b[2],5))) for a,b in seg]
        s2=[s for s in s2 if s[0]!=s[1]]
        ml=unary_union(MultiLineString(s2))
        polys=list(polygonize(ml))
        out.setdefault(g,[]).append((e[0],unary_union(polys) if polys else None,ml))
    return out
def elevation(n,uf):
    faces=[]
    for i,e in enumerate(els):
        if e[0].startswith(SKIP_ELEV): continue
        V=np.array(e[3])
        for a,b,c in e[4]:
            P=V[[a,b,c]]
            nn=np.cross(P[1]-P[0],P[2]-P[0]); ln=np.linalg.norm(nn)
            if ln<1e-9: continue
            nn/=ln
            if nn[0]*n[0]+nn[1]*n[1] < 1e-4: continue
            uv=[(uf(p[0],p[1]),p[2]) for p in P]
            poly=Polygon(uv)
            if poly.area<1e-7: continue
            d=[p[0]*n[0]+p[1]*n[1] for p in P]
            M=np.array([[uv[k][0],uv[k][1],1] for k in range(3)])
            try: co=np.linalg.solve(M,np.array(d))
            except Exception: continue
            faces.append((i,poly,co))
    polys=[f[1] for f in faces]; tree=STRtree(polys); res=[]
    for k,(i,poly,co) in enumerate(faces):
        vis=poly
        for j in tree.query(poly):
            if j==k: continue
            i2,p2,c2=faces[j]
            if not vis.intersects(p2): continue
            it=vis.intersection(p2)
            if it.area<1e-7: continue
            pt=it.representative_point(); u,v=pt.x,pt.y
            d1=co[0]*u+co[1]*v+co[2]; d2=c2[0]*u+c2[1]*v+c2[2]
            if d2>d1+1e-4:
                vis=vis.difference(p2)
                if vis.is_empty: break
        if not vis.is_empty and vis.area>1e-7: res.append((i,vis))
    byel={}
    for i,v in res: byel.setdefault(i,[]).append(v)
    out=[]
    for i,l in byel.items():
        u=unary_union([g.buffer(2e-4,join_style=2) for g in l]).buffer(-2e-4,join_style=2).simplify(2e-4)
        out.append((i,u))
    return out

