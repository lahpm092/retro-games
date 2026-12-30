"""a palm tree as a little picture: albedo + how much sky and sun it takes. original drawing, by geometry"""
import numpy as np
def hexc(s): return (np.array([int(s[i:i+2],16) for i in(0,2,4)])/255)**2.2
def palm(w=96,h=128,seed=3):
    r=np.random.default_rng(seed); al=np.zeros((h,w,3)); a=np.zeros((h,w)); sh=np.zeros((h,w)); Y,X=np.mgrid[0:h,0:w].astype(float)
    cx=w*.5
    for i in range(400):                                   # trunk, a gentle S
        u=i/399; x=cx-7+11*np.sin(u*1.9)+2; y=h-1-u*(h*.60); rad=5.2-2.6*u+(1.0 if (i//13)%2 else 0)*.7
        d=np.hypot(X-x,(Y-y)*1.4); m=d<rad; ring=.75+.25*((i//13)%2); al[m]=hexc("a9733f")*ring; sh[m]=np.clip(.55+.5*((x-X[m])/rad),.2,1); a[m]=1
    tx,ty=x,y
    fr=[(-2.95,1.0,.9),(-.2,1.0,.9),(-2.45,1.06,.72),(-.72,1.06,.72),(-1.95,.95,.5),(-1.2,.95,.5),(-1.57,.85,.4),(2.75,.86,1.0),(.40,.86,1.0),(-3.4,.7,1.1),(.28,.62,1.1)]
    for j,(an,ln,dr) in enumerate(fr):
        L=w*.47*ln; px,py=tx,ty; 
        for i in range(90):
            u=i/89; qx=tx+np.cos(an)*L*u; qy=ty+np.sin(an)*L*u*.9+dr*L*.85*u*u; dx,dy=qx-px+1e-6,qy-py; px,py=qx,qy
            wd=9.5*np.sin(np.pi*min(1,u*.93+.07))**.7+.8; nn=np.hypot(dx,dy); nx,ny=-dy/nn,dx/nn
            for s in np.linspace(-1,1,25):
                if i%5==4 and abs(s)>.45: continue
                ix=int(qx+nx*wd*s+dx/nn*abs(s)*-3); iy=int(qy+ny*wd*s+abs(s)*3.2)
                if 0<=ix<w and 0<=iy<h: al[iy,ix]=hexc("3f9a34")*(1-.35*u)+hexc("9fd046")*(.35*u+(.25 if abs(s)<.13 else 0)); a[iy,ix]=1; sh[iy,ix]=np.clip(1.0-.55*abs(s)-(.45 if dr>.85 else 0)+.15*(-ny if s<0 else ny),.18,1.1)
    for q in((-5,5),(4,6),(0,8)):
        m=np.hypot(X-tx-q[0],Y-ty-q[1])<4.2; al[m]=hexc("7a4a26"); a[m]=1; sh[m]=np.clip(.9-.12*(X[m]-tx-q[0])-.1*(Y[m]-ty-q[1]),.2,1)
    return al,a,sh
def scaled(H,**k):                                         # area-averaged to H rows, hard edge
    al,a,sh=palm(**k); h,w=a.shape; W=max(3,int(round(w*H/h))); ys=(np.arange(h)*H//h); xs=(np.arange(w)*W//w); o=np.zeros((H,W,5))
    for c,v in enumerate((al[...,0]*a,al[...,1]*a,al[...,2]*a,sh*a,a)): np.add.at(o[...,c],(ys[:,None],xs[None,:]),v)
    n=(np.bincount(ys,minlength=H)[:,None]*np.bincount(xs,minlength=W)[None,:]); m=o[...,4]/n>.42; aa=np.maximum(o[...,4:5],1e-6); return o[...,:3]/aa,o[...,3]/aa[...,0],m
