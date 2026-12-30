"""everything the cartridge holds apart from bank C0: maps, the compiled camera, horizon tables, palettes, codebook, warp tables"""
import numpy as np, os, sys, glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rays as RY, light as LT; from scipy.interpolate import PchipInterpolator
O=LT.O; BANK={}; DEF={}
B_H,B_C,B_RAY,B_T,B_PAL,B_SPAL,B_MISC=0xC1,0xC5,0xCB,0xE3,0xEC,0xED,0xEE
SLICES=[4,8,12,16,20,24,28,32,36,40,44,48]; NCH=14; CH0=4
def put(b,data,at=0):
    a=BANK.setdefault(b,bytearray(65536)); data=bytes(data); assert at+len(data)<=65536,(hex(b),at,len(data)); a[at:at+len(data)]=data
def maps():
    W=np.load(O+"world.npz"); Q=np.load(O+"quant.npz")
    for i,m in enumerate((W["H"],Q["H1"])):
        for j in(0,1): put(B_H+2*i+j,m.tobytes())
    for i in range(3):
        for j in(0,1): put(B_C+2*i+j,Q["C"][i].tobytes())
def le(v,n): return bytes((v>>(8*i))&255 for i in range(n))
RUN=0xFE40
def rays():
    OF,OC,OD=RY.offsets(); ent=[]; b=B_RAY; at=0; codes=[]
    for a in range(RY.A):
        c=bytearray()
        for k in range(RY.K):
            h=((B_H+2*(RY.band[k]>0))<<16)+(int(OF[a,k])&65535); cc=[((B_C+2*int(RY.band[k]))<<16)+(int(q[a,k])&65535) for q in(OC,OD)]
            if k in SLICES: c+=b"\x5a"                                             # phy: how high the land stands here
            s=bytearray(); pr=b"\x09\x80" if RY.pri[k] else b""; em=lambda q:b"\xbf"+le(q,3)+pr+b"\x85\x80\x88"+(b"\x85\x80\x88" if RY.two[k] else b"")
            T0=2+k*NCH*(RY.R+1); d=2 if RY.two[k] else 1; t=b"\xbf"+le(h,3)+b"\xd9"+le(T0,2)          # lda.l H+off,x : cmp.w T_k,y
            e1,e2=em(cc[0]),em(cc[1]); ahead=b"\xd9"+le(T0-d,2)                                      # the next row's test rides along in the carry: lda, sta and dey leave it alone
            s+=t+b"\x90"+le(3+len(e1)+2+len(e2)+2,1)+ahead+e1+b"\x90"+le(len(e2)+2,1)+e2; s+=b"\x80"+le((-(len(s)+2))&255,1); assert len(s)<128,len(s); c+=s
        codes.append(bytes(c))
    TAIL=lambda succ:b"\xf4"+le(succ-1,2)+b"\xb9"+le(0xF000,2)+b"\xc2\x20\x48\xe2\x20\x60"   # pea next : lda.w SK,y : rep #$20 : pha : sep #$20 : rts
    tl=len(TAIL(1)); per=[]; cur=[]; n=0
    for a in range(RY.A):
        L=len(codes[a])+tl
        if n+L>0xFE00: per.append(cur); cur=[]; n=0
        cur.append((a,n)); n+=L
    per.append(cur); addr={}
    for i,g in enumerate(per):
        for a,o in g: addr[a]=((B_RAY+i)<<16)+o
    for i,g in enumerate(per):
        bk=B_RAY+i
        for j,(a,o) in enumerate(g):
            last=j==len(g)-1; put(bk,codes[a]+TAIL(0xFF80 if last else g[j+1][1]),o)
            if last: put(bk,b"\x5c"+le(addr[(a+1)%RY.A],3),0xFF80)
        put(bk,b"\x64\x80"*RY.R,RUN)                                             # stz $80 x R, then the next column
        nx=b"\xc2\x20\xaf"+le(DEF["cntw"],3)+b"\x3a\x8f"+le(DEF["cntw"],3)+b"\x30\x0b\xaf"+le(DEF["yinit"],3)+b"\xa8\xa9\x00\xfe\xe2\x20\x60"+b"\xe2\x20\x5c"+le(DEF["ExitR"],3)
        put(bk,nx,RUN+2*RY.R)
    assert len(per)<=B_T-B_RAY,len(per); print("camera: %d rays, %d banks, %d bytes of code"%(RY.A,len(per),sum(map(len,codes))))
    return [addr[a] for a in range(RY.A)]
def tees():
    n=0
    for bi in range(9):
        bank=np.full(65536,255,np.uint8); T=np.zeros((RY.K,NCH,RY.R+1),np.uint8)
        for j in range(NCH): T[:,j]=RY.rows(min(CH0+2*(bi*NCH+j),255)); n+=1
        bank[2:2+T.size]=T.ravel(); sk=np.zeros((NCH,RY.R+1),np.uint8); sk[:]=((RUN+2*(RY.R-np.arange(RY.R+1))-1)&255); bank[0xF000:0xF000+sk.size]=sk.ravel(); put(B_T+bi,bank.tobytes())
def bgr(p): p=np.asarray(p).astype(int); return (p[...,0]|p[...,1]<<5|p[...,2]<<10).astype("<u2")
def round_the_clock(S,n=256):                                     # 64 hours -> 256 steps, rounding drifts softly
    T=S.shape[0]; x=np.arange(-4,T+5); f=PchipInterpolator(x,S[x%T],axis=0); return f(np.arange(n)*T/n)
def pals():
    Q=np.load(O+"quant.npz"); S=Q["S"].transpose(1,0,2); V=np.clip(np.round(round_the_clock(S)*31),0,31); w=bgr(V); w[:,0]=0; put(B_PAL,w.tobytes())
def tiles():                                                     # the tile's x runs up the screen, its y runs right
    t=np.load(O+"quant.npz")["tiles"]; o=np.zeros_like(t)
    for qy in(0,1):
        for qx in(0,1): o[:,qx*4:qx*4+4,(1-qy)*4:(1-qy)*4+4]=t[:,qy*4:qy*4+4,qx*4:qx*4+4]
    put(B_MISC,o.tobytes(),0); DEF["Tiles7"]=B_MISC<<16
VH=RY.HOR*2                                                      # horizon, lines below the top of the window
def skies():                                                     # one backdrop gradient per 64th of a day, straight for HDMA
    at=0x4000; tab=[]
    for t in range(64):
        z,h=[LT.key(t,k)**(1/2.2) for k in(LT.ZEN,LT.HOR)]; o=bytearray(); y=np.arange(0,160,2); u=np.clip(1-(y/(2*RY.HOR+6)),0,1)**.8; c=(h*(1-u[:,None])+z*u[:,None])*31
        o+=bytes((32,0,0,0,0));
        n=26; q=np.round(c[:n]).clip(0,31); w=bgr(q)
        for i in range(n): o+=bytes((2,0,0,int(w[i])&255,int(w[i])>>8))
        o+=b"\0"; tab.append(at); put(B_MISC,o,at); at+=len(o)
    DEF["SkyLen"]=tab[1]-tab[0]; DEF["Sky0"]=(B_MISC<<16)+0x4000; return at
WARPS=64
def warps(at):                                                   # moving forward by d cells squeezes line v below the horizon by 1 - d v /(f hc)
    at=0x8000
    fh=RY.F*6.5; tab=[]
    for i in range(WARPS):
        d=(i-24)/16; o=bytearray(); o+=bytes((33+VH-1,))+le(-1024&65535,2)+le(1024,2); v=np.arange(1,161-VH)/2; s=1-d*v/fh; w=np.round(1024*s).astype(int); n=len(v)
        o+=bytes((0x80|n,)); 
        for q in w: o+=le(-int(q)&65535,2)+le(int(q),2)
        o+=b"\0"; tab.append(at); put(B_MISC,o,at); at+=len(o)
    DEF["Warp0"]=(B_MISC<<16)+tab[0]; DEF["WarpLen"]=tab[1]-tab[0]; return at
def small():                                                     # tables that live in bank C0, as text for asar
    th=np.arange(RY.A)*2*np.pi/RY.A; s=[]
    w=lambda n,v:s.append(n+":\n"+"\n".join(" dw "+",".join("$%04x"%(int(x)&65535) for x in v[i:i+16]) for i in range(0,len(v),16)))
    w("SinT",np.round(np.sin(np.arange(RY.A+192)*2*np.pi/RY.A)*256)); w("DhX",np.round(np.sin(th)*RY.DH*256)); w("DhY",np.round(-np.cos(th)*RY.DH*256))
    w("ChY",[(i%NCH)*(RY.R+1)+RY.R for i in range(126)]); w("ChB",[B_T+i//NCH for i in range(126)]); return "\n".join(s)+"\n"
def build(addr):
    DEF.update(addr); maps(); ra=rays(); tees(); pals(); tiles(); at=skies(); warps(at)
    t=small()+"RayA:\n"+"\n".join(" dl "+",".join("$%06x"%x for x in ra[i:i+12]) for i in range(0,len(ra),12))+"\n"; open(O+"tables.inc","w").write(t)
    open(O+"defs.inc","w").write("".join("!%s = $%06x\n"%(k,v) for k,v in DEF.items())+"!K = %d\n!R = %d\n!COLS = %d\n!NA = %d\n!NCH = %d\n!CH0 = %d\n!NSL = %d\n!HORL = %d\n!B_PAL = $%02x\n!B_SPAL = $%02x\n!B_H = $%02x\n!B_C = $%02x\n"%(RY.K,RY.R,RY.COLS,RY.A,NCH,CH0,len(SLICES),VH,B_PAL,B_SPAL,B_H,B_C))
    for f in glob.glob(O+"b[c-f][0-9a-f].bin"): os.remove(f)          # nothing left over from an older build
    for b,d in BANK.items(): open(O+"b%02x.bin"%b,"wb").write(d)
    print("banks:"," ".join("%02X"%b for b in sorted(BANK)))
if __name__=="__main__": build({"cntw":0x0000F0,"yinit":0x0000F2,"ExitR":0xC08040})
