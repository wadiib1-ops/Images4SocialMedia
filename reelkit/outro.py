#!/usr/bin/env python3
"""Abspann fuer Reels (Nutzerwunsch 04.12.2026): Seitenlogo mit Facebook- bzw. Instagram-Abzeichen
(page "both": beide Logos gleichzeitig, ein Video fuer Facebook und Instagram),
Einladung zum Folgen und zum Kommentieren. 1080x1920, 25 fps, sanfte Animation (Einblenden, Pop-in, Glanz).
Aufruf (Test): python3 reelkit/outro.py --page both|fb|ig --dur 5 --out outro.mp4
"""
import os, sys, math, argparse, subprocess
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import feed_template as ft

W, H, FPS = 1080, 1920, 25
LOGO = os.path.join(os.path.dirname(HERE), "images", "logo-neu.png")
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GREEN = (11, 61, 46); DEEP = (5, 30, 23); CREAM = (244, 237, 225); GOLD = (214, 178, 94); RED = (193, 39, 45)
PAGE = {"fb": "كرة القدم المغربية", "ig": "@moroccanfootballandfutsal", "both": "كرة القدم المغربية"}
FOLLOW = {"fb": "تابعوا صفحتنا على فيسبوك", "ig": "تابعوا حسابنا على إنستغرام", "both": "تابعونا على فيسبوك وإنستغرام"}
BTN = {"fb": "متابعة الصفحة", "ig": "متابعة الحساب", "both": "متابعة"}
COMMENT = "شاركونا رأيكم في التعليقات"
CX = 502  # Mitte des Inhalts: rechts bleibt Platz fuer die Like-/Kommentar-Buttons der App (x > 932)


def ease_out(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def ease_back(t):
    t = min(max(t, 0), 1); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def fb_icon(s):
    k = 4; S = s * k; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S - 1, S - 1), fill=(24, 119, 242, 255))
    f = ImageFont.truetype(LATIN, int(S * 0.78)); bb = d.textbbox((0, 0), "f", font=f)
    d.text(((S - (bb[2] - bb[0])) / 2 - bb[0] + S * 0.04, S - (bb[3] - bb[1]) - bb[1] + S * 0.02), "f", font=f, fill="white")
    return im.resize((s, s), Image.LANCZOS)


def ig_icon(s):
    k = 4; S = s * k
    g = Image.new("RGBA", (S, S)); px = g.load()
    stops = [(0.0, (254, 218, 117)), (0.3, (250, 126, 30)), (0.55, (214, 41, 118)), (0.8, (150, 47, 191)), (1.0, (79, 91, 213))]
    for y in range(0, S, 2):
        for x in range(0, S, 2):
            t = min(1, max(0, ((S - y) * 0.75 + (S - x) * 0.25) / S)); t = 1 - t
            for i in range(len(stops) - 1):
                if stops[i][0] <= t <= stops[i + 1][0]:
                    a = (t - stops[i][0]) / (stops[i + 1][0] - stops[i][0]); c0, c1 = stops[i][1], stops[i + 1][1]
                    c = tuple(int(c0[j] + (c1[j] - c0[j]) * a) for j in range(3)) + (255,); break
            for dy in (0, 1):
                for dx in (0, 1):
                    if x + dx < S and y + dy < S: px[x + dx, y + dy] = c
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, S - 1, S - 1), radius=int(S * 0.28), fill=255)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); im.paste(g, (0, 0), m); d = ImageDraw.Draw(im)
    w = int(S * 0.075); p = S * 0.2
    d.rounded_rectangle((p, p, S - p, S - p), radius=int(S * 0.17), outline="white", width=w)
    r = S * 0.15; d.ellipse((S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r), outline="white", width=w)
    r2 = S * 0.045; d.ellipse((S * 0.70 - r2, S * 0.30 - r2, S * 0.70 + r2, S * 0.30 + r2), fill="white")
    return im.resize((s, s), Image.LANCZOS)


def bubble_icon(s, col):
    k = 4; S = s * k; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((S * 0.05, S * 0.1, S * 0.95, S * 0.72), radius=int(S * 0.22), fill=col)
    d.polygon([(S * 0.25, S * 0.66), (S * 0.22, S * 0.94), (S * 0.48, S * 0.70)], fill=col)
    for i in range(3):
        cx = S * (0.30 + 0.20 * i); r = S * 0.065
        d.ellipse((cx - r, S * 0.41 - r, cx + r, S * 0.41 + r), fill=GREEN + (255,))
    return im.resize((s, s), Image.LANCZOS)


def background():
    bg = Image.new("RGB", (W, H), DEEP); d = ImageDraw.Draw(bg)
    for i in range(60):  # weicher Lichtkegel hinter dem Logo
        r = 900 - i * 14; a = i / 60
        c = tuple(int(DEEP[j] + (GREEN[j] * 1.25 - DEEP[j]) * a) for j in range(3))
        d.ellipse((CX - r, 700 - r, CX + r, 700 + r), fill=c)
    bg = bg.filter(ImageFilter.GaussianBlur(40))
    d = ImageDraw.Draw(bg)
    d.rectangle((0, 0, W, 10), fill=RED); d.rectangle((0, H - 10, W, H), fill=RED)
    return bg.convert("RGBA")


def text_layer(text, font, fill, rtl=True):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    kw = dict(direction="rtl", language="ar") if rtl else {}
    bb = d.textbbox((0, 0), text, font=font, **kw)
    im = Image.new("RGBA", (bb[2] - bb[0] + 20, bb[3] - bb[1] + 30), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0], 12 - bb[1]), text, font=font, fill=fill, **kw)
    return im


def put(frame, layer, cx, y, alpha=1.0, scale=1.0):
    if alpha <= 0 or scale <= 0.01: return
    l = layer
    if abs(scale - 1) > 1e-3:
        l = l.resize((max(1, int(l.width * scale)), max(1, int(l.height * scale))), Image.LANCZOS)
    if alpha < 1:
        l = l.copy(); a = l.getchannel("A").point(lambda v: int(v * alpha)); l.putalpha(a)
    frame.alpha_composite(l, (int(cx - l.width / 2), int(y - l.height / 2)))


def render(page, dur, out):
    bg = background()
    logo = Image.open(LOGO).convert("RGBA").resize((470, 470), Image.LANCZOS)
    ring = Image.new("RGBA", (560, 560), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring)
    rd.ellipse((4, 4, 555, 555), outline=GOLD + (255,), width=7)
    glow = Image.new("RGBA", (700, 700), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((90, 90, 610, 610), fill=(255, 255, 255, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(45))
    # Abzeichen: "both" = Facebook links unten, Instagram rechts unten am Logo, gleichzeitig sichtbar
    badges = [(fb_icon(124), -210), (ig_icon(124), 210)] if page == "both" else [((fb_icon if page == "fb" else ig_icon)(124), 210)]
    bring = Image.new("RGBA", (148, 148), (0, 0, 0, 0)); ImageDraw.Draw(bring).ellipse((0, 0, 147, 147), fill=DEEP + (255,))
    f_big = ImageFont.truetype(ft.FONT, 66); f_mid = ImageFont.truetype(ft.FONT, 44); f_btn = ImageFont.truetype(ft.FONT, 46)
    fs = 66
    while True:  # Zeile passt in die Breite links der App-Buttons
        t_follow = text_layer(FOLLOW[page], ImageFont.truetype(ft.FONT, fs), CREAM)
        if t_follow.width <= 860 or fs <= 44: break
        fs -= 2
    t_page = text_layer(PAGE[page], f_mid if page != "ig" else ImageFont.truetype(LATIN, 40), GOLD, rtl=page != "ig")
    t_handle = text_layer(PAGE["ig"], ImageFont.truetype(LATIN, 34), CREAM, rtl=False) if page == "both" else None
    dy = 50 if t_handle else 0  # Platz fuer die zweite Namenszeile (Instagram-Konto)
    # Button "متابعة" mit Plus-Zeichen
    bt = text_layer(BTN[page], f_btn, (255, 255, 255))
    bw, bh = bt.width + 150, 108
    btn = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(btn)
    bd.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=bh // 2, fill=RED + (255,))
    btn.alpha_composite(bt, (40, (bh - bt.height) // 2 + 2))
    px, py = bw - 62, bh // 2
    bd.rectangle((px - 18, py - 4, px + 18, py + 4), fill="white"); bd.rectangle((px - 4, py - 18, px + 4, py + 18), fill="white")
    # Kommentar-Zeile mit Sprechblase
    tc = text_layer(COMMENT, f_mid, CREAM); ic = bubble_icon(70, GOLD + (255,))
    com = Image.new("RGBA", (tc.width + 100, max(tc.height, 80)), (0, 0, 0, 0))
    com.alpha_composite(tc, (0, (com.height - tc.height) // 2)); com.alpha_composite(ic, (tc.width + 22, (com.height - 70) // 2))
    line = Image.new("RGBA", (420, 5), GOLD + (255,))

    N = int(round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    LY = 680
    for i in range(N):
        t = i / FPS; fr = bg.copy()
        breathe = 1 + 0.018 * math.sin(2 * math.pi * max(0, t - 0.8) / 2.2)
        put(fr, glow, CX, LY, ease_out(t / 0.8) * (0.8 + 0.2 * math.sin(t * 2.5)))
        s = ease_back(t / 0.7) * breathe
        put(fr, ring, CX, LY, ease_out((t - 0.15) / 0.5), s)
        # Puls-Ring
        pt = (t - 0.7) % 1.8
        if t > 0.7: put(fr, ring, CX, LY, max(0, 0.55 * (1 - pt / 1.2)), 1 + 0.25 * ease_out(pt / 1.2))
        put(fr, logo, CX, LY, ease_out(t / 0.4), s)
        bs = ease_back((t - 0.55) / 0.45)
        for badge, bx in badges:
            put(fr, bring, CX + bx, LY + 210, 1 if bs > 0 else 0, bs); put(fr, badge, CX + bx, LY + 210, 1 if bs > 0 else 0, bs)
        a1 = ease_out((t - 0.8) / 0.5); put(fr, t_follow, CX, 1075 + 30 * (1 - a1), a1)
        a2 = ease_out((t - 1.0) / 0.5); put(fr, t_page, CX, 1158 + 24 * (1 - a2), a2)
        if t_handle: a2b = ease_out((t - 1.05) / 0.5); put(fr, t_handle, CX, 1212 + 24 * (1 - a2b), a2b)
        a3 = ease_out((t - 1.1) / 0.6); put(fr, line, CX, 1220 + dy, a3, max(0.01, a3))
        a4 = ease_back((t - 1.35) / 0.5); put(fr, btn, CX, 1330 + dy, 1 if a4 > 0 else 0, a4 * (1 + 0.03 * math.sin(max(0, t - 2) * 5)))
        a5 = ease_out((t - 1.8) / 0.5); put(fr, com, CX, 1475 + dy + 26 * (1 - a5), a5)
        if t > dur - 0.4:  # sanftes Abblenden zum Schluss
            fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (t - (dur - 0.4)) / 0.4 * 0.6))))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError("ffmpeg outro")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--page", choices=["both", "fb", "ig"], required=True)
    ap.add_argument("--dur", type=float, default=5); ap.add_argument("--out", required=True)
    a = ap.parse_args(); render(a.page, a.dur, a.out)
