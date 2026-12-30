import sys,os,glob; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../build/"); r=bytearray(4<<20); used=0
b=open(O+"bank0.sfc","rb").read(); r[:len(b[:65536])]=b[:65536]
for f in glob.glob(O+"b[c-f][0-9a-f].bin"): n=int(os.path.basename(f)[1:3],16)-0xC0; d=open(f,"rb").read(); r[n<<16:(n<<16)+len(d)]=d
r[0xffdc:0xffe0]=b"\xff\xff\0\0"; s=sum(r)&65535; r[0xffdc:0xffe0]=bytes(((s^65535)&255,(s^65535)>>8,s&255,s>>8)); open(sys.argv[1],"wb").write(r); print(sys.argv[1],"checksum %04x"%s)
