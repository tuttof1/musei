# Locandine generiche disegnate da noi: una per decennio, monoposto stilizzata, niente volti né titoli inventati.
import cairocffi as cairo, math
from PIL import Image
W, H = 600, 860
EPOCHE = [('ANNI ’50', (0.93, 0.86, 0.68), (0.62, 0.08, 0.08), 'sigaro'), ('ANNI ’60', (0.16, 0.30, 0.45), (0.95, 0.80, 0.25), 'sigaro2'),
          ('ANNI ’70', (0.95, 0.55, 0.15), (0.10, 0.10, 0.12), 'cuneo'), ('ANNI ’80', (0.08, 0.10, 0.25), (0.90, 0.15, 0.20), 'turbo'),
          ('ANNI ’90', (0.85, 0.85, 0.82), (0.10, 0.25, 0.65), 'novanta'), ('ANNI 2000', (0.12, 0.12, 0.12), (0.85, 0.85, 0.85), 'duemila'),
          ('ANNI 2010', (0.05, 0.25, 0.25), (0.30, 0.90, 0.80), 'ibrida'), ('ANNI 2020', (0.40, 0.05, 0.10), (0.98, 0.85, 0.30), 'effetto')]
def testo(c, t, x, y, size, col, peso=cairo.FONT_WEIGHT_BOLD):
    c.select_font_face('DejaVu Sans Condensed', cairo.FONT_SLANT_NORMAL, peso); c.set_font_size(size)
    xb, yb, ww, hh, _, _ = c.text_extents(t); c.move_to(x - ww / 2 - xb, y); c.set_source_rgb(*col); c.show_text(t)
def auto(c, tipo, x, y, L, col):
    s = L / 100.0
    c.save(); c.translate(x, y); c.scale(s, s)
    if tipo.startswith('sigaro'):
        c.move_to(-50, 0); c.curve_to(-50, -9, -30, -14, 0, -14); c.curve_to(25, -14, 45, -10, 52, -2); c.line_to(52, 2); c.line_to(-50, 2); c.close_path()
    elif tipo == 'cuneo':
        c.move_to(-52, 2); c.line_to(-52, -4); c.line_to(10, -12); c.line_to(30, -22); c.line_to(48, -22); c.line_to(48, -8); c.line_to(52, 2); c.close_path()
    else:
        c.move_to(-54, 2); c.line_to(-54, -2); c.curve_to(-30, -4, -10, -10, 10, -12); c.line_to(32, -14); c.line_to(40, -26); c.line_to(54, -26); c.line_to(54, -6); c.line_to(52, 2); c.close_path()
    c.set_source_rgb(*col); c.fill()
    if tipo not in ('sigaro', 'sigaro2'):
        c.rectangle(-58, -6, 10, 3); c.fill()     # ala anteriore
    if tipo in ('turbo', 'novanta', 'duemila', 'ibrida', 'effetto'):
        c.rectangle(44, -30, 14, 4); c.fill()     # ala posteriore alta
    c.arc(-6, -16, 5, math.pi, 2 * math.pi); c.set_source_rgb(0.1, 0.1, 0.1); c.fill()   # casco (senza volto)
    for wx, r in ((-34, 10 if tipo.startswith('sigaro') else 9), (34, 11 if tipo.startswith('sigaro') else 12)):
        c.arc(wx, 2, r, 0, 2 * math.pi); c.set_source_rgb(0.06, 0.06, 0.06); c.fill()
        c.arc(wx, 2, r * 0.45, 0, 2 * math.pi); c.set_source_rgb(0.55, 0.55, 0.55); c.fill()
    c.restore()
for i, (titolo, fondo, acc, tipo) in enumerate(EPOCHE):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    c.set_source_rgb(*fondo); c.paint()
    # raggi di velocità
    for k in range(18):
        y = 300 + k * 18; c.set_source_rgba(*acc, 0.10 + 0.02 * (k % 3)); c.rectangle(0, y, W, 6); c.fill()
    c.set_source_rgba(*acc, 1); c.set_line_width(10); c.rectangle(24, 24, W - 48, H - 48); c.stroke()
    chiaro = sum(fondo) > 1.6
    tc = (0.08, 0.08, 0.08) if chiaro else (0.97, 0.95, 0.9)
    testo(c, 'TUTTO F1', W / 2, 120, 72, tc)
    testo(c, 'AL CINEMA', W / 2, 168, 30, acc)
    auto(c, tipo, W / 2, 520, 460, acc if not chiaro else (0.62, 0.08, 0.08))
    c.set_source_rgba(*tc, 1); c.rectangle(60, 560, W - 120, 3); c.fill()
    testo(c, titolo, W / 2, 680, 76, tc)
    testo(c, 'PROSSIMAMENTE IN SALA', W / 2, 760, 26, acc, cairo.FONT_WEIGHT_NORMAL)
    s.write_to_png('/tmp/loc.png'); Image.open('/tmp/loc.png').convert('RGB').save(f'locandine/locandina_{i + 1}.webp', quality=86)
im = [Image.open(f'locandine/locandina_{i + 1}.webp').resize((150, 215)) for i in range(8)]
t = Image.new('RGB', (1200, 215)); [t.paste(x, (150 * i, 0)) for i, x in enumerate(im)]; t.save('/tmp/loc_tutte.png')
