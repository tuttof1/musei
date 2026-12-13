# decifra pagine StatiCrypt e file .bin dell'archivio; password solo da env STATICRYPT_PASSWORD
import os,sys,re,json,hashlib,hmac
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
SALE=json.load(open('/home/claude/tuttof1-dati/script/cifratura/staticrypt.json'))['salt']
def pb(pw,giri,alg): return hashlib.pbkdf2_hmac(alg,pw.encode(),SALE.encode(),giri,32).hex()
_H=None
def hashed():
    global _H
    if _H is None:
        h=pb(os.environ['STATICRYPT_PASSWORD'],1000,'sha1'); h=pb(h,14000,'sha256'); _H=pb(h,585000,'sha256')
    return _H
def aes(key,iv,ct):
    d=Cipher(algorithms.AES(key),modes.CBC(iv)).decryptor(); u=padding.PKCS7(128).unpadder()
    return u.update(d.update(ct)+d.finalize())+u.finalize()
def pagina(path):
    t=open(path,encoding='utf-8').read()
    m=re.search(r'"staticryptEncryptedMsgUniqueVariableName"\s*:\s*"([0-9a-f]+)"',t)
    s=m.group(1); msg=s[64:]
    return aes(bytes.fromhex(hashed()),bytes.fromhex(msg[:32]),bytes.fromhex(msg[32:])).decode('utf-8')
def binf(b):
    k=bytes.fromhex(hashed()); f,r=b[:32],b[32:]
    assert hmac.compare_digest(f,hmac.new(k,r,'sha256').digest())
    return aes(k,r[:16],r[16:])
