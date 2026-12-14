
from sheets import *
TT={'A-101':'GROUND FLOOR PLAN','A-102':'FIRST FLOOR PLAN','A-201':'SECTION A-A','A-202':'SECTION B-B','A-301':'ELEVATIONS NE / SW','A-302':'ELEVATIONS SE / NW'}
S=[]
S.append(sheet_plan(0,'A-101','GROUND FLOOR PLAN',R['g'],RG,gx,gy,True))
S.append(sheet_plan(1,'A-102','FIRST FLOOR PLAN (CUT AT +5.20 ABOVE GROUND FLOOR)',R['f'],RF,fx,fy,False))
S.append(sheet_sec(2,'A-201','SECTION A-A (AT Y = 3.0 M)',R['A'],''))
S.append(sheet_sec(3,'A-202','SECTION B-B (AT Y = 7.1 M)',R['B'],''))
S.append(sheet_elev(4,'A-301','ELEVATIONS NE AND SW','NE','NORTH-EAST ELEVATION (ENTRANCE)','SW','SOUTH-WEST ELEVATION'))
S.append(sheet_elev(5,'A-302','ELEVATIONS SE AND NW','SE','SOUTH-EAST ELEVATION','NW','NORTH-WEST ELEVATION'))
for name,ttl,bb in S:
    sh=finish(name,TT[name],'1:50',bb)
    print(name,bb[2]-bb[0],bb[3]-bb[1],sh.fit.get('model_window'),flush=True)
doc.layers.get('A-ANNO-SECT').dxf.linetype='Continuous'
print(drafting.check(doc))
doc.saveas('/work/ZEB_Pilot_House_Larvik_2D.dxf')
import ocs
ocs.open('/work/ZEB_Pilot_House_Larvik_2D.dxf'); print(ocs.save_verified('/out/ZEB_Pilot_House_Larvik_2D.dwg')['independent_check'])
import shutil; shutil.copy('/work/ZEB_Pilot_House_Larvik_2D.dxf','/out/ZEB_Pilot_House_Larvik_2D.dxf')
ocs.open('/out/ZEB_Pilot_House_Larvik_2D.dwg')
print(ocs.layouts())
ocs.open('/out/ZEB_Pilot_House_Larvik_2D.dwg')
print(ocs.plot('/out/work/sheets.pdf',layout='all',per_page=True,paper='ISO_A1_(594.00_x_841.00_MM)',orientation='landscape')['result']['pages'])
from pypdf import PdfWriter
w=PdfWriter()
for n in ['A-101','A-102','A-201','A-202','A-301','A-302']: w.append('/out/work/sheets-%s.pdf'%n)
w.write('/out/ZEB_Pilot_House_Larvik_Drawings.pdf')
import os
for n in ['Model','A-101','A-102','A-201','A-202','A-301','A-302']:
    try: os.remove('/out/work/sheets-%s.pdf'%n)
    except Exception: pass

