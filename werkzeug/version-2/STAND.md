# Version 2.0: Stand und nächste Schritte

Zweig `claude/version-2`. Live (Zweig `main`) ist noch die alte Fassung. Dieser Ordner fliegt vor dem Live-Schalten wieder raus.

## Fertig
- Neue Optik: Graphit, Weiß, eine Akzentfarbe (#336df0), Schrift Onest. Keine Glitzerschrift, nicht zu bunt.
- Start mit „Mein Binder“ ganz vorn, Gengar-Jagd, Weitersammeln, Seltenheiten, alle Sets.
- Große Karte: wischen, nach unten ziehen legt sie zurück ins Fach, halten neigt sie. Immer auch per Knopf.
- Je Karte freiwillig: woher, seit wann, Wert. Drittes Feld im Bestand: `[Anzahl, Zeit, {h,d,w in Cent}]`.
- Eine Auswahlzeile überall, Rest im Fenster „Filter“. Umschalter Blättern/Scrollen, Griff am Rand für große Sprünge.
- Suche gilt in der offenen Ansicht, auf der Startseite überall. „208/S-P“ geht.
- Zurück und „Vor ›“ mit gemerkter Scrollhöhe.
- „von Lukas für Klausi“ steht nur noch klein unten im Fenster „Geräte“.
- Scanner sucht in allen Sprachen zugleich (Rechenkern in WebAssembly). Gemessen: 357 von 360 Testaufnahmen richtiges Motiv, rund 30 ms je Bild. Anlass: Pikachu 208/S-P wurde nur mit eingestellter Sprache Japanisch erkannt.
- App liest Tagespreise aus dem Zweig `preise` (`preise.json`), Knopf „Preise aktualisieren“ im Binder. Reserve: Einzelabfrage bei TCGdex.
- `Abgleich.gs` hat eine fünfte Spalte für Herkunft, Datum, Wert.

## Offen, in dieser Reihenfolge
1. PC: Pfeiltaste und Ziehen mit der Maus wechseln in der großen Karte nicht richtig (2 Fehler in `test.js pc`). Alle anderen Tests laufen fehlerfrei.
2. Ungetestet seit dem Umbau: Scanner-Fenster (`scan-e2e.js`), Geräte-Abgleich mit der fünften Spalte (`synctest.js`), Wischen auf dem echten Handy.
3. Sets nach Jahr: Jahresleiste, die beim Scrollen mitläuft, umschaltbar auf Reihe. Kacheln mit großem Original-Logo in der Mitte. Logos fehlen vor allem bei Japanisch (16 von 301 da), Koreanisch, Chinesisch, Taiwan (keine). Nur echte Logos nehmen, nie nachbauen. 9 japanische Sets ohne Jahr. Das Datum 2024-01-01 bei chinesischen Promo-Packs sieht nach Platzhalter aus, prüfen.
4. Tägliche Preise: Zuordnung Cardmarket-Nummer zu Karte (`abgleich/preis0.py` deckt 19.466 deutsche, 20.637 englische, 10.796 japanische Karten ab), dazu `.github/workflows/preise.yml`, das einmal am Tag den Zweig `preise` neu schreibt. Ob sich Workflow-Dateien von hier hochladen lassen, ist noch nicht ausprobiert. Zeitpläne in öffentlichen Repos schalten sich nach 60 Tagen ohne Aktivität ab, also vorbeugen.
5. Fehlende Karten, Maßstab ist die Cardmarket-Liste (76.641 Einzelkarten, 798 Ausgaben):
   - 460 japanische Karten fehlen, vor allem Rainbow und Gold (HR/UR) aus Sonne & Mond und Schwert & Schild (`abgleich/miss.json`). Für 80 gibt es Bilder bei Limitless, für 99 koreanische Bilder, für den Rest englische Entsprechungen suchen und als Ersatzbild kennzeichnen.
   - Promos: S-P 60–67, 165, 277, 303–309, 323, 329–336; SV-P 147, 154; M-P 52, 77–84; SM-P 400, 401. S-P 134, 194–207, 222, 233 sind laut Bulbapedia nie erschienen.
   - Dieselben Rainbow- und Goldkarten fehlen auch bei Koreanisch und Taiwan.
   - Ganze Ausgaben: WM-Decks, Play! Prize Packs, chinesische Starterdecks und Geschenkboxen, Indonesisch/Thai (Idee: eigener Punkt „Weitere“ bei den Sprachen). Bilder über gleiche `idMetacard` anderer Ausgaben, als Beispielbild gekennzeichnet.
   - Nicht übernehmen: Code-Karten. Muster-Varianten (Poké Ball, Meisterball) stehen bei Cardmarket ohne Unterscheidung, deshalb nicht raten.
   - Danach Gengar-Liste und Fingerabdrücke neu bauen und mit `ev3.js` nachmessen.
6. README anpassen, alles testen, Lukas zeigen, dann live schalten und prüfen.

## Noch zu sagen, wenn es live geht
- Einmalige Einrichtung des Abgleichs (Schritte stehen in `werkzeug/Abgleich.gs` und README).
- Für Koreanisch, Chinesisch und Taiwan gibt es bisher keine Preise.
- Vermarkten geht so nicht: Kartenbilder, Logos und Namen gehören The Pokémon Company und anderen.

## Quellen
- Cardmarket: `https://downloads.s3.cardmarket.com/productCatalog/productList/products_singles_6.json` und `.../priceGuide/price_guide_6.json` (einmal täglich neu, Zugriff ist freigeschaltet).
- Kartendatenbank: `https://github.com/tcgdex/cards-database` (Dateien enthalten Cardmarket-Nummern).
- Die Skripte hier erwarten ihre Daten in einem Arbeitsordner, Pfade oben in der Datei anpassen.
