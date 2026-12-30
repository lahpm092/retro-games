"""walk.py out.png "input" "poke" start step n: a strip of what a player sees"""
import subprocess,sys; o,i,p,a,s,n=sys.argv[1:7]; f=[str(int(a)+int(s)*k) for k in range(int(n))]; sys.exit(subprocess.run([sys.executable,"tools/shot.py",o,*f,"--in",i,"--poke",p,"--n","5","--x","1"]).returncode)
