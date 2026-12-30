"""is the picture in the console's memory the picture of the model? compares every dot of several paintings, on both cores"""
import subprocess,sys,numpy as np,os; sys.path.insert(0,"gen"); import view as V, rays as RY
def run(core,frames,inp=None,rom="deliverable/kito.sfc"):
    f=f"build/wram_{core}.bin"; subprocess.run(["tools/run",f"tools/{core}.dylib",rom,str(frames),"-W",f]+(["-i",inp] if inp else []),capture_output=True); d=np.fromfile(f,np.uint8); os.remove(f); return d.reshape(-1,0x7000)
if __name__=="__main__":
    os.system("DEFS=-DNOPALM=1 OUT=build/check.sfc ./build.sh >/dev/null")                                     # the land alone
    n=int(sys.argv[1]) if len(sys.argv)>1 else 400; inp=sys.argv[2] if len(sys.argv)>2 else None
    for core in("snes9x","bsnes"):
        d=run(core,n,inp,"build/check.sfc"); w=lambda r,a:int(r[a])|int(r[a+1])<<8; tot=bad=pics=0; last=-1
        for r in d:
            p=w(r,0x32)
            if p==last or p==0: continue
            last=p; b=int(r[0x30])&1; q=0x440+8*b; cx,cy,ya,ch=[w(r,q+2*i) for i in range(4)]; o,_=V.fb(cx,cy,ch,ya-64); fb=r[0x2000+0x2800*b:][:10240].reshape(128,80); e=int((fb!=o).sum()); tot+=o.size; bad+=e; pics+=1
            if e and bad==e: print("first difference: picture",p,"camera",cx,cy,ya,ch,"dots",e)
        print(f"{core:7} {pics} pictures in {len(d)} frames = {60.1*pics/len(d):.1f} a second, {tot:,} dots compared, {bad} different, frames lost {d[-1][0x2a]}")
