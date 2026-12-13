# panorami dei caschi -> webp cifrati come il resto del museo (TF1C + IV + AES-GCM con la chiave dell'archivio da CHIAVE_MUSEI)
import os, sys, io
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
H = os.environ['CHIAVE_MUSEI']; K = AESGCM(bytes.fromhex(H)); src, dst = sys.argv[1], sys.argv[2]
for f in sorted(os.listdir(src)):
    if not f.endswith('.png'): continue
    b = io.BytesIO(); Image.open(os.path.join(src, f)).convert('RGB').save(b, 'WEBP', quality=84, method=6)
    iv = os.urandom(12); open(os.path.join(dst, 'pano_' + f[:-4] + '.webpx'), 'wb').write(b'TF1C' + iv + K.encrypt(iv, b.getvalue(), None)); print('cifrato', f)
