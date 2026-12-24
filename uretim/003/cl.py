# col.c icin Python sarmalayici: sahne tanimi, bina/insan yerlestirme
import ctypes as C,numpy as np,os,math
L=C.CDLL(os.environ.get('COL','/home/claude/col.so'));F=np.float32
class K(C.Structure):
    _fields_=[(a,C.c_float) for a in 'px py pz yaw foc hor sx sy sz'.split()]+[(a,C.c_float*3) for a in 'sun sky hz hs zen alb'.split()]+[(a,C.c_float) for a in 'dust ruz t grit sr stars frost'.split()]+[('fl',C.c_float*3),('flg',C.c_float)]
P=C.POINTER(C.c_float);p=lambda a:a.ctypes.data_as(P)
L.yuk.restype=C.c_float;L.yuk.argtypes=[C.c_float]*2;L.kur.argtypes=[C.c_int,C.c_float];L.pisir.argtypes=[C.c_float]*4
L.ciz.argtypes=[C.POINTER(K),P,C.c_int,C.c_int,C.c_int,P,P];L.firtina.argtypes=[C.c_int]*2+[C.c_float]*5+[P]*5
def sundir(az,el):a,e=math.radians(az),math.radians(el);return math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)
L.savur.argtypes=[C.POINTER(K),C.c_int,C.c_int,P,P,C.c_float]
def scene(**k):
    s=K()
    for a,v in k.items():
        if isinstance(v,(tuple,list)):v=(C.c_float*3)(*v)
        setattr(s,a,v)
    return s
def draw(s,w,h,B=None,g=.8):
    o=np.zeros((h,w,3),F);d=np.zeros((h,w),F);b=np.array(B if B is not None else np.zeros((1,6)),F);L.ciz(C.byref(s),p(b),0 if B is None else len(b),w,h,p(o),p(d));g and L.savur(C.byref(s),w,h,p(o),p(d),g);return o,d
def aces(c):c=np.maximum(c,0);return np.clip(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0,1)**(1/2.2)
