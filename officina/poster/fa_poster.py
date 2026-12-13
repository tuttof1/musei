# Poster del negozio: ogni vettura del garage (profilo già controllato) su fondo pieno, stile grafico, con nome e anno.
# Uso: python3 fa_poster.py garage_elenco.json cartella_disegni_in_chiaro cartella_uscita
# Uscita: <id>_g.webp (2000x1000, per aprire e salvare), <id>_p.webp (1024x512, per le cornici), poster.json
import sys, json, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
EL, SRC, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf'
def font(px, w=700, wd=75):
    f = ImageFont.truetype(FONT, px)
    try: f.set_variation_by_axes([w, wd])
    except Exception: pass
    return f
# colore di fondo per squadra (tinte piene, scelte per far risaltare la vettura)
COL = {'Ferrari': '#f3c623', 'McLaren': '#1f4e9c', 'Mercedes': '#0f8f86', 'Williams': '#d9dde3', 'Red Bull': '#e8312b',
       'Lotus': '#c9a227', 'Brabham': '#e8edf2', 'Benetton': '#1e3f8f', 'Tyrrell': '#e4dccb', 'Renault': '#1d1d1f', 'Honda': '#c41e2a',
       'Jordan': '#2b2b2b', 'BRM': '#d8d1bf', 'Maserati': '#203a68', 'Alfa Romeo': '#e9e1cf', 'March': '#f2a516', 'Matra': '#e8e2d2',
       'Brawn': '#1c1c1c', 'Vanwall': '#e8dfc7', 'Hesketh': '#c6202f', 'Shadow': '#eae6dd', 'Cooper': '#c62f2a', 'Racing Point': '#1d1d1f',
       'Ligier': '#e9e4d8', 'Wolf': '#c9b26b', 'Toro Rosso': '#e3241b', 'Penske': '#e9e4d8'}
def colore(sq):
    s = sq or ''
    for k in sorted(COL, key=len, reverse=True):
        if s.startswith(k) or k in s: return COL[k]
    return '#e9e4d8'
def chiaro(hexc):
    r, g, b = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]; return 0.299 * r + 0.587 * g + 0.114 * b > 150
el = json.load(open(EL)); out = []
W, H = 2000, 1000
for x in el:
    if not x['media']: continue
    pid = x['media'][:12]; c = x['campi']; sq = c.get('squadra', '')
    car = Image.open(os.path.join(SRC, x['media']))
    opaca = car.mode != 'RGBA' or np.array(car.convert('RGBA'))[:, :, 3].min() == 255
    car = car.convert('RGBA')
    fondo = colore(sq)
    if opaca:                                      # disegno su foglio bianco: il fondo del poster prende il colore del foglio
        a = np.array(car)[:, :, :3]; ang = np.concatenate([a[:8, :8].reshape(-1, 3), a[-8:, -8:].reshape(-1, 3)]).mean(0)
        fondo = '#%02x%02x%02x' % tuple(int(v) for v in ang)
    img = Image.new('RGB', (W, H), fondo)
    # vettura: occupa ~84% della larghezza, appoggiata su una linea di terra
    bb = car.getbbox() or (0, 0, car.width, car.height); car = car.crop(bb)
    sc = min(W * 0.84 / car.width, H * 0.56 / car.height); cw, ch = int(car.width * sc), int(car.height * sc)
    car = car.resize((cw, ch), Image.LANCZOS)
    x0, ybase = (W - cw) // 2, int(H * 0.72)
    if not opaca:                                  # ombra morbida a terra
        om = Image.new('L', (W, H), 0); d = ImageDraw.Draw(om)
        d.ellipse([x0 + cw * 0.06, ybase - 14, x0 + cw * 0.94, ybase + 22], fill=120)
        om = om.filter(ImageFilter.GaussianBlur(18))
        img.paste((0, 0, 0), (0, 0), om.point(lambda v: int(v * 0.55)))
    img.paste(car, (x0, ybase - ch), car)
    d = ImageDraw.Draw(img); ink = '#141414' if chiaro(fondo) else '#f7f3ea'
    # cornice interna sottile e didascalia
    d.rectangle([28, 28, W - 29, H - 29], outline=ink, width=3)
    anni = x['anni']; anno = anni[0] if len(anni) == 1 else anni[0] + '–' + anni[-1]
    nome = (c.get('nome') or x['nome'] or '').upper()
    d.text((70, H - 200), nome, font=font(92, 800, 75), fill=ink)
    d.text((72, H - 96), (sq or '').upper(), font=font(40, 500, 100), fill=ink)
    tw = d.textlength(anno, font=font(120, 800, 75)); d.text((W - 70 - tw, H - 214), anno, font=font(120, 800, 75), fill=ink)
    tf = 'TUTTO F1 · IL NEGOZIO DEI POSTER'; t2 = d.textlength(tf, font=font(26, 600, 100))
    d.text((W - 70 - t2, 64), tf, font=font(26, 600, 100), fill=ink)
    img.save(os.path.join(OUT, pid + '_g.webp'), 'WEBP', quality=88, method=6)
    img.resize((1024, 512), Image.LANCZOS).save(os.path.join(OUT, pid + '_p.webp'), 'WEBP', quality=84, method=6)
    out.append({'id': pid, 'nome': c.get('nome') or x['nome'], 'squadra': sq, 'anni': anni, 'piloti': x['piloti'], 'fondo': fondo})
out.sort(key=lambda p: (p['anni'][0], p['squadra'], p['nome']))
json.dump(out, open(os.path.join(OUT, 'poster.json'), 'w'), ensure_ascii=False, indent=0)
print('poster', len(out))
