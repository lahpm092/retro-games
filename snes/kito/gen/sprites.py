"""pictures -> console sprites. hero frames, things on the island, signs. palettes follow the clock like the land does"""
import numpy as np, os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import hero as HR, light as LT
O=LT.O
def kmeans(X,w,k,it=30,seed=0):
    r=np.random.default_rng(seed); c=[X[r.integers(len(X))]]; d=((X-c[0])**2).sum(1)
    for _ in range(k-1): p=d*w; c.append(X[r.choice(len(X),p=p/p.sum())]); d=np.minimum(d,((X-c[-1])**2).sum(1))
    c=np.array(c)
    for _ in range(it):
        a=((X[:,None]-c[None])**2).sum(2).argmin(1); m=np.bincount(a,w,k); g=m>0; c[g]=np.stack([np.bincount(a,w*X[:,j],k) for j in range(3)],1)[g]/m[g,None]
    return c
def rim(rgb,a,dark=.42):                                      # one darker dot all round the figure
    m=a>.5; p=np.pad(m,1); inn=p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]; e=m&~inn; o=rgb.copy(); o[e]*=dark; return o,m
def quant(imgs,k=15,sub=60000,seed=0,boost=None):             # shared colours for many pictures: list of (rgb 0..1, mask) -> index pictures
    X=np.concatenate([i[m] for i,m in imgs]); r=np.random.default_rng(1); Y=X[r.permutation(len(X))[:sub]]; w=np.ones(len(Y)); w*=1+2.2*(Y.max(1)-Y.min(1)); c=kmeans(Y,w,k,seed=seed); o=c@np.array([.3,.59,.11]); c=c[np.argsort(o)]
    out=[]
    for i,m in imgs: q=np.zeros(m.shape,np.uint8); q[m]=((i[m][:,None]-c[None])**2).sum(2).argmin(1)+1; out.append(q)
    return out,np.clip(np.round(c*31),0,31)/31
def tile4(q):                                                  # 8 x 8 indices -> 32 bytes
    b=((q[...,None]>>np.arange(4))&1).astype(np.uint8); pl=np.packbits(b.transpose(2,0,1),axis=2)[...,0]; o=np.zeros(32,np.uint8); o[0:16:2]=pl[0]; o[1:16:2]=pl[1]; o[16::2]=pl[2]; o[17::2]=pl[3]; return o.tobytes()
def hero_bytes(q):                                             # 48 x 48: six rows of six tiles, row by row
    return b"".join(tile4(q[y:y+8,x:x+8]) for y in range(0,48,8) for x in range(0,48,8))
def relight(pal,t,shade=0,glow=0):                             # a day's colour (0..1 display) seen at time t
    lin=pal**2.2; ref=LT.key(32,LT.SUNC)*.75+LT.key(32,LT.AMB); su=LT.key(t,LT.SUNC)*.75*(1-shade)+LT.key(t,LT.MOON)*1.2*(1-shade*.6)+LT.key(t,LT.AMB)*(1.0+.25*shade); f=su/ref; f=np.maximum(f,.085)
    r=np.clip(lin*f*1.03,0,1); r=r*(1-glow)+lin*glow; return np.clip(r,0,1)**(1/2.2)
def hero():
    Z=np.load(O+"hero.npz"); A=Z["A"].astype(np.float32); im=[]
    for q in A: g=HR.tone(q[...,:3]); l=g@np.array([.3,.59,.11],np.float32); g=np.clip(l[...,None]+(g-l[...,None])*1.18,0,1); im.append(rim(g,q[...,3]))
    q,c=quant(im,seed=3); return q,c
if __name__=="__main__":
    from PIL import Image
    q,c=hero(); P=np.r_[[[.35,.55,.35]],c]; n=len(q)//9; sel=[4,5,6,8,12,15,16,21,23,27]; im=np.concatenate([np.concatenate([P[q[f*9+h]] for h in range(9)],1) for f in sel]); Image.fromarray((im*255).astype(np.uint8)).resize((im.shape[1]*3,im.shape[0]*3),0).save(O+"hero_q.png"); print(n,"frames",n*9*1152,"bytes")
