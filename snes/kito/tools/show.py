"""show.py: one unbroken take for the film, still nothing but pad input: title, a run through the island, the sun dragged round the sky, stones by day and by night"""
import sys; sys.path.insert(0,"tools"); import bot,numpy as np
from bot import *
R1=128<<1; b=Bot(); e=b.e; T=bot.T; got=lambda i:e.ram[0xd6]>>i&1; S=T.seeds()
b.wait(400); b.step(ST); b.wait(3,ST); b.wait(150); say=lambda *a:print("%5.1fs"%(e.f/60.1),*a,"seeds",e.ram[0xd4],"stones",e.ram[0xd5],flush=True)
def stone(i,**k): q=T.STONES[i]; r=b.goto(near(q[0],q[1],2),lambda:got(i) or(i==3 and np.hypot(b.pos()[0]-q[0],b.pos()[1]-q[1])<3),2600,**k); b.wait(100 if r else 0); say("stone",i,r)
def seed(i): b.goto(near(S[i][0],S[i][1],1),lambda:e.ram[0x460+i//8]>>(i%8)&1,1500)
stone(6); b.wait(420,X); say("sun dragged"); stone(1); stone(3)
n=0
while not got(3) and n<900: b.step(X); n+=1
b.wait(120); say("night stone",n)
b.wait(260,X); stone(0); b.wait(240,X); stone(4)
np.savetxt("build/run.txt",b.log,"%d"); say("frames",len(b.log),"lost",e.w(0x2a))
