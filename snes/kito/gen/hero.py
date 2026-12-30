"""Kito's poses and pictures. every animation is a handful of curves; every frame is drawn at 17 headings and mirrored to 32"""
import numpy as np, ctypes as C, os, sys; from multiprocessing import Pool
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../build/"); f32=np.ctypeslib.ndpointer(np.float32,flags="C"); s,c,pi=np.sin,np.cos,np.pi
W=48; BOX=1.18; BASE=-.12; PITCH=.25
def pose(ball=0,roll=0,lean=0,bob=0,tw=0,hx=0,hz=0,fL=(-.115,.0,.05),fR=(.115,.0,.05),hL=(-.30,.05,.33),hR=(.30,.05,.33),pL=0,pR=0,tail=(0,0,0),scarf=(.6,0),blink=0,mouth=0,headp=0):
    sw,lift,curl=tail; t=[(0,-.10,.27)]; a=0
    for i in range(1,7): x,y,z=t[-1]; u=i/6; t.append((x+.10*s(sw*u*1.7),y-.098,max(z-.045*(1-1.9*u)+lift*.10*u+curl*.06*u*u,.045)))
    fl,ph=scarf; sc=[]
    for k in(0,1):
        p=[(.03-.09*k,-.15,.53)]
        for j in range(1,4): p.append((p[-1][0]+(.012-.03*k)*1.2+.03*s(ph+j*1.3+k),p[-1][1]-.115*fl-.012,p[-1][2]-.10*(1-fl)-.015+.045*s(ph+j*1.5+k*1.2)*fl))
        sc.append(p)
    v=[ball,roll,lean,bob,tw,hx,hz,*fL,*fR,*hL,*hR,pL,pR]+[q for p in t for q in p]+[q for k in sc for p in k for q in p]+[blink,mouth,headp,1]; return np.array(v,np.float32)
def frames():
    F=[]; name=[]
    def a(n,ps): name.append((n,len(F),len(ps))); F.extend(ps)
    a("IDLE",[pose(bob=0,hz=.012*s(k*pi/4),hL=(-.29,.05,.33+.012*s(k*pi/4+.6)),hR=(.29,.05,.33+.012*s(k*pi/4+.6)),tail=(.5*s(k*pi/4),0,.7),scarf=(.42,k*pi/4),blink=1 if k==7 else 0) for k in range(8)])
    def run(k,n=16):
        t=2*pi*k/n; f=lambda q:(.11,.25*c(q),.055+max(0,-s(q))*.17); l=f(t); r=f(t+pi); return pose(lean=.24,bob=.028*abs(s(t))+.012,tw=.22*c(t),headp=-.16,hz=.008*s(2*t),fL=(-l[0],l[1],l[2]),fR=r,hL=(-.27,-.20*c(t)+.03,.40+.06*abs(c(t))),hR=(.27,.20*c(t)+.03,.40+.06*abs(c(t))),pL=-.8*max(0,-s(t))*(1 if c(t)<0 else .1)+(.35 if c(t)>.6 else 0),pR=-.8*max(0,-s(t+pi))*(1 if c(t+pi)<0 else .1)+(.35 if c(t+pi)>.6 else 0),tail=(.55*s(t),.7,.6),scarf=(.95,t))
    a("RUN",[run(k) for k in range(16)])
    J=[pose(lean=.10,bob=.05,headp=-.25,fL=(-.12,.10,.20),fR=(.12,-.14,.06),pR=-.7,hL=(-.30,.12,.62),hR=(.32,-.06,.42),tail=(.3,-.4,0),scarf=(.55,1.0),mouth=1),pose(lean=.05,bob=.05,fL=(-.13,.12,.19),fR=(.13,.02,.17),hL=(-.36,.05,.52),hR=(.36,.05,.52),tail=(-.3,.6,.4),scarf=(.6,2.2),mouth=.6),pose(lean=-.08,bob=.05,headp=.18,fL=(-.14,.06,.12),fR=(.14,-.04,.09),hL=(-.35,.05,.66),hR=(.35,.05,.66),tail=(.2,1.7,.9),scarf=(.7,3.6),mouth=1)]; a("JUMP",[J[0],(J[0]+J[1])/2,J[1],(J[1]+J[2])/2,J[2]])
    a("ROLL",[pose(ball=1,roll=-k*2*pi/12) for k in range(12)])
    a("GLIDE",[pose(lean=.62,bob=.10,headp=-.62,fL=(-.12,-.26,.17),fR=(.12,-.26,.19),pL=-1.0,pR=-1.0,hL=(-.44,.06,.60+.02*q),hR=(.44,.06,.60+.02*q),tail=(.4*q,1.1,.2),scarf=(1.0,2.0+q*1.6)) for q in(-1,0,1)])
    a("SWIM",[pose(lean=.95,bob=-.10,headp=-.95,fL=(-.12,-.32,.22+.07*s(t)),fR=(.12,-.32,.22-.07*s(t)),pL=-1.2,pR=-1.2,hL=(-.30-.12*abs(s(t/2)),.16*c(t/2+.2),.62),hR=(.30+.12*abs(s(t/2)),.16*c(t/2+.2),.62),tail=(.8*s(t),.9,0),scarf=(.9,t)) for t in np.arange(8)*pi/4])
    a("SPIN",[pose(lean=.12,bob=.02,tw=.5,fL=(-.15,.10,.05),fR=(.15,-.08,.05),hL=(-.36,.12,.44),hR=(.34,.12,.46),tail=(.9,1.35,.1),scarf=(1,1.2),mouth=1)])
    a("CHEER",[pose(bob=.05*k,headp=-.12,hL=(-.27,.06,.80+.03*k),hR=(.27,.06,.80+.03*k),fL=(-.13,.04,.05+.05*k),fR=(.13,.04,.05+.05*k),tail=(.6*(2*k-1),.8,.8),scarf=(.5,k*2.0),mouth=1) for k in(0,.5,1)])
    a("HURT",[pose(lean=-.35,bob=.05,headp=.3,fL=(-.16,.16,.16),fR=(.16,.12,.12),hL=(-.36,.10,.62),hR=(.36,.10,.60),tail=(.2,1.2,.6),scarf=(.4,.5),mouth=1,blink=1)])
    return F,name
def one(q):
    p,h,w=q; L=C.CDLL(O+"kito.dylib"); L.draw.argtypes=[f32,C.c_float,C.c_float,C.c_int,C.c_float,C.c_float,C.c_int,f32]; assert L.psize()==len(p),(L.psize(),len(p)); o=np.zeros((w,w,4),np.float32); L.draw(p,h,PITCH,w,BOX,BASE,4 if w<100 else 3,o); return o
def tone(x): x=x*.92; return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)
if __name__=="__main__":
    from PIL import Image
    F,nm=frames(); print(len(F),nm)
    if len(sys.argv)>1:
        pick=[(0,5),(0,8),(5,2),(8,6),(12,7),(14,1),(15,4),(21,2),(23,6),(27,3),(28,8),(30,8)]
        with Pool(8) as P: r=P.map(one,[(F[a],h*pi/8,192) for a,h in pick]); sm=P.map(one,[(F[a],h*pi/8,48) for a,h in pick])
        f=lambda q:np.where(q[...,3:]>.5,tone(q[...,:3]),[.45,.62,.42]); im=np.concatenate([np.concatenate([f(q) for q in r[i:i+6]],1) for i in(0,6)]); im2=np.concatenate([np.concatenate([np.kron(f(q),np.ones((4,4,1))) for q in sm[i:i+6]],1) for i in(0,6)]); Image.fromarray((np.concatenate([im,im2])*255).astype(np.uint8)).save(O+"hero_t.png")
    else:
        with Pool(8) as P: r=P.map(one,[(p,h*pi/16,W) for p in F for h in range(17)],chunksize=4)
        np.savez_compressed(O+"hero.npz",A=np.array(r,np.float16),names=np.array([n for n,_,_ in nm]),start=[a for _,a,_ in nm],num=[b for _,_,b in nm])
