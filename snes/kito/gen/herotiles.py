"""Kito's 969 pictures as words over a shared alphabet of 8 x 8 tiles, one alphabet per group of headings"""
import numpy as np, os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sprites as SP
HD=17
def cost(c,clear=.30):                                          # how wrong is colour b where a belongs? 0 = see-through
    p=np.r_[[[0,0,0]],c]; w=np.array([.5,.75,.4]); d=(((p[:,None]-p[None])**2)*w).sum(2); d[0,:]=clear; d[:,0]=clear; d[0,0]=0; return d.astype(np.float32)
def cut(q): n=len(q); return q.reshape(n,6,8,6,8).transpose(0,1,3,2,4).reshape(-1,64)
def alphabet(t,k,D,it=14):                                      # Lloyd's on index pictures: assign to the cheapest word, then each dot of a word votes for its cheapest colour
    u,inv,cnt=np.unique(t,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); cnt=cnt.astype(np.float32)
    if len(u)<=k: return u,inv
    L,V=np.linalg.eigh(-.5*(np.eye(16)-1/16)@D@(np.eye(16)-1/16)); g=V*np.sqrt(np.maximum(L,0)); E=g[:,-5:].astype(np.float32)   # colours as points whose distances are the costs
    X=E[u].reshape(len(u),-1); bl=np.nonzero((u==0).all(1))[0]; r=np.random.default_rng(4); pick=[int(bl[0])] if len(bl) else [0]; w=cnt.copy(); w[bl]=1
    d=((X-X[pick[0]])**2).sum(1)
    while len(pick)<k:                                           # spread the first guesses out
        c=r.choice(len(u),size=min(64,k-len(pick)),replace=False,p=(d*w)/(d*w).sum()) if (d>0).sum()>64 else np.nonzero(d>0)[0][:k-len(pick)]
        if len(c)==0: break
        pick+=list(c); d=np.minimum(d,np.maximum((X**2).sum(1)[:,None]+(X[c]**2).sum(1)[None]-2*X@X[c].T,0).min(1)); d[pick]=0
    W=u[pick].copy(); S=E@E.T
    for i in range(it):
        Y=E[W].reshape(len(W),-1); dd=(X**2).sum(1)[:,None]+(Y**2).sum(1)[None]-2*X@Y.T; a=dd.argmin(1); m=dd[np.arange(len(u)),a]
        if i==it-1: break
        H=np.zeros((len(W),64,16),np.float32); np.add.at(H,(a[:,None],np.arange(64)[None],u),cnt[:,None]); new=(H@D).argmin(2).astype(W.dtype); used=np.bincount(a,minlength=len(W))>0; W[used]=new[used]
        e=np.nonzero(~used)[0]
        if len(e): W[e]=u[np.argsort(-m*w)[:len(e)]]
        W[0]=0
    return W,a[inv]
def groups(n): return np.minimum(np.arange(HD)*n//HD,n-1)
def pack(q,c,banks=2,words=2048):
    D=cost(c); g=groups(banks); h=np.arange(len(q))%HD; A=[]; I=np.zeros((len(q),36),int)
    for b in range(banks): s=g[h]==b; W,a=alphabet(cut(q[s]),words,D); A.append(W); I[s]=a.reshape(-1,36)
    return A,I,g
def unpack(A,I,g):
    o=np.zeros((len(I),48,48),np.uint8)
    for i in range(len(I)): o[i]=A[g[i%HD]][I[i]].reshape(6,6,8,8).transpose(0,2,1,3).reshape(48,48)
    return o
if __name__=="__main__":
    from PIL import Image
    q,c=SP.hero(); q=np.array(q); P=np.r_[[[.35,.55,.35]],c]; t=cut(q); print(len(q),"pictures,",len(q)*1152,"bytes plain, distinct tiles",len(np.unique(t,axis=0))); sel=[8*HD+3,12*HD+8,16*HD+13,24*HD+5,31*HD+4,42*HD+2,47*HD+9,53*HD+16]; rows=[np.concatenate([P[q[i]] for i in sel],1)]
    for b in(1,2,3,4):
        A,I,g=pack(q,c,b); r=unpack(A,I,g); m=(q>0)|(r>0); e=P[q]-P[r]; mse=(e[m]**2).mean(); print(b,"banks: %d bytes, %.1f times smaller, psnr on the figure %.1f dB, wrong outline %.2f %% of dots"%(b*65536+len(q)*72,len(q)*1152/(b*65536+len(q)*72),-10*np.log10(mse),100*((q>0)!=(r>0)).sum()/(q>0).sum())); rows.append(np.concatenate([P[r[i]] for i in sel],1))
    im=np.concatenate(rows); Image.fromarray((im*255).astype(np.uint8)).resize((im.shape[1]*4,im.shape[0]*4),0).save("build/ht.png")
