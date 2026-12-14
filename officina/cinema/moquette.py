# Moquette rossa a disegni (disegno nostro): fondo = trama Poly Haven «quatrefoil jacquard» (CC0) tinta rosso cinema, motivi dorati disegnati qui.
import cairocffi as cairo, numpy as np, cv2, math
N = 2048
base = cv2.resize(cv2.imread('ph/quatrefoil_jacquard_fabric_diff.jpg'), (N, N)).astype(np.float32)
lum = base.mean(2, keepdims=True) / base.mean()
rosso = np.array([0x22, 0x22, 0xB2], np.float32)[None, None] * 0.78   # BGR di #B22222 un po' più scuro
img = np.clip(rosso * (0.75 + 0.35 * lum), 0, 255)
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N); c = cairo.Context(s)
c.set_source_rgba(0, 0, 0, 0); c.paint()
def motivo(cx, cy, r):
    c.save(); c.translate(cx, cy)
    for k in range(4):
        c.save(); c.rotate(k * math.pi / 2)
        c.move_to(0, -r * 0.15)
        c.curve_to(r * 0.35, -r * 0.4, r * 0.25, -r * 0.95, 0, -r)
        c.curve_to(-r * 0.25, -r * 0.95, -r * 0.35, -r * 0.4, 0, -r * 0.15)
        c.close_path(); c.restore()
    c.set_source_rgba(0.72, 0.48, 0.2, 1); c.fill_preserve(); c.set_source_rgba(0.45, 0.3, 0.05, 1); c.set_line_width(N / 700); c.stroke()
    c.arc(0, 0, r * 0.13, 0, 2 * math.pi); c.set_source_rgba(0.72, 0.48, 0.2, 1); c.fill()
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4; c.arc(math.cos(a) * r * 0.62, math.sin(a) * r * 0.62, r * 0.07, 0, 2 * math.pi); c.fill()
    c.restore()
P = N / 2
for i in range(3):
    for j in range(3):
        motivo(i * P, j * P, P * 0.30)
for i in range(2):
    for j in range(2):
        cx, cy = P / 2 + i * P, P / 2 + j * P
        c.save(); c.translate(cx, cy); c.rotate(math.pi / 4)
        c.rectangle(-P * 0.06, -P * 0.06, P * 0.12, P * 0.12); c.set_source_rgba(0.72, 0.48, 0.2, 0.9); c.fill(); c.restore()
        for k in range(8):
            a = k * math.pi / 4; c.arc(cx + math.cos(a) * P * 0.2, cy + math.sin(a) * P * 0.2, P * 0.018, 0, 2 * math.pi)
            c.set_source_rgba(0.72, 0.48, 0.2, 0.85); c.fill()
a = np.frombuffer(s.get_data(), np.uint8).reshape(N, N, 4).astype(np.float32)
al = a[:, :, 3:4] / 255
oro = a[:, :, :3] * (0.8 + 0.25 * lum)
al = al * 0.72
out = img * (1 - al) + oro * al
cv2.imwrite('ph/moquette_diff.png', np.clip(out, 0, 255).astype(np.uint8))
cv2.imwrite('/tmp/moq.png', cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (512, 512)))
