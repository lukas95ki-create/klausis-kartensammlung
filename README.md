# Klausis Kartensammlung

Web-App zum Abhaken von Pokémon-Karten in sechs Sprachlisten. Installierbar auf Handy und PC.

- `index.html`: die ganze App
- `katalog/<sprache>.js`: Kartenlisten, eine Karte ist `[Nr, Name, Bild, Originalname, Ersatzbild-Sprache, Variante, Zweitbild, feste ID]`
- `katalog/logos.js`, `logos/`: Original-Set-Logos. Sets ohne auffindbares Logo zeigen drei echte Karten
- `scan.js`, `scan/`: Kartenscanner und Fingerabdrücke aller Kartenbilder. Läuft ganz auf dem Gerät, Fotos werden nicht hochgeladen
- `werkzeug/`: erzeugt `scan/` neu
- `titel.woff2`: Schrift Lilita One (SIL Open Font License)
- `sw.js`, `manifest.webmanifest`: Installation und Offline-Start

Der Bestand liegt nur im Browser des Nutzers (`localStorage`, Schlüssel `klausi_sammlung_v1`, Einträge `sprache|set|karte`).
Set-IDs und Kartennummern deshalb nie umbenennen, sonst gehen Häkchen verloren.

## Neue Karten scannbar machen

Nach jeder Änderung am Katalog, sonst kennt der Scanner die neuen Karten nicht:

    npm i --no-save sharp && pip install numpy scipy opencv-python-headless
    node werkzeug/1-bilder.js /tmp/bilder
    python3 werkzeug/2-abdruecke.py /tmp/bilder

Schwellen in `scan.js`: `LIVE` für die automatische Erkennung, `SURE` für „Erkannt“ statt „Unsicher“, `TWIN` für Karten mit gleichem Motiv.
