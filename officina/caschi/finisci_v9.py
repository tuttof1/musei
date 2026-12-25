import os, sys, ctypes, glob, json, numpy as np, cv2
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
K = bytes.fromhex(os.environ['CHIAVE_MUSEI']); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
LIB = glob.glob('/usr/local/lib/python3*/*-packages/bpy/lib/libOpenImageDenoise.so.2')[0].rsplit('/', 1)[0] + '/'
for n in [os.path.basename(x) for x in glob.glob(LIB + 'libtbb.so*') + glob.glob(LIB + 'libOpenImageDenoise_core.so*') + glob.glob(LIB + 'libOpenImageDenoise_device_cpu.so*')]:
    try: ctypes.CDLL(LIB + n, mode=ctypes.RTLD_GLOBAL)
    except OSError: pass
O = ctypes.CDLL(LIB + 'libOpenImageDenoise.so.2')
O.oidnNewDevice.restype = ctypes.c_void_p; O.oidnNewFilter.restype = ctypes.c_void_p; O.oidnNewFilter.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
O.oidnCommitDevice.argtypes = [ctypes.c_void_p]
O.oidnSetSharedFilterImage.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t]
O.oidnSetFilterBool.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]; O.oidnSetFilterInt.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]; O.oidnCommitFilter.argtypes = [ctypes.c_void_p]; O.oidnExecuteFilter.argtypes = [ctypes.c_void_p]
def pulisci(a):
    a = np.ascontiguousarray(a, dtype=np.float32); out = np.empty_like(a); H, W = a.shape[:2]
    d = O.oidnNewDevice(1); O.oidnCommitDevice(d); f = O.oidnNewFilter(d, b'RT')
    O.oidnSetSharedFilterImage(f, b'color', a.ctypes.data, 3, W, H, 0, 0, 0); O.oidnSetSharedFilterImage(f, b'output', out.ctypes.data, 3, W, H, 0, 0, 0)
    O.oidnSetFilterBool(f, b'hdr', True); O.oidnCommitFilter(f); O.oidnExecuteFilter(f); return out
def cifra(b, f):
    iv = os.urandom(12); open(f, 'wb').write(b'TF1C' + iv + AESGCM(K).encrypt(iv, b, None))
GR = ['pavimento', 'pareti', 'soffitto', 'basi']
# media delle mappe vecchie (sRGB decodificato) × 11.5 = luminosità di riferimento
def dec(u8): return (u8.astype(np.float32) / 255) ** 2.2
ref = {}
for g in ('pavimento', 'pareti'):
    o = cv2.imread(f'lm_{g}.webp')[:, :, ::-1]; m = o.sum(2) > 6; ref[g] = float(dec(o)[m].mean())
out = {}
for mom in ('sera', 'giorno'):
    A = {g: np.load(f'cotto/{mom}_{g}.npy')[::-1] for g in GR}
    v = np.concatenate([A[g][A[g].sum(2) > 1e-6].ravel() for g in ('pavimento', 'pareti', 'basi')])
    scala = 0.9 / float(np.percentile(v, 99.3)); st = {}
    for g in GR:
        a = A[g]; m = (a.sum(2) > 1e-7).astype(np.uint8)
        a = np.maximum(pulisci(a), 0) * m[:, :, None]
        e = np.clip(a * scala, 0, 1) ** (1 / 2.2); d = (e * 255 + 0.5).astype(np.uint8)
        mf = m.astype(np.float32); sig = 0.6
        num = cv2.GaussianBlur(d.astype(np.float32) * mf[:, :, None], (0, 0), sig); den = cv2.GaussianBlur(mf, (0, 0), sig)[:, :, None]
        d = np.where(m[:, :, None] > 0, np.clip(num / np.maximum(den, 1e-4), 0, 255), d).astype(np.uint8)
        mm = cv2.erode(m, np.ones((3, 3), np.uint8)); buco = (mm == 0).astype(np.uint8)
        if buco.any() and mm.any(): d = cv2.inpaint(np.ascontiguousarray(d), buco, 3, cv2.INPAINT_TELEA)
        ok, b = cv2.imencode('.webp', np.ascontiguousarray(d[:, :, ::-1]), [cv2.IMWRITE_WEBP_QUALITY, 88])
        cifra(b.tobytes(), f'{OUT}/lm_{mom}_{g}.webpx'); cv2.imwrite(f'cotto/anteprima_{mom}_{g}.jpg', d[:, :, ::-1])
        if g in ref: st[g] = float(dec(d)[m > 0].mean())
    out[mom] = {'scala': scala, 'media': st}
# k: sera come la v8 (× SERA), giorno con la stessa luce assoluta della sera (rapporto delle scale)
SERA = float(os.environ.get('SERA', '0.95'))
ks = SERA * 11.5 * (ref['pavimento'] + ref['pareti']) / (out['sera']['media']['pavimento'] + out['sera']['media']['pareti'])
kg = ks * out['sera']['scala'] / out['giorno']['scala'] * float(os.environ.get('GIORNO', '1.0'))
res = {'giorno': {'k': round(kg, 4)}, 'sera': {'k': round(ks, 4)}}
json.dump(res, open(f'{OUT}/luce.json', 'w')); print(json.dumps(res), json.dumps({m: out[m]['media'] for m in out}), ref)
