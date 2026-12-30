"""The island. 256 x 256 cells, height in quarter cells, sea surface at 12. Everything is procedural.
writes build/world.npz: H (0..254), alb (linear rgb), emi (linear rgb), mat, water, trees, items"""
import numpy as np, os
from scipy import ndimage as nd
N=256; SEA=12
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../build/")
rng=np.random.default_rng(7)
Y,X=np.mgrid[0:N,0:N].astype(float)
def noise(scale,seed,octs=4,gain=.5):            # tileable value noise -> about -1..1
    r=np.random.default_rng(seed); out=np.zeros((N,N)); a=1; tot=0
    for o in range(octs):
        n=max(2,int(round(N/scale*2**o))); n=min(n,N); g=r.normal(size=(n,n))
        yy=(Y/N*n); xx=(X/N*n); out+=a*nd.map_coordinates(g,[yy,xx],order=3,mode="grid-wrap"); tot+=a*a; a*=gain
    return out/np.sqrt(tot)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def dist(cx,cy): return np.hypot(X-cx,Y-cy)
def seg(px,py,qx,qy):
    dx,dy=qx-px,qy-py; t=np.clip(((X-px)*dx+(Y-py)*dy)/(dx*dx+dy*dy),0,1); return np.hypot(X-px-t*dx,Y-py-t*dy),t
def poly(pts):                                    # distance to a polyline and height along it
    best=np.full((N,N),1e9); hh=np.zeros((N,N))
    for (a,b) in zip(pts[:-1],pts[1:]):
        d,t=seg(a[0],a[1],b[0],b[1]); m=d<best; best[m]=d[m]; hh[m]=(a[2]+(b[2]-a[2])*t)[m]
    return best,hh
n1=noise(60,1); n2=noise(24,2); n3=noise(9,3,3); n4=noise(3.2,4,2); n5=noise(1.6,5,1)
# ---- coast
ang=np.arctan2(Y-128,X-128); R=97+9*np.sin(3*ang+.6)+6*np.sin(5*ang+2.1)+5*n2
coast=R-dist(128,128)                              # cells inland
LAG=(122,152); bay=ss(30,20,np.hypot((X-LAG[0])/1.25,Y-LAG[1])+2.5*n3)
riv,_=poly([(122,160,0),(114,186,0),(120,206,0),(112,232,0),(112,250,0)]); river=ss(7.5,3.5,riv+1.2*n3)
land=np.minimum(coast,60)
H=SEA-10+ss(-14,4,land)*13+ss(3,22,land)*14+ss(16,60,land)*(10+7*n1)+2.2*n2*ss(6,26,land)
plate=SEA+26
# ---- mountain with a path that winds up
VC=(182,74); vd=dist(*VC); va=np.arctan2(Y-VC[1],X-VC[0])
cone=205*np.clip(1-vd/50,0,1)**1.32; ridg=9*np.sin(va*9+vd*.12)+5*n3
vol=H+cone+ridg*ss(3,14,cone)*ss(8,16,vd)
crater=ss(8.5,5.5,vd); vol=np.where(vd<11,np.minimum(vol,186),vol)
sp=[]; turns=2.35
for i in range(140):
    u=i/139; a=2.2+u*turns*2*np.pi; r=47-36.5*u**.85; sp.append((VC[0]+r*np.cos(a),VC[1]+r*np.sin(a),SEA+22+(188-SEA-22)*u))
sd,sh=poly(sp); w=ss(4.4,2.6,sd); H=np.maximum(H,vol); H=H*(1-w)+sh*w
H=np.where(vd<9.5,188-10*ss(8.5,5,vd),H)
lava=vd<6.5
# ---- temple: five steps and a stair
TC=(82,82); tdx,tdy=X-TC[0],Y-TC[1]; td=np.maximum(abs(tdx),abs(tdy))
tb=ss(34,27,td); H=H*(1-tb)+44*tb
temple=np.zeros((N,N),int); 
for i,(hw,hh) in enumerate([(23,56),(19,70),(15,84),(11,98),(7,112)]):
    m=td<=hw; H[m]=hh; temple[m]=i+1
st=(abs(tdx)<=3.2)&(tdy>6)&(tdy<27); H[st]=np.round((112-(tdy-7)*(112-44)/19.5)[st]/3)*3; H[st]=np.maximum(H[st],44)
rail=(abs(abs(tdx)-4.3)<.8)&(tdy>7)&(tdy<27); H[rail]=(112-(tdy-7)*(112-44)/19.5+5)[rail]
shrine=(td<=4.4)&(td>2.6)&~((abs(tdx)<1.6)); H[shrine]=130; 
for cx in(-21,21):
    for cy in(-21,21): m=(abs(tdx-cx)<=1.4)&(abs(tdy-cy)<=1.4); H[m]=84; temple[m]=7
# ---- red mesas in the west
mes=[(44,146,11,86),(60,166,8,70),(36,170,8.5,58),(56,132,6.5,64),(28,148,6,50),(50,184,6,44),(72,150,5.5,54)]
mesa=np.zeros((N,N),bool); mb=ss(40,24,np.hypot(X-48,(Y-156)*.8)); H=H*(1-mb)+(SEA+18+3*n3)*mb*(land>2)+H*mb*(land<=2)
for (cx,cy,r,h) in mes:
    d=dist(cx,cy)+1.3*n3; m=d<r; H=np.where(m,h+1.0*n4,np.where(d<r+3.2,np.maximum(H,SEA+18+(r+3.2-d)*4),H)); mesa|=d<r+1
# ---- stone circle on the eastern hill, with the great dial
HC=(206,146); hd=dist(*HC); H+=30*ss(30,12,hd)*(land>0); H=np.where(hd<16,SEA+62+0*H,H) if False else H
flat=ss(19,14,hd); H=H*(1-flat)+70*flat; henge=np.zeros((N,N),bool)
for i in range(12):
    a=i*np.pi/6+.13; m=np.maximum(abs(X-(HC[0]+12.5*np.cos(a))),abs(Y-(HC[1]+12.5*np.sin(a))))<=1.1; H[m]=70+28; henge|=m
ob=np.maximum(abs(X-HC[0]),abs(Y-HC[1])); 
for hw,hh in((3,75),(1.6,112),(.7,128)): H[ob<=hw]=hh; henge|=ob<=hw
# ---- village huts
huts=[(158,196,5.0),(172,188,4.2),(170,204,4.6),(150,210,4.0),(184,198,4.0)]; roof=np.zeros((N,N),bool); wall=np.zeros((N,N),bool); lamps=[]
vb=ss(26,16,np.hypot(X-167,Y-198)); H=H*(1-vb)+(SEA+16)*vb
for (cx,cy,r) in huts:
    d=dist(cx,cy); m=d<r; H=np.where(m,np.maximum(H,SEA+16+13+(r-d)*5.2),H); roof|=m; wall|=(d<r)&(d>r-1.05)
    lamps.append((cx+r+1.5,cy+1.5))
# ---- lagoon, river, pillars
wat=np.maximum(bay,river); H=H*(1-wat)+(SEA-9)*wat
pil=[(112,146,3.0,26),(121,141,2.6,36),(130,146,2.8,46),(127,155,2.5,56),(117,158,2.6,66),(122,150,3.2,78)]
pill=np.zeros((N,N),bool)
for (cx,cy,r,h) in pil: m=dist(cx,cy)<r; H[m]=h; pill|=m
# waterfall: from a ledge in the mountain's flank into a pool that joins the lagoon
fd,_=poly([(163,112,0),(150,124,0),(138,138,0)]); fr=ss(5.5,3,fd+n3); H=H*(1-fr)+(SEA-8)*fr
cl=(dist(166,106)<9.5); H=np.where(cl,np.maximum(H,104),H); fall=(abs((X-163.2)*.75-(Y-109.0)*.66)<1.9)&(dist(163.5,109.5)<7)
# ---- jungle: canopies are part of the height field, paths stay free
paths=[[(122,214),(134,196),(146,186),(160,190)],[(146,186),(152,164),(150,146),(166,140),(188,146)],[(150,146),(146,128),(132,122),(112,120),(98,116),(84,112)],
 [(98,116),(86,128),(70,138),(56,148)],[(188,146),(192,130),(178,122),(168,118)],[(134,196),(122,190)],[(84,112),(84,106)],[(178,122),(154,107)]]
pd=np.full((N,N),1e9)
for p in paths: d,_=poly([(a,b,0) for a,b in p]); pd=np.minimum(pd,d+1.1*n3)
pathm=ss(3.4,1.6,pd)
base=nd.gaussian_filter(H,2.2); H=np.where((pd<4)&(H>SEA+3)&(sd>5)&(vd>49)&(temple==0),H*(1-ss(4,2,pd))+base*ss(4,2,pd),H)
free=(pd>5.5)&(coast>20)&(wat<.02)&(td>33)&(vd>50)&(hd>26)&(np.hypot(X-167,Y-198)>25)&(np.hypot(X-48,(Y-156)*.8)>33)&(fr<.02)&~cl&(H>SEA+8)
jd=nd.distance_transform_edt(free)
bump=noise(6.5,11,2); dens=noise(30,12,2)
can=ss(.5,3.0,jd)*(dens>-.35)*np.clip(1+.28*bump,0.4,1.6); canopy=can>.3
G=H.copy()                                          # the ground under the trees
H=H+can*(25+5*dens)
# loose rocks, sea stacks, one far islet
rocks=np.zeros((N,N),bool)
for k in range(46):
    cx,cy=rng.uniform(20,236,2); r=rng.uniform(1.0,2.4); ix,iy=int(cx),int(cy)
    if pd[iy,ix]<5 or temple[iy,ix] or vd[iy,ix]<48 or roof[iy,ix] or canopy[iy,ix] or wat[iy,ix]>.1 or hd[iy,ix]<20 or coast[iy,ix]<-9: continue
    d=dist(cx,cy); m=d<r; H[m]=np.maximum(H,G+(1.2-(d/r)**2)*r*5)[m]; rocks|=m
for (cx,cy,r,h) in[(24,60,4.5,64),(16,72,2.6,40),(236,206,4,58),(228,216,2.4,36),(60,232,3.4,46),(206,238,2.6,34),(238,96,3.2,52)]:
    d=dist(cx,cy)+n3*.8; m=d<r; H=np.where(m,h+2*n4,H); mesa|=False; rocks|=m
isl=dist(26,24); H=np.maximum(H,SEA+9-isl*.95+n3); rocks|=(isl<2.2); H=np.where(isl<2.2,SEA+34,H)
H=np.clip(np.round(H),0,254); deep=SEA-H; water=(H<=SEA); depth=np.clip(deep,0,12); H=np.where(water,SEA,H)
# ---- colour of things, linear rgb
def hexc(s): c=np.array([int(s[i:i+2],16) for i in(0,2,4)])/255; return c**2.2
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
C=np.zeros((N,N,3)); gx=nd.sobel(H,1)/8; gy=nd.sobel(H,0)/8; slope=np.hypot(gx,gy)
grass=mix(np.broadcast_to(hexc("5a9a38"),(N,N,3)),hexc("9cbc4a"),np.clip(.5+.42*n2+.25*n4,0,1)); grass=mix(grass,hexc("2c7a35"),np.clip(.2+.5*n1+.3*n5,0,1)*.7)
sand=mix(np.broadcast_to(hexc("f2d58e"),(N,N,3)),hexc("dfb163"),np.clip(.4+.3*n3+.35*n5,0,1))
C[:]=mix(sand,grass,ss(17,23,H-SEA+3+2.2*n3+1.0*n5))
dirt=mix(np.broadcast_to(hexc("c98f4e"),(N,N,3)),hexc("a86d38"),np.clip(.5+.5*n4,0,1)); C=mix(C,dirt,pathm*(H>SEA+4)*.92)
rock=mix(np.broadcast_to(hexc("8d8478"),(N,N,3)),hexc("5f5a5c"),np.clip(.5+.45*n4+.25*n5,0,1))
C=mix(C,rock,ss(5.5,9,slope)*(~canopy)*(H>SEA))
vr=mix(np.broadcast_to(hexc("7b5a4c"),(N,N,3)),hexc("4a3b41"),np.clip(.5+.5*np.sin(va*9+vd*.12)+.2*n4,0,1)); C=mix(C,vr,ss(8,34,cone+4*n3)*(sd>3.4)); C=mix(C,mix(dirt,hexc("e8c48a"),np.full((N,N),.35)),ss(4.2,2.8,sd))
C=mix(C,np.broadcast_to(hexc("6a4a4c"),(N,N,3)),ss(150,186,H+5*n4)*(vd<30)*(sd>3)*.8)
red=mix(np.broadcast_to(hexc("d9743a"),(N,N,3)),hexc("a8482c"),np.clip(.5+.8*np.sin(H*.55)+.2*n5,0,1)); C=mix(C,mix(sand,hexc("d98a4a"),np.full((N,N),.6)),mb*(H>SEA+4)*.85); C[mesa]=red[mesa]; top=mesa&(slope<4); C[top]=mix(red,hexc("e9b064"),np.full((N,N),.55))[top]
stone=mix(np.broadcast_to(hexc("d8c79a"),(N,N,3)),hexc("b09c6c"),np.clip(.5+.5*n5+.3*n4,0,1)); mossy=mix(stone,hexc("6f9a45"),ss(.2,1.2,n3+n4*.5)); C[(temple>0)]=mossy[(temple>0)]
edge=np.zeros((N,N),bool); 
for hw in(23,19,15,11,7): edge|=(td>hw-1)&(td<=hw)
C[edge&(temple>0)]=hexc("f0dfae"); C[st]=mix(stone,hexc("fff0c4"),((np.floor(tdy)%2)==0)*.6)[st]; C[shrine]=hexc("e7a93a"); C[(td<=2.6)]=hexc("3fb7a8")
chk=((np.floor(X/2)+np.floor(Y/2))%2==0)&(temple>0)&(temple<6)&~edge&~st&(td>7); C[chk]=C[chk]*.80
C[henge]=mix(rock,hexc("c9c2d6"),np.full((N,N),.55))[henge]
ring=(hd<16)&(hd>4)&~henge; C[ring]=mix(stone,hexc("8fae6a"),np.clip(.35+.4*n4,0,1))[ring]
tick=ring&(np.abs(((np.arctan2(Y-HC[1],X-HC[0])/(np.pi/6)-.248+.5)%1)-.5)<.11)&(hd>5)&(hd<11); C[tick]=hexc("e9b84a")
C[pill]=mix(stone,hexc("8fb06a"),np.clip(.4+.4*n4,0,1))[pill]
C[roof]=mix(np.broadcast_to(hexc("d8a24a"),(N,N,3)),hexc("9a5f2c"),np.clip(.5+.5*np.sin(np.arctan2(Y%1,X%1)*3+n5*3),0,1))[roof]; C[wall]=hexc("e7d3a4")
leaf=mix(np.broadcast_to(hexc("2f8a3a"),(N,N,3)),hexc("7fb548"),np.clip(.35+.45*bump+.3*n5,0,1)); leaf=mix(leaf,hexc("1c5a3a"),np.clip(.3-.6*bump-.2*n4,0,1)); C=mix(C,leaf,ss(.2,.45,can))
C[rocks]=rock[rocks]
sea=mix(np.broadcast_to(hexc("7fe3d0"),(N,N,3)),hexc("1f9fc4"),ss(0,5,depth)); sea=mix(sea,hexc("0f5fa8"),ss(4,11,depth)); C[water]=sea[water]
foam=water&(nd.distance_transform_edt(water)<1.9+.7*n5); C[foam]=hexc("e8fbf4")
C[fall]=hexc("cdf3f4"); 
E=np.zeros((N,N,3)); E[lava]=mix(np.broadcast_to(hexc("ff6a10"),(N,N,3)),hexc("ffd23c"),np.clip(.4+.6*n5,0,1))[lava]*1.6; C[lava]=hexc("301510")
def glow(cx,cy,r,col,p): 
    d=np.sqrt(dist(cx,cy)**2+3.0); E[:]+=(col*p/(1+(d/r)**2.6))[...,None][...,0] if False else (p/(1+(d/r)**2.6))[...,None]*col*np.clip(C,0.05,1)
vein=ss(.93,.99,np.sin(va*4+vd*.21+1.1*n3))*ss(70,150,cone+8*n4)*(sd>3.6)*(vd>8.5); E+=vein[...,None]*hexc("ff5a14")*.9; C=C*(1-.7*vein[...,None])
warm=hexc("ffb04a"); cyan=hexc("52ffe0"); pink=hexc("ff5fd0")
for (lx,ly) in lamps: glow(lx,ly,5.5,warm,2.2)
for cx in(-21,21):
    for cy in(-21,21): glow(TC[0]+cx,TC[1]+cy,6,warm,1.9)
glow(TC[0],TC[1],6,cyan,2.4); glow(HC[0],HC[1],7,cyan,1.6); glow(*VC,13,hexc("ff5a1a"),1.5)
for (cx,cy,c) in[(134,133,cyan),(108,133,pink),(150,152,cyan),(66,144,pink),(182,128,pink),(136,186,cyan),(98,122,cyan)]: glow(cx,cy,4.2,c,1.7)
E[water]*=.6
trees=[]
def tree(x,y,kind): trees.append((x,y,kind))
r=np.random.default_rng(21); cand=0
while len(trees)<64 and cand<9000:
    cand+=1; x,y=r.uniform(14,242,2); ix,iy=int(x),int(y)
    if not(4<coast[iy,ix]<21) or pd[iy,ix]<3.5 or water[iy,ix] or slope[iy,ix]>4 or canopy[iy,ix] or mesa[iy,ix] or roof[iy,ix] or rocks[iy,ix] or temple[iy,ix] or vd[iy,ix]<50 or hd[iy,ix]<20 or np.hypot(x-167,y-198)<17: continue
    if any(np.hypot(x-a,y-b)<9 for a,b,_ in trees): continue
    tree(x,y,0)
tree(29.5,26,0)
np.savez(O+"world.npz",H=H.astype(np.uint8),alb=C,emi=E,water=water,depth=depth,fall=fall,lava=lava,canopy=canopy,trees=np.array(trees),G=G,temple=temple,pd=pd,foam=foam)
if __name__=="__main__":
    from PIL import Image
    l=np.array([-.5,-.6,.62]); nn=np.dstack([-gx/4*1.0,-gy/4*1.0,np.ones((N,N))*1.0]); nn/=np.linalg.norm(nn,axis=2,keepdims=True); s=np.clip((nn*l).sum(2)/np.linalg.norm(l),0,1)
    im=np.clip((C*(.25+1.1*s[...,None])),0,1)**(1/2.2)
    for x,y,k in trees: im[int(y),int(x)]=(1,0,0)
    Image.fromarray((im*255).astype(np.uint8)).resize((1024,1024),0).save(O+"world.png"); Image.fromarray(H.astype(np.uint8)).resize((512,512),0).save(O+"height.png"); print("trees",len(trees),"max",H.max(),"water",water.mean())
