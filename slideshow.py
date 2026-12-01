#!/usr/bin/env python3
"""Slideshow aus 2 bis 5 Fotos (Nutzerwunsch 01.12.2026) fuer Reel und Story: Ausgabe ist ein MP4, das als --photo an
mkn_template.py video bzw. reel_duell.py uebergeben wird.
  /tmp/venv/bin/python slideshow.py --out slide.mp4 --dur 44.5 --win 1100 foto1.jpg foto2.jpg ...
--win: Fensterhoehe (mkn_template video: 1100; reel_duell: Fotohoehe laut Skript). Ueberblendung 0,5 s."""
import argparse, subprocess
a = argparse.ArgumentParser(); a.add_argument("--out", required=True); a.add_argument("--dur", type=float, required=True)
a.add_argument("--win", type=int, default=1100); a.add_argument("photos", nargs="+"); r = a.parse_args()
n = min(len(r.photos), 5); ph = r.photos[:n]; X = 0.5; seg = (r.dur + X * (n - 1)) / n
ins = []; fc = []
for i, p in enumerate(ph):
    ins += ["-loop", "1", "-framerate", "25", "-t", "%.3f" % seg, "-i", p]
    fc.append("[%d:v]scale=1080:%d:force_original_aspect_ratio=increase,crop=1080:%d,setsar=1[s%d]" % (i, r.win, r.win, i))
if n == 1: fc.append("[s0]null[v]")
else:
    prev = "s0"
    for i in range(1, n):
        o = "x%d" % i if i < n - 1 else "v"
        fc.append("[%s][s%d]xfade=transition=fade:duration=%s:offset=%.3f[%s]" % (prev, i, X, i * seg - i * X, o)); prev = o
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + ins + ["-filter_complex", ";".join(fc), "-map", "[v]", "-r", "25",
               "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", r.out], check=True)
