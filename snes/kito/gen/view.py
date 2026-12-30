"""pictures from the exact model: view.py out.png  x,y,heading(0-767),tod ..."""
import numpy as np, ctypes as C, os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rays as RY, light as LT; O=LT.O
u8=np.ctypeslib.ndpointer(np.uint8,flags="C"); i32=np.ctypeslib.ndpointer(np.int32,flags="C"); L=C.CDLL(O+"core.dylib")
L.render.argtypes=[u8,u8,i32,i32,i32,C.c_int,C.c_int,u8,u8,u8,u8,C.c_int,C.c_int,C.c_int,C.c_int,u8,u8]
W=np.load(O+"world.npz"); Q=np.load(O+"quant.npz"); Hm=np.concatenate([W["H"].ravel(),Q["H1"].ravel()]); Cm=np.ascontiguousarray(Q["C"].ravel()); OF,OC,OD=RY.offsets()
def fb(cx,cy,ch,a0):
    o=np.zeros((RY.COLS,RY.R),np.uint8); cl=np.zeros((RY.COLS,RY.K),np.uint8); L.render(Hm,Cm,OF,OC,OD,RY.K,RY.A,RY.band,RY.two,RY.pri,RY.rows(ch),RY.R,RY.COLS,(int(cy)&255)*256+(int(cx)&255),a0,o,cl); return o,cl
def sky(t,hor=RY.HOR,R=RY.R):
    z,h=[LT.key(t,k)**(1/2.2) for k in(LT.ZEN,LT.HOR)]; y=np.arange(2*R); u=np.clip(1-(y/(2*hor+6)),0,1)**.8; return h*(1-u[:,None])+z*u[:,None]
def show(o,t,ph=0,x=1):
    t=int(t)&63; P=Q["P"][t]*(255/31); b=o[:,::-1].T; tl=Q["tiles"]; im=np.zeros((2*RY.R,2*RY.COLS,3)); sk=sky(t)*255
    for qy in(0,1):
        for qx in(0,1): im[qy::2,qx::2]=P[tl[b,qy*4+(ph>>2),qx*4+(ph&3)]&127]
    m=np.kron(b,np.ones((2,2)))==0; im=np.where(m[...,None],sk[:,None],im); return np.clip(im,0,255).astype(np.uint8)
def behind(hx,hy,a0,hc=26):                                          # camera DH cells behind the hero, looking along a0+64
    th=(a0+RY.COLS/2)*2*np.pi/RY.A; cx,cy=hx-np.sin(th)*RY.DH,hy+np.cos(th)*RY.DH; g=int(W["H"][int(hy)&255,int(hx)&255]); c=int(Hm[(int(round(cy))&255)*256+(int(round(cx))&255)]); return round(cx),round(cy),min(max(g+hc,c+10),254)
if __name__=="__main__":
    from PIL import Image
    ims=[]
    for s in sys.argv[2:]:
        hx,hy,hd,t=[float(q) for q in s.split(",")]; a0=int(hd)-64; o,_=fb(*behind(hx,hy,a0),a0); im=show(o,t); ims.append(im)
    n=min(3,len(ims)); rows=[np.concatenate(ims[i:i+n]+[np.zeros_like(ims[0])]*(n-len(ims[i:i+n])),1) for i in range(0,len(ims),n)]; im=Image.fromarray(np.concatenate(rows)); im.resize((im.width*2,im.height*2),0).save(sys.argv[1])
    print("per column: steps %.0f, single rows %.0f, double %.0f"%tuple(np.array((C.c_long*4).in_dll(L,"ops")[:3])/len(ims)/RY.COLS))
