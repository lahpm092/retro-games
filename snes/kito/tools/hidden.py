"""hidden.py [run.txt]: over a whole run, how often does the land stand between the lens and Kito (sampled along the line of sight on the real height field)"""
import sys,numpy as np; sys.path.insert(0,"tools"); sys.path.insert(0,"gen"); from emu import Emu
import bot; H=bot.H; e=Emu(rom=sys.argv[2] if len(sys.argv)>2 else 'deliverable/kito.sfc'); n=h=0; run=0; long=[]
for k in [int(x) for x in open(sys.argv[1] if len(sys.argv)>1 else "build/run.txt")]:
    e.step(k)
    if e.ram[0xd0]!=1: continue
    hx,hy,hz=e.w(0x10)/256,e.w(0x12)/256,e.w(0x14)/256+7; cx,cy=e.w(0x1a)/256,e.w(0x1c)/256; cz=e.w(0x18)/256; t=np.linspace(.08,.97,40); b=(H[(hy+(cy-hy)*t).astype(int)%256,(hx+(cx-hx)*t).astype(int)%256]>hz+3+(cz-hz-3)*t).any()
    n+=1; h+=b
    if b: run+=1
    else:
        if run>30: long.append(run)
        run=0
print("hidden %.1f%% of %d frames; longer than half a second: %d times, longest %.1f s"%(100*h/n,n,len(long),max(long+[0])/60))
