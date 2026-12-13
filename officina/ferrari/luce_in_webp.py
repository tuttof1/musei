# Copia per Ferrari/Benetton (identica a officina/script/luce_in_webp.py, ma usa la oidn_lm.py di questa cartella).
# mappe di luce cotte (float, .npy) -> webp sRGB (valore = luce * scala), con riduzione del rumore e bordi estesi
import numpy as np, cv2, sys, glob, os, json
cart, uscita, sale = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
os.makedirs(uscita, exist_ok=True)
pav = [np.load(f'{cart}/{k}_lm_pavimento.npy') for k in sale]
v = np.concatenate([p[p.sum(2) > 1e-6].ravel() for p in pav])
scala = float(os.environ['SCALA']) if os.environ.get('SCALA') else 0.92 / float(np.percentile(v, 99.6))
OIDN = os.environ.get('OIDN', '').split(',')
if any(OIDN):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import oidn_lm
info = {'scala': scala}
for k in sale:
    for f in sorted(glob.glob(f'{cart}/{k}_lm_*.npy')):
        g = os.path.basename(f)[len(k) + 4:-4]
        a = np.load(f)[::-1]                       # Blender salva dal basso: capovolgi per l'immagine
        m = (a.sum(2) > 1e-7).astype(np.uint8)
        pulita = k in OIDN
        if pulita: a = np.maximum(oidn_lm.pulisci(np.ascontiguousarray(a)), 0) * m[:, :, None]   # OpenImageDenoise: via il rumore, restano le ombre nette
        e = np.clip(a * scala, 0, 1) ** (1 / 2.2)
        u8 = (e * 255 + 0.5).astype(np.uint8)
        # rumore: filtro che rispetta i bordi, poi un velo di sfocatura solo dentro le isole
        d = u8 if pulita else cv2.fastNlMeansDenoisingColored(np.ascontiguousarray(u8[:, :, ::-1]), None, 5, 5, 5, 15)[:, :, ::-1]
        # pareti e soffitto: luce che cambia piano, quindi una sfocatura più forte (solo dentro le isole, senza sporcare i bordi)
        sig = {'pareti': 3.0, 'soffitto': 3.0, 'pedane': 1.6, 'pavimento': 1.2}.get(g, 1.5)
        if pulita: sig = {'pareti': 1.2, 'soffitto': 1.5}.get(g, 0.5)
        mf = m.astype(np.float32)
        num = cv2.GaussianBlur(d.astype(np.float32) * mf[:, :, None], (0, 0), sig); den = cv2.GaussianBlur(mf, (0, 0), sig)[:, :, None]
        d = np.where(m[:, :, None] > 0, np.clip(num / np.maximum(den, 1e-4), 0, 255), d).astype(np.uint8)
        # estendi il colore oltre i bordi delle isole (niente aloni scuri con il mipmap)
        mm = cv2.erode(m, np.ones((3, 3), np.uint8))
        buco = (mm == 0).astype(np.uint8)
        d = cv2.inpaint(np.ascontiguousarray(d), buco, 3, cv2.INPAINT_TELEA) if buco.any() and mm.any() else d
        out = f'{uscita}/{k}_lm_{g}.webp'
        cv2.imwrite(out, np.ascontiguousarray(d[:, :, ::-1]), [cv2.IMWRITE_WEBP_QUALITY, 88])
        info[f'{k}_{g}'] = [int(os.path.getsize(out) / 1024), float(np.percentile(a[m > 0], 50)) if m.any() else 0]
json.dump(info, open(f'{uscita}/luce_info.json', 'w'), indent=1)
print(info)
