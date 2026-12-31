# Klausis Kartensammlung

Web-App zum Abhaken von Pokémon-Karten in sechs Sprachlisten. Installierbar auf Handy und PC.

- `index.html`: die ganze App
- `katalog/<sprache>.js`: Kartenlisten, eine Karte ist `[Nr, Name, Bild, Originalname, Ersatzbild-Sprache, Variante, Zweitbild, feste ID]`
- `katalog/logos.js`, `logos/`: Original-Set-Logos. Sets ohne auffindbares Logo zeigen drei echte Karten
- `scan.js`, `scan/`: Kartenscanner und Fingerabdrücke aller Kartenbilder. Läuft ganz auf dem Gerät, Fotos werden nicht hochgeladen
- `selten/`: Seltenheit je Karte. Deutsch und Englisch aus pokemon-tcg-data und TCGdex, bei asiatischen Karten Lücken über gleiche Motive gefüllt, sonst ohne Angabe. Erzeugt mit `werkzeug/seltenheit/` (Quellen als `p/` und `t/` entpackt danebenlegen)
- `werkzeug/`: erzeugt `scan/` neu
- `titel.woff2`: Schrift Lilita One (SIL Open Font License)
- `sw.js`, `manifest.webmanifest`: Installation und Offline-Start

Der Bestand liegt im Browser des Nutzers und, wenn eingeschaltet, in einer privaten Google-Tabelle (`localStorage`, Schlüssel `klausi_sammlung_v1`, Einträge `sprache|set|karte`).
Set-IDs und Kartennummern deshalb nie umbenennen, sonst gehen Häkchen verloren.

## Neue Karten scannbar machen

Nach jeder Änderung am Katalog, sonst kennt der Scanner die neuen Karten nicht:

    npm i --no-save sharp && pip install numpy scipy opencv-python-headless
    node werkzeug/1-bilder.js /tmp/bilder
    python3 werkzeug/2-abdruecke.py /tmp/bilder

Schwellen in `scan.js`: `LIVE` für die automatische Erkennung, `SURE` für „Erkannt“ statt „Unsicher“, `TWIN` für Karten mit gleichem Motiv.

## Handy und PC abgleichen

Eine private Google-Tabelle hält den gemeinsamen Stand. Schlüssel und Link stehen nur dort, nie in diesem Repo.

1. Neue Google-Tabelle anlegen, Erweiterungen > Apps Script, Inhalt von `werkzeug/Abgleich.gs` einfügen, speichern
2. Funktion `einrichten` ausführen und den Zugriff erlauben
3. Bereitstellen > Neue Bereitstellung > Web-App, ausführen als „Ich“, Zugriff „Jeder“. Die URL kopieren
4. In der Tabelle im Blatt „Einrichtung“ die URL in B1 einfügen. In B2 steht dann der Link für die Geräte

Je Karte gilt die neueste Änderung. Gesendet werden nur Änderungen, offline Geändertes wird nachgeholt.
