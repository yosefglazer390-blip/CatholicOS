"""Lumen stained-glass wallpapers (original artwork, CC0).
A fan of leaded glass at the top; colored light falls from it across a calm field."""
import cairo, math, random, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "config/includes.chroot/usr/share/backgrounds/lumen"
W, H = 1920, 1080
JEWELS = [(0.66, 0.12, 0.18), (0.15, 0.30, 0.68), (0.11, 0.50, 0.33), (0.88, 0.66, 0.20),
          (0.45, 0.20, 0.58), (0.18, 0.50, 0.72)]

def poly(c, pts):
    c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.close_path()

def draw(dark):
    random.seed(9)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    bg = cairo.LinearGradient(0, 0, 0, H)
    if dark:
        bg.add_color_stop_rgb(0, 0.08, 0.10, 0.20); bg.add_color_stop_rgb(1, 0.03, 0.04, 0.08)
    else:
        bg.add_color_stop_rgb(0, 0.98, 0.95, 0.88); bg.add_color_stop_rgb(1, 0.93, 0.89, 0.80)
    c.set_source(bg); c.paint()
    cx, cy = W * 0.5, -H * 0.02
    a0, a1 = math.radians(38), math.radians(142)
    rays = 20
    angs = [a0 + (a1 - a0) * i / rays for i in range(rays + 1)]
    radii = [H * 0.13, H * 0.22, H * 0.30, H * 0.37, H * 0.43, H * 0.48]
    lead = (0.04, 0.05, 0.10) if dark else (0.33, 0.27, 0.22)
    colors = {}
    # 1) light beams falling from each pane column (drawn first, under the glass)
    for i in range(rays):
        col = random.choice(JEWELS); colors[i] = col
        m = (angs[i] + angs[i + 1]) / 2
        w0 = (angs[i + 1] - angs[i]) * radii[-1] * 0.5
        x0, y0 = cx + math.cos(m) * radii[-1], cy + math.sin(m) * radii[-1]
        dx, dy = math.cos(m), math.sin(m)
        L = H * 1.4
        px, py = -dy, dx
        pts = [(x0 + px * w0, y0 + py * w0), (x0 - px * w0, y0 - py * w0),
               (x0 + dx * L - px * w0 * 2.2, y0 + dy * L - py * w0 * 2.2), (x0 + dx * L + px * w0 * 2.2, y0 + dy * L + py * w0 * 2.2)]
        g = cairo.LinearGradient(x0, y0, x0 + dx * L * 0.8, y0 + dy * L * 0.8)
        a = 0.20 if dark else 0.16
        g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
        poly(c, pts); c.set_source(g); c.fill()
    # 2) the leaded glass
    for i in range(rays):
        for j in range(len(radii) - 1):
            ra, rb = radii[j], radii[j + 1]
            A = [(cx + math.cos(angs[i]) * ra, cy + math.sin(angs[i]) * ra),
                 (cx + math.cos(angs[i + 1]) * ra, cy + math.sin(angs[i + 1]) * ra),
                 (cx + math.cos(angs[i + 1]) * rb, cy + math.sin(angs[i + 1]) * rb),
                 (cx + math.cos(angs[i]) * rb, cy + math.sin(angs[i]) * rb)]
            col = colors[i] if random.random() < 0.6 else random.choice(JEWELS + [(1, 0.95, 0.82)])
            pieces = [A] if random.random() < 0.6 else [[A[0], A[1], A[2]], [A[0], A[2], A[3]]]
            for k, pc in enumerate(pieces):
                cc = col if k == 0 else random.choice(JEWELS)
                g = cairo.LinearGradient(pc[0][0], pc[0][1], pc[-1][0], pc[-1][1])
                g.add_color_stop_rgba(0, *[min(1, v * 1.45 + 0.1) for v in cc], 0.95 if dark else 0.85)
                g.add_color_stop_rgba(1, *cc, 0.92 if dark else 0.8)
                poly(c, pc); c.set_source(g); c.fill_preserve()
                c.set_source_rgb(*lead); c.set_line_width(4); c.stroke()
    # outer frame of the window
    c.set_source_rgb(*lead); c.set_line_width(9)
    c.arc(cx, cy, radii[-1], a0, a1); c.stroke()
    c.arc(cx, cy, radii[0], a0, a1); c.stroke()
    for a in (a0, a1):
        c.move_to(cx + math.cos(a) * radii[0], cy + math.sin(a) * radii[0]); c.line_to(cx + math.cos(a) * radii[-1], cy + math.sin(a) * radii[-1]); c.stroke()
    # gold center disc with a cross
    c.arc(cx, cy, radii[0], 0, math.pi); c.set_source_rgb(0.86, 0.66, 0.24); c.fill_preserve(); c.set_source_rgb(*lead); c.set_line_width(6); c.stroke()
    c.set_source_rgb(*lead); c.rectangle(cx - 7, cy + 40, 14, 84); c.rectangle(cx - 30, cy + 64, 60, 14); c.fill()
    # glow
    r = cairo.RadialGradient(cx, cy, 10, cx, cy, H * 0.75)
    r.add_color_stop_rgba(0, 1, 0.95, 0.80, 0.30 if dark else 0.35); r.add_color_stop_rgba(1, 1, 0.95, 0.80, 0)
    c.set_source(r); c.paint()
    s.write_to_png(f"{OUT}/lumen-glass-{'dark' if dark else 'light'}.png")

draw(False); draw(True)
print("ok")
