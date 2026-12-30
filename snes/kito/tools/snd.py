"""snd.py frames ["input"] ["poke"]: records both cores to wav and measures: level, clipping, and whether each bar sounds in its written harmony. nothing is played"""
import subprocess,sys,numpy as np,wave,os; sys.path.insert(0,"gen"); import warnings; warnings.filterwarnings("ignore")
def rec(core,n,inp=None,poke=None):
    f=f"build/a_{core}.wav"; subprocess.run(["tools/run",f"tools/{core}.dylib","deliverable/kito.sfc",str(n),"-a",f]+(["-i",inp] if inp else [])+(["-P",poke] if poke else []),capture_output=True); w=wave.open(f); r=w.getframerate(); return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2)/32768,r
if __name__=="__main__":
    n=int(sys.argv[1]); a=[x if x!="-" else None for x in sys.argv[2:]]+[None]*2
    for core in("snes9x","bsnes"):
        x,r=rec(core,n,a[0],a[1]); m=x.mean(1); s=np.nonzero(np.abs(m)>.004)[0]; print(core,"starts %.2f s, peak %.2f, rms %.3f, at the rails %d, L/R %.2f"%(s[0]/r if len(s) else -1,np.abs(x).max(),np.sqrt((m[s[0]:]**2).mean()),(np.abs(x)>.998).sum(),x[:,0].std()/x[:,1].std()))
        import music as M; bl=96*172/8000; t0=s[0]/r; N="C Db D Eb E F Gb G Ab A Bb B".split(); ok=0; rows=[]
        for b in range(min(32,int((len(m)/r-t0)/bl))):
            q=m[int((t0+b*bl)*r):int((t0+(b+1)*bl)*r)]; F=np.abs(np.fft.rfft(q*np.hanning(len(q)),65536)); f=np.fft.rfftfreq(65536,1/r); c=np.zeros(12); k=(f>60)&(f<1400); np.add.at(c,np.round(12*np.log2(f[k]/32.7032)).astype(int)%12,F[k]**2); top=[N[i] for i in np.argsort(-c)[:4]]; want=set(y[:-1] for y in M.CH[M.PROG[b]][1]); hit=len(want&set(top)); ok+=hit>=2; rows.append(f"{M.PROG[b]}:{'/'.join(top)}")
        print("  bars in their harmony %d of %d "%(ok,len(rows)),"  ".join(rows[:16]))
