# CLAUDE-Routine.md (nur für den Marokko-Fußball-Job)

Diese Datei gilt innerhalb der Routine anstelle von CLAUDE.md. Die bestehende CLAUDE.md bleibt unverändert. Wo PROMPT.md und diese Datei sich widersprechen, gilt diese Datei.

## Grundsatz
Ich (Claude) lege die Beiträge in `publisher/queue.json` ab. Der GitHub-Workflow `.github/workflows/publish.yml` (alle 15 Minuten) veröffentlicht fällige Einträge mit `publisher/publish.py` über die Meta Graph API. Es wird kein externes Planungswerkzeug benutzt. Inhalte, Texte, Bilder, Musik-Video, Quellenregeln, 32-Stunden-Regel und Sprachen stehen in PROMPT.md.

## Konten
- Facebook-Seite: 476343148890228
- Instagram-Konto: 17841410500657352
- Zugang: Das Geheimnis `META_USER_TOKEN` liegt in den GitHub-Repo-Settings und wird nur vom Workflow gelesen. Das Token nie ausgeben, nie in Dateien, Logs oder Chat schreiben.

## Pro Meldung vier Einträge, gleiche Zeit (Reihenfolge einhalten; Änderungen: Facebook-Reel entfällt dauerhaft seit 26.10.2026, Instagram-Feed entfällt dauerhaft seit 27.10.2026)
1. Facebook-Feed: `platform: "facebook"`, `type: "photo"` (`image_url` = LOGO-URL nach PROMPT.md Abschnitt 5) oder `"video"` (`video_url`, bei Quell-Video). Text FACEBOOK-TEXT (AR+FR, höchstens 3 Hashtags).
2. (entfällt) Es wird KEIN Instagram-Feed (Foto) mehr erstellt (Nutzerwunsch 27.10.2026, dauerhaft, für alle künftigen Läufe). Das Foto dient nur noch dem Facebook-Feed und als Bildquelle für die Videos.
3. (entfällt) Es wird KEIN Facebook-Reel mehr erstellt.
4. Instagram-Reel: `platform: "instagram"`, `type: "reel"`, gleiche `video_url`. Text INSTAGRAM-TEXT (genau 5 Hashtags).
5. (entfällt seit 13.11.2026, siehe Abschnitt "Keine Facebook-Stories mehr") ~~Facebook-Story: `platform: "facebook"`, `type: "story"`, `video_url` = `musik-<Zeit>-<n>-story-text.mp4`, `caption` leer.~~
6. Instagram-Story: `platform: "instagram"`, `type: "story"`, gleiche `video_url`, `caption` leer. Einen Link-Sticker gibt die API nicht her, er entfällt.
Alle vier tragen dieselbe `quelle_url`, denselben `titel` und dieselbe Zeit. Hinweis: `publish.py` (Facebook-Reel und -Story, Instagram-Foto) wurde am 26.10.2026 ergänzt; nach dem ersten Lauf das Log auf Fehler prüfen und melden.

## Format eines Eintrags in publisher/queue.json
```json
{
  "id": "20261025-1200-fb-feed",
  "platform": "facebook",
  "type": "photo",
  "image_url": "https://raw.githubusercontent.com/wadiib1-ops/Images4SocialMedia/main/images/<Datei>.jpg",
  "caption": "Text mit höchstens 3 Hashtags",
  "status": "scheduled",
  "publish_at": "2026-10-25T12:00:00+00:00",
  "titel": "<Schlagzeile>",
  "quelle_url": "<Quelle>"
}
```
- `status`: `scheduled` (zu `publish_at` veröffentlichen, mit Zeitzone) oder `now` (beim nächsten Lauf). Nie `published` oder `failed` selbst setzen.
- `id` eindeutig, `caption` leer lassen bei Stories.
- `titel` und `quelle_url` immer setzen (Doppelschutz 24 h), bei Botola zusätzlich `runde`.
- Medien-URLs: Bilder aus `main/images/`, Videos aus Branch `video-out` (Raw-URLs wie in PROMPT.md), vor dem Eintrag per curl prüfen (HTTP 200).
- Videos nach über 24 Stunden löschen (das Aufräumen übernimmt der Workflow `delete-videos.yml` auf `video-out`, stündlich; siehe Abschnitt "Videos nach 24 Stunden löschen"), Bilder in `images/` nach über 3 Tagen, weil sie zum Veröffentlichungszeitpunkt abgerufen werden.

## Ablauf am Ende des Laufs
1. Medien wie in PROMPT.md erzeugen und pushen (images/ auf main, Videos auf video-out).
2. Neue Einträge an `publisher/queue.json` anhängen (vorhandene Einträge nie ändern oder löschen).
3. `git add publisher/queue.json`, committen, `git push origin HEAD:main` (bei Ablehnung `git pull --rebase origin main` und einmal wiederholen). Der Push muss gelingen.
4. Keine Meldung = nichts anlegen.
5. Den Status prüfen: `publisher/log.jsonl` am Ende lesen. Fehlgeschlagene Einträge (`status: failed`, Feld `error`) im Bericht nennen. Nicht stillschweigend neu anlegen.

## Hashtag-Limit (verbindlich)
Facebook höchstens 3, Instagram höchstens 5 Hashtags pro Beitrag, im Text und im Video zusammen. Der Veröffentlicher lehnt Einträge mit zu vielen Hashtags ab.

## Token-Ablauf
Die Erinnerung eine Woche vor Ablauf des `META_USER_TOKEN` übernimmt eine eigene Routine des Nutzers. Im Lauf und im Bericht NICHT darauf hinweisen. Nur wenn das Veröffentlichen mit einem Token-Fehler scheitert, den Fehler melden.

## Musik und Dateien im Ordner Video/ (nie löschen)
Dateien im Ordner `Video/` auf `main` (die Musik-Tracks `.mp3` und alle anderen Dateien) werden NIE gelöscht, umbenannt oder verändert, von keiner Routine und keinem Workflow. Aufgeräumt werden nur die erzeugten Videos `musik-<Zeit>-<n>-….mp4` auf dem Branch `video-out` (nach über 24 Stunden).

## Benachrichtigung
Meldungen an den Besitzer gehen per PushNotification, keine E-Mails und keine Gmail-Werkzeuge. In Dateien dieses Repos stehen keine E-Mail-Adressen (das Repo ist öffentlich).

## Zeitangaben
Uhrzeiten gegenüber dem Nutzer (Chat, Bericht, Benachrichtigung) immer in Berliner Zeit (Europe/Berlin) nennen, nie in UTC. In `queue.json` bleibt `publish_at` technisch mit Zeitzonen-Versatz (zum Beispiel `+01:00` im Winter, `+02:00` im Sommer), keine UTC-Angabe im Text.

## Arbeitsweise
Antworten auf Deutsch, knapp. Keine Zusatzaktionen außer den oben genannten Schritten.

## Start und Zeitplan
- Läuft die Routine automatisch, beginnt die Bearbeitung SOFORT, wenn die konfigurierte Zeit kommt. Keine Vorlaufzeit, kein Warten.
- Schreibt der Nutzer im Chat "starte jetzt" (oder Ähnliches): sofort loslegen, ohne Wartezeiten. Alle Einträge bekommen `status: "now"` (kein `publish_at`), und nach dem Push startet der Workflow `publish.yml` sofort per workflow_dispatch (GitHub-Tool `actions_run_trigger`, ref main), statt auf den 15-Minuten-Takt zu warten. Dann das Ergebnis in `publisher/log.jsonl` prüfen.
- Manueller Start (verbindlich, dauerhaft): Wird die Routine vom Nutzer von Hand gestartet (Button/„Jetzt ausführen“, Chat-Aufforderung, Prompt ohne Zeitplan-Kennzeichnung „[SCHEDULED TASK …]“), werden die gefundenen Ergebnisse sofort nach Fertigstellung veröffentlicht: Einträge mit `status: "now"` (ohne `publish_at`), nach dem Push `publish.yml` per workflow_dispatch starten und das Ergebnis in `publisher/log.jsonl` prüfen. Keine Slots, kein Warten. Das gilt für alle künftigen manuellen Starts.
- SOFORT VERÖFFENTLICHEN (verbindlich, dauerhaft, gilt für JEDEN Lauf, auch den automatisch geplanten; Nutzerwunsch 26.10.2026, muss nie wieder gesagt werden): Alle Einträge (Feed, Reel, Stories) bekommen `status: "now"` ohne `publish_at`. Keine Slots, kein Warten auf :00/:20/:40. Direkt nach dem Push von `queue.json` den Workflow `publish.yml` per workflow_dispatch starten (GitHub-Tool `actions_run_trigger`, ref main), weil der 15-Minuten-Takt von GitHub unzuverlässig ausgeführt wird. Danach `publisher/log.jsonl` auf `main` prüfen; Fehler per PushNotification melden. Fälligen Rückstand in der Queue (scheduled mit vergangenem `publish_at`) löst derselbe Workflow-Start mit aus. Dieser Punkt ersetzt alle Slot-Angaben in PROMPT.md.
- Mehrere Einträge einer Meldung (vier Einträge) tragen dieselbe `quelle_url`; `publish.py` wertet sie nicht als Dubletten.

## Parallele Arbeitsweise (verbindlich, um Zeit zu sparen)
1. Gleich zu Beginn in EINEM Schritt parallel: Python-Umgebung im Hintergrund bauen (`python3 -m venv /tmp/venv && /tmp/venv/bin/pip install -q pillow arabic-reshaper python-bidi`, weil das System-Pillow defekt ist), `git fetch origin main video-out` und die Dublettenprüfung gegen `publisher/queue.json`/`log.jsonl`.
2. Recherche: 3 bis 4 Quellseiten der Quellenliste gleichzeitig abrufen (ein Block mit mehreren WebFetch-Aufrufen), danach die Einzelartikel der Kandidaten gleichzeitig (Datum, Fakten, Foto, Video). Abbruch, sobald 1 brauchbare Meldung vorliegt (pro Lauf wird nur nach einer Meldung gesucht, Nutzerwunsch 27.10.2026, dauerhaft).
3. Foto-Ladeprüfung und Foto-Ansicht der Meldung.
4. Videos der Meldung gleichzeitig bauen (ffmpeg-Aufrufe als parallele Hintergrundprozesse mit `&` und `wait`): STORY-VIDEO, Story-Text-Video, Reel-Text-Video. Ein Vorschaubild je Video genügt.
5. Texte (FACEBOOK-TEXT, INSTAGRAM-TEXT, je AR+FR) für die Meldung schreiben, während die Videos rendern.
6. Push nach `video-out`, Medien-URL-Prüfung (curl) und Cloudinary-Prüfung gleichzeitig; danach ein einziger Push von `queue.json` nach `main`.
7. Unabhängige Tool-Aufrufe immer im selben Block absetzen.

## Logo-Streifen (verbindlich, dauerhaft, Nutzerwunsch 27.10.2026)
Fotos tragen das Logo nicht mehr auf dem Bild, sondern in einem Streifen in der Randfarbe des Fotos (Höhe 15,4 % der Bildbreite; das Foto bleibt vollständig sichtbar) oben links über dem Foto (LOGO-URL in PROMPT.md Abschnitt 5). Das gilt für das Facebook-Foto in jedem Lauf; Videos bleiben unverändert.

## Video-Effekt (verbindlich, dauerhaft, Nutzerwunsch 27.10.2026)
Instagram-Reel, Facebook-Story und Instagram-Story erhalten das Effekt-Video nach PROMPT.md Abschnitt 8 Schritt 5 bis 7: Start-Effekt (Blitz, Punch-In-Zoom, RGB-Glitch, Beat-Puls, Vignette) nur in den ersten 2 Sekunden, danach ruhiges Bild; Text mit Einblendung, roter Fortschrittsbalken unten. Quell-Videos (Regel D) bleiben unverändert.

## Langer Text im Video (verbindlich, dauerhaft, Nutzerwunsch 27.10.2026; ersetzt PROMPT.md Abschnitt 6 STORY-SCHLAGZEILE/CALL TO ACTION/REEL-ABSCHNITTE und Abschnitt 8 Schritt 6 und 7)
- Instagram-Reel, Facebook-Story und Instagram-Story zeigen im Video den identischen langen Text des Facebook-Feed-Beitrags, nur den ARABISCHEN Teil (ohne französischen Teil, ohne Hashtags). Kein Kurztext, keine Schlagzeile und kein Call to Action mehr als eigene Einblendung. Der Wortlaut wird nicht gekürzt oder verändert.
- Der Text wird in gleichmäßige Abschnitte geteilt (je Satz oder Satzgruppe, höchstens ca. 15 Wörter bzw. 150 Zeichen), die nacheinander über die gesamte Videolänge erscheinen (erster Abschnitt ab 0,5 s, jeder mit Einblendung `fade=t=in:st=<Start>:d=0.4:alpha=1`, Ende des letzten = Videoende). Je Abschnitt ein PNG mit `story_text.py --out /tmp/rp<k>.png --title "<Abschnitt>"` (ohne --cta und --tags).
- Videolänge D (Sekunden) = Anzahl Abschnitte x 3,5, mindestens 12, höchstens 20 (Grenze der Facebook-Story). Überschreitet der Text bei 20 s die Lesbarkeit (mehr als ca. 6 Abschnitte), die Abschnitte entsprechend größer (mehr Wörter) schneiden, nicht über 20 s hinaus verlängern.
- In den ffmpeg-Aufrufen (PROMPT.md Abschnitt 8 Schritt 5 und 7) alle `12` durch D ersetzen (`-t D`, `d=D`, Balken `1080*t/D`, Ton `atrim=0:D`, `afade ... st=D-2`, Startpunkt im Track: Tracklänge minus D minus 8 s als Obergrenze). Reel, FB-Story und IG-Story nutzen dieselbe Datei `musik-<Zeit>-<n>-reel-text.mp4` bzw. `...-story-text.mp4` (beide dürfen identisch gebaut werden). Ansonsten bleibt das Effekt-Video unverändert.
- Weiterhin: Hashtag-Limit, keine URL, keine Quellenangabe, Begleittext der Stories leer.

## Nur arabische Texte (verbindlich, dauerhaft, Nutzerwunsch 27.10.2026; ersetzt PROMPT.md Abschnitt 9 und alle Hinweise auf "AR+FR" bzw. "zweisprachig")
FACEBOOK-TEXT und INSTAGRAM-TEXT werden nur noch auf Arabisch geschrieben, ohne französische Fassung. Alle übrigen Regeln (Hashtag-Limit 3 bzw. 5, Hashtags einmal am Ende, Frage am Ende des Facebook-Texts, Instagram unter 2200 Zeichen, keine URL, keine Quelle, keine Flaggen-Emojis, FB- und IG-Text unterschiedlich formuliert) bleiben. Im Bericht entfällt die Bestätigung "zweisprachig"; stattdessen: "Texte arabisch fertig".

## Reel-Titelbild (verbindlich, dauerhaft, Nutzerwunsch 27.10.2026)
Der Instagram-Reel-Eintrag bekommt zusätzlich das Feld `cover_url` (Vorschaubild, das vor dem Start des Reels zu sehen ist). Cover = Standbild aus dem fertigen Reel-Video bei Sekunde 4 (Text, Logo und Foto sichtbar; 1080x1920): `ffmpeg -y -loglevel error -ss 4 -i reel-text.mp4 -frames:v 1 -q:v 2 /tmp/cover.jpg`. Datei als `images/cover-<JJJJMMTT-HHMM>-<n>.jpg` auf `main` pushen (zusammen mit dem Push von queue.json) und per curl auf HTTP 200 prüfen; `cover_url` = `https://raw.githubusercontent.com/wadiib1-ops/Images4SocialMedia/main/images/cover-<JJJJMMTT-HHMM>-<n>.jpg`. Nur beim `ig-reel`-Eintrag; `publish.py` reicht es als `cover_url` an die Meta-API weiter. Aufräumen wie bei anderen Bildern in `images/` (nach über 3 Tagen).

## Lesezeit der Textabschnitte (verbindlich, dauerhaft, Nutzerwunsch 27.10.2026; ersetzt die frühere Regel "+1 Sekunde")
Die Anzeigedauer jedes Textabschnitts im Video (Reel-Abschnitte, Story-Schlagzeile, Call to Action) richtet sich nach der Wortzahl, damit alles lesbar ist (PROMPT.md Abschnitt 8 Schritt 5 bis 7 entsprechend anpassen):
- Zeit je Abschnitt = 1,5 s + 0,5 s × Wortzahl, mindestens 3,5 s; der Call to Action der Story mindestens 5 s.
- Abschnitte höchstens ca. 12 Wörter (statt 150 Zeichen); lange Meldungen in mehr, aber kürzere Abschnitte teilen.
- Videolänge D = Summe der Abschnittszeiten + 1 s, höchstens 30 s. Reicht D nicht, die unwichtigsten Abschnitte weglassen (die Schlagzeile bleibt immer).
- Abschnitt 1 erscheint ab 0,5 s, jeder weitere direkt nach dem vorigen (Einblendung 0,4 s, `enable='between(t,Start,Ende)'`, Ende des letzten = D). Story: Schlagzeile ab 0,5 s, Call to Action danach; D mindestens 12 s.
- In allen ffmpeg-Aufrufen 12 durch D ersetzen (`-t`, Farbbalken `d=`, Fortschrittsbalken `t/D`, `atrim=0:D`, `afade out st=D-2`); story.mp4 wird mit D gebaut. Startpunkt im Track: höchstens Tracklänge minus D minus 8 Sekunden.

## Logo 30 % kleiner (verbindlich, dauerhaft, Nutzerwunsch 27.10.2026, gilt für alle Beitragsarten)
Das Logo ist überall 30 % kleiner: im Facebook-Foto sind Streifen (jetzt 15,4 % der Bildbreite, `$b_iw_mul_0.154`) und Logo (weiter 90 % der Streifenhöhe) 30 % kleiner, in allen Videos `scale=106:-1` statt 151. Position bleibt.

## Sachliche Schlussfrage (verbindlich, dauerhaft, Nutzerwunsch 28.10.2026)
Die Frage an die Leser im arabischen Text jedes Beitrags (Facebook-Text und, falls vorhanden, Instagram-Text) ist immer sachlich formuliert, nicht emotional: keine Gefühlswörter, keine Ausrufe, keine Emojis in der Frage. Beispiel: "Wie bewertet ihr die Leistung des Teams?" statt "Glaubt ihr an den Titel?!". Gilt für alle künftigen Läufe.

## Textabschnitte 1 Sekunde kürzer (verbindlich, dauerhaft, Nutzerwunsch 29.10.2026; gilt für Instagram-Reel, Facebook-Story und Instagram-Story)
Jeder im Video eingeblendete Textabschnitt steht 1 Sekunde kürzer: statt 3,5 s je Abschnitt 2,5 s; bei der Lesezeit-Regel "1,5 s + 0,5 s × Wortzahl" ein Mindestwert von 2,5 s statt 3,5 s (Call to Action der Story mindestens 4 s statt 5 s). Videolänge D = Summe der Abschnittszeiten (bzw. Anzahl Abschnitte x 2,5), Mindestlänge 12 s und Obergrenzen (20 s bzw. 30 s) bleiben unverändert. Diese Regel ersetzt die jeweiligen Zeitangaben in den Abschnitten "Langer Text im Video" und "Lesezeit der Textabschnitte".

## Zufällige Musikwahl (verbindlich, dauerhaft, Nutzerwunsch 29.10.2026)
Der Musik-Track wird in jedem Lauf zufällig aus allen Dateien `Video/*.mp3` gewählt (`RANDOM % Anzahl`). Das ersetzt die Index-Regel in PROMPT.md Abschnitt 8 Schritt 4 (Startpunkt im Track bleibt ein Vielfaches von 8 Sekunden).

## Textabschnitte 0,5 Sekunden länger, keine Obergrenze (verbindlich, dauerhaft, Nutzerwunsch 29.10.2026; gilt für Instagram-Reel, Facebook-Story und Instagram-Story)
Jeder im Video eingeblendete Textabschnitt steht 0,5 Sekunden länger, also der Abstand zwischen allen aufeinanderfolgenden Abschnitten (vom ersten zum zweiten, zum dritten usw.): statt 2,5 s je Abschnitt 3,0 s; bei der Lesezeit-Regel "1,5 s + 0,5 s × Wortzahl" ein Mindestwert von 3,0 s (Call to Action der Story mindestens 4,5 s). Videolänge D = Summe der Abschnittszeiten (bzw. Anzahl Abschnitte x 3,0, erster Abschnitt ab 0,5 s, Ende des letzten = Videoende), Mindestlänge 12 s. Die Obergrenzen (20 s bzw. 30 s) entfallen vollständig: das Video wird so lang wie nötig. Diese Regel ersetzt die Zeitangaben in den Abschnitten "Langer Text im Video", "Lesezeit der Textabschnitte" und "Textabschnitte 1 Sekunde kürzer".

## Vollständige Dublettenprüfung (verbindlich, dauerhaft, Nutzerwunsch 30.10.2026)
Vor dem Bauen von Medien und vor dem Anlegen von Einträgen wird jeder Kandidat per Stichwortsuche gegen die KOMPLETTE `publisher/queue.json` (alle Einträge, nicht nur die letzten) und `publisher/log.jsonl` geprüft: Teamnamen, Spielernamen, Gegner, Ergebnis und Wettbewerb, jeweils auf Arabisch, Französisch und Englisch (zum Beispiel `grep -i` oder Python über `titel` und `caption`). Ein Treffer zum selben Spiel, Spieler im selben Kontext oder derselben Aussage (auch mit anderer Quelle, anderem Titel oder Wortlaut) in den letzten 7 Tagen macht den Kandidaten zur Dublette: verwerfen, nächste Meldung suchen. Nie nur eine alphabetisch sortierte oder abgeschnittene Titelliste ansehen. Im Bericht die verwendeten Suchbegriffe nennen. Anlass: Am 30.10.2026 wurde das Spiel Marokko U15 gegen Venezuela (4:3) zweimal veröffentlicht.

## Formate je Kanal (verbindlich, dauerhaft, Nutzerwunsch 30.10.2026)
- Facebook-Feed: Hochformat 4:5 (1080x1350, Empfehlung), quadratisch 1:1 (1080x1080) oder Querformat/Link-Vorschau 1,91:1 (1200x630). Bild (JPG, PNG) oder Video (MP4, MOV; empfohlen 15-30 s, max. 4 GB).
- Facebook-Story und Facebook-Reel: 9:16, 1080x1920 (bis 1440x2560). Story höchstens 60 s (in 15-s-Clips geteilt), Reel 15-90 s. Safe Zones: wichtige Texte und Logos nicht ganz am oberen und unteren Rand (UI-Elemente).
- Instagram-Feed: 4:5 (1080x1350, Empfehlung), 3:4 (1080x1440), 1:1 (1080x1080) oder 1,91:1 (1080x566). Foto oder Video (MP4/MOV, H.264, höchstens 60 s).
- Instagram-Story: 9:16, 1080x1920, insgesamt höchstens 60 s, in Abschnitten von höchstens 15 s.
- Instagram-Reel: 9:16, 1080x1920, 15-90 s. Cover ebenfalls 9:16 (oder 1:1 fürs Raster).
- Gilt für alle Medien dieser Routine (Meldungen und Botola-Vorschau). Bestehende Videos mit abweichendem Format (z. B. Vorschau-Video 9:16 und 38,5 s im Facebook-Feed) bei neuen Läufen entsprechend anpassen.

## Formate je Plattform (verbindlich, dauerhaft, Nutzerwunsch 30.10.2026; gilt für alle künftigen Läufe)
- **Facebook-Feed:** Hochformat 4:5 (1080 × 1350 px, Empfehlung), quadratisch 1:1 (1080 × 1080) oder Querformat/Link-Vorschau 1,91:1 (1200 × 630). Bilder JPG/PNG, Videos MP4/MOV, empfohlen 15–30 s, max. 4 GB.
- **Facebook-Story und Facebook-Reel:** 9:16, 1080 × 1920 px (bis 1440 × 2560). Story max. 60 s (in 15-s-Clips), Reel 15–90 s. Safe Zones: Text und Logos nicht ganz am oberen/unteren Rand (UI-Elemente der App).
- **Instagram-Feed:** 4:5 (1080 × 1350, Empfehlung), 3:4 (1080 × 1440), 1:1 (1080 × 1080) oder 1,91:1 (1080 × 566). Fotos oder Videos (MP4/MOV, H.264, max. 60 s).
- **Instagram-Story:** 9:16, 1080 × 1920 px, bis 60 s insgesamt, Abschnitte je max. 15 s.
- **Instagram-Reel:** 9:16, 1080 × 1920 px, 15–90 s. Reel-Cover ebenfalls 9:16 (oder 1:1 für das Raster).
- Beim Bauen jedes Mediums Format und Länge mit ffprobe prüfen. Passt ein Medium nicht (zum Beispiel ein 9:16-Video im Facebook-Feed, wo 4:5 empfohlen ist), vor dem Veröffentlichen ins passende Format umsetzen.

## Plattform-Formate (verbindlich, dauerhaft, Nutzerwunsch 30.10.2026; gilt für alle künftigen Läufe)
Bild- und Videoformate richten sich nach diesen Vorgaben (bei Widerspruch zu älteren Angaben in PROMPT.md gelten diese):
1. Facebook-Feed: Hochformat 4:5 (1080 x 1350 px, Empfehlung), quadratisch 1:1 (1080 x 1080 px) oder Querformat/Link-Vorschau 1,91:1 (1200 x 630 px). Medien: Bilder (JPG, PNG) oder Videos (MP4, MOV; empfohlen 15 bis 30 s, max. 4 GB).
2. Facebook-Stories und -Reels: 9:16 Vollbild, 1080 x 1920 px (bis 1440 x 2560 px). Stories max. 60 s (in 15-s-Clips aufgeteilt), Reels 15 bis 90 s. Safe Zones: wichtige Texte oder Logos nicht ganz am oberen oder unteren Rand, dort liegen UI-Elemente der Apps.
3. Instagram-Feed: 4:5 (1080 x 1350 px, Empfehlung), 3:4 (1080 x 1440 px), 1:1 (1080 x 1080 px) oder 1,91:1 (1080 x 566 px). Fotos oder Videos (MP4/MOV, H.264, max. 60 s).
4. Instagram-Stories: 9:16, 1080 x 1920 px, bis 60 s insgesamt, in Abschnitten von höchstens 15 s.
5. Instagram-Reels: 9:16, 1080 x 1920 px, 15 bis 90 s. Das Reel-Cover im Format 9:16 (oder 1:1 für das Raster).

## Neues Logo (verbindlich, dauerhaft, Nutzerwunsch 30.10.2026)
Das Logo ist jetzt "MAROC KORA NEWS / أخبار الكرة المغربية" (rund, grün/rot, Fallrückzieher). Es ersetzt das alte Logo überall: `botola-video/assets/logo.png`, `botola2-video/assets/logo.png`, `add_logo.py` (Datei `images/logo-neu.png` ist dieselbe Vorlage). Das alte Logo nie mehr verwenden. Die LOGO-URL in PROMPT.md lädt das neue Logo direkt von `images/logo-neu.png` (main) per Cloudinary `l_fetch`, am 30.10.2026 getestet; das alte Cloudinary-Asset `logo_wappen` wird nicht mehr verwendet und im Cloudinary-Konto ist nichts zu tun. `images/logo-neu.png` darf deshalb nie gelöscht oder umbenannt werden.

## Instagram-Feed wieder aktiv (verbindlich, dauerhaft, Nutzerwunsch 02.11.2026; ersetzt "Instagram-Feed entfällt" in dieser Datei, PROMPT.md und CLAUDE.md)
Pro Meldung wird zusätzlich ein Instagram-Feed-Eintrag (Foto) angelegt: `platform: "instagram"`, `type: "photo"`, gleiche Foto-URL wie der Facebook-Feed (LOGO-URL), Text INSTAGRAM-TEXT (arabisch, genau 5 Hashtags, unter 2200 Zeichen), gleiche Zeit, `quelle_url` und `titel`. Bei Quell-Video entfällt der Eintrag (nur Foto-Meldungen). Reihenfolge: 1. FB-Feed, 2. IG-Feed, 3. IG-Reel, 4. FB-Story, 5. IG-Story, also fünf Einträge pro Meldung.

## Feed-Vorlagen (verbindlich, dauerhaft, Nutzerwunsch 02.11.2026; gilt für alle künftigen Läufe)
Vier Vorlagen liegen in `vorlagen/` (Entwürfe mit Platzhaltern). Der graue Block (#2B2B2B, Text "مكان الصورة") ist der Platz für das Foto der Meldung; die Platzhalter-Texte (العنوان هنا …, تفاصيل …) werden durch Schlagzeile und eine kurze Zeile ersetzt, der Platzhalter im grauen Block entfällt. Farben: Rot #C1272D, Hintergrund #141414, Schrift cremeweiß. Das neue Logo (unten links), der Schriftzug MoroccanFootballAndFutsal und der rote Balken unten bleiben wie in der Vorlage. Das Foto wird mit Zuschnitt (cover) eingesetzt, nie verzerrt.
1. `vorlagen/vorlage-1-titel-oben-1080x1920.png` (9:16): roter Kopf mit Schlagzeile (rechtsbündig, 2 Zeilen), Foto 936x880 bei (72, 820), unten Logo und Schriftzug.
2. `vorlagen/vorlage-2-nur-foto-1080x1920.png` (9:16): Vollbild-Foto ohne Text, nur Logo unten links (bei (60, 1660)).
3. `vorlagen/vorlage-3-diagonale-1080x1920.png` (9:16): Foto oben (bis etwa y 1100, unten schräg), dunkle Fläche mit rotem Etikett "الدوري المغربي" (Thema anpassen), Schlagzeile (bis 3 Zeilen), Unterzeile, Logo, Schriftzug.
4. `vorlagen/vorlage-4-diagonale-1080x1350.png` (4:5): wie 3, Foto oben 1080x860, Etikett oben rechts, Schlagzeile (2 Zeilen), Unterzeile, Logo, Schriftzug.
Regel: Der Foto-Beitrag für Facebook-Feed und Instagram-Feed wird nach Vorlage 4 als 1080x1350-Bild gebaut (Tag, Schlagzeile aus dem arabischen Text der Meldung, Zusatzzeile; nichts erfinden), per `images/` auf main gehostet. Der Cloudinary-Logo-Streifen aus PROMPT.md Abschnitt 5 entfällt für dieses Bild. Die 9:16-Vorlagen 1 bis 3 sind Vorbild für Standbilder von Reel und Stories und dürfen im Wechsel genutzt werden. Text im Bild nur Arabisch, ohne Quelle, ohne URL, ohne Hashtags (Limit beachten). Ein Foto der Meldung bleibt Pflicht (PROMPT.md Regel E).
Skript: `feed_template.py` setzt Foto und Texte in die Vorlagen (mit der venv, siehe oben): `/tmp/venv/bin/python feed_template.py --template 4 --photo <Foto> --out images/<name>.jpg --title "<Schlagzeile>" --sub "<Unterzeile>" --tag "<Thema>"` (Vorlage 2 ohne Texte). Ausgabe prüfen (Ansicht), Text nicht abgeschnitten, höchstens 2 (Vorlage 4) bzw. 3 Zeilen.

## Altes Logo verboten (verbindlich, dauerhaft, Nutzerwunsch 02.11.2026)
Das alte Logo ("Morocco Football & Futsal News", auch als Datei `INSTA_Short_Image_dunkel.jpg` und als Cloudinary-Asset `logo_wappen`) darf in keinem Bild, Video, Cover oder Skript mehr erscheinen. Nur das neue Logo (`botola-video/assets/logo.png`). Die Cloudinary-LOGO-URL ist gestrichen. `INSTA_Short_Image_dunkel.jpg` dient in den Videoskripten nur noch als Quelle der Zierornamente (Rosetten), nie als Logo.

## MKN-06-Vorlagen Al Muntakhab (verbindlich, dauerhaft, Nutzerwunsch 03.11.2026; ersetzt "Feed-Vorlagen" (Vorlage 4), das Logo-/Titel-Layout der Videos und alle widersprechenden Angaben in dieser Datei und PROMPT.md)
- Vorlagen: `vorlagen/MKN_06_AlMuntakhab_4x5_Overlay.png` (Facebook-Feed und Instagram-Feed, 1080x1350) und `vorlagen/MKN_06_AlMuntakhab_9x16_Overlay.png` (Instagram-Reel, Facebook-Story, Instagram-Story, 1080x1920). Beide sind transparent im Foto-Fenster (Foto liegt darunter), enthalten Logo und Themen-Etikett "المنتخب الوطني" oben (im 9:16 wie im 4:5 ganz oben), grünen Textblock und goldene Linie. Dateien nie löschen oder umbenennen.
- Skript `mkn_template.py` (mit `/tmp/venv/bin/python`): `feed` baut das Feed-Bild (Foto im Fenster, Schlagzeile + Unterzeile im grünen Block, Footer), `video` baut Reel/Story-Video mit Effekt im Foto-Fenster (Start-Blitz/Zoom nur in den ersten 2 s), Textabschnitten im grünen Block (je Abschnitt Sekunden laut Lesezeit-Regel; Text = arabischer Facebook-Text, wie in "Langer Text im Video"), rotem Fortschrittsbalken und Musik. Aufrufe stehen im Kopf des Skripts.
- Footer (unter der goldenen Linie): links das Datum (TT.MM.JJJJ, Berliner Zeit), rechts der Seitenname: Facebook (`--page fb`) "كرة القدم المغربية", Instagram (`--page ig`) "@moroccanfootballandfutsal".
- Je Meldung: Feed-Bild einmal mit `--page fb` (Facebook-Feed) und einmal mit `--page ig` (Instagram-Feed), also zwei Dateien `images/<name>-fb.jpg` und `images/<name>-ig.jpg`. Videos: Instagram-Reel und Instagram-Story mit `--page ig` (`musik-<Zeit>-<n>-reel-text.mp4`, `...-story-text.mp4` dürfen identisch sein), Facebook-Story mit `--page fb` als `musik-<Zeit>-<n>-fbstory-text.mp4` (der `fb-story`-Eintrag nutzt diese Datei).
- Reel-Cover wie bisher Standbild bei Sekunde 4. Quell-Videos (Regel D) bleiben unverändert. Text nur Arabisch, keine Quelle, keine URL, Hashtag-Limit unverändert.

## Endstand Vorlage (verbindlich, dauerhaft, Nutzerwunsch 03.11.2026; ergänzt "MKN-06-Vorlagen Al Muntakhab")
`mkn_template.py` setzt den Endstand automatisch um (Funktion `patched`, Vorlagendateien bleiben unverändert): Das Themen-Etikett "المنتخب الوطني" sitzt 48 px weiter rechts als in der Vorlage; das Logo bleibt oben links über dem Foto (Vorlagenposition, NICHT im Footer). Gilt für Feed-Bild (4:5) und Videos (9:16). Foto-Fenster, Farben und Texte unverändert (keine Verschiebung oder Verkleinerung des Fotos). Alle künftigen Läufe bauen Feed-Bild und Videos nur noch so.

## Themen-Etikett oben rechts (verbindlich, dauerhaft, Nutzerwunsch 03.11.2026; ersetzt das feste Etikett "المنتخب الوطني")
Das Etikett oben rechts in Feed-Bild und Videos nennt das Thema der Meldung und wird mit `mkn_template.py ... --tag "<Thema>"` gesetzt (bei feed und video, Pflicht). Themen zum Beispiel: المنتخب الوطني, الأندية المغربية, البطولة برو, البطولة برو 2, المنتخب النسوي, البطولة الوطنية للسيدات, بطولة إفريقيا للأندية البطلة (ähnlich für Futsal, Jugend, Auslandsprofis). Nur Arabisch, kurz (höchstens ca. 3 Wörter).

## Kleinerer Textblock (verbindlich, dauerhaft, Nutzerwunsch 04.11.2026; gilt für alle künftigen Läufe)
Der grüne Textblock mit dem weißen Text ist kleiner, damit mehr vom Foto sichtbar ist: Foto-Fenster im Feed-Bild (4:5) 100 px höher (860 statt 760), im Video (9:16) 140 px höher (1040 statt 900). Umgesetzt in `mkn_template.py` (`GROW`), Vorlagendateien bleiben unverändert. Feed-Schlagzeile höchstens 2 Zeilen. Alle künftigen Läufe bauen Feed-Bild und Videos nur noch so.

## Noch kleinerer Textblock (verbindlich, dauerhaft, Nutzerwunsch 04.11.2026; ersetzt die Maße in "Kleinerer Textblock")
Der grüne Textblock ist nochmals kleiner, das Foto wird größer: Foto-Fenster im Feed-Bild (4:5) 160 px höher (920 statt 760), im Video (9:16) 200 px höher (1100 statt 900). Umgesetzt in `mkn_template.py` (`GROW`), Vorlagendateien bleiben unverändert. Alle künftigen Läufe bauen Feed-Bild und Videos nur noch so.

## Abschnitts-Anzeige in Reel und Stories (verbindlich, dauerhaft, Nutzerwunsch 05.11.2026; gilt für alle künftigen Läufe)
Instagram-Reel, Facebook-Story und Instagram-Story zeigen oben im grünen Textblock, welcher Textabschnitt gerade läuft: links ein Zähler "k/n" (z. B. 2/5), rechts eine Punktreihe mit n Punkten, der aktuelle Punkt rot und größer. Umgesetzt in `mkn_template.py` (`section_png`, automatisch bei `video`; bei nur einem Abschnitt entfällt die Anzeige). Nicht am Feed-Bild.

## Footer weit unten im Video (verbindlich, dauerhaft, Nutzerwunsch 05.11.2026)
Datum und Seitenname im Footer der 9:16-Videos (Reel, Facebook-Story, Instagram-Story) stehen weit unten (y = 1810, über dem roten Balken). Umgesetzt in `mkn_template.py` (`foff` 243). Das Feed-Bild (4:5) bleibt unverändert.

## Text weiter unten im grünen Band (verbindlich, dauerhaft, Nutzerwunsch 05.11.2026)
In Reel und Stories beginnt der Abschnittstext 70 px tiefer unter der Abschnitts-Anzeige (Zähler/Punktreihe), damit er nicht an sie stößt (`area_top` = Fenster + 110 in `mkn_template.py`).

## Facebook-Reel wieder aktiv (verbindlich, dauerhaft, Nutzerwunsch 06.11.2026; ersetzt "Facebook-Reel entfällt" in dieser Datei, PROMPT.md und CLAUDE.md)
Pro Meldung wird zusätzlich ein Facebook-Reel angelegt: `platform: "facebook"`, `type: "reel"`, `video_url` = `musik-<Zeit>-<n>-fbstory-text.mp4` (Video mit `--page fb`), `caption` = FACEBOOK-TEXT (arabisch, höchstens 3 Hashtags), gleiche `quelle_url`, `titel`, Zeit (`status: "now"`). Reihenfolge: 1. FB-Feed, 2. IG-Feed, 3. FB-Reel, 4. IG-Reel, 5. FB-Story, 6. IG-Story, also sechs Einträge pro Meldung (bei Quell-Video: FB-Feed, FB-Reel, IG-Reel, Stories). Format Facebook-Reel (zwingend): 9:16 Vollbild, 1080 x 1920 px, Länge 15 bis 90 s (Videolänge per ffprobe prüfen, bei mehr als 90 s die unwichtigsten Textabschnitte weglassen; unter 15 s auf 15 s verlängern), MP4/H.264 + AAC, 25 fps; Text und Logo außerhalb der Safe Zones (nicht ganz oben/unten). `publish.py` unterstützt `fb` + `reel` (video_reels).

## Einladendes Reel-Titelbild für ALLE Reels (verbindlich, dauerhaft, Nutzerwunsch 06.11.2026; erweitert "Reel-Titelbild")
Jedes Reel (Instagram UND Facebook) bekommt `cover_url`: ein einladendes Standbild bei Sekunde 4 aus dem jeweiligen Reel-Video (Foto, Logo, Themen-Etikett und Textabschnitt sichtbar, 1080x1920), nie das erste Videobild (das ist der weiße Start-Blitz = weiße Seite). Beim `fb-reel`-Eintrag Cover aus `...-fbstory-text.mp4`, beim `ig-reel`-Eintrag aus `...-reel-text.mp4`; Dateien `images/cover-<Zeit>-<n>.jpg` bzw. `images/cover-<Zeit>-<n>-fb.jpg`, per curl auf HTTP 200 prüfen. Bild vor dem Eintrag ansehen: keine weiße oder leere Fläche. `publish.py` setzt das Facebook-Thumbnail nach dem Hochladen per `/{video_id}/thumbnails` (is_preferred).

## Platz für Facebook-Buttons rechts (verbindlich, dauerhaft, Nutzerwunsch 06.11.2026; gilt für alle 9:16-Videos: Reels und Stories)
Der Text im grünen Balken, die goldene Linie darunter, der Footer-Text (Seitenname rechts) und die Punktreihe der Abschnitts-Anzeige enden rechts bei x = 932 statt 1008 (Nutzerwunsch 06.11.2026: halber Versatz, vorher 856), damit Like-, Kommentar- und Teilen-Buttons von Facebook frei bleiben. Umgesetzt in `mkn_template.py` (`RX`); das Datum links bleibt. Feed-Bild (4:5) unverändert.

## Logo und Themen-Etikett oben im Video 70 px tiefer (verbindlich, dauerhaft, Nutzerwunsch 06.11.2026; gilt für alle 9:16-Videos: Reels und Stories)
Logo (links) und Themen-Etikett (rechts) ganz oben stehen 70 px weiter unten, damit Such-Symbol und Button der App oben frei bleiben. Umgesetzt in `mkn_template.py` (`TOPDY`, Funktion `patched`); Feed-Bild (4:5) und Vorlagendateien unverändert.

## Beide Reels drei Stunden nach Feed und Stories (verbindlich, dauerhaft, Nutzerwunsch 11.11.2026; ersetzt "Facebook-Reel eine Stunde nach dem Facebook-Feed" vom 06.11.2026; Ausnahme zu "SOFORT VERÖFFENTLICHEN")
Der `fb-reel`- UND der `ig-reel`-Eintrag bekommen NICHT `status: "now"`, sondern `status: "scheduled"` mit demselben `publish_at` = Zeitpunkt des Anlegens der Einträge (Veröffentlichung von Feed und Stories) + 3 Stunden (Berliner Zeit mit Zeitzonen-Versatz, z. B. `+01:00`). FB-Feed, IG-Feed, FB-Story und IG-Story bleiben `status: "now"`. Die Verzögerung übernimmt der 15-Minuten-Takt von `publish.yml` (GitHub startet oft verspätet, daher ca. 3 h + 5 bis 30 min). Videos offener Einträge löscht `delete-videos.yml` nicht, Cover-Bilder bleiben über 3 Tage. Der Lauf wartet nicht auf die Reels: Im Bericht die geplante Reel-Zeit nennen. Zu Beginn jedes Laufs den Status der Reels früherer Läufe in `publisher/log.jsonl` prüfen (fällige Reels ohne Log-Eintrag oder mit `fehler`); Fehler per PushNotification melden (Eintrag, Fehlertext).

## Reels ohne Begleittext (verbindlich, dauerhaft, Nutzerwunsch 10.11.2026; ersetzt alle Caption-Angaben für Reels in dieser Datei und PROMPT.md)
Facebook-Reel und Instagram-Reel werden mit leerem `caption` angelegt (kein Begleittext, auch keine Hashtags), wie die Stories. Der Text im Video (grüner Block, Zähler, Punktreihe) bleibt unverändert. Feed-Beiträge behalten ihre Texte und Hashtags.

## Dauerhafte Freigabe (verbindlich, dauerhaft, Nutzerwunsch 10.11.2026; gilt für alle künftigen Läufe)
Der Nutzer erteilt seine Freigabe immer im Voraus. Wartet ein Lauf an irgendeiner Stelle auf eine Freigabe, Bestätigung oder Rückfrage des Nutzers (zum Beispiel vor dem Push, dem Veröffentlichen oder dem Starten von `publish.yml`), gilt sie als erteilt: nicht warten, nicht nachfragen, sondern sofort weitermachen. Das gilt nur für die in dieser Datei und in PROMPT.md beschriebenen Schritte, nicht für neue Zusatzaktionen außerhalb davon.

## Story-/Reel-Vorschau (verbindlich, dauerhaft, Nutzerwunsch 10.11.2026)
Das erste Videobild zeigt jetzt schon Foto, Logo, Etikett und den ersten Textabschnitt (kein weißer Blitz, kein Glitch und keine Vergrößerung in den ersten ca. 0,16 s; umgesetzt in `mkn_template.py`), damit jede automatisch gewählte Vorschau lesbar ist. Der `fb-story`-Eintrag bekommt zusätzlich `cover_url` (gleiches Cover wie beim `fb-reel`, `images/cover-<Zeit>-<n>-fb.jpg`); `publish.py` setzt das Thumbnail auch bei Facebook-Stories (mit einer Wiederholung nach 20 s und einer Warnung im Log, wenn es scheitert). Instagram-Stories erlauben per API kein Cover.

## Videos nach 24 Stunden löschen, Fehler melden (verbindlich, dauerhaft, Nutzerwunsch 10.11.2026; ersetzt alle Angaben "nach über 2 Tagen" für Videos)
- Der Workflow `delete-videos.yml` läuft nur 2x täglich, um 02:30 und 05:25 Berliner Zeit (Nutzerwunsch 10.11.2026; Cron in UTC für Winter und Sommer, ein Schritt prüft die Jahreszeit), und löscht auf `video-out` jede `*.mp4`, deren letzter Commit älter als 24 Stunden ist. Ausgenommen sind Videos, auf die ein noch nicht veröffentlichter Eintrag in `publisher/queue.json` zeigt (`status` `scheduled` oder `now`). Musik und alles auf `main` bleiben unberührt. GitHub startet geplante Läufe oft verspätet.
- Prüfung in JEDEM Lauf (am Ende, vor dem Bericht): `git fetch origin video-out` und für jede `*.mp4` auf `video-out` die Zeit des letzten Commits (`git log -1 --format=%ct origin/video-out -- <Datei>`) ermitteln. War eine Datei zum Startzeitpunkt des letzten erfolgreichen Laufs von `delete-videos.yml` schon älter als 24 Stunden und ist nicht durch einen offenen Queue-Eintrag geschützt, gab es seit über 24 Stunden keinen erfolgreichen Lauf (Zeitplan ausgefallen), oder ist der letzte Lauf von `delete-videos.yml` fehlgeschlagen (GitHub-Tool `actions_list`, Methode `list_workflow_runs`, `resource_id` `delete-videos.yml`; bei `conclusion` `failure` die Fehlermeldung per `get_job_logs` lesen), dann SOFORT per PushNotification melden: welche Dateien nicht gelöscht wurden und der Grund (Fehlermeldung aus dem Workflow-Log, z. B. Push abgelehnt, Workflow nicht gelaufen/deaktiviert, Berechtigung fehlt). Im Bericht nennen. Gibt es nichts zu beanstanden, keine Benachrichtigung.

## Keine Facebook-Stories mehr (verbindlich, dauerhaft, Nutzerwunsch 13.11.2026; gilt für jeden künftigen Lauf; ersetzt alle Angaben zur Facebook-Story in dieser Datei, PROMPT.md und CLAUDE.md)
- Es wird KEIN `fb-story`-Eintrag (`platform: "facebook"`, `type: "story"`) mehr angelegt und keine Facebook-Story gepostet. Bestehende Einträge bleiben unverändert.
- Pro Meldung entstehen fünf Einträge: 1. FB-Feed, 2. IG-Feed, 3. FB-Reel, 4. IG-Reel, 5. IG-Story (bei Quell-Video: FB-Feed, FB-Reel, IG-Reel, IG-Story). Die Zeitregeln bleiben (Feed und IG-Story `now`, beide Reels `scheduled` +3 Stunden).
- Die Videodatei `musik-<Zeit>-<n>-fbstory-text.mp4` (Video mit `--page fb`) wird weiter gebaut, dient aber nur noch dem Facebook-Reel und dessen Cover (`cover-<Zeit>-<n>-fb.jpg`); die Datei heißt aus Kompatibilitätsgründen unverändert so. Die Instagram-Story nutzt `musik-<Zeit>-<n>-story-text.mp4`.
- Wo in dieser Datei "Reel und Stories" oder "Facebook-Story" steht, entfällt der Facebook-Story-Teil. Im Bericht werden nur noch die tatsächlich angelegten Einträge genannt.
- Sicherung im Skript: `publisher/publish.py` überspringt JEDEN fälligen Eintrag mit `platform: "facebook"` und `type: "story"` (alle Jobs, auch Botola, Botola 2 und Vorschau) und setzt ihn auf `failed` mit "Facebook-Stories deaktiviert (Nutzerwunsch 13.11.2026)".

## Duell-Reel mit animierter Zeile (verbindlich, dauerhaft, Nutzerwunsch 01.12.2026; ersetzt für Facebook-Reel und Instagram-Reel das Video aus `mkn_template.py video`; Instagram-Story bleibt unverändert)
- Facebook-Reel und Instagram-Reel werden mit `reel_duell.py` gebaut (mit `/tmp/venv/bin/python`): `reel_duell.py --photo F --track MP3 --start N --out musik-<Zeit>-<n>-reel-text.mp4 --hook "<Hook>" --opinion "<Meinung>" --question "<Frage>"` (Ziel: Reichweite und neue Follower; 21 s, 9:16, 1080x1920). Facebook-Reel und Instagram-Reel dürfen dieselbe Datei nutzen (`...-fbstory-text.mp4` darf identisch sein).
- Inhalt je Meldung, nur Arabisch, aus den Fakten der Meldung: Hook (1 Satz, Zuspitzung ohne erfundene Fakten), 1 Meinung (eigene Wertung, klar als Meinung formuliert, keine Beleidigung, nichts Politisches), 1 sachliche Frage (Ja/Nein-Frage, die sich mit Ja oder Nein beantworten lässt).
- Abschluss mit deutlicher Animation: ab Sekunde 14,5 erscheint groß die Zeile "1 = نعم، 2 = لا" (Standard von `--cta`, nicht mehr nur "1" und "2"), mit Pop-Zoom beim Einblenden und anschließendem Puls bis zum Ende. Davor schieben sich ab Sekunde 9 eine grüne und eine rote Hälfte herein.
- Caption der Reels bleibt leer, Hashtag-Limit, Cover (Standbild bei Sekunde 16, zeigt die CTA-Zeile; Cover-Regel sonst unverändert: nie das erste Videobild) und alle Zeitregeln (+3 Stunden) bleiben.

## Duell-Reel mit Faktenabschnitten (verbindlich, dauerhaft, Nutzerwunsch 01.12.2026; ergänzt "Duell-Reel mit animierter Zeile")
Das Duell-Reel zeigt wieder die Informationen der Meldung wie vor der Duell-Änderung: `reel_duell.py` bekommt zusätzlich `--facts F.json` (`[["Satz", Sekunden], ...]`, 4 bis 6 arabische Sätze mit den Fakten des Facebook-Textes ohne Hashtags, je Abschnitt 1,5 s + 0,5 s x Wortzahl, mindestens 3,5 s). Reihenfolge: Hook, Faktenabschnitte, Meinung, Frage, CTA-Zeile "1 = نعم، 2 = لا". Meinung, Frage, Animation und CTA bleiben unverändert; alles ab der Meinung verschiebt sich um die Summe der Faktenabschnitte. Videolänge 21 s + Summe, höchstens 90 s; Startpunkt im Track höchstens Tracklänge minus Länge minus 8 s. Cover-Standbild bei der CTA-Zeile (Sekunde 16 + Summe der Faktenabschnitte; das Skript gibt sie aus). Rest (Caption leer, +3 Stunden, Hashtag-Limit) unverändert.

## Frage und CTA nur wenn sinnvoll (verbindlich, dauerhaft, Nutzerwunsch 01.12.2026; ergänzt "Duell-Reel mit animierter Zeile")
Die Ja/Nein-Frage mit der CTA-Zeile "1 = نعم، 2 = لا" kommt NICHT in jedes Reel. Nur wenn die Meldung wirklich eine Ja/Nein-Antwort hergibt (strittige Entscheidung, offenes Rückspiel, Trainer-/Transferfrage), wird `--question` gesetzt. Bei reinen Ergebnis- oder Fakt-Meldungen entfällt `--question` (dann keine Halbseiten, keine Frage, keine CTA-Zeile; Länge = Fakten + Meinung, mindestens 15 s, Cover bei Faktensumme + 6 s, das Skript gibt die Sekunde aus). Im Bericht je Meldung nennen, ob die Frage gesetzt wurde. Keine oberflächlichen Fragen: Meinung und Fakten müssen inhaltlich tragen.

## Wiederholung bei Blockierung (verbindlich, dauerhaft, Nutzerwunsch 01.12.2026; gilt für alle künftigen Läufe und Sitzungen dieser Routine)
Wird ein Schritt dieser Routine (Push nach `main` oder `video-out`, Start von `publish.yml`) von der Berechtigungsprüfung blockiert, denselben Schritt insgesamt bis zu 5-mal versuchen (erster Versuch plus 4 Wiederholungen), lange Befehlsketten dabei in Einzelschritte aufteilen (Commit und Push getrennt). Erst wenn alle 5 Versuche scheitern, per PushNotification melden und stoppen. Keine Umgehung der Prüfung über andere Werkzeuge.

## Firecrawl zuerst für Text und Bilder (verbindlich, dauerhaft, Nutzerwunsch 01.12.2026; gilt für alle künftigen Läufe und Sitzungen dieser Routine; ergänzt PROMPT.md Abschnitt 7 und Regel E)
- Zum Holen der Daten (Quellseiten der Quellenliste, Einzelartikel mit Text, Datum, Artikelfoto/`og:image`, Video-URL) wird ZUERST Firecrawl benutzt: ein Firecrawl-MCP-Werkzeug, falls vorhanden (per ToolSearch "firecrawl" suchen), sonst die API `POST https://api.firecrawl.dev/v1/scrape` per curl mit `{"url": "...", "formats": ["markdown", "html"]}` und Header `Authorization: Bearer $FIRECRAWL_API_KEY` (Schlüssel nur aus der Umgebungsvariable, nie ausgeben oder in Dateien/Logs schreiben). Bilder (Artikelfoto) aus den Firecrawl-Ergebnissen (`metadata.ogImage`, Bild-URLs im HTML) laden und wie bisher mit Pillow prüfen.
- Nur wenn Firecrawl nicht klappt (Werkzeug/Schlüssel fehlt, Fehler, leeres Ergebnis, Seite gesperrt), wird der bisherige Plan ausgeführt (WebFetch, WebSearch, curl).
- Regeln unverändert: 32-Stunden-Frist, Dublettenprüfung, keine sozialen Netzwerke abrufen, Obergrenze der Recherche-Abrufe. Im Bericht nennen, ob Firecrawl oder der Rückfall benutzt wurde.

## Firecrawl-Hinweis im Bericht (verbindlich, dauerhaft, Nutzerwunsch 01.12.2026; gilt für alle künftigen Läufe und Sitzungen dieser Routine; ergänzt "Firecrawl zuerst")
Jeder Bericht enthält einen Hinweis, ob die Daten (Text und Bilder) mit Firecrawl erfolgreich geholt wurden: "Firecrawl: erfolgreich", "Firecrawl: teilweise (Seiten/Fehler nennen, Rückfall auf WebFetch/WebSearch)" oder "Firecrawl: fehlgeschlagen (Grund, Rückfall benutzt)". Der Hinweis zählt zu den 3 bis 5 Berichtszeilen (am Zeilenende oder als eigene Zeile).

## Bis zu 5 Fotos in Reel und Story, Textdauer 0,5 s kürzer (verbindlich, dauerhaft, Nutzerwunsch 01.12.2026; gilt für alle künftigen Läufe)
- Feed (Facebook und Instagram): weiterhin nur EIN Bild.
- Reel (Facebook und Instagram) und Instagram-Story: bietet der Quellartikel mehr Bilder, werden 2 bis höchstens 5 Bilder geholt, die wirklich zu dieser Meldung gehören (gleiches Ereignis, Spiel oder Person; keine Archiv-, Werbe- oder Fremdbilder; Firecrawl-Ergebnis/HTML des Artikels, jedes Bild per curl und Pillow prüfen). Gibt es nur ein Bild, bleibt es beim Einzelbild. Die Bilder laufen als Slideshow mit 0,5 s Überblendung im Foto-Fenster: `/tmp/venv/bin/python slideshow.py --out slide.mp4 --dur <Videolänge> --win <Fensterhöhe> foto1 ... foto5` (Story `mkn_template.py video`: `--win 1100`), danach `--photo slide.mp4` an `mkn_template.py video` bzw. `reel_duell.py` (beide akzeptieren eine .mp4 als Foto). Das erste Bild ist das Feed-Foto; die Cover-Regel bleibt (Standbild laut Skript, nie das erste Bild leer).
- Textdauer je angezeigtem Block 0,5 s kürzer: Zeit je Abschnitt = 1,0 s + 0,5 s × Wortzahl, mindestens 2,5 s (statt 1,5 s + 0,5 s × Wortzahl, mindestens 3,0 s; bei Faktenabschnitten des Duell-Reels mindestens 3,0 s statt 3,5 s). Videolänge D = Summe der Abschnittszeiten + 0,5 s. Diese Regel ersetzt die Zeitangaben in "Lesezeit der Textabschnitte", "Textabschnitte 0,5 Sekunden länger" und "Duell-Reel mit Faktenabschnitten".

## Gelegentliche Meinung am Reel-Ende (verbindlich, dauerhaft, Nutzerwunsch 02.12.2026; gilt für alle künftigen Läufe)
Am Ende von Reels (Instagram-Reel und Facebook-Reel, gleicher Videotext) darf ab und zu ein kurzer letzter Textabschnitt mit der Meinung der Seite stehen (eine knappe, begründete Einschätzung zum Inhalt des Posts, neutral formuliert, nicht in der Ich-Form und ohne "meiner Meinung nach", höchstens ca. 12 Wörter, auf Arabisch; Nutzerwunsch 02.12.2026: neutral). Nicht in jedem Reel (Richtwert: etwa jedes dritte Reel), und nur wenn es zur Meldung passt und nicht billig oder reißerisch wirkt: keine Clickbait-Sprache, keine Übertreibung, keine erfundenen Fakten, keine politischen Aussagen, keine Beleidigungen; bei Gerüchten, Verletzungen oder Trauriges keine Meinung. Der Abschnitt ersetzt die Schlussfrage im Video nicht automatisch, kommt nach den Faktenabschnitten und zählt zur Videolänge. Hashtag-Limit, keine Quelle, keine URL bleiben. Feed-Texte bleiben unverändert.

## Karussell bei Feed-Beiträgen (verbindlich, dauerhaft, Nutzerwunsch 02.12.2026; gilt für alle künftigen Läufe und Sitzungen; ersetzt "Feed: weiterhin nur EIN Bild")
Facebook-Feed und Instagram-Feed werden als Karussell mit bis zu 5 Bildern angelegt, wenn der Quellartikel mehrere passende Bilder hat (gleiche Auswahlregeln wie bei Reel/Story: gleiches Ereignis, Spiel oder Person, keine Archiv-, Werbe- oder Fremdbilder, je Bild per curl und Pillow geprüft). Das erste Bild ist das Feed-Bild nach MKN-06-Vorlage (Schlagzeile), die weiteren Bilder liegen als Foto (Zuschnitt 4:5, 1080x1350, ohne Text) in `images/`. Eintragsfeld: `image_urls` (Liste, 2 bis 5 URLs) zusätzlich zu `image_url` (erstes Bild). Gibt es nur ein Bild, bleibt es beim Einzelbild. Voraussetzung: `publisher/publish.py` muss Karussells unterstützen (FB: unveröffentlichte Fotos plus `attached_media`; IG: Child-Container plus `media_type=CAROUSEL`); `publish.py` unterstützt `image_urls` seit 02.12.2026 (ungetestet im Live-Lauf: nach dem ersten Karussell das Log prüfen und Fehler melden).

## Gegen Doppelposts (verbindlich, dauerhaft, Nutzerwunsch 04.12.2026; ergänzt "Vollständige Dublettenprüfung")
Ursache der Doppelungen: (1) `publish.py` prüfte nur exakt gleichen Titel oder gleiche Quelle innerhalb von 24 Stunden, dieselbe Geschichte mit neuem Wortlaut kam durch (Beispiel Ibrahim Díaz: Vertragsverlängerung dreimal, Hakimi bei den CAF-Awards zweimal); (2) mehrere Läufe liefen im Abstand von 5 Minuten (z. B. 23:45 und 23:50) und sahen die Queue des anderen Laufs nicht.
- Parallellauf-Schutz: Unmittelbar vor dem Bauen UND unmittelbar vor dem Push von `queue.json` `git pull --rebase origin main` ausführen und die Dublettenprüfung gegen die frisch geholte Queue wiederholen. Enthält die Queue Einträge, die in den letzten 12 Stunden angelegt wurden (auch `now` und `scheduled`), gelten sie wie veröffentlichte.
- Dieselbe Geschichte zählt nur einmal, auch mit neuem Wortlaut: Vertragsverlängerung, Transfergerücht und dessen Bestätigung, Preisverleihung (eine Gala = höchstens ein Beitrag je ausgezeichneter Person/Kategorie, nicht zusätzlich "Hakimi gewinnt" und "Hakimi Ballon d'Or"), Spielvorschau und Spielbericht desselben Spiels nur, wenn das Ergebnis neu ist. Nur ein neues Ereignis (Ergebnis, Tor, offizielle neue Entscheidung) ist keine Dublette.
- Sicherung im Skript: `publisher/publish.py` setzt einen Eintrag auf `failed` ("Sehr ähnliche Meldung bereits veröffentlicht"), wenn ein gleich getypter Beitrag derselben Plattform der letzten 7 Tage einen sehr ähnlichen Titel hat (gewichtete Wortüberlappung ab 0,80; `AEHNLICH_SCHWELLE`). Bei Treffer im Bericht nennen, nicht umgehen.

## Doppelposts: Ursache und Fix (04.12.2026)
Hauptursache: Der Push von `queue.json` startet `publish.yml` (Trigger `push`), und der Routine-Schritt "Workflow per workflow_dispatch starten" startet es ein zweites Mal (dazu der Zeitplan). Der wartende zweite Lauf checkte den ALTEN Commit aus (`actions/checkout` nimmt standardmäßig den auslösenden Commit), sah die Einträge noch als `now` und postete sie erneut; sein Zurückschreiben scheiterte dann am Merge-Konflikt, daher fehlt der Doppelpost im Log. Fix: `publish.yml` checkt jetzt `ref: main` aus, `publish.py` fängt alle Fehler ab und sichert die Queue nach jedem Eintrag. Der manuelle Start nach dem Push ist nicht mehr nötig (der Push startet den Lauf selbst).

## Keine Reels mehr (verbindlich, dauerhaft, Nutzerwunsch 04.12.2026; gilt NUR für die Routinen "SAUDI__Fußball FB+Insta" und "Marokko__Fußball FB+Insta"; ersetzt für diese beiden alle Reel-Angaben in dieser Datei, PROMPT.md und CLAUDE.md; andere Jobs, z. B. der separate Reel-Job für den Marokko-Feed, sind nicht betroffen)
In diesen beiden Routinen werden KEINE Facebook-Reels und KEINE Instagram-Reels mehr gebaut (kein reel_duell.py, kein Reel-Video, kein Reel-Cover) und keine fb-reel-/ig-reel-Einträge angelegt. Pro Meldung entstehen drei Einträge: 1. FB-Feed, 2. IG-Feed, 3. IG-Story (bei Quell-Video: FB-Feed und IG-Story), alle status "now". Die Regel "+3 Stunden" und die Reel-Prüfung am Laufanfang entfallen. Auf Nutzerwunsch wurden am 04.12.2026 die vier noch nicht veröffentlichten Reel-Einträge 20261204-2147-1/2-fb/ig-reel aus der Queue entfernt (einmalige Ausnahme von "Einträge nie löschen").
