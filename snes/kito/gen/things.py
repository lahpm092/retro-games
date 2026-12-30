"""where things are, the compiled palms, the sprite banks -> more banks + tables2.inc"""
import numpy as np, os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rays as RY, light as LT, palm as PM, sprites as SP, herotiles as HT, hero as HR, objs as OB, romdata as RD
from scipy import ndimage as nd
O=LT.O; put=RD.put; le=RD.le; DEF=RD.DEF
B_ABC,B_HIDX,B_OBJ,B_PALM,B_SHADE=0xEF,0xF2,0xF4,0xF5,0xF7; ABCS=3   # Kito: three alphabets of 2048 tiles, and his pictures written in them
SIZES=[64,54,46,39,33,28,24,20,17,14,12,10]; PALMH=9.5
W=np.load(O+"world.npz"); H=W["H"]
def h(x,y): return int(H[int(y)&255,int(x)&255])
def seeds():
    S=[]
    def row(pts,n,dz=5):
        p=np.array(pts,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
        for u in np.linspace(0,L[-1],n): x,y=[np.interp(u,L,p[:,i]) for i in(0,1)]; S.append((int(round(x)),int(round(y)),h(round(x),round(y))+dz))
    row([(124,204),(128,199),(134,195),(142,189)],7); row([(152,160),(150,147),(158,142)],6); row([(178,143),(190,146)],4)
    row([(143,126),(132,122),(118,120),(104,117)],8); row([(82,104),(82,93)],6); row([(76,133),(66,141)],4)
    for a in range(8): S.append((int(round(206+8*np.cos(a*np.pi/4+.4))),int(round(146+8*np.sin(a*np.pi/4+.4))),75))      # round the dial
    import importlib; vs=[]                                    # up the mountain's path
    for i in range(4,140,9):
        u=i/139; a=2.2+u*2.35*2*np.pi; r=47-36.5*u**.85; x,y=182+r*np.cos(a),74+r*np.sin(a); S.append((int(round(x)),int(round(y)),h(round(x),round(y))+5))
    for x,y in((112,146),(121,141),(130,146),(127,155),(117,158)): S.append((x,y,h(x,y)+6))
    for x,y in((50,184),(36,170),(60,166),(56,132),(72,150)): S.append((x,y,h(x,y)+6))
    for x,y in((62,67),(102,67),(62,98),(102,98)): S.append((x,y,h(x,y)+5))
    row([(110,44),(124,38),(140,40)],6); row([(160,214),(178,210)],4); row([(114,192),(119,208),(112,226)],5,3)
    for a in range(5): S.append((int(round(26+6*np.cos(a*1.2566))),int(round(24+6*np.sin(a*1.2566))),h(26+6*np.cos(a*1.2566),24+6*np.sin(a*1.2566))+5))
    for x,y in((166,106),(160,102),(228,150),(222,128),(94,186),(84,196),(30,130),(100,28),(206,186),(214,112)): S.append((x,y,h(x,y)+5))
    S=[tuple(s) for s in dict.fromkeys(S)]; print("seeds placed",len(S)); return S[:100]
STONES=[(82,82,h(82,82)+4),(188,81,h(188,81)+4),(122,150,h(122,150)+4),(206,152,h(206,152)+4),(44,146,h(44,146)+4),(26,24,h(26,24)+4),(158,196,h(158,196)+4),(126,42,h(126,42)+5)]
CRABS=[(116,40),(132,36),(142,44),(120,30),(106,38),(134,48),(152,222),(190,206),(68,182),(222,170)]
def palms():
    Q=np.load(O+"quant.npz"); S=Q["S"][1:int(Q["K"])+1]; data=bytearray(); W2=[]; heads=[]; tot=0
    for H0 in SIZES:
        al,sh,m=PM.scaled(H0); px=[]
        for t in range(0,64,4):
            su=LT.key(t,LT.SUNC); d=LT.sun(t); up=.35+.5*max(d[2]/np.linalg.norm(d),0); mo=LT.key(t,LT.MOON)*.5; am=LT.key(t,LT.AMB); px.append(LT.tone(al*(sh[...,None]*(su*up+mo)+am*(.35+.5*sh[...,None]))))
        px=np.array(px).transpose(1,2,0,3).reshape(*m.shape,-1); s=S[:,::4].reshape(len(S),-1); code=((px[:,:,None]-s[None,None])**2).sum(3).argmin(2)+1; near=H0>=54; w=m.shape[1]; cols=[]
        for x in range(w):
            y=H0-1; runs=[]
            while y>=0:
                if m[y,x]:
                    y0=y
                    while y>=0 and m[y,x]: y-=1
                    c=b"".join(bytes((0xa9,int(code[r,x])|(128 if near else 0),0x8d,0x80,0x21)) for r in range(y0,y,-1))+b"\x6b"; runs.append((H0-1-y0,y0-y,c)); tot+=y0-y
                else: y-=1
            cols.append(runs)
        ptr=[]
        for runs in cols:
            pos=[]
            for s0,n,c in runs: pos.append((s0,n,0x100+len(data))); data+=c
            ptr.append(0x100+len(data)); 
            for s0,n,a in pos: data+=bytes((s0,n))+le(a,2)
            data+=b"\xff\xff"
        heads.append((0x100+len(data),w)); 
        for p in ptr: data+=le(p,2)
    hd=b"".join(le(a,2)+le(w,2) for a,w in heads); put(B_PALM,hd,0); put(B_PALM,data,0x100); print("palms: %d dots compiled, %d bytes"%(tot,len(data)))
def build(): 
    q,c=SP.hero(); n=len(q); 
    A,I,hg=HT.pack(np.array(q),c,ABCS)
    for b,al in enumerate(A): put(B_ABC+b,b"".join(SP.tile4(t.reshape(8,8)) for t in al),0)
    for i,w in enumerate(I): put(B_HIDX+i//910,(w*32).astype("<u2").tobytes(),(i%910)*72)
    np.savez_compressed(O+"herotiles.npz",r=HT.unpack(A,I,hg)); print("Kito: %d pictures, %d bytes plain, %d packed"%(n,n*1152,sum(len(al) for al in A)*32+n*72))
    for nm,st,num in HR.frames()[1]: DEF["HF_"+nm]=st
    VR,P,D=OB.build(); DEF.update(D); P[0]=c; put(B_OBJ,b"".join(SP.tile4(t) for t in VR),0)
    GL={0:0,1:.05,2:.72,3:1,4:1,5:0,6:.1,7:0}; 
    for sh,bank in((0,RD.B_SPAL),(1,B_SHADE)):
        o=np.zeros((256,8,16,3)); 
        for t in range(256):
            for k,v in P.items(): 
                r=SP.relight(np.asarray(v),t/4,shade=sh if k==0 else 0,glow=GL[k])
                if k==5: hz=LT.key(t/4,LT.HOR)**(1/2.2); ze=LT.key(t/4,LT.ZEN)**(1/2.2); u=np.asarray(v).mean(1)[:,None]; r=np.clip((ze*(1-u)+hz*u)*.55+r*.55,0,1)
                o[t,k,1:1+len(r)]=r
        put(bank,RD.bgr(np.clip(np.round(o*31),0,31)).tobytes())
    # is a cell in the shade at this hour? ask its own answer to the light
    Q=np.load(O+"quant.npz"); S=Q["S"]; lum=S@np.array([.3,.59,.11]); sh=np.zeros((64,128),np.uint8); W0=Q["C"][0].ravel(); cnt=np.bincount(W0,minlength=128)
    mx=lum[:,28:36].max(1); K=int(Q["K"])
    for t in range(64):
        rel=lum[1:K+1,t]/np.maximum(mx[1:K+1],.02); med=np.sort(rel)[int(.72*K)]; sh[t,1:K+1]=(rel<med*.70)&(LT.key(t,LT.SUNC).max()>.4)
    put(B_OBJ,sh.tobytes(),0x4000); DEF["ShadeT"]=(B_OBJ<<16)+0x4000
    palms(); s=[]
    by=lambda n,v:s.append(n+":\n"+"\n".join(" db "+",".join("$%02x"%(int(x)&255) for x in v[i:i+24]) for i in range(0,len(v),24)))
    wd=lambda n,v:s.append(n+":\n"+"\n".join(" dw "+",".join("$%04x"%(int(x)&65535) for x in v[i:i+16]) for i in range(0,len(v),16)))
    SD=seeds(); T=W["trees"]; PL=[(int(x),int(y),h(x,y)) for x,y,_ in T]
    for n,v in(("Seed",SD),("Stone",STONES),("Crab",[(x,y,0) for x,y in CRABS]),("Palm",PL)): [by(n+a,[q[i] for q in v]) for i,a in enumerate("XYZ")]; by(n+"Xp",[q[0]+2 for q in v]); DEF["N_"+n.upper()]=len(v)
    zi=np.arange(1024); z=np.maximum(zi,1)*32/254; wd("InvR",np.minimum(np.round(524288/np.maximum(zi,1)),65535)); wd("InvV",np.minimum(np.round(485*256/np.maximum(zi,1)),65535)); by("InvA",np.minimum(np.round(16256/np.maximum(zi,1)),255)); by("InvL",np.minimum(np.round(2*RY.F*8*254/32/np.maximum(zi,1)),255))
    by("HBankT",[B_ABC+int(g) for g in hg]); by("BallT",[DEF["HF_ROLL"]+int(k*60/64)%12 for k in range(64)]); by("PingT",[0,1,2,1]); by("AtanPx",np.round(np.arctan(np.arange(192)/256)*RY.F*2)); 
    sl=[0]*256; 
    for i in range(256):
        zz=(i*4+2)*32/254; j=0
        for q,k in enumerate(RD.SLICES):
            if RY.rk[k]<=zz-.8: j=q+1
        sl[i]=j
    by("SliceOf",sl); rows=RY.F*PALMH/np.maximum((zi[::4]+2)*32/254,.1); by("PalmOf",[int(np.argmin(np.abs(np.log(np.array(SIZES)/r)))) if r>8.6 else 255 for r in rows])
    th=np.arange(960)*2*np.pi/RY.A; by("Sin8",np.round(np.sin(th)*127)); by("NearR",[int(np.floor(q)) for q in RY.rk])
    # the sun and the moon on the sky: heading and height
    sx=[];sy=[];mxx=[];my=[]
    for t in range(256):
        d=LT.sun(t/4); up=np.sin((t/4-13)/38*np.pi) if 12<=t/4<=52 else -1; sx.append(int(round(np.arctan2(d[0],-d[1])/(2*np.pi)*RY.A))%RY.A); sy.append(int(round(30-34*max(up,-.6)**1 if up>0 else 34+60*min(-up,.5))) if up>-1 else 99)
        d=LT.moon(t/4); q=((t/4-51)%64)/26; up=np.sin(q*np.pi) if q<=1 else -1; mxx.append(int(round(np.arctan2(d[0],-d[1])/(2*np.pi)*RY.A))%RY.A); my.append(int(round(30-26*up)) if up>0 else 99)
    wd("SunHd",sx); by("SunY",sy); wd("MoonHd",mxx); by("MoonY",my)
    r=np.random.default_rng(4); SK=lambda v,m:(np.asarray(v)*16+1024+m*8)%12288; wd("StarHd",SK(np.sort(r.integers(0,768,24)),0)); by("StarY",r.integers(1,30,24)); wd("CloudHd",SK([20,130,235,350,470,600,690],-24)); by("CloudY",[8,2,12,5,14,3,10])
    open(O+"tables2.inc","w").write("\n".join(s)+"\n"); DEF["B_HIDX"]=B_HIDX; DEF["B_OBJ"]=B_OBJ; DEF["B_PALM"]=B_PALM; DEF["B_SHADE"]=B_SHADE
if __name__=="__main__":
    put(0xF6,open(O+"spcblock.bin","rb").read(),0); DEF["Spc"]=0xF60000; build(); RD.build({"cntw":0x0000F0,"yinit":0x0000F2,"ExitR":0xC08040})
