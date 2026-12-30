import sys,numpy as np; sys.path.insert(0,"gen"); import view as V, rays as RY
r=np.random.default_rng(1); H=V.W["H"]; N=40; D=[]
while len(D)<N:
    x,y=r.integers(20,236,2)
    if H[y,x]<13 or H[y,x]>120: continue
    a=int(r.integers(0,768)); o,cl=V.fb(*V.behind(x,y,a),a); 
    e=np.concatenate([cl.astype(int),((o!=0).sum(1)*0+RY.R-(o!=0).sum(1))[:,None]],1); D.append(-np.diff(e,axis=1))
D=np.array(D); print("land dots/col",D.sum(2).mean())
two=RY.two.astype(bool)
for nm,m in(("near two-row steps",two),("rest",~two)):
    d=D[:,:,m]; u=np.ceil(d/2).astype(int) if m is two else d; h=np.bincount(np.minimum(u,8).ravel(),minlength=9)/u.size; print(nm,"units per step",np.round(h,3),"mean",u.mean().round(3))
def cost(first,nxt,nxt2=None): pass
u=np.where(two,np.ceil(D/2),D).astype(int)
n=u.size; nz=u>0; tw=np.broadcast_to(two,u.shape); w=np.where(tw,5,0)
# first test 13 when it fails; a pair = 5+5+2+5+[5+3+2]+2+[5+3+2]+3, a lone one 5+5+2+5+[10]+3
pair=u//2; odd=u%2; cyc=(pair*42+odd*30+(odd==0)*13+w*u).sum(); print("K %d near %d: %.0f cycles = %.2f frames"%(RY.K,RY.NEAR2,cyc/N,cyc/N*6*1.04/357368))

