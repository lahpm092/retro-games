"""film.py out.mp4 [core] [extra frames]: replays build/run.txt on the untouched rom, picture and sound into a file. nothing is played aloud"""
import sys,subprocess,numpy as np,wave; sys.path.insert(0,"tools"); from emu import Emu
o=sys.argv[1]; e=Emu(sys.argv[2] if len(sys.argv)>2 else "snes9x",video=True,audio=True); run=[int(x) for x in open("build/run.txt")]+[0]*int(sys.argv[3] if len(sys.argv)>3 else 0)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","256x224","-r","60.0988","-i","-","-vf","scale=1024:896:flags=neighbor","-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p","build/film_v.mp4"],stdin=subprocess.PIPE)
for k in run: e.step(k); h=e.img.shape[0]; p.stdin.write(e.img[(h-224)//2:(h-224)//2+224,:256].tobytes() if e.img.shape[1]==256 else np.zeros((224,256,3),np.uint8).tobytes())
p.stdin.close(); p.wait(); a=np.concatenate(e.au); r=round(len(a)/2/len(run)*60.0988); w=wave.open("build/film_a.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(r); w.writeframes(a.tobytes()); w.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","build/film_v.mp4","-i","build/film_a.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",o]); print(o,len(run)/60.0988,"s")
