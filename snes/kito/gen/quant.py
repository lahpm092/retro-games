"""learn 127 ways of answering to a day of light. one code per cell; the clock only changes the palette.
-> build/quant.npz: C (3 bands x 256 x 256 codes), P (64 x 128 x 3 in 0..31), tiles, palm codes"""
import numpy as np, os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy import ndimage as nd; import light as LT, palm as PM
O=LT.O; T=64; NW=32; K=127-NW
FOG=[0,.13,.32]                                     # haze of the three distance bands
def km(X,w,k,it=40,seed=1):
    r=np.random.default_rng(seed); n=len(X); c=[X[r.integers(n)]]; d=((X-c[0])**2).sum(1)*1.0
    for _ in range(k-1): p=d*w; c.append(X[r.choice(n,p=p/p.sum())]); d=np.minimum(d,((X-c[-1])**2).sum(1))
    c=np.array(c)
    for i in range(it):
        a=assign(X,c); m=np.bincount(a,w,k); s=np.stack([np.bincount(a,w*X[:,j],k) for j in range(X.shape[1])],1); g=m>0; c[g]=s[g]/m[g,None]
        if (~g).any(): e=((X-c[a])**2).sum(1)*w; c[~g]=X[np.argsort(e)[-(~g).sum():]]
    return c,assign(X,c)
def assign(X,c): return np.concatenate([(((q**2).sum(1)[:,None]-2*q@c.T)+(c**2).sum(1)).argmin(1) for q in np.array_split(X,max(1,len(X)//8192))])
def calm(R,H,canopy):                               # the top edge of a cliff paints the whole cliff below it: even out its colour, along the edge and per side
    H=H.astype(float); drop=H-nd.minimum_filter(H,3,mode="wrap"); hh=nd.gaussian_filter(H/4,.45); gx=nd.sobel(hh,1,mode="wrap")/8; gy=nd.sobel(hh,0,mode="wrap")/8; n=np.hypot(gx,gy)+.35; nx,ny=gx/n,gy/n; w=np.zeros_like(H); o=np.zeros_like(R)
    for dy in range(-3,4):
        for dx in range(-3,4):
            ro=lambda a:np.roll(a,(dy,dx),(-2,-1)); g=np.exp(-(dx*dx+dy*dy)/7-((ro(H)-H)/7)**2-((ro(nx)-nx)**2+(ro(ny)-ny)**2)*2.2); w+=g; o+=np.roll(R,(dy,dx),(1,2))*g[None,...,None]
    k=np.clip((drop-6)/10,0,1)*np.where(canopy,.3,.92); return R*(1-k[None,...,None])+(o/w[None,...,None])*k[None,...,None]
def main():
    R=np.load(O+"light.npz")["rad"]; W=np.load(O+"world.npz"); R=np.where((W["water"]|W["lava"]|W["fall"])[None,...,None],R,calm(R,W["H"],W["canopy"])); water=W["water"]; N=256; fall=W["fall"]; lava=W["lava"]; foam=W["foam"]; dep=W["depth"]
    hz=np.array([LT.key(t,LT.HOR) for t in range(T)])**(1/2.2); sunc=np.array([LT.key(t,LT.SUNC)*.5+LT.key(t,LT.MOON)*.9 for t in range(T)])
    H1=nd.uniform_filter(W["H"].astype(float),3,mode="wrap"); mx=nd.maximum_filter(W["H"],2,mode="wrap"); H1=np.where(mx-H1>10,W["H"],H1); H1=np.where(water,W["H"],H1)
    blur=[R,nd.uniform_filter(R,(0,2,2,0),mode="wrap"),nd.uniform_filter(R,(0,3,3,0),mode="wrap")]
    V=[(b*(1-f)+hz[:,None,None]*f) for b,f in zip(blur,FOG)]; fluid=water|lava|fall
    al,sh,m=PM.scaled(64); pt=[]
    for t in range(T):
        su=LT.key(t,LT.SUNC); d=LT.sun(t); up=.35+.5*max(d[2]/np.linalg.norm(d),0); mo=LT.key(t,LT.MOON)*.5; am=LT.key(t,LT.AMB); pt.append(LT.tone(al*(sh[...,None]*(su*up+mo)+am*(.35+.5*sh[...,None]))))
    pt=np.array(pt); px=pt[:,m].transpose(1,0,2); land=~fluid
    X=np.concatenate([v.transpose(1,2,0,3).reshape(N*N,T*3)[land.ravel()] for v in V]+[px.reshape(-1,T*3)]).astype(np.float32); nl=int(land.sum())
    wt=np.concatenate([np.full(nl,q) for q in(1.0,.42,.22)]+[np.full(len(px),3.0)])
    mu=X.mean(0); G=X-mu; ev,U=np.linalg.eigh(np.cov(G[::7].T)); U=U[:,::-1][:,:14]; Z=G@U; print("14 numbers keep %.2f %% of the light"%(100*Z.var(0).sum()/G.var(0).sum()))
    c,a=km(Z,wt,K); s=np.stack([np.bincount(a,wt*X[:,j],K) for j in range(X.shape[1])],1)/np.maximum(np.bincount(a,wt,K),1e-9)[:,None]
    lum=s.reshape(K,T,3)[:,30]@np.array([.3,.59,.11]); o=np.argsort(lum); inv=np.argsort(o); s=s[o]; a=inv[a]+1
    err=((X-s[a-1])**2).mean(1); print("rms error of a land cell over the whole day: %.3f of full scale"%np.sqrt((err*wt).sum()/wt.sum()))
    S=np.zeros((128,T,3)); S[1:K+1]=s.reshape(K,T,3); C=np.zeros((3,N*N),np.uint8)
    for b in range(3): C[b,land.ravel()]=a[b*nl:(b+1)*nl]
    C=C.reshape(3,N,N); tiles=np.zeros((256,8,8),np.uint8)
    # land: 2 x 2 dots, grain from the nearest darker and lighter answers, so the mean stays
    Y=S@np.array([.3,.59,.11]); D=((S[1:K+1,None]-S[None,1:K+1])**2).mean((2,3)); dl=(Y[None,1:K+1]-Y[1:K+1,None]).mean(2); np.fill_diagonal(D,9)
    for i in range(1,K+1):
        dn=np.where((dl[i-1]<-.008)&(dl[i-1]>-.05),D[i-1],9); up=np.where((dl[i-1]>.008)&(dl[i-1]<.05),D[i-1],9); lo=dn.argmin()+1 if dn.min()<.0022 else i; hi=up.argmin()+1 if up.min()<.0022 else i
        q=[[[i,lo],[hi,i]],[[hi,i],[i,lo]],[[i,i],[lo,hi]],[[lo,i],[hi,i]]][i&3]; tiles[i]=np.kron(np.array(q),np.ones((4,4),int))
    # what moves: a code is a place in a wave, the 16 sampling phases of its tile run the wave. one register write moves the whole sea
    Yy,Xx=np.mgrid[0:N,0:N].astype(float); r=np.random.default_rng(9); ns=nd.gaussian_filter(r.normal(size=(N,N)),5,mode="wrap"); ns/=ns.std(); n2=nd.gaussian_filter(r.normal(size=(N,N)),1.6,mode="wrap"); n2/=n2.std()
    wave=((Xx*3+Yy*5)*np.pi*2/64+1.7*ns+.9*n2)/(2*np.pi)%1; at=K+1
    def group(mask,bands,n,ramp):                       # ramp(u)->(T,3), u = place in the wave 0..1
        nonlocal at
        for j in range(n): S[at+j]=np.clip(ramp(j/n),0,1)
        for b in bands: C[b][mask]=at+np.floor(wave[mask]*n).astype(int)%n
        for j in range(n):
            for ph in range(16):
                for qy in(0,1):
                    for qx in(0,1): tiles[at+j,qy*4+ph//4,qx*4+ph%4]=at+int(np.floor(j+ph*n/16+(qx*.35+qy*.5)*n/6))%n
        at+=n
    def sea(mask,b,hiA,loA):
        base=V[b][:,mask].mean(1); gl=np.clip(hz*.55+(np.clip(sunc,0,1)**(1/2.2))*.55,0,1)
        def f(u):
            w=np.cos(2*np.pi*u); return base*(1-loA*max(-w,0))+(gl-base)*(hiA*max(w,0)**2.2)
        return f
    dp=water&~foam&(dep>7); md=water&~foam&(dep<=7)&(dep>2.5); sw=water&~foam&(dep<=2.5)
    group(dp,[0],8,sea(dp,0,.38,.10)); group(md,[0],5,sea(md,0,.30,.06)); group(sw,[0],3,sea(sw,0,.30,.04)); group(dp|md,[1],3,sea(dp,1,.20,.05)); group(sw,[1],1,sea(sw,1,0,0)); group(dp|md,[2],3,sea(dp,2,.12,.03)); group(sw,[2],1,sea(sw,2,0,0))
    group(foam,[0,1,2],2,lambda u:V[0][:,foam].mean(1)*(1-.13*(u>.3))); fw=V[0][:,fall].mean(1); group(fall,[0,1,2],3,lambda u:fw*(1-.35*u)); 
    group(lava,[0,1,2],3,lambda u:np.array([[1,.32+.5*u,.05+.25*u]]*T)); print("codes used",at-1,"of 127")
    tiles[128:]=tiles[:128]|128; pc=np.zeros(m.shape,np.uint8); pc[m]=a[3*nl:]
    np.savez(O+"quant.npz",C=C,H1=H1.astype(np.uint8),P=np.clip(np.round(S.transpose(1,0,2)*31),0,31).astype(np.uint8),tiles=tiles,S=S.astype(np.float32),K=K)
if __name__=="__main__": main()
