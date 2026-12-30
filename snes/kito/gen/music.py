"""'Isle of Suns': instruments made from sines and noise, a 32-bar tune in day and night clothes, the noises -> one block for the sound chip (bank F6)"""
import numpy as np, subprocess, os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../build/"); SRC=O+"../rom/spc.asm"
FL=[(0,0),(15/16,0),(61/32,-15/16),(115/64,-13/16)]
def brr(x,loop=None):                                            # 16 samples -> 9 bytes, best filter and shift by trying them all. loop = sample where it goes round
    x=np.clip(np.round(x),-32000,32000).astype(int); out=bytearray(); p1=p2=0; n=len(x)//16
    for b in range(n):
        s=x[b*16:b*16+16]; best=None
        for f in ([0] if b==0 or (loop is not None and b==loop//16) else [0,1,2,3]):
            a,c=FL[f]
            for sh in range(0,13):
                q1,q2=p1,p2; err=0; nib=[]
                for v in s:
                    pr=a*q1+c*q2; d=max(-8,min(7,int(round((v/2-pr)*2/(1<<sh))))); r=max(-32768,min(32767,int(((d<<sh)>>1)+pr))); r=(((r*2+32768)&65535)-32768)//2; nib.append(d&15); err+=(v/2-r)**2; q2,q1=q1,r
                    if best and err>best[0]: break
                else: best=(err,f,sh,nib,q1,q2)
        _,f,sh,nib,p1,p2=best; end=b==n-1; out.append(sh<<4|f<<2|(2 if loop is not None and end else 0)|(1 if end else 0)); out+=bytes(nib[i]<<4|nib[i+1] for i in range(0,16,2))
    return bytes(out)
rn=np.random.default_rng(5); norm=lambda x,a: x/np.abs(x).max()*a; C5=523.2511
def struck(per,cyc,att,parts,noise=0,nd=400,a=26000):            # a struck thing: partials (ratio, loudness, decay per second). ends in whole cycles of the first one
    sr=per*C5; n=att+cyc*per; t=np.arange(n)/sr; w=2*np.pi*C5*t; k=np.clip(1-np.arange(n)/att,0,1)**.6; x=np.zeros(n)
    for r,l,d in parts: h=abs(r-round(r))<1e-6; x+=l*np.sin(w*r+(.3*r))*(np.exp(-d*np.minimum(t,att/sr)) if h else np.exp(-d*t)*k)
    if noise: z=rn.normal(size=n); z=np.convolve(z,np.ones(3)/3,"same"); x+=noise*z*np.exp(-t*nd)
    return norm(x,a),n-cyc*per,sr/C5
def flute():
    per=32; n0=1024; L=3040; n=n0+L; t=np.arange(n); vib=np.sin(2*np.pi*(t-n0)/L); ph=2*np.pi*t/per+.55*vib*np.clip(t/n0,0,1)
    x=np.sin(ph)+.34*np.sin(2*ph+.4)+.13*np.sin(3*ph)+.05*np.sin(4*ph); x*=(1+.10*vib)*np.minimum(1,t/260); z=np.convolve(rn.normal(size=n),np.ones(4)/4,"same"); z=z-np.convolve(z,np.ones(24)/24,"same"); br=np.zeros(n); br[:n0]=z[:n0]*np.exp(-t[:n0]/300)*.5+z[:n0]*.05; lz=z[n0:]*.05; br[n0:]=lz
    q=128; f=np.linspace(0,1,q); br[n-q:]=br[n-q:]*(1-f)+br[n0-q:n0]*f; return norm(x+br,22000),n0,per
def pad():
    per=32; L=4096; t=np.arange(L)/L; x=np.zeros(L)
    for h,l in((1,1),(2,.55),(3,.34),(4,.20),(5,.13),(6,.08),(7,.05)):
        for d,g in((-1,.8),(0,1),(1,.8)): x+=l*g*np.sin(2*np.pi*((128*h+d*min(h,3))*t+rn.random()))
    return norm(x,20000),0,per
def bass():
    per=64; att=1024; n=att+per; t=np.arange(n)/per; e=np.exp(-np.minimum(np.arange(n),att)/420); x=np.sin(2*np.pi*t)+(.18+.6*e)*np.sin(4*np.pi*t+.5)+(.05+.5*e)*np.sin(6*np.pi*t+1)+.22*e*np.sin(8*np.pi*t)+.12*e*np.sin(10*np.pi*t); return norm(x,27000),att,per
def hit(sr,sec,f): n=int(sr*sec)//16*16; t=np.arange(n)/sr; return f(t,n),None,sr/C5
def nz(n,k): z=rn.normal(size=n); return z-np.convolve(z,np.ones(k)/k,"same")
def lp(z,k): return np.convolve(z,np.ones(k)/k,"same")
sw=lambda t,a,b,d:2*np.pi*np.cumsum(a+b*np.exp(-t*d))/(1/(t[1]-t[0]))
SMP=dict(
 pan=struck(32,2,2592,[(1,1,3),(2,.62,5),(3,.30,9),(4,.10,13),(2.02,.20,11),(4.07,.16,16),(5.3,.09,30)],.10,900),
 mar=struck(32,1,1504,[(1,1,7),(3.93,.36,40),(9.2,.12,110),(2,.07,12)],.16,1500),
 box=struck(16,2,1504,[(1,1,4),(2.76,.30,26),(5.4,.14,60),(2,.08,9)],.05,2500),
 flu=flute(),pad=pad(),bas=bass(),
 kik=hit(8000,.20,lambda t,n:norm(np.sin(sw(t,48,130,34))*np.exp(-t*15)*np.minimum(1,t*900)+.12*lp(nz(n,9),2)*np.exp(-t*160),29000)),
 rim=hit(16000,.07,lambda t,n:norm((np.sin(2*np.pi*1750*t)+.7*np.sin(2*np.pi*2630*t)+.5*nz(n,5))*np.exp(-t*85),24000)),
 coh=hit(16000,.17,lambda t,n:norm((np.sin(sw(t,330,70,60))+.35*np.sin(sw(t,690,80,60))*np.exp(-t*40)+.25*nz(n,7)*np.exp(-t*220))*np.exp(-t*24),26000)),
 shk=hit(16000,.08,lambda t,n:norm(nz(n,4)*np.minimum(1,t*110)*np.exp(-np.maximum(t-.012,0)*62),17000)),
 whs=hit(12000,.42,lambda t,n:norm(lp(nz(n,14),2)*np.sin(np.pi*np.clip(t/.42,0,1))**1.6,22000)),
 spl=hit(12000,.50,lambda t,n:norm((nz(n,10)*.8+lp(rn.normal(size=n),5)*.9)*np.exp(-t*8.5)*np.minimum(1,t*200)*(1+.5*np.sin(2*np.pi*t*(23+30*t))),25000)),
 cri=hit(16000,.13,lambda t,n:norm(np.sin(2*np.pi*4300*t)*np.clip(np.sin(2*np.pi*30*t),0,1)**.7*np.minimum(1,t*300)*np.exp(-t*3),14000)))
#       sample  ADSR1 ADSR2  L   R
INS=dict(pan=("pan",0x9f,0xb0,84,72),mar=("mar",0x9f,0xb4,56,92),mar2=("mar",0x9f,0xb6,92,50),box=("box",0x9f,0xaf,70,96),flu=("flu",0xfc,0xe8,82,74),pad=("pad",0xf3,0xe4,46,92),pad2=("pad",0xf3,0xe4,92,46),bas=("bas",0xaf,0xae,80,80),sub=("bas",0xf9,0xec,74,74),
 kik=("kik",0xff,0xe0,96,96),rim=("rim",0xff,0xe0,62,84),coh=("coh",0xff,0xe0,96,58),shk=("shk",0xff,0xe0,58,92),whs=("whs",0xff,0xe0,80,80),spl=("spl",0xff,0xe0,86,86),cri=("cri",0xff,0xe0,40,96),kal=("box",0xaf,0xb2,86,86),blp=("flu",0xff,0xf4,84,84))
SN=list(SMP); IN=list(INS)
NM={k:i for i,k in enumerate("C Db D Eb E F Gb G Ab A Bb B".split())}
def note(s): return NM[s[:-1]]+12*(int(s[-1])-1)                 # C1 = 0
def bar(ins,vol,txt,swing=1):                                     # "C5:3 -:2 x:1 D5:2!9 @kik C4:1"  lengths in sixteenths
    o=bytearray(); at=0; T=lambda u:int(round(u*6))+(swing if abs(u-round(u))<1e-6 and int(round(u))%2 else 0); cur=(None,None,None); pend=[(ins,vol)]
    def ln(d):
        nonlocal cur
        if cur[2]!=d: o.append(0x80|d); cur=(cur[0],cur[1],d)
    for w in txt.split():
        if w[0]=="@": ins=w[1:]; continue
        if w=="~": o.append(0xfe); continue
        v=vol
        if "!" in w: w,q=w.split("!"); v=int(q)
        nm,d=w.split(":") if ":" in w else (w,"1"); t0,t1=T(at),T(at+float(d)); at+=float(d); n=t1-t0
        if nm not in "-x":
            if cur[0]!=ins: o.append(0xc0|IN.index(ins)); cur=(ins,cur[1],cur[2])
            if cur[1]!=v: o.append(0xe0|v); cur=(cur[0],v,cur[2])
        first=True
        while n>0:
            k=min(n,63); ln(k); o.append((0x61 if nm=="x" else 0x60 if nm=="-" else note(nm)) if first else 0x60); n-=k; first=False
    assert abs(at-16)<1e-6 or swing==0,(txt,at); o.append(0xff); return bytes(o)
# ---- harmony: root, colours for arpeggio (low to high), two inner notes for stabs, two for pads
CH={"F":("F2",["C4","F4","A4","C5"],("A4","C5"),("A3","E4")),"Bb":("Bb1",["D4","F4","Bb4","D5"],("Bb4","D5"),("D4","A4")),"C":("C2",["C4","E4","G4","C5"],("G4","C5"),("E4","Bb3")),"Dm":("D2",["D4","F4","A4","D5"],("A4","D5"),("F4","C4")),
 "Gm":("G1",["Bb3","D4","G4","Bb4"],("G4","Bb4"),("Bb3","F4")),"Am":("A1",["C4","E4","A4","C5"],("A4","C5"),("C4","G4")),"C7":("C2",["Bb3","E4","G4","Bb4"],("G4","Bb4"),("E4","Bb3")),"Db":("Db2",["Db4","F4","Ab4","Db5"],("Ab4","Db5"),("F4","C4")),"Eb":("Eb2",["Bb3","Eb4","G4","Bb4"],("G4","Bb4"),("G3","D4"))}
A="F F Bb C Dm Bb Gm C7".split(); B="Bb C Am Dm Gm C F C7".split(); B2="Bb C Am Dm Db Eb F C7".split(); PROG=A+B+A+B2
MA=["C5:3 D5:3 C5:2 A4:3 F4:3 G4:2","A4:6 x:2 C5:2 A4:2 G4:2 F4:2","D5:3 F5:3 D5:2 C5:3 Bb4:3 A4:2","G4:7 x:3 C5:2 D5:2 E5:2","F5:3 E5:3 D5:2 A4:3 D5:3 F5:2","G5:4 F5:2 D5:2 Bb4:4 D5:4","C5:3 Bb4:3 G4:2 Bb4:3 D5:3 C5:2","G4:3 A4:3 Bb4:2 C5:6 x:2"]
MB=["D5:6 F5:2 A5:4 G5:2 F5:2","E5:6 G5:2 C5:6 x:2","C5:3 E5:3 A5:2 G5:3 E5:3 C5:2","F5:6 E5:2 D5:6 x:2","Bb4:3 D5:3 G5:2 F5:3 D5:3 Bb4:2","C5:3 E5:3 G5:2 Bb5:4 A5:2 G5:2","A5:3 F5:3 C5:2 D5:3 C5:3 A4:2","F4:4 G4:2 A4:2 C5:5 x:3"]
MC=["A5:4 G5:2 F5:2 C5:6 x:2","C5:2 F5:2 A5:3 G5:3 F5:2 E5:2 F5:2","F5:3 D5:3 Bb4:2 D5:3 F5:3 A5:2","G5:9 x:3 E5:2 F5:2","A5:3 F5:3 D5:2 F5:3 A5:3 C6:2","Bb5:4 A5:2 F5:2 D5:6 x:2","D5:3 F5:3 G5:2 Bb5:3 A5:3 G5:2","E5:3 F5:3 G5:2 C5:6 x:2"]
MD=["D5:6 F5:2 A5:4 Bb5:2 A5:2","G5:6 E5:2 C5:6 x:2","E5:3 G5:3 A5:2 C6:3 B5:3 A5:2","A5:6 F5:2 D5:6 x:2","Ab5:3 F5:3 Db5:2 F5:3 Ab5:3 C6:2","Bb5:4 G5:2 Eb5:2 G5:4 Bb5:4","A5:3 C6:3 A5:2 F5:3 G5:3 A5:2","C5:4 Bb4:2 G4:2 C5:5 x:3"]
def up(n,k): return "%s%d"%(n[:-1],int(n[-1])+k)
def arrange(b):
    c=CH[PROG[b]]; r,ar,st,pd=c; half=b//16; q=b%8; fifth=ar[2] if PROG[b] in("C","F","Dm","Am","Bb") else ar[1]
    lead=(MA+MB+MC+MD)[b]; L=bar("pan",22,lead) if half==0 else bar("flu",21,lead)
    f=lambda i:ar[i]; seq=[2,3,1,2,3,0] if b%2==0 else [1,2,3,2,1,3]; arp=" ".join(f"{f(i)}:{d}!{v}" for i,d,v in zip(seq,(3,3,2,3,3,2),(17,13,15,16,13,15)))
    if half: arp=" ".join(f"{f(i)}:{d}!{v}" for i,d,v in zip([0,2,3,1,2,3,2,1],(2,)*8,(16,12,15,12,16,12,14,12)))
    s1=" ".join(["-:2",f"{st[0]}:2","-:2",f"{st[0]}:1","-:3",f"{st[0]}:2","-:2",f"{st[0]}:2"]); s2=" ".join(["-:2",f"{st[1]}:2","-:2",f"{st[1]}:1","-:3",f"{st[1]}:2","-:2",f"{st[1]}:2"])
    R=r; R8=up(r,1); F5=up(fifth,-1 if int(fifth[-1])>3 else 0); F5=up(fifth,2-int(fifth[-1])) if NM[fifth[:-1]]>=NM[r[:-1]] and int(r[-1])==2 else up(fifth,2-int(fifth[-1])); nx=CH[PROG[(b+1)%32]][0]
    bs=f"{R}:3 {R}:3!18 {F5}:2 x:1 {R8}:2!20 x:1 {F5}:2 {R}:1!17 {nx}:1!19" if b%2 else f"{R}:3 {R8}:1!17 x:2 {F5}:2 {R}:3 {R}:3!18 {F5}:2"
    dr="@kik C5:3!24 @coh C5:1!12 @rim C5:2!19 @coh G4:1!15 @kik C5:3!20 @coh C5:2!13 @rim C5:2!20 @coh G4:1!16 G4:1!14"
    if b%2: dr="@kik C5:2!24 @coh G4:1!13 C5:1!12 @rim C5:2!19 @kik C5:2!19 -:2 @coh C5:1!15 E5:1!13 @rim C5:2!20 @coh C5:1!16 G4:1!15"
    if q==7: dr="@kik C5:2!24 @coh E5:1!16 C5:1!14 @rim C5:2!20 @coh E5:1!17 C5:1!15 G4:1!18 G4:1!15 C5:1!18 E5:1!18 @rim C5:1!20 @coh C5:1!19 G4:1!20 E4:1!21"
    sh=" ".join(f"C5:1!{v}" for v in(22,11,17,12,24,11,18,14)*2)
    day=[L,bar("mar" if half==0 else "pan",15,arp),bar("mar2",13,s1),bar("mar",13,s2),bar("bas",21,bs),bar("kik",24,dr),bar("shk",12,sh)]
    # night: the same bars, asleep
    keep=[]; at=0; out=[]
    for w in (MA+MB+MA+MB)[b].split():
        n,d=w.split(":"); d=int(d); (keep.append((at,n)) if n!="x" and at%8 in(0,3,4) else None); at+=d
    keep=[k for i,k in enumerate(keep) if i<3]; at=0
    for (p,n),e in zip(keep,[k[0] for k in keep[1:]]+[16]):
        if p>at: out.append(f"-:{p-at}")
        out.append(f"{up(n,1)}:{e-p}"); at=e
    NL=bar("box",17," ".join(out),0) if b%8!=3 else bar("box",17,"-:16",0); na=bar("mar",11," ".join(f"{ar[i]}:2!{v}" for i,v in zip([0,1,2,3,2,1,2,1],(13,9,11,9,12,9,10,8))),0)
    np_=lambda i,n:bar(i,14,f"{n}:15 x:1",0); nb=bar("sub",18,f"{R}:10 {F5}:5!14 x:1",0); nd=bar("coh",9,"@kik C4:6!13 @coh G4:2!8 @rim C5:4!7 @coh C5:2!7 G4:2!9",0) if b%2 else bar("kik",12,"C4:12!13 @coh G4:2!7 C5:2!6",0)
    nc=bar("cri",6,"-:2 C5:2!7 C5:2!5 -:4 C5:2!6 -:4",0) if b%3==0 else bar("cri",6,"-:7 D5:2!5 D5:7!4",0) if b%3==1 else bar("cri",6,"-:16",0)
    return day,[NL,na,np_("pad",pd[0]),np_("pad2",pd[1]),nb,nd,nc]
def fx(ins,vol,txt): return bar(ins,vol,txt,0)
SFX=[fx("kal",25,"F4:.5 A4:.5 C5:.5 F5:.5 A5:.5 C6:3"),fx("whs",17,"C4:1 @shk G3:1!18"),fx("whs",24,"G5:2.5"),fx("spl",23,"C5:5"),fx("blp",16,"~ C5:.34 E5:.17 G5:.17 A5:.17 C6:.17 D6:.17 x:.2"),
 fx("coh",15,"C4:1"),fx("pan",24,"B4:.5 F4:.5 @kik G5:.5 @pan Bb3:2"),fx("kal",24,"A5:.5 E6:2"),fx("pan",26,"C5:.6 F5:.6 A5:.6 C6:1.4 A5:.6 C6:5"),fx("rim",25,"C4:.5 G3:.5 @coh E5:.5 C5:.5 @kik C5:2"),
 fx("pan",26,"F4:1 A4:1 C5:1 F5:2 E5:1 F5:1 A5:2 G5:1 A5:1 C6:6")]
def build():
    DIR=0x2400; TEMPO=172; mem=bytearray(65536); at=DIR+4*len(SN)
    at=(at+15)&~15; tot=0
    for i,k in enumerate(SN):
        x,lo,per=SMP[k]; b=brr(x,lo); mem[DIR+4*i:DIR+4*i+4]=bytes((at&255,at>>8))+(at+(lo or 0)//16*9).to_bytes(2,"little"); mem[at:at+len(b)]=b; at+=len(b); tot+=len(x)*2
    assert at<0xd800,hex(at); L=[]; by=lambda n,v:L.append(n+":\n"+"\n".join(" db "+",".join("$%02x"%q for q in v[i:i+32]) for i in range(0,len(v),32)))
    tabs={}; 
    for k in IN: s=INS[k][0]; tabs.setdefault(s,"Pit_"+s)
    for s,n in tabs.items():
        per=SMP[s][2]; f=32.7032*2**(np.arange(96)/12); p=np.minimum(np.round(f*per*4096/32000),0x3fff).astype(int)
        if s in("kik","rim","coh","shk","whs","spl","cri"): p=np.minimum(np.round(per*C5*4096/32000*2**((np.arange(96)-48)/12)),0x3fff).astype(int)   # C5 = as recorded
        if s=="bas": p=np.minimum(np.round(f*per*4096/32000),0x3fff).astype(int)
        L.append(n+":\n dw "+",".join("$%04x"%q for q in p))
    L.append("InsPL:\n db "+",".join(f"{tabs[INS[k][0]]}&$ff" for k in IN)); L.append("InsPH:\n db "+",".join(f"({tabs[INS[k][0]]}>>8)&$ff" for k in IN))
    by("InsS",[SN.index(INS[k][0]) for k in IN]); by("InsA",[INS[k][1] for k in IN]); by("InsD",[INS[k][2] for k in IN]); by("InsL",[INS[k][3] for k in IN]); by("InsR",[INS[k][4] for k in IN])
    pats={}; order=[]
    for b in range(32):
        for part in arrange(b):
            for i,p in enumerate(part):
                if os.environ.get('SOLO') not in(None,str(i)): p=b'\xff'
                order.append(pats.setdefault(p,"P%d"%len(pats)))
    L.append("Order:"); [L.append(" dw "+",".join(order[i:i+14])) for i in range(0,len(order),14)]
    for p,n in pats.items(): by(n,p)
    L.append("Sfx:\n dw "+",".join("S%d"%i for i in range(len(SFX)))); [by("S%d"%i,s) for i,s in enumerate(SFX)]
    open(O+"music.asm","w").write("\n".join(L)+"\n"); open(O+"music.inc","w").write(f"!DIR = ${DIR:04x}\n!TEMPO = {TEMPO}\n!BARS = 32\n!ECHO = $%02x\n"%(0b10001111))
    if os.path.exists(O+"spc.bin"): os.remove(O+"spc.bin")
    r=subprocess.run(["asar","--no-title-check",SRC,O+"spc.bin"],capture_output=True,text=True); print(r.stdout,r.stderr); code=open(O+"spc.bin","rb").read(); assert len(code)<=DIR-0x200,len(code)
    mem[0x200:0x200+len(code)]=code; blk=bytes(mem[0x200:at]); print("sound: %d bytes of driver and score, %d of samples (from %d), %d patterns, %d in all, %.1f s round"%(len(code),at-DIR,tot,len(pats),len(blk),32*96*TEMPO/8000)); return len(blk).to_bytes(2,"little")+blk
if __name__=="__main__": open(O+"spcblock.bin","wb").write(build())
