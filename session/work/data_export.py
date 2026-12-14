
import sys, json, csv, math
sys.path.insert(0,'/work')
import numpy as np, trimesh, build
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
els=build.els
def cat(e):
    n,c,p,V,F,col=e
    if n.startswith('PV'): return 'PV module'
    if n.startswith('Solar collector'): return 'Solar collector zone'
    if n.startswith('Terrain') or n.startswith('Crawl'): return 'Terrain'
    if c=='IfcWall': return 'Wall - foundation' if n.startswith('Foundation') else ('Wall - gabion' if col=='gabion' else 'Wall')
    return {'IfcWindow':'Window / glazing','IfcDoor':'Door','IfcSlab':'Slab','IfcRoof':'Roof','IfcFooting':'Footing','IfcStairFlight':'Stair step','IfcFurniture':'Furniture'}.get(c,c)
rows=[]
for i,e in enumerate(els):
    n,c,p,V,F,col=e
    V=np.array(V); m=trimesh.Trimesh(V,np.array(F),process=False)
    fn=m.face_normals; fa=m.area_faces
    top=float(fa[fn[:,2]>0.3].sum())
    mn=V.min(0); mx=V.max(0)
    rows.append(dict(id=i+1,name=n,ifc=c,ptype=p or '',category=cat(e),material_key=col,
        volume=round(abs(float(m.volume)),3),top_area=round(top,2),
        dx=round(float(mx[0]-mn[0]),3),dy=round(float(mx[1]-mn[1]),3),dz=round(float(mx[2]-mn[2]),3),
        zmin=round(float(mn[2]),3),zmax=round(float(mx[2]),3),tris=len(F)))
WIN=[ # mark,desc,w,h,qty,facade,placed,sill,source
('V3','Window',2988,2088,1,'NE','Yes','by model','Report Fig. A1.4 (p.72)'),
('V5','Window (tilted upper bay)',1140,3090,4,'NW','Yes','by model','Report Fig. A1.4 (p.72)'),
('V7','Window',1340,2088,1,'SW','Yes','by model','Report Fig. A1.4 (p.72)'),
('V6','Window',2988,1340,1,'SE','Yes','0.80 m ASSUMED','Report Fig. A1.4; sill assumed'),
('V8','Window (slit in gabion wall)',3000,550,1,'NW','Yes','1.00 m ASSUMED','Report Fig. A1.4; sill assumed'),
('V4','Window (atrium)',4500,2590,2,'Atrium W/E','Yes','0.00','Report Fig. A1.4 (p.72)'),
('TV1','Roof light',3600,550,1,'Roof','Yes','n/a','Report Fig. A1.4 (p.72)'),
('YD1','Entrance door',1305,2090,1,'NE','Yes','0.00','Report Fig. A1.4 (p.72)'),
('V1','Escape window (19 deg rotated)',614,2058,2,'TBC','NO - location TBC','TBC','Report Fig. A1.4; not placed'),
('V2','Window',1200,1350,1,'SE','NO - location TBC','TBC','Report Fig. A1.4; not placed'),
]
ASSUME=[
'Model reconstructed from the ZEB Project report no. 33-2017 (figures, tables) and supplied photos; the building was NOT surveyed. Dimensions are +/-0.2-0.3 m.',
'Plan/section geometry scaled from report figures 2.3-2.5; key dimensions from Table 2.1; window/door sizes from Fig. A1.4; wall 0.45 m, floor 0.55 m, roof 0.65 m thick (Table 2.2).',
'Coordinate system: origin = SW corner of ground floor of west block, x towards SE, y towards NE, z up; z=0 is ground floor = +81.65 m. True north is rotated 45 deg (towards plan up-left).',
'Roof plane 19 deg; east wall and west upper bay walls tilted 19 deg (from drawings/photos).',
'PV: 92 modules of 0.965 x 1.65 m (plan) tiled over the roof, approx. 154.9 m2 on slope (report: 150 m2). Solar collectors (report 16 m2) shown as one approximate zone.',
'Sills of V6 (0.80 m) and V8 (1.00 m) assumed. Lounge glazing on the SE/E walls is not in the window schedule - sized from the plan (TBC).',
'Windows V1 (2 no.) and V2 (1 no.) are in the schedule but their location is unknown - not placed in the model.',
'Interior partitions, stair (16 risers), kitchen island and foundation extents (strip footings at x=0.2, 6.55, 10.65, 15.0 m) are approximate; the report section shows a slab only.',
'Not modelled: carport, stores, pool, garden/site elements and finishes; terrain is a simplified surface falling to -0.45 m on the east side.',
'Wall openings are not cut: walls are split into pieces around windows/doors (solid-body model).',
'Areas/volumes are mesh-derived and overlapping solids are not merged; do not use for cost or code purposes without verification.',
'DATA REQUIRED: client, project number, surveyed dimensions, manufacturer/model/U-values of windows, door swing and hardware, wall/roof build-ups. Marks V1-V8, YD1, TV1 are from the report; element IDs in the Elements sheet are assigned by Nomic Assistant - CONFIRM.']
# --- XLSX
wb=Workbook(); thin=Side(style='thin',color='BBBBBB'); bd=Border(left=thin,right=thin,top=thin,bottom=thin)
HF=Font(bold=True,color='FFFFFF'); HFILL=PatternFill('solid',fgColor='1F3A5F')
def hdr(ws,row,cols):
    for j,c in enumerate(cols,1):
        x=ws.cell(row=row,column=j,value=c); x.font=HF; x.fill=HFILL; x.alignment=Alignment(wrap_text=True,vertical='center'); x.border=bd
def widths(ws,w):
    for i,v in enumerate(w,1): ws.column_dimensions[get_column_letter(i)].width=v
ws=wb.active; ws.title='Windows & Doors'
ws['A1']='ZEB Pilot House, Larvik - window and door schedule (reconstructed, NOT surveyed)'; ws['A1'].font=Font(bold=True,size=13)
ws['A2']='Source: ZEB Project report 33-2017, Fig. A1.4. Sizes in mm. Items marked ASSUMED/TBC are not given in the source. Nomic Assistant, 2026-12-14.'
hdr(ws,4,['Mark','Description','Width mm','Height mm','Qty','Facade','Placed in model','Sill height','Unit area m2','Total area m2','Source / note'])
r0=5
for k,w in enumerate(WIN):
    r=r0+k
    for j,v in enumerate([w[0],w[1],w[2],w[3],w[4],w[5],w[6],w[7]],1): ws.cell(row=r,column=j,value=v)
    ws.cell(row=r,column=9,value=f'=C{r}*D{r}/1000000'); ws.cell(row=r,column=10,value=f'=I{r}*E{r}'); ws.cell(row=r,column=11,value=w[8])
    for j in range(1,12): ws.cell(row=r,column=j).border=bd
    ws.cell(row=r,column=9).number_format='0.00'; ws.cell(row=r,column=10).number_format='0.00'
rl=r0+len(WIN)-1; rt=rl+1
ws.cell(row=rt,column=1,value='Total (schedule, incl. not-placed V1/V2)').font=Font(bold=True)
ws.cell(row=rt,column=5,value=f'=SUM(E{r0}:E{rl})'); ws.cell(row=rt,column=10,value=f'=SUM(J{r0}:J{rl})'); ws.cell(row=rt,column=10).number_format='0.00'
ws.cell(row=rt+1,column=1,value='Note: lounge glazing (SE/E wall) is not in the schedule; modelled from the plan - size TBC.')
widths(ws,[8,30,11,11,6,12,20,16,12,13,40]); ws.freeze_panes='A5'
we=wb.create_sheet('Elements')
cols=['ID (assigned - CONFIRM)','Name','IFC class','Predefined type','Category','Material key','Volume m3','Top-facing area m2','Size X m','Size Y m','Size Z m','Z min m','Z max m','Triangles']
hdr(we,1,cols)
for k,r in enumerate(rows):
    vals=[r['id'],r['name'],r['ifc'],r['ptype'],r['category'],r['material_key'],r['volume'],r['top_area'],r['dx'],r['dy'],r['dz'],r['zmin'],r['zmax'],r['tris']]
    for j,v in enumerate(vals,1): we.cell(row=k+2,column=j,value=v)
last=len(rows)+1; widths(we,[12,40,18,16,22,14,11,14,9,9,9,9,9,9]); we.freeze_panes='A2'; we.auto_filter.ref=f'A1:N{last}'
wsu=wb.create_sheet('Summary')
wsu['A1']='Quantity summary by category (mesh-derived; overlapping solids not merged)'; wsu['A1'].font=Font(bold=True,size=13)
hdr(wsu,3,['Category','Count','Volume m3','Top-facing area m2','Comment'])
cats=['Wall','Wall - gabion','Wall - foundation','Slab','Roof','PV module','Solar collector zone','Window / glazing','Door','Footing','Stair step','Furniture','Terrain']
com={'Slab':'Top-facing area = plan area of slabs (ground slabs + first floor + bay soffit)','Roof':'Top-facing area = roof area on slope (report: 172 m2)','PV module':'Report: PV area 150 m2','Solar collector zone':'Report: 16 m2 (position approximate)','Window / glazing':'Count of glazing pieces (not schedule quantities)','Terrain':'Simplified surface','Wall':'Wall pieces around openings; volume of solid pieces'}
for k,c in enumerate(cats):
    r=4+k; wsu.cell(row=r,column=1,value=c)
    wsu.cell(row=r,column=2,value=f'=COUNTIF(Elements!$E$2:$E${last},A{r})')
    wsu.cell(row=r,column=3,value=f'=SUMIF(Elements!$E$2:$E${last},A{r},Elements!$G$2:$G${last})')
    wsu.cell(row=r,column=4,value=f'=SUMIF(Elements!$E$2:$E${last},A{r},Elements!$H$2:$H${last})')
    wsu.cell(row=r,column=5,value=com.get(c,''))
    wsu.cell(row=r,column=3).number_format='0.0'; wsu.cell(row=r,column=4).number_format='0.0'
    for j in range(1,6): wsu.cell(row=r,column=j).border=bd
rr=4+len(cats)+1
wsu.cell(row=rr,column=1,value='Model vs report (reference values)').font=Font(bold=True)
hdr(wsu,rr+1,['Item','Model','Report','Difference','Source'])
cmp=[('PV area on slope m2',f'=D{4+cats.index("PV module")}',150,'Report: PV area 150 m2'),('Roof area m2',f'=D{4+cats.index("Roof")}',172,'Report: roof 172 m2 (model includes overhangs)'),('Schedule glazing m2',"='Windows & Doors'!J%d"%rt,59,'Report: glazed area 59 m2 (schedule excludes lounge glazing)'),('Overall length m',build.L,15.5,'Table 2.1'),('Overall width m',build.W,11.7,'Table 2.1')]
for k,(a,b,c,s) in enumerate(cmp):
    r=rr+2+k; wsu.cell(row=r,column=1,value=a); wsu.cell(row=r,column=2,value=b); wsu.cell(row=r,column=3,value=c); wsu.cell(row=r,column=4,value=f'=B{r}-C{r}'); wsu.cell(row=r,column=5,value=s)
    for j in (2,3,4): wsu.cell(row=r,column=j).number_format='0.0'
    for j in range(1,6): wsu.cell(row=r,column=j).border=bd
widths(wsu,[30,12,14,18,70])
wl=wb.create_sheet('Levels')
hdr(wl,1,['Level','Height above ground floor m','Absolute level m','Note'])
for k,(a,b,c) in enumerate([('Ground floor',0.0,'Datum +81.65 m (site reference elevation)'),('First floor',build.F1,'Slab top, x 0-6.4 m'),('Foundation slab underside',-0.55,'Floor thickness 0.55 m'),('Strip footing base',-2.65,'ASSUMED extent'),('Roof high point (west edge)',8.47,'From model'),('Terrain east',-0.45,'Falls to +81.20')]):
    wl.cell(row=k+2,column=1,value=a); wl.cell(row=k+2,column=2,value=b); wl.cell(row=k+2,column=3,value=f'=81.65+B{k+2}'); wl.cell(row=k+2,column=4,value=c)
widths(wl,[30,26,18,50])
wa=wb.create_sheet('Assumptions')
hdr(wa,1,['#','Assumption / open item'])
for k,a in enumerate(ASSUME):
    wa.cell(row=k+2,column=1,value=k+1); c=wa.cell(row=k+2,column=2,value=a); c.alignment=Alignment(wrap_text=True,vertical='top')
widths(wa,[5,150])
wb.save('/out/ZEB_Pilot_House_Larvik_Schedules.xlsx')
import xlsx
print(xlsx.recalc('/out/ZEB_Pilot_House_Larvik_Schedules.xlsx'))
# --- CSV / JSON / MD
with open('/out/ZEB_Pilot_House_Larvik_elements.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with open('/out/ZEB_Pilot_House_Larvik_windows_doors.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['mark','description','width_mm','height_mm','qty','facade','placed_in_model','sill','source']); w.writerows(WIN)
summ={}
for r in rows:
    s=summ.setdefault(r['category'],dict(count=0,volume_m3=0.0,top_area_m2=0.0)); s['count']+=1; s['volume_m3']+=r['volume']; s['top_area_m2']+=r['top_area']
for s in summ.values():
    s['volume_m3']=round(s['volume_m3'],2); s['top_area_m2']=round(s['top_area_m2'],2)
meta=dict(project='ZEB Pilot House, Larvik',source='ZEB Project report 33-2017 (reconstructed, not surveyed)',units='m (mesh); schedule sizes mm',date='2026-12-14',generator='Nomic Assistant',
 origin='SW corner of ground floor west block; x SE, y NE, z up; z=0 = +81.65 m',true_north_vector_xy=[-0.7071,0.7071])
json.dump(dict(meta=meta,windows_doors=[dict(zip(['mark','description','width_mm','height_mm','qty','facade','placed_in_model','sill','source'],w)) for w in WIN],elements=rows,summary_by_category=summ,assumptions=ASSUME),open('/out/ZEB_Pilot_House_Larvik_data.json','w'),indent=1,ensure_ascii=False)
md=['# ZEB Pilot House, Larvik - reconstructed model summary','','Source: ZEB Project report no. 33-2017 and supplied photos. **Reconstructed, not surveyed.** Generated by Nomic Assistant, 2026-12-14.','','## Key figures','','| Item | Model | Report |','|---|---|---|','| Overall length x width | 15.5 x 11.7 m | 15.5 x 11.7 m (Table 2.1) |','| Roof pitch | 19 deg | 19 deg |',f"| PV area (slope) | {summ['PV module']['top_area_m2']} m2 ({summ['PV module']['count']} modules) | 150 m2 |",f"| Roof area (slope, incl. overhangs) | {summ['Roof']['top_area_m2']} m2 | 172 m2 |",'','## Window and door schedule (mm)','','| Mark | Description | W | H | Qty | Facade | Placed | Sill |','|---|---|---|---|---|---|---|---|']
md+=[f'| {w[0]} | {w[1]} | {w[2]} | {w[3]} | {w[4]} | {w[5]} | {w[6]} | {w[7]} |' for w in WIN]
md+=['','## Quantities by category (mesh-derived)','','| Category | Count | Volume m3 | Top-facing area m2 |','|---|---|---|---|']
md+=[f"| {k} | {v['count']} | {v['volume_m3']} | {v['top_area_m2']} |" for k,v in sorted(summ.items())]
md+=['','## Assumptions and open items','']+[f'{i+1}. {a}' for i,a in enumerate(ASSUME)]
open('/out/ZEB_Pilot_House_Larvik_summary.md','w').write("\n".join(md))
print(json.dumps(summ,indent=0)[:1500])

