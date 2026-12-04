#!/usr/bin/env python3
"""Ein Reel aus einer Feed-Meldung (Facebook-Feed der Routine FB+Insta).
Aufruf: python3 reelkit/make_reel.py --id <FEED-ID> --tag "<Thema>" --out <Ordner>
Ausgabe: <Ordner>/<Name>.mp4 und eine JSON-Zeile auf stdout (id, out, dauer, abschnitte, bilder).
Stimme: ar-SA-HamedNeural ohne Vokalzeichen. Musik leise, unter der Stimme abgesenkt. Bilder mit Zoom rein/raus.
"""
import sys, os, re, json, asyncio, subprocess, argparse, urllib.request
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import certifi
certifi.where = lambda: "/root/.ccr/ca-bundle.crt"   # Proxy-Zertifikat (Prüfung bleibt aktiv)
import edge_tts, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import mkn_template as mt, feed_template as ft

VOICE = "ar-SA-HamedNeural"; MUSIC = os.path.join(HERE, "music.mp3")
MUSIC_VOL = 0.15; ZOOM = 0.12; XF = 0.5
RAW = "https://raw.githubusercontent.com/wadiib1-ops/Images4SocialMedia/main/"

def run(*a):
    subprocess.run(list(a), check=True, capture_output=True)
def dur(p):
    return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",p],capture_output=True,text=True).stdout.strip())
def fits(text):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10))); f = ImageFont.truetype(ft.FONT, mt.SECF)
    return len(ft.wrap(d, text, f, mt.RX - 72)) <= 5
def chunks(text):
    out = []
    for para in [p.strip() for p in text.split("\n") if p.strip()]:
        cur = ""
        for s in [x.strip() for x in re.split(r"(?<=[.!؟?])\s+", para) if x.strip()]:
            t = (cur + " " + s).strip()
            if fits(t): cur = t; continue
            if cur: out.append(cur)
            parts = [x.strip() for x in re.split(r"(?<=،)\s+", s) if x.strip()]; buf = ""
            for p_ in parts:
                tt = (buf + " " + p_).strip()
                if fits(tt): buf = tt
                else:
                    if buf: out.append(buf)
                    buf = p_
                    while not fits(buf) and " " in buf:
                        w = buf.split(); h = len(w) // 2
                        out.append(" ".join(w[:h])); buf = " ".join(w[h:])
            cur = buf
        if cur: out.append(cur)
    return out
def clean_feed_photo(src, dst):
    """Feed-Bild (4:5) enthält Logo, Etikett und Titel: nur den Fotobereich oberhalb des grünen Blocks behalten."""
    im = cv2.imread(src); mask = np.zeros(im.shape[:2], np.uint8)
    mask[0:16, :] = 255; mask[48:176, 58:192] = 255; mask[70:150, 712:1062] = 255
    out = cv2.inpaint(im, mask, 9, cv2.INPAINT_TELEA)[0:918, :]
    cv2.imwrite(dst, out); return dst
def download(url, dst):
    data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
    open(dst, "wb").write(data); Image.open(dst).verify(); return dst
def kb_clip(photo, out, d, mode):
    N = int(round(d * 25))
    z = {"in": f"1+{ZOOM}*on/{N}", "out": f"1+{ZOOM}-{ZOOM}*on/{N}", "inout": f"1+{ZOOM}*(1-abs(2*on/{N}-1))"}[mode]
    vf = (f"scale=2160:2200:force_original_aspect_ratio=increase,crop=2160:2200,"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s=1080x1100:fps=25,format=yuv420p")
    run("ffmpeg","-y","-loop","1","-i",photo,"-vf",vf,"-t",f"{d:.3f}","-c:v","libx264","-preset","veryfast","-crf","20",out)
    return out
def animate(photos, out, D_n, W):
    n = len(photos); seg = (D_n + XF*(n-1)) / n; clips = []
    for i, p in enumerate(photos):
        mode = "inout" if n == 1 else ("in" if i % 2 == 0 else "out")
        clips.append(kb_clip(p, out + f".k{i}.mp4", seg, mode))
    if n == 1:
        run("ffmpeg","-y","-i",clips[0],"-c","copy",out); return out
    ins = []
    for c in clips: ins += ["-i", c]
    fc = []; prev = "0:v"
    for i in range(1, n):
        o = f"x{i}" if i < n-1 else "v"
        fc.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={i*seg - i*XF:.3f}[{o}]"); prev = o
    run("ffmpeg","-y",*ins,"-filter_complex",";".join(fc),"-map","[v]","-r","25","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out)
    return out
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--id", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--queue", default="publisher/queue.json")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); W = os.path.join(a.out, "work"); os.makedirs(W, exist_ok=True)
    Q = json.load(open(a.queue)) if os.path.exists(a.queue) else json.loads(urllib.request.urlopen(RAW+"publisher/queue.json", timeout=60).read())
    e = [x for x in Q if x.get("id") == a.id][0]
    text = re.sub(r"(?<!\S)#\S+", "", e["caption"]).strip(); text = re.sub(r"\n\s*\n+", "\n", text)
    # Bilder: Feed-Bild bereinigt, weitere Bilder ohne Text
    feed = download(e["image_url"], os.path.join(W, "feed.jpg"))
    photos = [clean_feed_photo(feed, os.path.join(W, "photo0.jpg"))]
    for i, u in enumerate(e.get("image_urls") or [], 1):
        if u == e["image_url"] or len(photos) >= 5: continue
        try: photos.append(download(u, os.path.join(W, f"photo{i}.jpg")))
        except Exception: pass
    chs = chunks(text)
    items = [(c, os.path.join(W, f"c{i}.mp3")) for i, c in enumerate(chs, 1)]
    async def tts():
        for c, p in items: await edge_tts.Communicate(c, VOICE, rate="-5%").save(p)
    asyncio.run(tts())
    files, secs = [], []
    def sil(sec, name):
        p = os.path.join(W, name); run("ffmpeg","-y","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t",f"{sec:.3f}",p); return p
    files.append(sil(0.5, "lead.wav"))
    for i, (c, p) in enumerate(items, 1):
        wav = os.path.join(W, f"c{i}.wav"); run("ffmpeg","-y","-i",p,"-ar","44100","-ac","2",wav)
        files.append(wav); secs.append([c, round(dur(wav) + 0.3, 3)]); files.append(sil(0.3, f"g{i}.wav"))
    lst = os.path.join(W, "list.txt"); open(lst,"w").write("".join(f"file '{f}'\n" for f in files))
    voice = os.path.join(W, "voice.wav"); run("ffmpeg","-y","-f","concat","-safe","0","-i",lst,"-ar","44100","-ac","2",voice)
    total = dur(voice); mix = os.path.join(W, "mix.wav")
    run("ffmpeg","-y","-stream_loop","-1","-i",MUSIC,"-i",voice,"-filter_complex",
        f"[0:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=1,volume={MUSIC_VOL},afade=t=out:st={total-2:.3f}:d=2[m0];"
        f"[1:a]asplit=2[v1][v2];[m0][v1]sidechaincompress=threshold=0.02:ratio=4:attack=15:release=350[m];"
        f"[v2][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7[a]",
        "-map","[a]","-ar","44100","-ac","2",mix)
    D_n = 0.5 + sum(s[1] for s in secs)
    anim = animate(photos, os.path.join(W, "anim.mp4"), D_n, W)
    segp = os.path.join(W, "seg.mp4")
    mt.video(anim, voice, 0, secs, "fb", mt.today(), segp, a.tag)
    name = f"{a.id}-reel.mp4"; final = os.path.join(a.out, name)
    run("ffmpeg","-y","-i",segp,"-i",mix,"-map","0:v","-map","1:a","-shortest","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",final)
    print(json.dumps({"id": a.id, "out": final, "dauer": round(dur(final),2), "abschnitte": len(secs), "bilder": len(photos), "titel": e.get("titel","")}, ensure_ascii=False))
main()
