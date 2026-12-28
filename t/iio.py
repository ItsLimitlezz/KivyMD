# ImageIO through ctypes, drawing a frame in the same way as Kivy's img_imageio.pyx
import ctypes as C
F = '/System/Library/Frameworks/'
def lib(n): return C.CDLL(f'{F}{n}.framework/{n}')
cf, cg, ii = lib('CoreFoundation'), lib('CoreGraphics'), lib('ImageIO')
V, Z, L, I, U = C.c_void_p, C.c_size_t, C.c_long, C.c_int, C.c_uint32
def f(l, name, res, *a):
    x = getattr(l, name); x.restype = res; x.argtypes = a; return x
class Rect(C.Structure): _fields_ = [(n, C.c_double) for n in 'xywh']
DataCreate = f(cf, 'CFDataCreate', V, V, C.c_char_p, L); Release = f(cf, 'CFRelease', None, V); Refs = f(cf, 'CFGetRetainCount', L, V)
Str = f(cf, 'CFStringGetCString', C.c_bool, V, C.c_char_p, L, U)
Dict = f(cf, 'CFDictionaryCreate', V, V, C.POINTER(V), C.POINTER(V), L, V, V)
SrcData = f(ii, 'CGImageSourceCreateWithData', V, V, V); Count = f(ii, 'CGImageSourceGetCount', Z, V); Type = f(ii, 'CGImageSourceGetType', V, V)
Status = f(ii, 'CGImageSourceGetStatus', I, V); StatusAt = f(ii, 'CGImageSourceGetStatusAtIndex', I, V, Z); At = f(ii, 'CGImageSourceCreateImageAtIndex', V, V, Z, V)
W = f(cg, 'CGImageGetWidth', Z, V); H = f(cg, 'CGImageGetHeight', Z, V)
Space = f(cg, 'CGColorSpaceCreateDeviceRGB', V); SpRel = f(cg, 'CGColorSpaceRelease', None, V)
Ctx = f(cg, 'CGBitmapContextCreate', V, V, Z, Z, Z, Z, V, U); CtxRel = f(cg, 'CGContextRelease', None, V)
Draw = f(cg, 'CGContextDrawImage', None, V, Rect, V); Blend = f(cg, 'CGContextSetBlendMode', None, V, I)
def key(name): return V.in_dll(ii, name)
def options(**k):
    n = len(k); ks = (V * n)(*[key(x).value for x in k]); vs = (V * n)(*[V.in_dll(cf, 'kCFBooleanTrue' if v else 'kCFBooleanFalse').value for v in k.values()])
    return Dict(None, ks, vs, n, C.addressof(C.c_char.in_dll(cf, 'kCFTypeDictionaryKeyCallBacks')), C.addressof(C.c_char.in_dll(cf, 'kCFTypeDictionaryValueCallBacks')))
def pixels(img):
    w, h = W(img), H(img); buf = C.create_string_buffer(w * h * 4); sp = Space(); c = Ctx(buf, w, h, 8, w * 4, sp, (2 << 12) | 6)
    Blend(c, 17); Draw(c, Rect(0, 0, w, h), img); CtxRel(c); SpRel(sp)
    b = bytearray(buf.raw[:w * h * 4]); b[0::4], b[2::4] = b[2::4], b[0::4]; return w, h, bytes(b)
def typ(s):
    t = Type(s); b = C.create_string_buffer(200); return b.value.decode() if t and Str(t, b, 200, 0x08000100) else None
def source(data):
    d = DataCreate(None, data, len(data)); s = SrcData(d, None); return d, s
def read(data, limit=None):
    '''(type, status of the file, [(status, pixels or None) of every image])'''
    d, s = source(data); Release(d)
    if not s: return None, None, []
    out = []
    for i in range(Count(s)):
        im = At(s, i, None); st = StatusAt(s, i); p = pixels(im) if im else None; out.append((st, StatusAt(s, i), p))
        if im: Release(im)
    r = typ(s), Status(s), out; Release(s); return r
