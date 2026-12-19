# Texture della facciata del Museo Alfa Romeo (esterno per la piazza).
# Tutto fatto qui: pietra crema da Poly Haven (CC0) + giunti delle lastre, luci a terra,
# interno delle vetrine (foto vere d'epoca dall'archivio) e atrio dietro la porta.
import cv2, numpy as np, os
T = '/home/claude/lavoro/tex/'
OUT = '/home/claude/lavoro/esterno/tex/'
os.makedirs(OUT, exist_ok=True)
FOTO = '/home/claude/musei/pionieri-v2/'

def tile(img, w, h):
    ry, rx = -(-h // img.shape[0]), -(-w // img.shape[1])
    return np.tile(img, (ry, rx, 1))[:h, :w]

# ---------------------------------------------------------------- pietra crema (tileable, 1 px = 1 cm su 2 m)
pietra = cv2.imread(T + 'beige_wall_001_Diffuse.jpg').astype(np.float32) / 255
g = cv2.cvtColor(pietra, cv2.COLOR_BGR2GRAY)
g = (g - g.mean()) * 0.8 + 1.0                       # solo la trama, colore lo diamo noi
crema = np.array([0.66, 0.80, 0.90], np.float32)      # BGR: crema caldo (circa #f0e3cc)
P = np.clip(g[:, :, None] * crema, 0, 1)
cv2.imwrite(OUT + 'crema_tile.jpg', (P * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])

# ---------------------------------------------------------------- facciata intera: 30 m x 10 m su 2048 x 1024
W, H = 2048, 1024
pxm_x, pxm_y = W / 30.0, H / 10.0
base = cv2.resize(P, (int(2 * pxm_x), int(2 * pxm_y)), interpolation=cv2.INTER_AREA)   # 2 m per ripetizione
fac = tile(base, W, H).copy()
# lastre di pietra 1,5 x 0,75 m con giunti sottili e lieve variazione di tono per lastra
rng = np.random.default_rng(7)
for j in range(0, 14):
    y0, y1 = int(H - (j + 1) * 0.75 * pxm_y), int(H - j * 0.75 * pxm_y)
    off = 0.75 if j % 2 else 0.0
    xs = np.arange(-1.5 + off, 31.5, 1.5)
    for a in xs:
        x0, x1 = int(a * pxm_x), int((a + 1.5) * pxm_x)
        x0c, x1c, y0c, y1c = max(0, x0), min(W, x1), max(0, y0), min(H, y1)
        if x1c <= x0c or y1c <= y0c: continue
        fac[y0c:y1c, x0c:x1c] *= 1.0 + rng.uniform(-0.035, 0.035)
    cv2.line(fac, (0, max(0, y0)), (W, max(0, y0)), (0.50, 0.60, 0.68), 2, cv2.LINE_AA)
    for a in xs:
        x = int(a * pxm_x)
        cv2.line(fac, (x, max(0, y0)), (x, y1), (0.50, 0.60, 0.68), 2, cv2.LINE_AA)
# zoccolo un po' più scuro (0 - 0,75 m) e sporco leggero alla base
yz = int(H - 0.75 * pxm_y)
fac[yz:] *= 0.86
grad = np.linspace(1.0, 0.9, H - int(H - 0.4 * pxm_y))[:, None, None]
fac[int(H - 0.4 * pxm_y):] *= grad
cv2.imwrite(OUT + 'facciata.jpg', np.clip(fac * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])

# ---------------------------------------------------------------- luce: lame calde dalle luci a terra (mappa emissiva)
E = np.zeros((H // 2, W // 2), np.float32)
ex, ey = (W // 2) / 30.0, (H // 2) / 10.0
luci = [-14.4, -5.6, 5.6, 14.4, -9.9, 9.9]          # ai piedi dei pilastri e al centro dei muri
for lx in luci:
    cx = int((lx + 15) * ex)
    for yy in range(E.shape[0]):
        h = (E.shape[0] - yy) / ey                  # metri da terra
        if h < 0.05 or h > 7.6: continue
        larg = 0.25 + h * 0.32
        inten = np.exp(-h / 4.5) * (1.0 if h > 0.3 else h / 0.3)
        xs = np.arange(E.shape[1])
        E[yy] += inten * np.exp(-((xs - cx) / ex / larg) ** 2)
E = np.clip(E, 0, 1)
em = np.dstack([E * 0.42, E * 0.72, E * 1.0])         # BGR caldo
em = cv2.GaussianBlur(em, (0, 0), 2)
cv2.imwrite(OUT + 'facciata_luce.jpg', np.clip(em * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])

# ---------------------------------------------------------------- interno vetrine (atlante 2048 x 1024, «unlit»)
# riquadri: [0] parete di fondo sinistra (foto Alfetta n. 1), [1] parete di fondo destra (Farina 158),
# [2] pavimento, [3] soffitto, [4] fianchi; [5] atrio dietro la porta
A = np.zeros((1024, 2048, 3), np.float32)
def fondo(foto_path, w, h):
    img = cv2.imread(foto_path).astype(np.float32) / 255
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = np.dstack([g * 0.97, g * 0.99, g * 1.02])   # bianco e nero appena caldo
    # parete crema con la foto grande incorniciata
    wall = np.ones((h, w, 3), np.float32) * np.array([0.78, 0.86, 0.91])
    fw, fh = int(w * 0.80), int(h * 0.62)
    ih, iw = g.shape[:2]
    s = max(fw / iw, fh / ih); r = cv2.resize(g, (int(iw * s) + 1, int(ih * s) + 1), interpolation=cv2.INTER_AREA)
    oy, ox = (r.shape[0] - fh) // 2, (r.shape[1] - fw) // 2
    x0, y0 = (w - fw) // 2, int(h * 0.12)
    wall[y0 - 6:y0 + fh + 6, x0 - 6:x0 + fw + 6] = (0.12, 0.12, 0.12)
    wall[y0:y0 + fh, x0:x0 + fw] = r[oy:oy + fh, ox:ox + fw]
    # pozze di luce dai faretti (dall'alto) e penombra in basso
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    L = 0.55 + 0.0 * xx
    for cx in (0.2, 0.5, 0.8):
        L += 0.55 * np.exp(-(((xx - cx * w) / (0.16 * w)) ** 2) - (((yy - 0.05 * h) / (0.55 * h)) ** 2))
    L *= 1.0 - 0.35 * (yy / h) ** 2
    return np.clip(wall * L[:, :, None] * 1.05, 0, 1)
A[0:512, 0:1024] = fondo(FOTO + 'foto_alfetta.webp', 1024, 512)
A[0:512, 1024:2048] = fondo(FOTO + 'foto_alfa.webp', 1024, 512)
# pavimento lucido grigio scuro con riflessi delle luci
yy, xx = np.mgrid[0:256, 0:512].astype(np.float32)
pav = np.ones((256, 512, 3), np.float32) * np.array([0.20, 0.20, 0.22])
for cx in (0.2, 0.5, 0.8):
    pav += 0.25 * np.exp(-(((xx - cx * 512) / 50) ** 2) - (((yy - 60) / 90) ** 2))[:, :, None]
A[512:768, 0:512] = np.clip(pav, 0, 1)
# soffitto crema con faretti accesi
sof = np.ones((256, 512, 3), np.float32) * np.array([0.80, 0.88, 0.93])
for i in range(8):
    for j in range(3):
        cv2.circle(sof, (int(32 + i * 64), int(50 + j * 78)), 9, (0.85, 0.97, 1.0), -1, cv2.LINE_AA)
        cv2.circle(sof, (int(32 + i * 64), int(50 + j * 78)), 18, (0.82, 0.92, 0.97), 2, cv2.LINE_AA)
A[512:768, 512:1024] = sof
# fianchi: crema con lesena rossa
fi = np.ones((256, 512, 3), np.float32) * np.array([0.74, 0.83, 0.88])
fi[:, 200:312] = (0.10, 0.10, 0.52)                  # rosso Alfa (BGR)
fi *= np.linspace(1.05, 0.75, 256)[:, None, None]
A[768:1024, 0:512] = fi
# atrio dietro la porta: parete di fondo crema, fascia rossa, banco reception in ottone, luce calda
at = np.ones((512, 1024, 3), np.float32) * np.array([0.72, 0.84, 0.92])
at[300:340] = (0.10, 0.10, 0.55)
at[380:] = (0.35, 0.40, 0.45)
cv2.rectangle(at, (380, 330), (644, 420), (0.30, 0.55, 0.72), -1)
cv2.rectangle(at, (380, 330), (644, 340), (0.45, 0.70, 0.85), -1)
yy, xx = np.mgrid[0:512, 0:1024].astype(np.float32)
at *= (0.75 + 0.45 * np.exp(-(((xx - 512) / 380) ** 2) - (((yy - 120) / 260) ** 2)))[:, :, None]
A[512:1024, 1024:2048] = np.clip(at, 0, 1)
cv2.imwrite(OUT + 'vetrine.jpg', np.clip(A * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])

# ---------------------------------------------------------------- pavimento esterno e siepe (tile)
pv = cv2.imread(T + 'rectangular_paving_Diffuse.jpg').astype(np.float32) / 255
pv = np.clip(pv * np.array([0.93, 0.98, 1.02]) * 1.05, 0, 1)
cv2.imwrite(OUT + 'pavimento.jpg', cv2.resize((pv * 255).astype(np.uint8), (512, 512), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 86])
rng = np.random.default_rng(3)
n = rng.random((128, 128)).astype(np.float32)
n = cv2.GaussianBlur(cv2.resize(n, (256, 256)), (0, 0), 1.2)
foglie = np.dstack([0.10 + 0.10 * n, 0.25 + 0.22 * n, 0.14 + 0.10 * n])
cv2.imwrite(OUT + 'siepe.jpg', np.clip(foglie * 255, 0, 255).astype(np.uint8))
# loghi (già ritagliati puliti dall'immagine di Luca)
for a in ('1950', '1982', '2015'):
    l = cv2.imread(f'/home/claude/lavoro/loghi/logo_{a}.png', cv2.IMREAD_UNCHANGED)
    cv2.imwrite(OUT + f'logo_{a}.png', l)
print('texture pronte')
