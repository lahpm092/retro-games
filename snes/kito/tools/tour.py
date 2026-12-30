"""tour.py out.png x,y,heading,tod ...: the real console at any spot of the island. optional 5th number: frames of walking forward first"""
import subprocess,sys,os,glob; from PIL import Image
core=os.environ.get("CORE","snes9x"); ims=[]
for i,a in enumerate(sys.argv[2:]):
    v=[float(q) for q in a.split(",")]; x,y,h,t=v[:4]; w=int(v[4]) if len(v)>4 else 0; n=240
    p=f"{n}:10:{int(x*256):04x},{n}:12:{int(y*256):04x},{n}:16:{int(h*16):04x},{n}:c0:{int(h):04x},{n}:24:{int(t*1024)&65535:04x},{n}:47c:{int(x*256):04x},{n}:47e:{int(y*256):04x},{n}:14:{0x7f00:04x}"
    e=n+70+w; S=f"build/shots/t{os.getpid()}_{i}_"; os.makedirs("build/shots",exist_ok=True)
    c=["tools/run",f"tools/{core}.dylib","deliverable/kito.sfc",str(e+2),"-s",str(e),"-p",S,"-P",p,"-i","130-134:8"+(f",{n+40}-{e}:10" if w else "")]
    subprocess.run(c,capture_output=True); f=glob.glob(S+"*.ppm")[0]; m=Image.open(f).convert("RGB"); os.remove(f); m=m.resize((256,m.height if m.height<300 else m.height//2),0).crop((0,30,256,192)); ims.append(m)
n=min(3,len(ims)); w,h=ims[0].size; o=Image.new("RGB",(n*(w+4),((len(ims)+n-1)//n)*(h+4)),(40,40,60)); [o.paste(m,((i%n)*(w+4),(i//n)*(h+4))) for i,m in enumerate(ims)]; o.resize((o.width*2,o.height*2),0).save(sys.argv[1])
