# Impacchetta la facciata per la piazza: file cifrati come i musei a sale (SHA-256('tuttof1-musei:'+hash), IV 12 byte + testo).
# uso: CHIAVE_MUSEI=<hash dell'archivio> python3 impacchetta.py <cartella_out> <facciata.glb> [foto_giorno.jpg foto_sera.jpg]
# La chiave arriva solo dalla variabile d'ambiente: non viene mai scritta in un file.
import sys, os, hashlib, shutil
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
H = os.environ.get('CHIAVE_MUSEI'); assert H and len(H) == 64, 'manca CHIAVE_MUSEI'
CH = AESGCM(hashlib.sha256(('tuttof1-musei:' + H).encode()).digest())
out, glb = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
def cifra(dati, dst):
    iv = os.urandom(12); open(dst, 'wb').write(iv + CH.encrypt(iv, dati, None))
cifra(open(glb, 'rb').read(), os.path.join(out, 'facciata.cif'))
cifra(b'tuttof1-musei', os.path.join(out, 'verifica.cif'))
for f, n in zip(sys.argv[3:5], ('foto_giorno.cif', 'foto_sera.cif')): cifra(open(f, 'rb').read(), os.path.join(out, n))
QUI = os.path.dirname(os.path.abspath(__file__))
shutil.copy(os.path.join(QUI, 'vedi.html'), os.path.join(out, 'index.html'))
shutil.copy(os.path.join(QUI, 'LEGGIMI.md'), os.path.join(out, 'LEGGIMI.md'))
for f in os.listdir(out):
    b = open(os.path.join(out, f), 'rb').read(); assert H.encode() not in b, f
print('pronto', out, sorted(os.listdir(out)))
