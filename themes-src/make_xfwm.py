"""Generate the Lumen xfwm4 window frame (original artwork, CC0).
Navy title bar, thin gold line, ivory line-glyph buttons."""
import cairo, math, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "config/includes.chroot/usr/share/themes/Lumen/xfwm4"
os.makedirs(OUT, exist_ok=True)
TH, R, BW = 30, 8, 3
NAVY_A = ((0.13, 0.19, 0.36), (0.07, 0.10, 0.20))   # active gradient top/bottom
NAVY_I = ((0.20, 0.24, 0.35), (0.15, 0.18, 0.27))   # inactive
GOLD_A, GOLD_I = (0.84, 0.64, 0.24), (0.45, 0.40, 0.30)
IVORY = (0.95, 0.92, 0.82)

def surf(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)

def bar(cr, w, active):
    top, bot = NAVY_A if active else NAVY_I
    g = cairo.LinearGradient(0, 0, 0, TH); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    cr.set_source(g); cr.rectangle(0, 0, w, TH); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.10 if active else 0.05); cr.rectangle(0, 0, w, 1); cr.fill()
    cr.set_source_rgb(*(GOLD_A if active else GOLD_I)); cr.rectangle(0, TH - 2, w, 2); cr.fill()

def piece(name, w, active, corner=None):
    s, cr = surf(w, TH)
    if corner:
        if corner == "left":
            cr.move_to(0, TH); cr.line_to(0, R); cr.arc(R, R, R, math.pi, 1.5 * math.pi); cr.line_to(w, 0); cr.line_to(w, TH)
        else:
            cr.move_to(0, TH); cr.line_to(0, 0); cr.line_to(w - R, 0); cr.arc(w - R, R, R, 1.5 * math.pi, 2 * math.pi); cr.line_to(w, TH)
        cr.close_path(); cr.clip()
    bar(cr, w, active); s.write_to_png(f"{OUT}/{name}")

def edge(name, w, h, active):
    s, cr = surf(w, h)
    cr.set_source_rgb(*(NAVY_A[1] if active else NAVY_I[1])); cr.paint(); s.write_to_png(f"{OUT}/{name}")

def button(name, glyph, state):
    W = 30; s, cr = surf(W, TH); cx, cy = W / 2, (TH - 2) / 2
    active = state != "inactive"
    if state in ("prelight", "pressed"):
        col = (0.64, 0.13, 0.18) if glyph == "close" else (0.84, 0.64, 0.24)
        a = 0.95 if state == "pressed" else 0.85
        cr.arc(cx, cy, 10, 0, 2 * math.pi); cr.set_source_rgba(*col, a); cr.fill()
    c = IVORY if active else (0.55, 0.58, 0.66)
    if state in ("prelight", "pressed") and glyph != "close":
        c = (0.12, 0.09, 0.02)
    cr.set_source_rgb(*c); cr.set_line_width(1.6); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    d = 4.5
    if glyph == "close":
        cr.move_to(cx - d, cy - d); cr.line_to(cx + d, cy + d); cr.move_to(cx + d, cy - d); cr.line_to(cx - d, cy + d)
    elif glyph == "hide":
        cr.move_to(cx - d, cy + 3); cr.line_to(cx + d, cy + 3)
    elif glyph == "maximize":
        cr.rectangle(cx - d, cy - d, 2 * d, 2 * d)
    elif glyph == "maximize-toggled":
        cr.rectangle(cx - d, cy - d + 2.5, 2 * d - 2.5, 2 * d - 2.5); cr.move_to(cx - d + 2.5, cy - d); cr.line_to(cx + d, cy - d); cr.line_to(cx + d, cy + d - 2.5)
    elif glyph == "menu":
        cr.set_line_width(2.2); cr.move_to(cx, cy - 6); cr.line_to(cx, cy + 6); cr.move_to(cx - 4.5, cy - 2); cr.line_to(cx + 4.5, cy - 2)
    elif glyph in ("shade", "shade-toggled"):
        cr.move_to(cx - d, cy + (1 if glyph == "shade" else -2)); cr.line_to(cx, cy + (-3 if glyph == "shade" else 2)); cr.line_to(cx + d, cy + (1 if glyph == "shade" else -2))
    elif glyph in ("stick", "stick-toggled"):
        cr.arc(cx, cy, 3 if glyph == "stick" else 4.5, 0, 2 * math.pi)
        if glyph == "stick-toggled": cr.fill()
    cr.stroke(); s.write_to_png(f"{OUT}/{name}-{state}.png")

for act, suf in ((True, "active"), (False, "inactive")):
    for i in range(1, 6): piece(f"title-{i}-{suf}.png", 8, act)
    piece(f"top-left-{suf}.png", R + 2, act, "left"); piece(f"top-right-{suf}.png", R + 2, act, "right")
    edge(f"left-{suf}.png", BW, 8, act); edge(f"right-{suf}.png", BW, 8, act)
    edge(f"bottom-{suf}.png", 8, BW, act); edge(f"bottom-left-{suf}.png", BW, BW, act); edge(f"bottom-right-{suf}.png", BW, BW, act)
for g in ("close", "hide", "maximize", "maximize-toggled", "menu", "shade", "shade-toggled", "stick", "stick-toggled"):
    for st in ("active", "inactive", "prelight", "pressed"):
        button(g, g, st)
open(f"{OUT}/themerc", "w").write("""# Lumen — xfwm4 theme for Lumen OS (original artwork, CC0)
button_offset=6
button_spacing=0
full_width_title=true
title_alignment=center
title_vertical_offset_active=-1
title_vertical_offset_inactive=-1
title_shadow_active=false
title_shadow_inactive=false
active_text_color=#f3ead2
inactive_text_color=#9aa3bd
show_app_icon=true
shadow_delta_height=4
shadow_delta_width=0
shadow_delta_x=0
shadow_delta_y=-2
shadow_opacity=40
""")
print("frames:", len(os.listdir(OUT)))
