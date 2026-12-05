#!/usr/bin/env python3
"""Ein Reel aus einer Feed-Meldung (Facebook-Feed der Routine FB+Insta).
Aufruf: python3 reelkit/make_reel.py --id <FEED-ID> [--id <FEED-ID> ...] --tag "<Thema>" [--tag ...] --out <Ordner> [--name <Name>]
Mehrere Meldungen: nacheinander in einem Reel; bei vielen Meldungen wird der Text automatisch gekuerzt
(bis 3 Meldungen ganzer Text, ab 4 Meldungen Titel + 1. Absatz); keine Hoechstdauer.
Am Ende ein Abspann (reelkit/outro.py) mit Seitenlogo, Facebook- und Instagram-Logo gleichzeitig, Aufruf zum Folgen und Kommentieren.
Ausgabe: <Ordner>/<Name>-reel.mp4 (ein Video fuer Facebook und Instagram) und eine JSON-Zeile auf stdout.
Stimme: ar-MA-JamalNeural, Sprechtext mit Vokalzeichen (--speech), im Bild ohne. Musik leise, unter der Stimme abgesenkt. Bilder mit Zoom rein/raus.
"""
import sys, os, re, json, asyncio, subprocess, argparse, urllib.request
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

# Fehlen Pakete im System-Python (z. B. edge_tts), baut sich das Skript eine eigene
# Umgebung unter /tmp/venv und startet sich darin neu. So genügt "python3 -I reelkit/make_reel.py ...".
VENV = "/tmp/venv"; PKGS = ["edge-tts", "opencv-python-headless", "numpy", "pillow", "certifi", "arabic-reshaper", "python-bidi"]
try:
    import certifi; certifi.where = lambda: "/root/.ccr/ca-bundle.crt"  # vor edge_tts setzen (liest das Zertifikat beim Import)
    import edge_tts, cv2, numpy, PIL
except ImportError:
    vpy = os.path.join(VENV, "bin", "python")
    if sys.prefix != sys.base_prefix or os.environ.get("REELKIT_VENV"):
        raise
    if not os.path.exists(vpy):
        subprocess.run([sys.executable, "-m", "venv", VENV], check=True)
    subprocess.run([vpy, "-m", "pip", "install", "-q", "--disable-pip-version-check"] + PKGS, check=True, stdout=sys.stderr)
    os.environ["REELKIT_VENV"] = "1"
    os.execv(vpy, [vpy, "-I", os.path.abspath(__file__)] + sys.argv[1:])
import certifi
certifi.where = lambda: "/root/.ccr/ca-bundle.crt"   # Proxy-Zertifikat (Prüfung bleibt aktiv)
import edge_tts, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import mkn_template as mt, feed_template as ft, outro, intro

VOICE = "ar-MA-JamalNeural"  # marokkanisch (Nutzerwunsch 04.12.2026, vorher ar-SA-HamedNeural)
VOICE_OLD = "ar-SA-HamedNeural"; MUSIC = os.path.join(HERE, "music.mp3")
MUSIC_VOL = 0.15; RATE = "-2%";  # Sprechtempo minimal schneller (vorher -5%, Nutzerwunsch 04.12.2026)
ZOOM = 0.12; XF = 0.5
RAW = "https://raw.githubusercontent.com/wadiib1-ops/Images4SocialMedia/main/"

def run(*a):
    subprocess.run(list(a), check=True, capture_output=True)
def dur(p):
    return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",p],capture_output=True,text=True).stdout.strip())
# Sprechtext (Nutzerwunsch 04.12.2026): Die Stimme bekommt einen eigenen Text mit Vokalzeichen,
# im Bild erscheint derselbe Text ohne Vokalzeichen. {Anzeige|Aussprache} zeigt links und spricht rechts,
# z. B. {2030|أَلْفَيْنِ وَثَلَاثِين}.
HARAKAT = re.compile(r"[\u064B-\u0652\u0670\u0640]")
MARK = re.compile(r"\{([^{}|]*)\|([^{}]*)\}")
NBSP = "\u2060"  # Platzhalter fuer Leerzeichen innerhalb von {...|...}, damit Abschnitte dort nicht trennen
def protect(t): return MARK.sub(lambda m: "{" + m.group(1).replace(" ", NBSP) + "|" + m.group(2).replace(" ", NBSP) + "}", t)
def shown(t): return HARAKAT.sub("", MARK.sub(lambda m: m.group(1), t)).replace(NBSP, " ")
# Facebook und Instagram immer englisch aussprechen (Nutzerwunsch 04.12.2026): diese Woerter spricht eine
# englische Stimme, der Rest bleibt bei der marokkanischen Stimme; die Teile werden aneinandergehaengt.
H_ = "[\u064B-\u0652]*"
EN_WORDS = [
    (re.compile(rf"ف{H_}ا?{H_}ي{H_}س{H_}\s?ب{H_}و{H_}ك{H_}|\bfacebook\b", re.I), "Facebook", "en-US-AndrewNeural"),
    (re.compile(rf"[اإ]{H_}ن{H_}س{H_}ت{H_}ا?{H_}[غجق]{H_}ر{H_}ا{H_}م{H_}|\binstagram\b", re.I), "Instagram", "en-US-AndrewNeural"),
    # Eindhoven (Nutzerwunsch 05.12.2026): die arabische Stimme sagt "Aindat-hov", deshalb niederlaendische Stimme
    (re.compile(rf"[آأا]{H_}ي{H_}ن{H_}د{H_}\s?ه{H_}و{H_}ف{H_}ي?{H_}ن{H_}|\beindhoven\b", re.I), "Eindhoven", "nl-NL-MaartenNeural"),
]
def spoken(t):
    return MARK.sub(lambda m: m.group(2), t).replace(NBSP, " ")
def split_lang(t):
    """[(text, Stimme), ...] - Woerter aus EN_WORDS als eigene Teile mit ihrer Stimme, der Rest arabisch."""
    marks = sorted((m.start(), m.end(), w, v) for rx, w, v in EN_WORDS for m in rx.finditer(t))
    out, pos = [], 0
    for a, b, w, v in marks:
        if a < pos: continue
        if t[pos:a].strip(): out.append((t[pos:a], VOICE))
        out.append((w, v)); pos = b
    if t[pos:].strip(): out.append((t[pos:], VOICE))
    return out
def fits(text):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10))); f = ImageFont.truetype(ft.FONT, mt.SECF)
    return len(ft.wrap(d, shown(text), f, mt.RX - 72)) <= 5
def chunks(text):
    text = protect(text); out = []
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
QUESTION = re.compile(r"[؟?]\s*$")
def clean_text(e):
    t = re.sub(r"(?<!\S)#\S+", "", e["caption"]).strip()
    paras = [p.strip() for p in t.split("\n") if p.strip()]
    return [p for p in paras if not QUESTION.search(p)]  # Leserfragen ("كيف تتوقعون ...؟") nicht vorlesen
def text_for(e, level):
    """Kuerzung je nach Anzahl der Meldungen (Nutzerwunsch 04.12.2026):
    0 = ganzer Text, 1 = Titel + erster Absatz, 2 = Titel + erster Satz, 3 = nur Titel."""
    paras = clean_text(e); title = e.get("titel", "").strip()
    if level == 0: return "\n".join(paras)
    if level == 1: return "\n".join([title] + paras[:1])
    if level == 2:
        first = re.split(r"(?<=[.!])\s+", paras[0])[0] if paras else ""
        return "\n".join([title, first])
    return title
def est(text):  # geschaetzte Sprechdauer in s
    return len(text) / 13.0 + 0.6 * len(chunks(text))
def news_date(e):  # Datum der Meldung aus der ID (JJJJMMTT-...), sonst heute
    d8 = e["id"][:8]
    return f"{d8[6:8]}.{d8[4:6]}.{d8[:4]}" if d8.isdigit() else mt.today()
OUTRO_TXT = "تَابِعُونَا عَلَى فِيسْبُوك وَإِنْسِتَغْرَام، وَشَارِكُونَا رَأْيَكُمْ فِي التَّعْلِيقَات"
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True, action="append", help="Feed-ID, mehrfach moeglich (Reihenfolge = Reihenfolge im Reel)")
    ap.add_argument("--tag", required=True, action="append", help="Thema je Meldung (ein Wert gilt fuer alle)")
    ap.add_argument("--out", required=True); ap.add_argument("--queue", default="publisher/queue.json")
    ap.add_argument("--name", default=None, help="Dateiname ohne Endung (Standard: letzte ID)")
    ap.add_argument("--top", action="append", default=[], help="Staerkste Meldung(en), kommen zuerst und ins Intro/Titelbild (Reihenfolge = Rang, hoechstens 3)")
    ap.add_argument("--speech", default=None, help="JSON {Feed-ID: Sprechtext mit Vokalzeichen} (Standard: <out>/sprechtext.json, falls vorhanden)")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); W = os.path.join(a.out, "work"); os.makedirs(W, exist_ok=True)
    sp = a.speech or os.path.join(a.out, "sprechtext.json")
    SPEECH = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    if a.speech and not SPEECH: sys.exit(f"Sprechtext leer: {sp}")
    Q = json.load(open(a.queue)) if os.path.exists(a.queue) else json.loads(urllib.request.urlopen(RAW+"publisher/queue.json", timeout=60).read())
    byid = {x.get("id"): x for x in Q}
    tags = a.tag if len(a.tag) == len(a.id) else [a.tag[0]] * len(a.id)
    # Nur Foto-Meldungen (z. B. Video-Vorschauen anderer Routinen ohne image_url werden uebersprungen)
    skip = [i for i in a.id if not byid[i].get("image_url")]
    for i in skip: print(f"uebersprungen (kein Bild): {i}", file=sys.stderr)
    tags = [t for i, t in zip(a.id, tags) if i not in skip]
    E = [byid[i] for i in a.id if i not in skip]
    if not E: sys.exit("keine Foto-Meldung")
    # Staerkste Meldungen zuerst (Nutzerwunsch 05.12.2026), Rest in der bisherigen Reihenfolge
    top = [i for i in a.top if i in [e["id"] for e in E]]
    order = sorted(range(len(E)), key=lambda j: top.index(E[j]["id"]) if E[j]["id"] in top else len(top) + j)
    E = [E[j] for j in order]; tags = [tags[j] for j in order]
    OUT_D = 5.5
    # Keine Hoechstdauer (Nutzerwunsch 04.12.2026): nur leicht kuerzen, wenn es viele Meldungen sind
    level = 0 if len(E) <= 3 else 1
    async def say(items):
        for c, p in items:
            parts = split_lang(spoken(c))
            if len(parts) == 1 and parts[0][1] == VOICE:
                await edge_tts.Communicate(parts[0][0], VOICE, rate=RATE).save(p); continue
            wavs = []
            for j, (txt, vc) in enumerate(parts):
                mp = f"{p}.{j}.mp3"; wv = f"{p}.{j}.wav"
                await edge_tts.Communicate(txt, vc, rate=RATE).save(mp)
                # Stille am Anfang und Ende abschneiden, damit die Teile fliessend aneinanderschliessen
                trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
                run("ffmpeg","-y","-i",mp,"-af",trim,"-ar","24000","-ac","1",wv); wavs.append(wv)
            gap = os.path.join(os.path.dirname(p), "gap80.wav")
            if not os.path.exists(gap): run("ffmpeg","-y","-f","lavfi","-i","anullsrc=r=24000:cl=mono","-t","0.08",gap)
            seq = [x for w in wavs for x in (w, gap)][:-1]
            ins = [y for w in seq for y in ("-i", w)]
            run("ffmpeg","-y",*ins,"-filter_complex","".join(f"[{i}:a]" for i in range(len(seq))) + f"concat=n={len(seq)}:v=0:a=1[a]","-map","[a]","-c:a","libmp3lame","-b:a","96k",p)
    def sil(sec, name):
        p = os.path.join(W, name); run("ffmpeg","-y","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t",f"{sec:.3f}",p); return p
    if True:
        news = []
        for k, e in enumerate(E):
            txt = SPEECH.get(e["id"])
            if not txt: print(f"kein Sprechtext mit Vokalzeichen fuer {e['id']}, lese Originaltext", file=sys.stderr)
            chs = chunks(txt or text_for(e, level))
            items = [(c, os.path.join(W, f"n{k}c{i}.mp3")) for i, c in enumerate(chs, 1)]
            asyncio.run(say(items))
            files, secs = [sil(0.5, f"n{k}lead.wav")], []
            for i, (c, p) in enumerate(items, 1):
                wav = os.path.join(W, f"n{k}c{i}.wav"); run("ffmpeg","-y","-i",p,"-ar","44100","-ac","2",wav)
                files.append(wav); secs.append([shown(c), round(dur(wav) + 0.3, 3)]); files.append(sil(0.3, f"n{k}g{i}.wav"))
            news.append((files, secs))
    # Abspann-Stimme
    op = os.path.join(W, "outro.mp3"); asyncio.run(say([(OUTRO_TXT, op)]))
    ow = os.path.join(W, "outro_v.wav"); run("ffmpeg","-y","-i",op,"-ar","44100","-ac","2",ow)
    OUT_D = max(OUT_D, round(dur(ow) + 1.6, 3))
    outro_voice = os.path.join(W, "outro_voice.wav")
    run("ffmpeg","-y","-i",ow,"-af",f"adelay=900|900,apad","-t",f"{OUT_D:.3f}","-ar","44100","-ac","2",outro_voice)
    # Segmente je Meldung
    segs, all_files, nb = [], [], 0
    for k, (e, (files, secs)) in enumerate(zip(E, news)):
        feed = download(e["image_url"], os.path.join(W, f"n{k}feed.jpg"))
        photos = [clean_feed_photo(feed, os.path.join(W, f"n{k}photo0.jpg"))]
        maxp = 5 if len(E) == 1 else 2
        for i, u in enumerate(e.get("image_urls") or [], 1):
            if u == e["image_url"] or len(photos) >= maxp: continue
            try: photos.append(download(u, os.path.join(W, f"n{k}photo{i}.jpg")))
            except Exception: pass
        nb += len(photos)
        lst = os.path.join(W, f"n{k}list.txt"); open(lst,"w").write("".join(f"file '{f}'\n" for f in files))
        voice = os.path.join(W, f"n{k}voice.wav"); run("ffmpeg","-y","-f","concat","-safe","0","-i",lst,"-ar","44100","-ac","2",voice)
        D_n = 0.5 + sum(s[1] for s in secs)
        anim = animate(photos, os.path.join(W, f"n{k}anim.mp4"), D_n, W)
        segp = os.path.join(W, f"n{k}seg.mp4")
        mt.video(anim, voice, 0, secs, "fb", news_date(e), segp, tags[k], (k + 1, len(E)))
        segs.append(segp); all_files.append(voice)
    # Hook am Anfang (Nutzerwunsch 05.12.2026, nur Sammel-Reels): Zahl der Meldungen + 2 staerkste Schlagzeilen (Stichworte statt Vorlesen), dazu Titelbild
    cover = None; IN_D = 0
    if len(E) > 1:
        date = news_date(E[0])
        titles = [e.get("titel", "") for e in E[:intro.HOOK_N]]
        # Ansagen zuerst erzeugen und ohne Stille messen, dann den Zeitplan danach richten (keine Ueberlappung, Nutzerwunsch 05.12.2026)
        texts = [intro.count_spoken(len(E)) + " الْيَوْمَ"] + [SPEECH.get("hook:" + e["id"], "") for e in E[:intro.HOOK_N]]
        trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
        cue_wavs, vdur = [], []
        for j, txt in enumerate(texts):
            if not txt: cue_wavs.append(None); vdur.append(0.0); continue
            mp = os.path.join(W, f"intro{j}.mp3"); asyncio.run(say([(txt, mp)]))
            wv = os.path.join(W, f"intro{j}.wav"); run("ffmpeg","-y","-i",mp,"-af",trim,"-ar","44100","-ac","2",wv)
            cue_wavs.append(wv); vdur.append(dur(wv))
        starts, IN_D = intro.plan(titles, vdur)
        offs = [0.15] + [st + 0.35 for st in starts]
        parts = [(o, f) for o, f in zip(offs, cue_wavs) if f]
        wh = os.path.join(W, "whoosh.wav")
        run("ffmpeg","-y","-f","lavfi","-i","anoisesrc=d=0.45:c=pink:a=0.5","-af","highpass=f=600,lowpass=f=5000,afade=t=in:d=0.2,afade=t=out:st=0.2:d=0.25,volume=0.5","-ar","44100","-ac","2",wh)
        parts += [(max(0, st - 0.1), wh) for st in starts]
        ins = []; fc = ""
        for j, (st, f) in enumerate(parts):
            ins += ["-i", f]; ms = int(st * 1000); fc += f"[{j}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms}[p{j}];"
        intro_voice = os.path.join(W, "intro_voice.wav")
        run("ffmpeg","-y",*ins,"-filter_complex",fc + "".join(f"[p{j}]" for j in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad[a]",
            "-map","[a]","-t",f"{IN_D:.3f}","-ar","44100","-ac","2",intro_voice)
        photos0 = [os.path.join(W, f"n{j}photo0.jpg") for j in range(min(len(E), intro.HOOK_N))]; ph0 = photos0[0]
        ip, _, _ = intro.render(photos0, len(E), titles, date, os.path.join(W, "intro.mp4"), vdur)
        segs.insert(0, ip); all_files.insert(0, intro_voice)
        cover = intro.cover(ph0, len(E), titles[0], os.path.join(a.out, f"{a.name or a.id[-1]}-cover.jpg"))
    lst = os.path.join(W, "list.txt"); open(lst,"w").write("".join(f"file '{f}'\n" for f in all_files + [outro_voice]))
    voice = os.path.join(W, "voice.wav"); run("ffmpeg","-y","-f","concat","-safe","0","-i",lst,"-ar","44100","-ac","2",voice)
    total = dur(voice); mix = os.path.join(W, "mix.wav")
    run("ffmpeg","-y","-stream_loop","-1","-i",MUSIC,"-i",voice,"-filter_complex",
        f"[0:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=1,volume='if(lt(t,{IN_D}),{MUSIC_VOL*2.2},{MUSIC_VOL})':eval=frame,afade=t=out:st={total-2:.3f}:d=2[m0];"
        f"[1:a]asplit=2[v1][v2];[m0][v1]sidechaincompress=threshold=0.02:ratio=4:attack=15:release=350[m];"
        f"[v2][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7[a]",
        "-map","[a]","-ar","44100","-ac","2",mix)
    base = a.name or a.id[-1]
    # Eine Fassung fuer Facebook und Instagram (Nutzerwunsch 04.12.2026): Abspann mit beiden Logos gleichzeitig
    ov = outro.render("both", OUT_D, os.path.join(W, "outro-both.mp4"))
    ins = []
    for f in segs + [ov]: ins += ["-i", f]
    n = len(segs) + 1
    fc = "".join(f"[{i}:v]fps=25,format=yuv420p,setsar=1[v{i}];" for i in range(n)) + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]"
    final = os.path.join(a.out, f"{base}-reel.mp4")
    run("ffmpeg","-y",*ins,"-i",mix,"-filter_complex",fc,"-map","[v]","-map",f"{n}:a","-shortest","-c:v","libx264","-preset","veryfast","-crf","22",
        "-c:a","aac","-b:a","192k","-movflags","+faststart",final)
    print(json.dumps({"ids": [e["id"] for e in E], "uebersprungen": skip, "out": final, "cover": cover, "dauer": round(dur(final),2), "meldungen": len(E),
                      "kuerzung": level, "bilder": nb, "titel": [e.get("titel","") for e in E]}, ensure_ascii=False))
main()
