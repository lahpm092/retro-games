"""vars.py frames "input" [core]: frame rate, lost frames and the interrupt's time, from a dump of work ram"""
import sys,subprocess,re,numpy as np
n=int(sys.argv[1]); c=sys.argv[3] if len(sys.argv)>3 else 'snes9x'
subprocess.run(["tools/run",f"tools/{c}.dylib","deliverable/kito.sfc",str(n),"-W","build/w.bin"]+(["-i",sys.argv[2]] if len(sys.argv)>2 and sys.argv[2] else []),capture_output=True)
w=np.fromfile("build/w.bin",np.uint8).reshape(-1,0x7000); V={a:int(b,16) for a,b in re.findall(r"^!(\w+) = \$(\w+)",open("rom/vars.asm").read(),re.M)}
g=lambda k,W=2:(w[:,V[k]].astype(int)|(w[:,V[k]+1].astype(int)<<8 if W==2 else 0))
if __name__=="__main__":
    p=g("pics"); l=g("lost"); print(c,"pictures",p[-1],"= %.1f/s"%(p[-1]/n*60.1),"lost",l[-1],"frames",g("frame")[-1])
    d=np.diff(l.astype(int)); print("lost at",np.nonzero(d)[0][:40])
    for k in "hx hy hz yaw camh gnd tod seedn".split(): print(k,hex(g(k)[-1]),end="  ")
    print()
