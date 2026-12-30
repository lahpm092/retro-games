"""prof.py frames "input": lines each part of the frame interrupt takes, frames each part of a picture takes"""
import sys,subprocess,os,numpy as np
os.system("DEFS=-DPROBE=1 OUT=build/prof.sfc ./build.sh >/dev/null")
core=sys.argv[3] if len(sys.argv)>3 else "snes9x"
subprocess.run(["tools/run",f"tools/{core}.dylib","build/prof.sfc",sys.argv[1],"-W","build/w.bin"]+(["-i",sys.argv[2]] if len(sys.argv)>2 and sys.argv[2] else []),capture_output=True)
w=np.fromfile("build/w.bin",np.uint8).reshape(-1,0x7000); g=lambda a:w[:,a].astype(int)|w[:,a+1].astype(int)<<8
P=np.stack([(g(0x4a0+2*i)-193)%262 for i in range(8)],1); st=int(sys.argv[4]) if len(sys.argv)>4 else 120
N="regs+oam+pal hero upload mode follow warp sprites".split(); last=np.zeros(len(P))
print("end line, mean / max after line 193:")
for i,n in zip((0,1,2,3,4,5,7),N): print("  %-13s %6.1f %5d"%(n,P[st:,i].mean(),P[st:,i].max()))
t=lambda k:g(0x4b0+k-8)+((g(0x4b2+k-8)-193)%262)/262
a,b,c=t(16),t(8),t(12); i=np.nonzero(np.diff(c)!=0)[0]+1; i=i[i>st]
k=np.nonzero(np.diff(b)!=0)[0]+1; k=k[k>st]; S=[(b[j]-a[j-1],c[i[i>=j][0]]-b[j]) for j in k if (i>=j).any()]; S=np.array(S); print("land %.2f frames, things %.2f frames (max %.2f), pictures %d in %d"%(S[:,0].mean(),S[:,1].mean(),S[:,1].max(),len(i),len(w)-st))
