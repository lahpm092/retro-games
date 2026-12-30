"""64 times of day. What every cell sends to the eye at each of them -> build/light.npz"""
import numpy as np, ctypes as C, os
from scipy import ndimage as nd
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../build/"); L=C.CDLL(O+"core.dylib"); f32=np.ctypeslib.ndpointer(np.float32,flags="C"); 
L.sunvis.argtypes=[f32,C.c_float,C.c_float,C.c_float,C.c_float,f32]; L.ao.argtypes=[f32,f32]
W=np.load(O+"world.npz"); H=W["H"].astype(np.float32); N=256; T=64
hexc=lambda s:(np.array([int(s[i:i+2],16) for i in(0,2,4)])/255)**2.2
def key(t,ks):                                # smooth colour keys round the clock
    ts=[k[0] for k in ks]; v=np.array([k[1] for k in ks]); ts2=np.r_[ts[-1]-T,ts,ts[0]+T]; v2=np.r_[v[-1:],v,v[:1]]; return np.array([np.interp(t,ts2,v2[:,i]) for i in range(v.shape[1])])
SUNC=[(12,hexc("ff5a28")*0),(14,hexc("ff6a30")*.8),(17,hexc("ffa04a")*2.0),(22,hexc("ffd890")*2.9),(32,hexc("fff4d8")*3.3),(42,hexc("ffd488")*3.0),(47,hexc("ff9440")*2.5),(50,hexc("ff5420")*1.2),(52,hexc("ff4a20")*0)]
AMB=[(0,hexc("5a7ad8")*.56),(9,hexc("5a7ad8")*.56),(13,hexc("8a7ac8")*.55),(17,hexc("a8b0e0")*.75),(24,hexc("9cc4f0")*.95),(32,hexc("a4ccf4")*1.0),(41,hexc("a8bce8")*.92),(47,hexc("c08ac0")*.75),(51,hexc("8a5cb8")*.55),(55,hexc("5a7ad8")*.56)]
MOON=[(0,hexc("90b0ff")*.95),(10,hexc("90b0ff")*.8),(13,hexc("88a8ff")*0),(52,hexc("88a8ff")*0),(56,hexc("90b0ff")*.8)]
ZEN=[(0,hexc("0a1238")),(9,hexc("0c163f")),(13,hexc("2c3070")),(16,hexc("4a6cb8")),(22,hexc("2f86e0")),(32,hexc("1f7ae6")),(42,hexc("3580d8")),(47,hexc("4a4ea8")),(50,hexc("40307c")),(55,hexc("0c1440"))]
HOR=[(0,hexc("243c78")),(9,hexc("2a4080")),(13,hexc("c0607c")),(16,hexc("ffb070")),(22,hexc("bfe4f4")),(32,hexc("b4e6fa")),(41,hexc("cfe4e4")),(46,hexc("ffb460")),(50,hexc("ff6a48")),(53,hexc("7a4488")),(57,hexc("283c7a"))]
def sun(t):
    ph=(t-13)/38*np.pi; el=np.sin(ph); return np.array([np.cos(ph)*.92,.30+.18*el,max(el,0.0)*1.15+.045])
def moon(t): ph=((t-51)%64)/26*np.pi; return np.array([np.cos(ph)*.8,.45,max(np.sin(ph),0)*1.2+.12])
def tone(x): x=x*.60; y=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); y=np.clip(y,0,1)**(1/2.2); g=y@np.array([.3,.59,.11]); return np.clip(g[...,None]+(y-g[...,None])*1.04,0,1)
def main():
    hc=H/4; hh=nd.gaussian_filter(hc,.45); gx=nd.sobel(hh,1,mode="wrap")/8; gy=nd.sobel(hh,0,mode="wrap")/8; n=np.dstack([-gx,-gy,np.ones((N,N))*.62]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    a=np.zeros((N,N),np.float32); L.ao(np.ascontiguousarray(hc,np.float32),a); a=np.clip(a,0.12,1); alb=W["alb"]; emi=W["emi"]; water=W["water"]; trees=W["trees"]; Y,X=np.mgrid[0:N,0:N].astype(float)
    h2=np.ascontiguousarray(hc,np.float32); out=np.zeros((T,N,N,3),np.float32); v=np.zeros((N,N),np.float32)
    for t in range(T):
        r=np.zeros((N,N,3)); amb=key(t,AMB)
        for d,c,sp in((sun(t),key(t,SUNC),.06),(moon(t),key(t,MOON),.12)):
            if c.max()<1e-3: continue
            u=d/np.linalg.norm(d); L.sunvis(h2,*[float(q) for q in u],sp,v); s=v.astype(float).copy()
            for (x,y,k) in trees:                                                # a palm's shade: trunk line and crown
                g=H[int(y),int(x)]/4; cx,cy=x-u[0]/u[2]*8.2,y-u[1]/u[2]*8.2
                if abs(u[0]/u[2])<4: dd=np.hypot((X-cx+128)%256-128,(Y-cy+128)%256-128); s*=1-.62*np.exp(-(dd/2.5)**4)
            nl=np.clip((n*u).sum(2),0,1); nl=np.where(water,.55*max(u[2],.1)+.25,nl*.92+.08*max(u[2],0)); r+=(nl*s)[...,None]*c
        bounce=amb*.18+key(t,SUNC)*.05
        r=alb*(r+amb*a[...,None]*(.62+.38*n[...,2:3])+bounce*(1-a[...,None])); hz=key(t,HOR); r=np.where(water[...,None],r*.80+hz*.13,r)
        dark=np.clip(1.25-key(t,SUNC).max()*.55,0.10,1); out[t]=tone(r+emi*dark)
    np.savez(O+"light.npz",rad=out,ao=a); return out
if __name__=="__main__":
    from PIL import Image
    r=main(); im=np.concatenate([np.concatenate([r[t] for t in row],1) for row in((14,18,24,32),(44,48,54,0))]); Image.fromarray((im*255).astype(np.uint8)).save(O+"light.png")
