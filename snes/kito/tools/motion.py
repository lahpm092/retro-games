"""motion.py "input" "poke" a b out.png: how far does the picture jump between frames, warp frames against new pictures"""
import subprocess,sys,numpy as np; from PIL import Image
inp,poke,a,b,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
subprocess.run(["tools/run","tools/snes9x.dylib","deliverable/kito.sfc",str(b+1),"-i",inp,"-P",poke,"-v","build/m.rgb","-W","build/w.bin"],capture_output=True)
v=np.fromfile("build/m.rgb",np.uint8).reshape(-1,224,256,3)[a:b].astype(int); w=np.fromfile("build/w.bin",np.uint8).reshape(-1,0x7000)[a:b]; pics=w[:,0x32].astype(int); g=lambda k:(w[:,k].astype(int)|w[:,k+1].astype(int)<<8).astype(np.int16)
R=v[:,36:186,12:244]; d=np.abs(np.diff(R,axis=0)).mean((1,2,3)); s=np.diff(pics)!=0; s2=np.r_[False,s[:-1]]
print("frames",b-a,"pictures",s.sum()); print("mean change, warp frame %.2f, new picture %.2f / after %.2f"%(d[~s&~s2].mean(),d[s].mean(),d[s2].mean()))
for i in range(min(30,b-a)): print(i,pics[i],"wf %5.2f wl %5.2f wt %4d dl %3d  d %.1f"%(g(0x3c)[i]/256,g(0x3e)[i]/256,g(0x40)[i],g(0xe2)[i],d[i]))
k=int(np.nonzero(s)[0][2]); im=np.concatenate([np.concatenate(list(v[k-2+3*j:k+1+3*j,33:189]),1) for j in range(2)]); Image.fromarray(im.astype(np.uint8)).resize((im.shape[1]*2,im.shape[0]*2),0).save(out)
