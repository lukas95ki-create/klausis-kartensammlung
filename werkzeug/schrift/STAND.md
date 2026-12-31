# Spracherkennung im Scanner: Zwischenstand, noch nicht live

Ziel: Bei gleichem Motiv entscheidet allein die Schrift auf der Karte über die Sprache, die Auswahl im Scanner fällt weg.

- Fertig: Rechenweg in `scan.js` (`schriftbild`, `lies`, `sprich`), Ablauf mit mehreren Bildern und Warten auf die passende Liste, Sprachauswahl entfernt, Mess-Skripte. JavaScript und PyTorch rechnen gleich.
- Noch zu schwach: das Netz `netz1.pt` (35 Minuten gelernt). Testkarten je 150, Sprache vorn richtig: de 121, en 120, ja 122, ko 125, zh 143, tw 52. Ohne Netz: 137, 93, 144, 150, 136, 116. So nicht live schalten.
- Kein Fehler im Ausschnitt: die Karte liegt gerade und scharf im Bild (`dump.js`). Das Netz neigt aber stark zu Chinesisch, achtet also wohl auf Schärfe und Bildquelle statt auf Buchstaben.
- Nächste Schritte: das Artwork weglassen (nur Namenszeile und untere Hälfte), viel länger lernen, mit AMX/bf16 rechnen (die CPU kann es), Testbilder wie in `mk2.py` auch zum Lernen, Bildquellen mischen. Danach `ev4.js` für alle sechs Sprachen und `e2e.js` im Browser.
- Lernbilder neu holen: `node laden.js 2000`, dann `python wm.py`.
