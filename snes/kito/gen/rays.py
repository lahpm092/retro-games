"""the camera, worked out once: 768 headings x K steps of cell offsets, and for every camera height the lowest cell height that shows in each row"""
import numpy as np, os
A=768; COLS=128; R=80; F=COLS/(np.pi/3)
K=int(os.environ.get("KK",50)); R0,R1=13.0,152.0
rk=R0*(R1/R0)**(np.arange(K)/(K-1)); NEAR2=int(os.environ.get("N2",20))                       # the first steps paint two rows at a time
DH=22.0                                                             # the hero stands this far from the camera
band=np.where(rk<46,0,np.where(rk<92,1,2)).astype(np.uint8); two=(np.arange(K)<NEAR2).astype(np.uint8); pri=(rk<DH-.6).astype(np.uint8)
HOR=20
def offsets():
    r=np.random.default_rng(3); th=np.arange(A)*2*np.pi/A; dx,dy=np.sin(th)[:,None],-np.cos(th)[:,None]; at=lambda f,l:np.stack([np.round(dy*f+dx*l),np.round(dx*f-dy*l)])
    q=at(rk,0); J=lambda a,b:r.uniform(a,b,(A,K))                        # colour comes from the cell itself or its neighbour, the second dot's from just behind it, so a wall keeps its own colours
    c=at(rk+J(-.3,.5),J(-.36,.36)); d=at(rk+J(.45,1.35),J(-.45,.45)); return [(v[0]*256+v[1]).astype(np.int32) for v in(q,c,d)]
def rows(ch,hor=HOR):                                               # T[k][0]=never, T[k][y+1] for row y
    y=np.arange(R)[None]; t=np.ceil(ch-4*(y+.5-hor)*rk[:,None]/F); T=np.full((K,R+1),255,np.uint8); T[:,1:]=np.clip(t,0,255); return T
