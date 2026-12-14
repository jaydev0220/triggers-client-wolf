import ctypes as c
egl=c.CDLL('libEGL.so.1')
egl.eglGetProcAddress.restype=c.c_void_p
def ext(name,restype,*args):
    return c.CFUNCTYPE(restype,*args)(egl.eglGetProcAddress(name.encode()))
ptr=c.c_void_p
devices=(ptr*16)()
count=c.c_int()
assert ext('eglQueryDevicesEXT',c.c_uint,c.c_int,ptr,ptr)(16,devices,c.byref(count))
egl.eglQueryString.restype=c.c_char_p
for device in devices[:count.value]:
    display=ptr(ext('eglGetPlatformDisplayEXT',ptr,c.c_uint,ptr,ptr)(0x313F,device,None))
    if egl.eglInitialize(display,None,None):
        vendor=egl.eglQueryString(display,0x3053)
        print(vendor)
        if b'NVIDIA' in vendor:
            assert egl.eglBindAPI(0x30A2)
            egl.eglCreateContext.restype=ptr
            ctx=ptr(egl.eglCreateContext(display,None,None,None))
            assert ctx and egl.eglMakeCurrent(display,None,None,ctx)
            renderer=ext('glGetString',c.c_char_p,c.c_uint)(0x1F01)
            print(renderer)
            assert b'NVIDIA' in renderer
            break
else:
    raise RuntimeError('No NVIDIA EGL display')
