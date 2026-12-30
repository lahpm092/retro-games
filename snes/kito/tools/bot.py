"""plays the real rom with nothing but the pad: finds its way over the height field, takes every seed, crab and stone, sees the ending. writes the button presses to build/run.txt"""
import sys,heapq,numpy as np; sys.path[:0]=["tools","gen"]
from emu import Emu; import things as T
B,Y,SEL,ST,U,D,L_,R_,A,X,LB,RB=[1<<i for i in range(12)]
H=np.load("build/world.npz")["H"].astype(int); lava=np.load("build/world.npz")["lava"]
def cost(a,b): 
    d=b-a
    return 1 if -8<d<=5 else 2.2 if d<=-8 else 4 if d<=20 else None
DIRS=[(np.cos(a),np.sin(a)) for a in np.arange(24)*np.pi/12]
hop_={}; AVOID=set()
def hops(p):                                   # leaps from an edge over a gap
    if p in hop_: return hop_[p]
    x,y=p; h=H[y,x]; o=[]
    if h>14 and h-H[y-1:y+2,x-1:x+2].min()>=8:
        for dx,dy in DIRS:
            top=h
            for r in range(1,12):
                u,v=int(round(x+dx*r)),int(round(y+dy*r)); g=H[v,u]
                if r>=3 and -30<=g-h<=15 and top<=h+16 and H[v-1:v+2,u-1:u+2].min()>=g-6 and not lava[v,u] and g>14: o.append((u,v,7+r+(3 if g>h else 0)))
                top=max(top,g)
                if top>h+16: break
    hop_[p]=o; return o
def route(s,goals,maxn=60000):
    G=set(goals); q=[(0,s)]; best={s:0}; prev={}
    while q:
        c,p=heapq.heappop(q)
        if p in G:
            o=[p]
            while p in prev: p=prev[p]; o.append(p)
            return o[::-1],c
        if c>best[p]: continue
        x,y=p
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            u,v=x+dx,y+dy
            if not(6<=u<250 and 6<=v<250) or lava[v,u] or (u,v) in AVOID: continue
            k=cost(H[y,x],H[v,u])
            if k is None: continue
            if dx and dy and (cost(H[y,x],H[y,u]) is None or cost(H[y,x],H[v,x]) is None): continue
            near=H[max(0,v-1):v+2,max(0,u-1):u+2]; k=k*(1.414 if dx and dy else 1)+(1.2 if H[v,u]<=12 else 0)+(.8 if near.max()-H[v,u]>6 else 0)
            n=c+k
            if n<best.get((u,v),1e9): best[(u,v)]=n; prev[(u,v)]=p; heapq.heappush(q,(n,(u,v)))
        for u,v,k in hops(p):
            if (u,v) in AVOID: continue
            n=c+k
            if n<best.get((u,v),1e9): best[(u,v)]=n; prev[(u,v)]=p; heapq.heappush(q,(n,(u,v)))
    return None,None
class Bot:
    def __init__(s,**k): s.e=Emu(**k); s.log=[]; s.pics=0; s.dirk=None; s.hook=None; s.stuck=0
    def step(s,p): 
        q=s.e.ram[0x32]; s.e.step(p); s.log.append(p); s.pics+=int(q!=s.e.ram[0x32])
        if s.hook: s.hook(s)
    def pos(s): return s.e.w(0x10)/256,s.e.w(0x12)/256
    @property
    def hz(s): return s.e.w(0x14)/256
    def wait(s,n,p=0): [s.step(p) for _ in range(n)]
    def pad_to(s,tx,ty):
        x,y=s.pos(); want=np.arctan2(tx-x,-(ty-y))/(2*np.pi)*768; rel=(want-s.e.w(0x1e))%768; k=int(round(rel/96))%8
        if s.dirk is not None and abs((rel-s.dirk*96+384)%768-384)<66: k=s.dirk                      # thumbs do not flicker
        s.dirk=k; return[U,U|R_,R_,R_|D,D,D|L_,L_,L_|U][k],np.hypot(tx-x,ty-y)
    def leap(s,q,done):
        tx,ty=q[0]+.5,q[1]+.5; n=0
        for k in range(150):
            x,y=s.pos(); p,d=s.pad_to(tx,ty); v=np.hypot(s.e.sw(0xc4),s.e.sw(0xc6))/256; 
            if k>4 and not s.e.ram[0xcc]: break
            up=H[int(y),int(x)]<H[q[1],q[0]]-4                                      # not over it yet
            s.step((p if d>v*5 else 0)|(B if d>1.6 or up or s.e.sw(0xc8)>0 else 0)); n+=1
            if done(): break
        s.wait(6); return n+6
    def goto(s,goals,done,limit=2400,sun=False,roll=False):
        """walk to the nearest of the goals until done() says so"""
        t=0; path=None; last=(0,0); still=0; jump=0; fails=0
        while t<limit:
            if done(): return True
            x,y=s.pos(); c=(int(x),int(y))
            if path is None or t%90==0:
                path,k=route(c,goals)
                if path is None:
                    if s.e.ram[0xcc]: s.step(0); t+=1; path=None; continue
                    return False
                i=0
            far=i<len(path)-1 and max(abs(path[i+1][0]-path[i][0]),abs(path[i+1][1]-path[i][1]))>1
            if far and np.hypot(path[i][0]+.5-x,path[i][1]+.5-y)<1.3 and not s.e.ram[0xcc]: t+=s.leap(path[i+1],done); path=None; continue
            while not far and i<len(path)-1 and np.hypot(path[i][0]+.5-x,path[i][1]+.5-y)<1.3: i+=1
            tx,ty=path[i][0]+.5,path[i][1]+.5; p,d=s.pad_to(tx,ty); air=s.e.ram[0xcc]; hz=s.hz; ahead=max([H[q[1],q[0]] for q in path[i:i+2]])
            if not air and jump<=0 and ahead>hz+5: jump=26
            if jump>0: 
                jump-=1
                if jump>1: p|=B
            elif air and s.e.sw(0xc8)<0 and s.hz-H[int(y),int(x)]>10 and i<len(path)-3: p|=B      # glide off high places
            if np.hypot(x-last[0],y-last[1])<.04: still+=1
            else: still=0
            last=(x,y)
            if still>25: jump=26; still=0; fails+=1; path=None if fails%2 else path
            if fails>14: s.wait(20,D|(B if fails%2 else 0)); fails=0; path=None
            if roll and not air and i<len(path)-6 and jump<=0 and ahead<=hz+4: p|=Y
            if sun: p|=X
            s.step(p); t+=1
        return False
def near(x,y,r): return[(x+i,y+j) for i in range(-r,r+1) for j in range(-r,r+1)]
def play(b,seeds=True,verbose=True):
    e=b.e; b.wait(130); b.step(ST); b.wait(3,ST); b.wait(110); assert e.ram[0xd0]==1,"no play mode"
    S=T.seeds(); left=set(range(100)) if seeds else set(); stones=set(range(8)); crabs=6; say=lambda *a:print("%6.1fs"%(e.f/60.1),*a,flush=True) if verbose else None
    got=lambda i:e.ram[0x460+i//8]>>(i%8)&1; bad={}
    while left or stones:
        left={i for i in left if not got(i)}; stones={i for i in stones if not e.ram[0xd6]>>i&1}
        if e.ram[0xd0]!=1: break
        x,y=b.pos(); c=[]; AVOID.clear()
        if left and np.hypot(x-122,y-150)>9: AVOID.update(near(122,150,4))
        tod=e.ram[0x25]
        for i in left: c.append((np.hypot(S[i][0]-x,S[i][1]-y)*(1+bad.get(("s",i),0)),"s",i))
        for i in stones:
            if len(stones)>1 or not left:
                if i==2 and left: continue
                if i==7 and e.ram[0x478]&0x3f!=0x3f: continue
                c.append((np.hypot(T.STONES[i][0]-x,T.STONES[i][1]-y)*1.15*(1+bad.get(("o",i),0)),"o",i))
        if 7 in stones and e.ram[0x478]&0x3f!=0x3f:
            for i in range(6):
                if not e.ram[0x478]>>i&1: c.append((np.hypot(e.w(0x700+2*i)/256-x,e.w(0x720+2*i)/256-y)*1.4*(1+bad.get(("c",i),0)),"c",i))
        if not c: break
        _,k,i=min(c)
        if k=="s": q=S[i]; ok=b.goto(near(q[0],q[1],1),lambda:got(i) or e.ram[0xd0]!=1,1500)
        elif k=="o":
            q=T.STONES[i]; ok=b.goto(near(q[0],q[1],2),lambda:e.ram[0xd6]>>i&1 or e.ram[0xd0]!=1 or (i==3 and np.hypot(b.pos()[0]-q[0],b.pos()[1]-q[1])<2.5 and 48<=e.ram[0x25]<212),2600)
            if i==3 and not e.ram[0xd6]>>3&1 and ok:                                              # the dial's stone wants the night: drag the sun
                n=0
                while not e.ram[0xd6]>>3&1 and n<900: b.step(X); n+=1
                ok=bool(e.ram[0xd6]>>3&1)
        else:
            t0=e.f; ok=False
            while e.f-t0<1500:
                if not e.w(0x740+2*i) or e.ram[0xd0]!=1: ok=True; break
                cx,cy=e.w(0x700+2*i)/256,e.w(0x720+2*i)/256; p,d=b.pad_to(cx,cy)
                t_=np.linspace(0,1,12); x,y=b.pos(); wall=max(H[(y+(cy-y)*t_).astype(int),(x+(cx-x)*t_).astype(int)])>b.hz+5
                if d>9 or(d>2.5 and wall): b.goto(near(int(cx),int(cy),1),lambda:b.pad_to(e.w(0x700+2*i)/256,e.w(0x720+2*i)/256)[1]<(3 if wall else 8) or e.f-t0>1500,150)
                else: b.step(p|(A if d<4 and e.f%2 else 0)|(B if H[int(cy),int(cx)]>b.hz+5 and e.f%30<20 else 0))
        name={"s":"seed","o":"stone","c":"crab"}[k]
        if not ok: bad[(k,i)]=bad.get((k,i),0)+1; say("could not get",name,i,"from",[round(v) for v in b.pos()],"z %.0f"%b.hz,"try",bad[(k,i)])
        elif k!="s": say("got",name,i," seeds",e.ram[0xd4],"stones",e.ram[0xd5],"hearts",e.ram[0xd2])
        if max(bad.values(),default=0)>4: say("giving up on",[q for q in bad if bad[q]>4]); left-={q[1] for q in bad if q[0]=="s" and bad[q]>4}; stones-={q[1] for q in bad if q[0]=="o" and bad[q]>4}; bad={q:v for q,v in bad.items() if v<=4}
    say("seeds",e.ram[0xd4],"stones",e.ram[0xd5],"mode",e.ram[0xd0],"lost frames",e.w(0x2a),"pictures/s %.1f"%(b.pics/e.f*60.1)); return b
if __name__=="__main__":
    b=play(Bot(core=sys.argv[1] if len(sys.argv)>1 else "snes9x")); np.savetxt("build/run.txt",b.log,"%d")
