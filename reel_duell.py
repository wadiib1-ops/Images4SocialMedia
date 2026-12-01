#!/usr/bin/env python3
"""Duell-Reel (Nutzerwunsch 01.12.2026): Hook + Meinung + Frage, danach grosse animierte Zeile "1 = نعم، 2 = لا".
Aufruf (mit /tmp/venv/bin/python):
  reel_duell.py --photo F --track MP3 --start 8 --out reel.mp4 --hook "..." --opinion "..." --question "..." [--facts F.json] [--cta "1 = نعم، 2 = لا"] [--tag T] [--date TT.MM.JJJJ]
Ablauf (21 s, 1080x1920): 0,3-4,5 Hook | 4,6-8,8 Meinung | ab 9 s gruene (1) und rote (2) Haelfte schieben herein |
9,5-14,5 Frage | ab 14,5 s CTA-Zeile mit Pop-Zoom und Puls bis zum Ende. Roter Fortschrittsbalken, Musik mit Ein-/Ausblendung.
"""
import argparse, json, os, subprocess, sys, tempfile
sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.join(HERE, "fonts", "Tajawal-Bold.ttf"); LOGO = os.path.join(HERE, "botola-video", "assets", "logo.png")
W, HH, D = 1080, 1920, 21

def card(path, text, size, fill=(255, 255, 255), bg=(10, 60, 45, 235), y=1150, maxw=860, pad=36, width=W):
    f = ImageFont.truetype(FB, size); d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lines, cur = [], ""
    for wd in text.split():
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f, direction="rtl", language="ar") <= maxw: cur = t
        else: lines.append(cur); cur = wd
    lines.append(cur); lh = int(size * 1.35); bh = lh * len(lines) + 2 * pad
    im = Image.new("RGBA", (width, HH), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((60, y, width - 60, y + bh), radius=36, fill=bg)
    for i, l in enumerate(lines):
        dr.text((width // 2, y + pad + i * lh + lh // 2), l, font=f, fill=fill, anchor="mm", direction="rtl", language="ar")
    im.save(path)

def cta_png(path, text):
    # eigene kleine Karte (nur die Zeile), wird per ffmpeg skaliert/animiert
    f = ImageFont.truetype(FB, 110); d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = int(d.textlength(text, font=f, direction="rtl", language="ar")) + 120; th = 230
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, tw - 1, th - 1), radius=50, fill=(255, 205, 60, 255), outline=(255, 255, 255, 255), width=8)
    dr.text((tw // 2, th // 2), text, font=f, fill=(20, 20, 20), anchor="mm", direction="rtl", language="ar")
    im.save(path); return tw

def main():
    a = argparse.ArgumentParser()
    for k in ("photo", "track", "out", "hook", "opinion"): a.add_argument("--" + k, required=True)
    a.add_argument("--question", default=None, help="optional; ohne Frage entfallen Halbseiten, Frage und CTA-Zeile")
    a.add_argument("--start", type=float, default=0); a.add_argument("--cta", default="1 = نعم، 2 = لا")
    a.add_argument("--tag", default=None); a.add_argument("--date", default=None)
    a.add_argument("--facts", default=None, help="JSON-Datei: [[Text, Sekunden], ...] Faktenabschnitte zwischen Hook und Meinung")
    r = a.parse_args(); tmp = tempfile.mkdtemp(prefix="duell_")
    P = lambda n: os.path.join(tmp, n)
    facts = json.load(open(r.facts, encoding="utf-8")) if r.facts else []
    F = sum(float(x[1]) for x in facts); Q = bool(r.question); D = (int(round(21 + F)) if F else 21) if Q else max(15, int(F + 10.9 + 0.999))   # alles ab Meinung verschiebt sich um F
    S = lambda t: "%.2f" % (t + F)
    card(P("c1.png"), r.hook, 74, bg=(193, 39, 45, 235), y=230)
    card(P("c2.png"), r.opinion, 64, bg=(10, 60, 45, 235), y=230)
    if Q: card(P("c3.png"), r.question, 74, bg=(10, 60, 45, 235), y=1060)
    else: card(P("c3.png"), " ", 10, bg=(0, 0, 0, 0), y=0)
    tw = cta_png(P("cta.png"), r.cta)
    pin = []
    for n in ("c1", "c2", "c3", "cta"): pin += ["-loop", "1", "-framerate", "25", "-t", str(D), "-i", P(n + ".png")]
    lav = lambda c, sz: ["-f", "lavfi", "-i", "color=c=%s:s=%s:r=25:d=%d" % (c, sz, D)]
    fin = []; fch = ""; prev = "p2"; t0 = 4.6
    for i, (txt, sec) in enumerate(facts):
        card(P("f%d.png" % i), txt, 60, bg=(10, 60, 45, 235), y=230)
        fin += ["-loop", "1", "-framerate", "25", "-t", str(D), "-i", P("f%d.png" % i)]
        t1 = t0 + float(sec)
        fch += ("[%d:v]format=rgba,fade=t=in:st=%.2f:d=0.4:alpha=1,fade=t=out:st=%.2f:d=0.3:alpha=1[ff%d];"
                "[%s][ff%d]overlay=0:0:enable='between(t,%.2f,%.2f)'[pf%d];" % (11 + i, t0, t1 - 0.3, i, prev, i, t0 - 0.1, t1, i))
        prev = "pf%d" % i; t0 = t1 + 0.1
    mid = (
     "[8:v]format=rgba,colorchannelmixer=aa=0.38[gl];[9:v]format=rgba,colorchannelmixer=aa=0.38[rl];"
     "[p4][gl]overlay=x='if(lt(t,%s),-540,if(lt(t,%s),-540+(t-%s)/0.5*540,0))':y=0:enable='gte(t,%s)'[p5];" % (S(9), S(9.5), S(9), S(9)) +
     "[p5][rl]overlay=x='if(lt(t,%s),1080,if(lt(t,%s),1080-(t-%s)/0.5*540,540))':y=0:enable='gte(t,%s)'[p6];" % (S(9), S(9.5), S(9), S(9)) +
     "[10:v]format=rgba[dv];[p6][dv]overlay=x=537:y=0:enable='gte(t,%s)'[p7];" % S(9.5) +
     "[5:v]format=rgba,fade=t=in:st=%s:d=0.4:alpha=1,fade=t=out:st=%s:d=0.3:alpha=1[c3];[p7][c3]overlay=0:0:enable='between(t,%s,%s)'[p8];" % (S(9.5), S(14.2), S(9.5), S(14.5)) +
     "[6:v]format=rgba,scale=w='%d*(1+0.7*exp(-9*max(0,t-%s))+0.05*sin(2*PI*max(0,t-%s)*2.5))':h=-1:eval=frame[cta];" % (tw, S(14.5), S(14.5)) +
     "[p8][cta]overlay=x='(W-w)/2':y='1400-h/2':eval=frame:enable='gte(t,%s)'[p9];" % S(14.5) )
    fc = (
     "[0:v]split=2[a][bl];[a]scale=1080:1920:force_original_aspect_ratio=increase,boxblur=40,crop=1080:1920,eq=brightness=-0.1[bg];"
     "[bl]scale=w='1000*(1+0.06*t/%d)':h=-2:eval=frame[fg];[bg][fg]overlay=x='(W-w)/2':y='(H-h)/2':eval=frame[p1];" % D +
     "[1:v]scale=106:-1[lg];[p1][lg]overlay=43:120[p2];"
     "[3:v]format=rgba,fade=t=in:st=0.3:d=0.4:alpha=1,fade=t=out:st=4.2:d=0.3:alpha=1[c1];[p2][c1]overlay=0:0:enable='between(t,0,4.5)'[p3];" +
     fch.replace("[p2]", "[p3]", 1) +
     "[4:v]format=rgba,fade=t=in:st=%s:d=0.4:alpha=1,fade=t=out:st=%s:d=0.3:alpha=1[c2];[%s][c2]overlay=0:0:enable='between(t,%s,%s)'[p4];" % (S(4.6), S(8.5), prev if facts else "p3", S(4.5), S(8.8)) +
     (mid if Q else "[p4]null[p9];") +
     "[p9]format=yuv420p[v0];[v0][7:v]overlay=x='-1080+1080*t/%d':y=1896:shortest=1[vv];[vv]format=yuv420p[v];" % D +
     "[2:a]atrim=0:%d,afade=t=in:d=0.6,afade=t=out:st=%d:d=2,loudnorm=I=-14:TP=-1.5:LRA=7[a]" % (D, D - 2))
    pin0 = ["-i", r.photo] if r.photo.lower().endswith(".mp4") else ["-loop", "1", "-framerate", "25", "-t", str(D), "-i", r.photo]  # Slideshow-Video oder Einzelfoto
    cmd = (["ffmpeg", "-y", "-loglevel", "error"] + pin0 + ["-i", LOGO,
            "-ss", str(r.start), "-i", r.track] + pin + lav("0xC1272D", "1080x24") + lav("0x1E8C50", "540x1920") +
           lav("0xC1272D", "540x1920") + lav("white", "6x1920") + fin +
           ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", str(D), "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "23", "-c:a", "aac", "-b:a", "128k", "-pix_fmt", "yuv420p", "-movflags", "+faststart", r.out])
    subprocess.run(cmd, check=True)
    print("Dauer %ds, Cover-Sekunde %s" % (D, S(16) if Q else "%.1f" % (F + 6)))

if __name__ == "__main__":
    main()
