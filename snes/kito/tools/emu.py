"""a libretro core driven one frame at a time from python: pad in, work ram, picture and sound out. never makes a noise"""
import ctypes as C, numpy as np, os
class Info(C.Structure): _fields_=[("path",C.c_char_p),("data",C.c_void_p),("size",C.c_size_t),("meta",C.c_char_p)]
class Emu:
    def __init__(s,core="snes9x",rom="deliverable/kito.sfc",video=False,audio=False):
        import shutil,tempfile                                                                   # a private copy, so several can run side by side in one process
        L=s.L=C.CDLL(os.path.abspath(f"tools/{core}.dylib")); s.pad=0; s.fmt=0; s.img=None; s.want=video; s.au=[]; s.sound=audio; s.f=0; s.core=core
        ENV=C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p); VID=C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t); AUS=C.CFUNCTYPE(None,C.c_int16,C.c_int16); AUB=C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t); POL=C.CFUNCTYPE(None); INP=C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
        s.keep=[ENV(s.env),VID(s.vid),AUS(lambda a,b:None),AUB(s.aub),POL(lambda:None),INP(s.inp)]; s.dir=C.c_char_p(b"/tmp")
        for n,k in zip("environment video_refresh audio_sample audio_sample_batch input_poll input_state".split(),s.keep): getattr(L,"retro_set_"+n)(k)
        L.retro_init(); s.rom=open(rom,"rb").read(); g=Info(rom.encode(),C.cast(C.c_char_p(s.rom),C.c_void_p),len(s.rom),None); L.retro_load_game.restype=C.c_bool; assert L.retro_load_game(C.byref(g))
        L.retro_get_memory_data.restype=C.c_void_p; s.ram=np.ctypeslib.as_array(C.cast(L.retro_get_memory_data(2),C.POINTER(C.c_uint8)),(0x20000,))
    def env(s,c,d):
        if c==10: s.fmt=C.cast(d,C.POINTER(C.c_int))[0]; return True
        if c in(9,31): C.cast(d,C.POINTER(C.c_char_p))[0]=b"/tmp"; return True
        if c==3: C.cast(d,C.POINTER(C.c_bool))[0]=True; return True
        return False
    def vid(s,p,w,h,pitch):
        if not p or not s.want: return
        if s.fmt==1: a=np.ctypeslib.as_array(C.cast(p,C.POINTER(C.c_uint32)),(h,pitch//4))[:,:w]; s.img=np.stack([a>>16&255,a>>8&255,a&255],2).astype(np.uint8)
        else: a=np.ctypeslib.as_array(C.cast(p,C.POINTER(C.c_uint16)),(h,pitch//2))[:,:w]; s.img=np.stack([(a>>11)*255//31,(a>>6&31)*255//31,(a&31)*255//31] if s.fmt==2 else [(a>>10&31)*255//31,(a>>5&31)*255//31,(a&31)*255//31],2).astype(np.uint8)
    def aub(s,p,n):
        if s.sound: s.au.append(np.ctypeslib.as_array(C.cast(p,C.POINTER(C.c_int16)),(n*2,)).copy())
        return n
    def inp(s,p,d,i,k): return 0 if p or d!=1 else (s.pad if k==256 else s.pad>>k&1)
    def step(s,pad=0): s.pad=pad; s.L.retro_run(); s.f+=1
    def w(s,a): return int(s.ram[a])|int(s.ram[a+1])<<8
    def sw(s,a): v=s.w(a); return v-65536 if v>32767 else v
