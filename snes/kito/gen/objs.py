"""everything that is a sprite but not Kito: seeds, sun stones, crabs, sky, signs, letters. all drawn here"""
import numpy as np, ctypes as C, os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import hero as HR, sprites as SP, light as LT, font_src as FS
from PIL import Image, ImageDraw
from scipy import ndimage as nd
O=LT.O; L=C.CDLL(O+"kito.dylib"); f32=HR.f32; L.draw.argtypes=[f32,C.c_float,C.c_float,C.c_int,C.c_float,C.c_float,C.c_int,f32]; hexc=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)])/255
def fig(f,roll,w,box,base,head=0,sat=1.15):
    L.figure(f); p=HR.pose(roll=roll); o=np.zeros((w,w,4),np.float32); L.draw(p,head,HR.PITCH,w,box,base,6,o); L.figure(0); g=HR.tone(o[...,:3]); l=g@np.array([.3,.59,.11],np.float32); return np.clip(l[...,None]+(g-l[...,None])*sat,0,1),o[...,3]
VR=np.zeros((512,8,8),np.uint8); DEF={}                       # the whole sprite memory, one byte a dot
def place(t,q):                                                # a picture at tile t of the 16-wide sheet
    h,w=q.shape
    for y in range(0,h,8):
        for x in range(0,w,8): VR[t+(y//8)*16+x//8]=q[y:y+8,x:x+8]
def center(q,W,H,bottom=False):
    h,w=q.shape; o=np.zeros((H,W),np.uint8); y=H-h if bottom else (H-h)//2; x=(W-w)//2; o[max(y,0):max(y,0)+min(h,H),max(x,0):max(x,0)+min(w,W)]=q[max(-y,0):,max(-x,0):][:H,:W]; return o
def glyph(c):
    m=np.zeros((8,8),bool); g=FS.glyph(c) if c!=" " else None
    if g is None: return m
    g=np.asarray(g[0] if isinstance(g,tuple) else g); g=g[:7,:7]; m[:g.shape[0],:g.shape[1]]=g>0; return m
def build():
    P={}
    # 2: gold that glows by itself. seeds in 4 turns and 4 sizes, stones in 4 sizes, the sun in the sky
    im=[]; keys=[]
    for k in range(4):
        for s in(16,12,8,6): keys.append(("seed",k,s)); r,a=fig(3,k*np.pi/4,s,.98 if s>8 else .92,-.05); im.append(SP.rim(r,a,.55) if s>8 else (r,a>.45))
    for k in range(2):
        for s in(32,24,16,8): keys.append(("stone",k,s)); r,a=fig(2,.35+k*.9,s,.96,-.03); im.append(SP.rim(r,a,.5) if s>8 else (r,a>.45))
    y,x=np.mgrid[0:32,0:32]-15.5; d=np.hypot(x,y); sun=np.where((d<11)[...,None],hexc("fff6c0"),np.where((d<13)[...,None],hexc("ffe880"),hexc("ffd050"))); keys.append(("sun",0,32)); chk=((x+y+31)%2==0); im.append((sun,(d<13)|((d<15.6)&chk)))
    q,c=SP.quant(im,seed=2); P[2]=c; T=dict(zip(keys,q))
    # 1: crabs
    im=[]; kc=[]
    for k in range(2):
        for s in(32,24,16,8): kc.append((k,s)); r,a=fig(1,k*np.pi,s,1.42,-.30,head=np.pi); im.append(SP.rim(r,a,.45) if s>8 else (r,a>.4))
    q,c=SP.quant(im,seed=4); P[1]=c; CR=dict(zip(kc,q))
    # page 1, top: stones and crabs share rows of 16 tiles
    DEF["T_STONE32"]=256; place(256,T["stone",0,32]); DEF["T_CRAB32"]=260; place(260,CR[0,32]); place(264,CR[1,32]); DEF["T_SUN"]=268; place(268,T["sun",0,32])
    DEF["T_STONE24"]=320; place(320,center(T["stone",0,24],32,32)); DEF["T_CRAB24"]=324; place(324,center(CR[0,24],32,32,True)); place(328,center(CR[1,24],32,32,True)); DEF["T_STONEB"]=332; place(332,T["stone",1,32])
    DEF["T_SEED16"]=384
    for k in range(4): place(384+2*k,T["seed",k,16]); place(392+2*k,center(T["seed",k,12],16,16,True))
    DEF["T_SEED12"]=392; DEF["T_STONE16"]=416; place(416,T["stone",0,16]); DEF["T_CRAB16"]=418; place(418,CR[0,16]); place(420,CR[1,16])
    # small ones
    DEF["T_SEED8"]=422
    for k in range(4): place(422+k,T["seed",k,8]); place(438+k,center(T["seed",k,6],8,8,True))
    DEF["T_SEED6"]=438; DEF["T_STONE8"]=426; place(426,T["stone",0,8]); DEF["T_CRAB8"]=427; place(427,CR[0,8]); 
    # 3: signs and letters: 1 white 2 shade 3 outline, 4.. for hearts, moon, stars
    P[3]=np.array([hexc(s) for s in("ffffff","ffe9a8","20183c","ff4a5e","ffb0a8","b01e40","e8ecff","b8c4f0","8894d0","ffd040","ff9020","60e0d0","ffffff","ffffff","ffffff")])
    y,x=np.mgrid[0:16,0:16]-7.5; m=(np.hypot(x,y)<7)&(np.hypot(x-4,y+2.5)>=5.8); mo=np.where(m,7,0); mo[m&(np.hypot(x-3,y+2)<7.0)]=8; DEF["T_MOON"]=428; place(428,mo.astype(np.uint8))
    st=np.zeros((8,8),np.uint8); st[3,3]=7; st[2,3]=st[4,3]=st[3,2]=st[3,4]=9; DEF["T_STAR"]=430; place(430,st); s2=np.zeros((8,8),np.uint8); s2[3,3]=8; place(431,s2)
    h=np.zeros((8,8),np.uint8)
    for r,t in enumerate(("01101100","15414410","14444410","14444460","01444600","00146000","00010000","00000000")): h[r]=[{"0":0,"1":3,"4":4,"5":5,"6":6}[v] for v in t]
    DEF["T_HEART"]=446; place(446,h); e=np.where(h==4,9,np.where((h==5)|(h==6),9,h)); place(447,e.astype(np.uint8))
    # 4: shade under feet (blended). 5: clouds. 6: puffs, splashes
    y,x=np.mgrid[0:8,0:32]; sh=(((x-15.5)/15.5)**2+((y-3.5)/3.8)**2<1).astype(np.uint8); DEF["T_SHADE"]=448; place(448,sh); s1=(((x-15.5)/9.5)**2+((y-3.5)/2.6)**2<1).astype(np.uint8); DEF["T_SHADE2"]=452; place(452,s1); P[4]=np.zeros((15,3))
    cl=[]; r=np.random.default_rng(8)
    for blobs in([(12,11,8),(24,8,8),(35,11,7),(20,13,6),(30,13,6)],[(10,12,5),(19,9,7),(30,11,6),(38,13,4)]):
        y,x=np.mgrid[0:16,0:48].astype(float); hgt=np.zeros((16,48)); 
        for bx,by,br in blobs: hgt=np.maximum(hgt,1-((x-bx)**2+((y-by)*1.15)**2)/br**2)
        m=(hgt>0)&(y<15); v=np.clip(.30+.9*np.sqrt(np.maximum(hgt,0))-(y-5)*.06,0,1); cl.append((m,v))
    P[5]=np.linspace(hexc("9fb6d8"),hexc("ffffff"),15); DEF["T_CLOUD"]=480; place(480,(np.where(cl[0][0],1+np.round(cl[0][1]*14),0)).astype(np.uint8)); place(486,(np.where(cl[1][0],1+np.round(cl[1][1]*14),0)).astype(np.uint8))
    y,x=np.mgrid[0:16,0:16]-7.5; pf=[]
    for rr,hole in((4.5,0),(6.2,2.0),(7.4,5.0)):
        an=np.arctan2(y,x); d=np.hypot(x,y); m=(d<rr+.9*np.sin(an*5))&(d>=hole+.6*np.sin(an*4)); pf.append(np.where(m,8+np.round(np.clip((-x-y)/3+3,0,6)),0).astype(np.uint8))
    P[6]=np.linspace(hexc("b89868"),hexc("fffaf0"),15); DEF["T_PUFF"]=492
    place(492,pf[0]); place(494,pf[1]); DEF["T_PUFF3"]=456; place(456,pf[2])
    sp=np.zeros((8,8),np.uint8); sp[3,1:7]=1; sp[1:7,3]=1; sp[3,3]=2; sp[2,3]=sp[4,3]=2; DEF["T_SPARK"]=458; place(458,sp); s2=np.zeros((8,8),np.uint8); s2[3,2:5]=1; s2[2:5,3]=1; place(459,s2)
    rg=(np.abs(np.hypot((x)*1.0,(y)*2.0)-6.6)<.9).astype(np.uint8)*14; DEF["T_RING"]=460; place(460,rg)
    # letters: 64 of them, page 0 rows 12-15, white with a dark edge
    DEF["T_FONT"]=192
    for i in range(64):
        g=glyph(chr(32+i)); o=nd.binary_fill_holes(nd.binary_closing(np.pad(nd.binary_dilation(np.pad(g,1),np.ones((3,3)))[1:-1,1:-1],4),np.ones((5,5))))[4:-4,4:-4]; q=np.where(g,1,np.where(o,3,0)); q[4:7]=np.where(q[4:7]==1,2,q[4:7]); place(192+i,q.astype(np.uint8))
    # the name: four letters, 32 x 48 each, page 0 rows 6-11. thick, gold, scaly
    S=8; big=[]
    for ch in "KITO":
        im=Image.new("L",(32*S,48*S),0); d=ImageDraw.Draw(im); w=10*S
        ln=lambda a,b,w=w:(d.line([tuple(np.array(a)*S),tuple(np.array(b)*S)],fill=255,width=w),[d.ellipse([p[0]*S-w/2,p[1]*S-w/2,p[0]*S+w/2,p[1]*S+w/2],fill=255) for p in(a,b)])
        if ch=="K": ln((8,8),(8,40)); ln((24,8),(10,25)); ln((12,23),(25,40))
        if ch=="I": ln((16,8),(16,40)); ln((9,8),(23,8)); ln((9,40),(23,40))
        if ch=="T": ln((7,8),(25,8)); ln((16,8),(16,40))
        if ch=="O": d.ellipse([3*S,3*S,29*S,45*S],fill=255); d.ellipse([12*S,13*S,20*S,35*S],fill=0)
        m=np.asarray(im)>127; big.append(m)
    gold=P[2]; near=lambda c:int(((gold-np.array(c))**2).sum(1).argmin())+1; ram=[near(c) for c in((.45,.16,.05),(.75,.30,.05),(.95,.48,.05),(1,.66,.10),(1,.84,.25),(1,.95,.6))]
    for i,m in enumerate(big):
        dt=nd.distance_transform_edt(m)/S; sm=m.reshape(48,S,32,S).mean((1,3))>.5; dd=dt.reshape(48,S,32,S).mean((1,3)); y,x=np.mgrid[0:48,0:32]; gy,gx=np.gradient(nd.gaussian_filter(dd,.8)); li=np.clip(.55+.42*(-gy*.8-gx*.5)*-1*-1+(24-y)*.010,0,1); sc=((x+4*((y//6)%2))%8-3.5)**2/14+((y%6)-0)**2/22; li=np.clip(li-.16*(sc>1.05),0,.99)
        q=np.array(ram)[(li*6).astype(int)]; q[(dd<1.25)]=ram[0]; q=np.where(sm,q,0); place(96+4*i if False else 96+4*i,q.astype(np.uint8))
    DEF["T_LOGO"]=96
    return VR,P,DEF
if __name__=="__main__":
    V,P,D=build(); print({k:v for k,v in D.items()}); im=np.zeros((256,128,3)); pal={}
    for t in range(512):
        p=2 if 96<=t<192 else 3 if 192<=t<256 else 2 if t in range(256,512) else 3
        row=(t-256)//16 if t>=256 else -1; col=t%16
        if t>=256:
            if row<8: p=1 if 4<=col<12 else 2
            if row in(8,9): p=2
            if row in(10,11): p=2 if col<2 or 6<=col<11 else 1 if col<6 or col==11 else 3
            if row in(12,13): p=4 if col<8 else 6
            if row in(14,15): p=5 if col<12 else 6
        c=np.r_[[[.35,.55,.45]],P[p]]; c[1:]=np.where(p==4,.1,c[1:]); q=c[V[t]]; im[(t//16)*8:(t//16)*8+8,col*8:col*8+8]=q
    Image.fromarray((np.concatenate([im[:128],im[128:]],1)*255).astype(np.uint8)).resize((1024,512),0).save(O+"objs.png")
