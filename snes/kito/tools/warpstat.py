"""how far is the painted picture from the wanted one, over the bot's whole run"""
import sys,numpy as np; sys.path.insert(0,"tools"); from emu import Emu
e=Emu(); run=[int(x) for x in open("build/run.txt")]; R=[]; last=0; age=0
for k in run:
    e.step(k)
    if e.ram[0xd0]!=1: continue
    p=int(e.ram[0x32]); age=0 if p!=last else age+1; last=p; R.append((age,e.sw(0x3c)/256,e.sw(0x3e)/256,e.sw(0x40)/8,e.sw(0xe2)))
R=np.array(R)[200:]; print("frames",len(R)); print("age  forward       sideways      turn        lines")
for a in range(9):
    q=R[R[:,0]==a]
    if len(q)>50: print(a," ".join("%6.2f±%4.2f"%(q[:,i].mean(),q[:,i].std()) for i in range(1,5)), "side 95%% %.2f  fwd min %.2f"%(np.percentile(abs(q[:,2]),95),np.percentile(q[:,1],2)))
