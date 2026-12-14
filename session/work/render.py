import numpy as np, math, sys
sys.path.insert(0,'/work')
import build
from PIL import Image, ImageDraw
els=build.els; COL=build.COL
def render(az,el,roof=True,W=900,H=700,s=26):
    a,e=math.radians(az),math.radians(el)
    R=np.array([[math.cos(a),math.sin(a),0],[-math.sin(a),math.cos(a),0],[0,0,1]])
    Rx=np.array([[1,0,0],[0,math.cos(e),-math.sin(e)],[0,math.sin(e),math.cos(e)]])
    M=Rx@R; tris=[];cols=[]
    for (n,c,p,V,F,col) in els:
        if not roof and n.startswith(('Roof','PV','TV1')): continue
        P=(np.array(V)-np.array([6,6,4]))@M.T; cc=COL[col]
        for f in F:
            t=P[list(f)]; nrm=np.cross(t[1]-t[0],t[2]-t[0]); nl=np.linalg.norm(nrm)
            if nl<1e-9: continue
            nrm/=nl; sh=0.55+0.45*abs(nrm@np.array([0.3,-0.5,0.8]))
            tris.append(t); cols.append((np.array(cc[:3])*min(1,sh),cc[3] if len(cc)>3 else 1))
    img=np.ones((H,W,3)); zb=np.full((H,W),1e9)
    for i in sorted(range(len(tris)),key=lambda i:cols[i][1]<1):
        t=tris[i]; col,al=cols[i]
        px=t[:,0]*s+W/2; py=H*0.55-t[:,2]*s; pz=t[:,1]
        x0,x1=int(max(0,px.min())),int(min(W-1,px.max()+1)); y0,y1=int(max(0,py.min())),int(min(H-1,py.max()+1))
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        d=(py[1]-py[2])*(px[0]-px[2])+(px[2]-px[1])*(py[0]-py[2])
        if abs(d)<1e-9: continue
        l1=((py[1]-py[2])*(X-px[2])+(px[2]-px[1])*(Y-py[2]))/d
        l2=((py[2]-py[0])*(X-px[2])+(px[0]-px[2])*(Y-py[2]))/d
        l3=1-l1-l2; inn=(l1>=0)&(l2>=0)&(l3>=0); Z=l1*pz[0]+l2*pz[1]+l3*pz[2]
        sub=zb[y0:y1+1,x0:x1+1]; ims=img[y0:y1+1,x0:x1+1]; ok=inn&(Z<sub)
        ims[ok]=ims[ok]*(1-al)+col*al if al<1 else col
        if al==1: sub[ok]=Z[ok]
    return Image.fromarray((img*255).astype('uint8'))
ims=[render(-35,28),render(145,28),render(-35,38,False),render(-125,25)]
out=Image.new('RGB',(sum(i.width for i in ims),700),'white'); x=0; d=ImageDraw.Draw(out)
for i,tt in zip(ims,['SW view','NE view','Roof removed (SW)','SE view']):
    out.paste(i,(x,0)); d.text((x+10,10),tt,fill=(0,0,0)); x+=i.width
out=out.resize((out.width*2//3,out.height*2//3)); out.save('/out/preview.png')
