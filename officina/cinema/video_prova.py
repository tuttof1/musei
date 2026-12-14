# Video di prova disegnati da noi: conto alla rovescia da vecchia pellicola (schermo) e segnaposto del corridoio.
import cairocffi as cairo, math, subprocess, numpy as np, sys
W, H, FPS = 1280, 720, 25
def scrivi(nome, n, disegna, audio=None):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if audio: cmd += ['-f', 'lavfi', '-i', audio, '-shortest', '-c:a', 'aac', '-b:a', '96k']
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', nome]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for i in range(n):
        c = cairo.Context(s); disegna(c, i / FPS); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close(); p.wait()
def testo(c, t, x, y, size, col=(1, 1, 1), peso=cairo.FONT_WEIGHT_BOLD):
    c.select_font_face('DejaVu Sans Condensed', cairo.FONT_SLANT_NORMAL, peso); c.set_font_size(size)
    xb, yb, ww, hh, _, _ = c.text_extents(t); c.move_to(x - ww / 2 - xb, y); c.set_source_rgb(*col); c.show_text(t)
rng = np.random.default_rng(3)
def pellicola(c, t):
    c.set_source_rgb(0.08, 0.08, 0.08); c.paint()
    if t < 8:
        k = 8 - int(t); f = t % 1
        c.set_source_rgb(0.55, 0.55, 0.55); c.paint()
        cx, cy = W / 2, H / 2
        c.move_to(cx, cy); c.arc(cx, cy, 900, -math.pi / 2, -math.pi / 2 + 2 * math.pi * f); c.close_path(); c.set_source_rgb(0.35, 0.35, 0.35); c.fill()
        c.set_line_width(6); c.set_source_rgb(0.95, 0.95, 0.95)
        for r in (250, 290): c.arc(cx, cy, r, 0, 2 * math.pi); c.stroke()
        c.move_to(0, cy); c.line_to(W, cy); c.move_to(cx, 0); c.line_to(cx, H); c.set_line_width(3); c.stroke()
        testo(c, str(k), cx, cy + 150, 420, (0.05, 0.05, 0.05))
    elif t < 20:
        u = t - 8
        c.set_source_rgb(0.06, 0.02, 0.03); c.paint()
        a = min(1, u / 1.5) * min(1, (12 - u) / 1.5)
        c.set_source_rgba(0.83, 0.69, 0.22, a); c.rectangle(W / 2 - 300, 250, 600, 4); c.fill(); c.rectangle(W / 2 - 300, 470, 600, 4); c.fill()
        testo(c, 'TUTTO F1', W / 2, 345, 96, (0.96 * a, 0.9 * a, 0.78 * a))
        testo(c, 'CINEMA', W / 2, 430, 64, (0.83 * a, 0.69 * a, 0.22 * a))
        testo(c, 'Video di prova · i filmati veri arriveranno presto', W / 2, 560, 30, (0.8 * a, 0.8 * a, 0.8 * a), cairo.FONT_WEIGHT_NORMAL)
    # graffi e polvere da vecchia pellicola
    for _ in range(int(rng.integers(0, 4))):
        x = rng.uniform(0, W); c.set_source_rgba(1, 1, 1, rng.uniform(0.1, 0.35)); c.set_line_width(rng.uniform(1, 2.5)); c.move_to(x, 0); c.line_to(x + rng.uniform(-8, 8), H); c.stroke()
    for _ in range(int(rng.integers(2, 10))):
        c.arc(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1, 4), 0, 7); c.set_source_rgba(0, 0, 0, 0.6); c.fill()
def corridoio(c, t):
    c.set_source_rgb(0.12, 0.02, 0.04); c.paint()
    # prospettiva del corridoio che scorre
    cx, cy = W / 2, H / 2
    for i in range(14):
        z = ((i - t * 1.6) % 14) + 0.6; s = 1 / z
        c.set_source_rgba(0.83, 0.69, 0.22, min(0.5, s * 1.2)); c.set_line_width(3)
        c.rectangle(cx - 900 * s, cy - 520 * s, 1800 * s, 1040 * s); c.stroke()
    a = min(1, t / 1.2) * min(1, (10 - t) / 1.0)
    c.set_source_rgba(0, 0, 0, 0.55 * a); c.rectangle(240, 270, 800, 190); c.fill()
    testo(c, 'Il corridoio delle locandine', W / 2, 345, 54, (0.97 * a, 0.92 * a, 0.8 * a))
    testo(c, 'video in arrivo · tocca «Salta» per entrare in sala', W / 2, 410, 28, (0.83 * a, 0.69 * a, 0.22 * a), cairo.FONT_WEIGHT_NORMAL)
bip = "aevalsrc='if(lt(mod(t,1),0.08)*lt(t,8),0.25*sin(2*PI*1000*t),0)':s=44100:d=20"
scrivi('video/film_prova.mp4', 20 * FPS, pellicola, bip)
scrivi('video/corridoio_prova.mp4', 10 * FPS, corridoio, "anullsrc=r=44100:cl=mono:d=10")
