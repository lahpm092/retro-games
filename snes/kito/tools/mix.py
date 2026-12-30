"""loudness of every part alone, day and night"""
import subprocess,os,sys,numpy as np; sys.path[:0]=["gen","tools"]; import snd
G=lambda x,r: 20*np.log10(np.sqrt((x**2).mean())+1e-9)
def aw(m,r):                                   # A-weighted level
    F=np.fft.rfft(m); f=np.fft.rfftfreq(len(m),1/r)+1e-3; w=12194**2*f**4/((f**2+20.6**2)*np.sqrt((f**2+107.7**2)*(f**2+737.9**2))*(f**2+12194**2))*1.2589; return G(np.fft.irfft(F*w),r)
for solo in[None]+list(range(7)):
    e=dict(os.environ); 
    if solo is not None: e["SOLO"]=str(solo)
    subprocess.run("./build.sh music",shell=True,capture_output=True,env=e); o=[]
    for tod in("5400","f000"):
        x,r=snd.rec("snes9x",2100,None,",".join(f"{k}:24:{tod}" for k in range(1,2100,8))); m=x.mean(1)[int(2*r):]; o.append("rms %6.1f dB  A %6.1f  peak %.2f"%(G(m,r),aw(m,r),np.abs(x).max()))
    print("all " if solo is None else "part%d"%solo," day",o[0],"  night",o[1])
subprocess.run("./build.sh music",shell=True,capture_output=True)
