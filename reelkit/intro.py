#!/usr/bin/env python3
"""Hook am Anfang von Sammel-Reels und Titelbild (Nutzerwunsch 05.12.2026).
intro.render(): 1080x1920-Clip (ca. 3 s): Zahl der Meldungen gross ("16 خبراً اليوم"), darunter die
3 staerksten Schlagzeilen als Karten, die nacheinander einspringen. Zahl und Titel sind ab dem ersten Bild sichtbar.
intro.cover(): Titelbild (1080x1920 JPG) mit dem Foto der staerksten Meldung, deren Schlagzeile und der Zahl der Meldungen.
"""
import os, sys, subprocess
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import feed_template as ft
from outro import LOGO, GREEN, DEEP, CREAM, GOLD, RED, CX, ease_out, ease_back, put

W, H, FPS = 1080, 1920, 25
CW = 860  # Inhaltsbreite links der App-Buttons (x < 932)


def count_label(n):
    """Anzeige: "16 خبراً" / "5 أخبار" / "خبران"."""
    if n == 2: return "خبران"
    return f"{n} أخبار" if 3 <= n <= 10 else f"{n} خبراً"


ONES = ["", "", "", "ثَلَاثَةُ", "أَرْبَعَةُ", "خَمْسَةُ", "سِتَّةُ", "سَبْعَةُ", "ثَمَانِيَةُ", "تِسْعَةُ", "عَشَرَةُ"]
TEENS = {11: "أَحَدَ عَشَرَ", 12: "اثْنَا عَشَرَ", 13: "ثَلَاثَةَ عَشَرَ", 14: "أَرْبَعَةَ عَشَرَ", 15: "خَمْسَةَ عَشَرَ",
         16: "سِتَّةَ عَشَرَ", 17: "سَبْعَةَ عَشَرَ", 18: "ثَمَانِيَةَ عَشَرَ", 19: "تِسْعَةَ عَشَرَ", 20: "عِشْرُونَ"}


def count_spoken(n):
    """Aussprache mit Vokalzeichen, z. B. "سِتَّةَ عَشَرَ خَبَراً"."""
    if n == 2: return "خَبَرَانِ"
    if 3 <= n <= 10: return f"{ONES[n]} أَخْبَارٍ"
    if n in TEENS: return f"{TEENS[n]} خَبَراً"
    return f"{n} خَبَراً"


def _bg(photo, blur):
    im = ImageOps.fit(Image.open(photo).convert("RGB"), (W, H), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = im.convert("RGBA")
    shade = Image.new("RGBA", (W, H), DEEP + (175 if blur else 0,))
    if not blur:  # Titelbild: Verlauf von unten, damit die Schlagzeile lesbar ist
        g = Image.new("L", (1, H)); [g.putpixel((0, y), int(240 * min(1, max(0, (y - H * 0.30) / (H * 0.40))) ** 0.9)) for y in range(H)]
        shade = Image.new("RGBA", (W, H), DEEP + (255,)); shade.putalpha(g.resize((W, H)))
    im.alpha_composite(shade)
    d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 10), fill=RED); d.rectangle((0, H - 10, W, H), fill=RED)
    return im


def _text(text, font, fill):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = d.textbbox((0, 0), text, font=font, direction="rtl", language="ar")
    im = Image.new("RGBA", (bb[2] - bb[0] + 20, bb[3] - bb[1] + 30), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0], 12 - bb[1]), text, font=font, fill=fill, direction="rtl", language="ar")
    return im


def _card(i, title):
    f = ImageFont.truetype(ft.FONT, 44); d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines = ft.wrap(d, title, f, CW - 150)[:2]
    if len(ft.wrap(d, title, f, CW - 150)) > 2: lines[-1] = lines[-1] + " …"
    h = 40 + 62 * len(lines)
    c = Image.new("RGBA", (CW, h), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
    cd.rounded_rectangle((0, 0, CW - 1, h - 1), radius=26, fill=CREAM + (240,))
    cd.ellipse((CW - 88, h // 2 - 34, CW - 20, h // 2 + 34), fill=RED + (255,))
    fn = ImageFont.truetype(ft.FONT, 42); nb = cd.textbbox((0, 0), str(i), font=fn)
    cd.text((CW - 54 - (nb[2] - nb[0]) / 2 - nb[0], h // 2 - (nb[3] - nb[1]) / 2 - nb[1]), str(i), font=fn, fill="white")
    y = 22
    for l in lines:
        ft.right_text(cd, CW - 112, y, l, f, GREEN + (255,)); y += 62
    return c


def _logo(s):
    return Image.open(LOGO).convert("RGBA").resize((s, s), Image.LANCZOS)


def render(photo, n, titles, date, dur, out):
    bg = _bg(photo, 22); logo = _logo(190)
    big = _text(count_label(n), ImageFont.truetype(ft.FONT, 150), GOLD)
    sub = _text("اليوم في الكرة المغربية", ImageFont.truetype(ft.FONT, 60), CREAM)
    dt = _text(date, ImageFont.truetype(ft.FONT, 36), CREAM)
    lead = _text("الأبرز:", ImageFont.truetype(ft.FONT, 40), GOLD)
    cards = [_card(i, t) for i, t in enumerate(titles[:3], 1)]
    N = int(round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(N):
        t = i / FPS; fr = bg.copy()
        put(fr, logo, CX, 420)
        put(fr, big, CX, 640, 1, 1 + 0.06 * (1 - ease_out(t / 0.5)))  # ab Bild 1 sichtbar, leichtes Einrasten
        put(fr, sub, CX, 770); put(fr, dt, CX, 850)
        put(fr, lead, CX + CW / 2 - lead.width / 2, 960, ease_out((t - 0.2) / 0.3))
        y = 1020
        for k, c in enumerate(cards):
            s = ease_back((t - 0.35 - 0.45 * k) / 0.4)
            put(fr, c, CX, y + c.height / 2, 1 if s > 0 else 0, s); y += c.height + 28
        if t > dur - 0.25:
            fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (t - (dur - 0.25)) / 0.25 * 0.5))))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError("ffmpeg intro")
    return out


def cover(photo, n, title, out):
    im = _bg(photo, 0); d = ImageDraw.Draw(im)
    im.alpha_composite(_logo(200), (40, 300))
    # Wichtiges im mittleren 4:5-Bereich (y 285-1635), den das Profilraster zeigt
    pill = _text(count_label(n) + " اليوم", ImageFont.truetype(ft.FONT, 58), (255, 255, 255))
    pw, ph = pill.width + 50, pill.height + 16
    pb = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); ImageDraw.Draw(pb).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=ph // 2, fill=RED + (255,))
    pb.alpha_composite(pill, (25, 8)); im.alpha_composite(pb, (CX + CW // 2 - pw, 1000))
    for fs in (84, 76, 68, 60):  # ganze Schlagzeile in hoechstens 4 Zeilen
        f = ImageFont.truetype(ft.FONT, fs); lines = ft.wrap(d, title, f, CW)
        if len(lines) <= 4: break
    lines = lines[:4]; y = 1000 + ph + 40
    for l in lines:
        ft.right_text(d, CX + CW // 2, y, l, f, CREAM); y += int(fs * 1.28)
    d.rectangle((CX + CW // 2 - 260, y + 20, CX + CW // 2, y + 28), fill=GOLD)
    m = n - 1; more = {1: "وخبر آخر", 2: "وخبران آخران"}.get(m) or (f"و{m} أخبار أخرى" if m <= 10 else f"و{m} خبراً آخر")
    ft.right_text(d, CX + CW // 2, y + 50, more, ImageFont.truetype(ft.FONT, 46), GOLD)
    im.convert("RGB").save(out, quality=92)
    return out
