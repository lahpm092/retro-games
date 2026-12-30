"""shot.py out.png frames.. [--core snes9x|bsnes] [--in a-b:hex,..] [--rom r]: stills from the untouched rom. never plays sound"""
import subprocess,sys,glob,os; from PIL import Image; a=sys.argv[1:]; opt={"--rom":"deliverable/kito.sfc","--core":"snes9x","--in":None,"--poke":None,"--n":"4","--x":"2"}
for k in list(opt):
    if k in a: i=a.index(k); opt[k]=a[i+1]; del a[i:i+2]
S="build/shots/"; os.makedirs(S,exist_ok=True); S+=f"sh{os.getpid()}_"; f=[int(x) for x in a[1:]]
c=["tools/run",f"tools/{opt['--core']}.dylib",opt["--rom"],str(max(f)+2),"-s",",".join(map(str,f)),"-p",S]; c+=["-i",opt["--in"]] if opt["--in"] else []; c+=["-P",opt["--poke"]] if opt["--poke"] else []
r=subprocess.run(c,capture_output=True,text=True); print(r.stderr.strip()[-200:]); im=[Image.open(x).convert("RGB") for x in sorted(glob.glob(S+"*.ppm"))]; n=int(opt["--n"]); x=int(opt["--x"]); w,h=im[0].size
if w==512: im=[m.resize((256,h if h<300 else h//2),0) for m in im]; w,h=im[0].size
o=Image.new("RGB",(min(n,len(im))*(w+4),((len(im)+n-1)//n)*(h+4)),(40,40,60)); [o.paste(m,((i%n)*(w+4),(i//n)*(h+4))) for i,m in enumerate(im)]; o.resize((o.width*x,o.height*x),0).save(a[0]); [os.remove(q) for q in glob.glob(S+"*.ppm")]
