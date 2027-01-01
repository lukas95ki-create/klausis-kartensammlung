# Klausis Kartensammlung

Web-App zum Abhaken von Pokémon-Karten in sieben Listen (Deutsch, Englisch, Japanisch, Koreanisch, Chinesisch, Taiwan, Weitere). Installierbar auf Handy und PC.

- `index.html`: die ganze App
- `katalog/<sprache>.js`: Kartenlisten, eine Karte ist `[Nr, Name, Bild, Originalname, Ersatzbild-Sprache, Variante, Zweitbild, feste ID]`. Bildkennung `bsp` heißt Beispielbild: gleiches Motiv aus einer anderen Ausgabe
- `katalog/logos.js`, `logos/`: Original-Set-Logos, für Japanisch und Koreanisch die Original-Packungen von den offiziellen Pokémon-Seiten (`logos/packung/`, erzeugt mit `werkzeug/logos/`). Sets ohne auffindbares Logo zeigen nur ihre schönste Karte, nichts wird nachgebaut
- `scan.js`, `scan/`: Kartenscanner und Fingerabdrücke aller Kartenbilder. Läuft ganz auf dem Gerät, Fotos werden nicht hochgeladen
- `selten/`: Seltenheit je Karte. Deutsch und Englisch aus pokemon-tcg-data und TCGdex, bei asiatischen Karten Lücken über gleiche Motive gefüllt, sonst ohne Angabe. Erzeugt mit `werkzeug/seltenheit/` (Quellen als `p/` und `t/` entpackt danebenlegen)
- `werkzeug/`: erzeugt `scan/` neu, holt Preise, prüft die App. Die Skripte in `cardmarket/`, `seltenheit/` und `test/` erwarten ihre Daten in einem Arbeitsordner, Pfade oben in der Datei anpassen
- `text.woff2`: Schrift Onest (SIL Open Font License)
- `sw.js`, `manifest.webmanifest`: Installation und Offline-Start

Der Bestand liegt im Browser des Nutzers und, wenn eingeschaltet, in einer privaten Google-Tabelle (`localStorage`, Schlüssel `klausi_sammlung_v1`, Einträge `sprache|set|karte` → `[Anzahl, Zeit, {h: Herkunft, d: Datum, w: eigener Wert in Cent}]`).
Set-IDs und Kartennummern deshalb nie umbenennen, sonst gehen Häkchen verloren.

## Tagespreise

`.github/workflows/preise.yml` lädt jeden Morgen die offizielle Preisliste von Cardmarket und legt sie als `preise.json` im Zweig `preise` ab, die App liest sie von dort. Von Hand: Actions > Cardmarket-Preise > Run workflow.

`werkzeug/preise/zuordnung.json` sagt, welche Karte welches Cardmarket-Produkt ist. Karten mit fester ID `cm123` tragen die Nummer schon in sich. Karten ohne sichere Zuordnung bekommen keinen Preis, geraten wird nicht. Für Koreanisch gibt es bei Cardmarket keine Preise, für Taiwan und einen Teil der chinesischen Karten kaum welche.

## Vollständigkeit

Maßstab ist die Produktliste von Cardmarket. Ausgaben, die vorher fehlten, haben Set-IDs `cm<Ausgabe>` und stehen mit Nummern und Daten aus Bulbapedia im Katalog (`werkzeug/cardmarket/`). Sonderdrucke einer schon vorhandenen Karte (gestempelt, andere Folie) sammeln sich je Reihe in `cm0…`. Nicht enthalten: Code-Karten.

## Neue Karten scannbar machen

Nach jeder Änderung am Katalog, sonst kennt der Scanner die neuen Karten nicht (Karten mit Beispielbild bleiben außen vor, ihr Motiv ist schon da):

    npm i --no-save sharp && pip install numpy scipy opencv-python-headless
    node werkzeug/1-bilder.js /tmp/bilder
    python3 werkzeug/2-abdruecke.py /tmp/bilder

Für ein paar neue Karten genügt statt des letzten Befehls `python3 werkzeug/3-nachtragen.py /tmp/bilder`, das geht in Sekunden.

Bei gleichem Motiv entscheidet die Schrift auf der Karte über die Sprache: ein kleines Faltungsnetz (`scan/schrift.bin`, 190 KB) liest Namenszeile und Textteil, das Artwork bleibt außen vor. Es läuft auf dem Gerät wie der Rest. Neue Karten brauchen kein neues Lernen. Falls doch (`werkzeug/schrift/`, Stand und Messwerte in `STAND.md`, braucht PyTorch): `laden2.js` holt Lernbilder, `wz.py` und `vor.py` rechnen das Wasserzeichen der koreanischen Bilder heraus, `train2.py` lernt, `export2.py` schreibt die Gewichte. `mk3.py` und `ev5.js` messen mit Karten, die nicht zum Lernen dienten, `e2e.js` und `foto.js` prüfen Kamera und Galerie im Browser.

Schwellen in `scan.js`: `LIVE` für die automatische Erkennung, `SURE` für „Erkannt“ statt „Unsicher“, `TWIN` für Karten mit gleichem Motiv.

## Handy und PC abgleichen

Eine private Google-Tabelle hält den gemeinsamen Stand. Schlüssel und Link stehen nur dort, nie in diesem Repo.

1. Neue Google-Tabelle anlegen, Erweiterungen > Apps Script, Inhalt von `werkzeug/Abgleich.gs` einfügen, speichern
2. Funktion `einrichten` ausführen und den Zugriff erlauben
3. Bereitstellen > Neue Bereitstellung > Web-App, ausführen als „Ich“, Zugriff „Jeder“. Die URL kopieren
4. In der Tabelle im Blatt „Einrichtung“ die URL in B1 einfügen. In B2 steht dann der Link für die Geräte

Je Karte gilt die neueste Änderung. Gesendet werden nur Änderungen, offline Geändertes wird nachgeholt.
