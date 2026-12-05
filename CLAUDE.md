# Arbeitsweise
- Beantworte zuerst genau die gestellte Frage in ein bis zwei Sätzen. Danach nur, was dafür nötig ist.
- Keine Zusatzaktionen (Dateien erstellen, committen, pushen) ohne ausdrückliche Aufforderung.
- Wenn der Nutzer ein Ergebnis verlangt (z. B. einen vollständigen Text), gib das Ergebnis direkt im Chat aus, nicht Teile davon oder einen Umweg.
- Wenn eine Antwort daneben lag und der Nutzer "falsch beantwortet" schreibt: Frage in einem Satz wiederholen und nur sie beantworten.

- Hashtag-Limit (Nutzerwunsch): Facebook (Feed, Reel, Story) höchstens 3 Hashtags, Instagram (Feed, Reel, Story) höchstens 5 Hashtags, pro Beitrag insgesamt, auch im Video eingeblendete.

- Fragen zuerst schriftlich beantworten (Nutzerwunsch, dauerhaft, jede Session): Stellt der Nutzer nur eine Frage ("kannst du", "geht das", "welche Quelle" usw.), gib IMMER nur eine schriftliche Antwort und ändere, baue, committe oder veröffentliche nichts, bis der Nutzer es ausdrücklich verlangt.

- Beitragsumfang pro Meldung (Nutzerwunsch, dauerhaft, ab 26.10.2026; Instagram-Feed entfällt dauerhaft seit 27.10.2026): je 1x Facebook-Feed (höchstens 3 Hashtags), Instagram-Reel (höchstens 5), Instagram-Story (Text im Video, Begleittext leer).

- Keine Facebook-Stories (Nutzerwunsch, dauerhaft, ab 13.11.2026): Facebook-Stories werden nicht mehr erstellt und nicht gepostet; Beitragsumfang pro Meldung laut CLAUDE-Routine.md.

- Keine Facebook-Stories (Nutzerwunsch, dauerhaft, ab 13.11.2026, alle Jobs und Sitzungen): weder erstellen noch in die Queue legen noch posten. `publisher/publish.py` blockiert sie zusätzlich.

- Keine Reels mehr (Nutzerwunsch, dauerhaft, ab 04.12.2026, NUR für die Routinen "SAUDI__Fußball FB+Insta" und "Marokko__Fußball FB+Insta"; alle anderen Jobs, z. B. der Reel-Job für den Marokko-Feed, dürfen weiter Reels erstellen und posten): in diesen beiden Routinen weder Facebook-Reels noch Instagram-Reels erstellen, in die Queue legen oder posten. Beitragsumfang pro Meldung: Facebook-Feed, Instagram-Feed, Instagram-Story. Ersetzt alle Reel-Angaben in CLAUDE-Routine.md und PROMPT.md.

- Reel-Job Marokko-Feed: Video-Einträge überspringen (Nutzerwunsch, dauerhaft, ab 05.12.2026): Reels werden nur aus Nachrichten-Feeds mit Text und Bild(ern) gebaut. Hat der nächste "-fb-feed"-Eintrag kein image_url (z. B. type video), ihn überspringen, den nächsten Bild-Feed nehmen und letzter_feed_id auf diesen setzen. Das gilt nicht als Fehler.

- Reel-Job Marokko-Feed: Sammel-Reel (Nutzerwunsch, dauerhaft, ab 05.12.2026, ersetzt "kleinste id nehmen" in der Routine-Anweisung): Jeder Lauf nimmt ALLE "-fb-feed"-Einträge mit Bild, die noch in keinem veröffentlichten Reel stecken (weder per quelle_url noch in "feed_ids" eines Reel-Eintrags mit status published), sortiert sie für die Reel-Reihenfolge (wichtigste zuerst, per --top), baut EIN Reel (make_reel.py mit mehrfachem --id, je Meldung ein --tag) und legt es mit status "now" in die Queue, damit es veröffentlicht wird. Queue-Einträge "<Datum>-sammel-<HHMM>-fb-reel"/"-ig-reel", caption leer, Feld "feed_ids" mit allen enthaltenen Feed-IDs. titel jedes Mal unterschiedlich aus den Schlagzeilen bilden (nicht "أخبار الكرة المغربية ليوم ..."), sonst blockiert die Ähnlichkeitssperre in publish.py. letzter_feed_id auf die größte verarbeitete id setzen.

- Reel-Job Marokko-Feed: Sprechtext Pflicht (Nutzerwunsch, dauerhaft, ab 05.12.2026): Vor jedem Reel eine sprechtext.json schreiben und mit --speech übergeben: je Meldung ("<Feed-ID>") Titel + erster Absatz mit VOLLEN Vokalzeichen, alle Zahlen/Daten/Ergebnisse als Wörter ({13|الثَّالِثَةَ عَشْرَةَ}), Namen von Spielern, Vereinen und Orten eindeutig vokalisiert; bei Sammel-Reels zusätzlich "hook:<Feed-ID>" (Stichworte) für die beiden Top-Meldungen. Ohne Sprechtext kein Reel bauen (make_reel.py meldet sonst "kein Sprechtext mit Vokalzeichen").
