"""poses.py [core]: plays the whole game and compares every picture of Kito that reaches video ram with the one the compressor meant"""
import sys,ctypes as C,numpy as np; sys.path.insert(0,"tools"); sys.path.insert(0,"gen"); import bot,sprites as SP
R=np.load("build/herotiles.npz")["r"]; want=[SP.hero_bytes(r) for r in R]; core=sys.argv[1] if len(sys.argv)>1 else "snes9x"
b=bot.Bot(core=core); L=b.e.L; L.retro_serialize_size.restype=C.c_size_t; L.retro_serialize.argtypes=[C.c_void_p,C.c_size_t]; buf=C.create_string_buffer(L.retro_serialize_size()+4096)
def grab(): n=L.retro_serialize_size(); assert L.retro_serialize(buf,n); return buf.raw[:n]                 # video ram sits in the core's save state
def state():                                                                                              # taken in a forked copy: saving a state can disturb the run
    import os; r,w=os.pipe(); p=os.fork()
    if p==0:
        os.close(r); f=os.fdopen(w,"wb"); f.write(grab()); f.flush(); os._exit(0)
    os.close(w); f=os.fdopen(r,"rb"); d=f.read(); f.close(); os.waitpid(p,0); return d
st=dict(at=None,seen=set(),n=0,bad=0,last=-1)
def look(b):
    k=b.e.w(0xda)
    if k==st["last"] or b.e.ram[0xd0]!=1 or k>=len(R): return
    st["last"]=k; st["all"]=st.get("all",0)+1
    if st["at"] is not None and st["all"]%4: st["seen"].add(k); return
    s=state()
    if st["at"] is None:
        i=s.find(want[k][384:576]); 
        if i<0 or s.find(want[k][384:576],i+1)>=0: st["last"]=-1; assert b.e.f<600,"no video ram found"; return
        st["at"]=i-0x8000-1024
    o=st["at"]+0x8000; got=b"".join(s[o+r*512:o+r*512+192] for r in range(6)); st["seen"].add(k); st["n"]+=1; st["bad"]+=got!=want[k]
b.hook=look; bot.play(b,verbose=False); r=b.e.ram
print(core,"play-through %.0f s: seeds %d stones %d, %.1f pictures of the land a second"%(b.e.f/60.1,r[0xd4],r[0xd5],b.pics/b.e.f*60.1)); np.savetxt(f"build/run_{core}.txt",b.log,"%d")
for k in range(3600):
    b.step(0)
    if r[0xd0]==0: print("  ending ran, back at the title after %.0f s, lost frames %d"%(k/60.1,b.e.w(0x2a))); break
print("  Kito: %d pictures shown (%.0f a second), %d different ones of %d; %d compared in video ram, wrong: %d"%(st["all"],st["all"]/b.e.f*60.1,len(st["seen"]),len(R),st["n"],st["bad"]))
