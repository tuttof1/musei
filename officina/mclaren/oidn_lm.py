# Pulisce dal rumore una mappa di luce float (H, W, 3) con OpenImageDenoise (filtro RTLightmap) — la libreria è quella dentro bpy
import ctypes, os, numpy as np
import glob as _g
LIB = os.path.dirname(_g.glob('/usr/local/lib/python3*/dist-packages/bpy/lib/libOpenImageDenoise.so.2')[0]) + '/'
for n in ['libtbb.so.12'] + [os.path.basename(f) for f in _g.glob(LIB + 'libOpenImageDenoise_core.so.*')]:
    try: ctypes.CDLL(LIB + n, mode=ctypes.RTLD_GLOBAL)
    except OSError: pass
O = ctypes.CDLL(LIB + 'libOpenImageDenoise.so.2')
O.oidnNewDevice.restype = ctypes.c_void_p; O.oidnNewFilter.restype = ctypes.c_void_p
O.oidnNewFilter.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
O.oidnCommitDevice.argtypes = [ctypes.c_void_p]
O.oidnSetSharedFilterImage.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t]
O.oidnSetFilterBool.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]
O.oidnSetFilterInt.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
O.oidnCommitFilter.argtypes = [ctypes.c_void_p]; O.oidnReleaseFilter.argtypes = [ctypes.c_void_p]; O.oidnReleaseDevice.argtypes = [ctypes.c_void_p]; O.oidnExecuteFilter.argtypes = [ctypes.c_void_p]
O.oidnGetDeviceError.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_char_p)]
FLOAT3 = 3   # OIDN_FORMAT_FLOAT3 (OIDN 2)
def pulisci(a, filtro=b'RT'):
    a = np.ascontiguousarray(a[:, :, :3], dtype=np.float32); out = np.empty_like(a); H, W = a.shape[:2]
    d = O.oidnNewDevice(1)   # CPU
    O.oidnCommitDevice(d)
    f = O.oidnNewFilter(d, filtro)
    O.oidnSetSharedFilterImage(f, b'color', a.ctypes.data, FLOAT3, W, H, 0, 0, 0)
    O.oidnSetSharedFilterImage(f, b'output', out.ctypes.data, FLOAT3, W, H, 0, 0, 0)
    if filtro == b'RT': O.oidnSetFilterBool(f, b'hdr', True)
    O.oidnSetFilterInt(f, b'maxMemoryMB', 900)
    O.oidnCommitFilter(f); O.oidnExecuteFilter(f)
    e = ctypes.c_char_p(); 
    if O.oidnGetDeviceError(d, ctypes.byref(e)): raise RuntimeError(e.value)
    O.oidnReleaseFilter(ctypes.c_void_p(f)); O.oidnReleaseDevice(ctypes.c_void_p(d))
    return out
if __name__ == '__main__':
    import sys
    a = np.load(sys.argv[1]); b = pulisci(a); print(a.mean(), b.mean(), a.std(), b.std())
