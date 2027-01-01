# Spracherkennung im Scanner

Bei gleichem Motiv entscheidet allein die Schrift auf der Karte über die Sprache. Gemessen am 01.01.2027 mit Karten, die nicht zum Lernen dienten, je ein nachgestelltes Kamerabild:

| Sprache | Karten | ohne Schrift richtig | mit Schrift richtig |
|---|---|---|---|
| de | 146 | 128 | 144 |
| en | 144 | 90 | 142 |
| ja | 148 | 136 | 148 |
| ko (ohne Wasserzeichen) | 149 | 67 | 148 |
| zh | 148 | 134 | 147 |
| tw | 150 | 120 | 142 |

War das Netz zu mindestens 97 % sicher, lag es nie falsch. Im Livebild zählen bis zu fünf Bilder zusammen.

- Gelernt: 20 Minuten, dann 30 Minuten weiter mit mehr Deutsch, Englisch, Chinesisch und Taiwan (`train2.py 20 n2.pt`, `train2.py 30 n3.pt n2.pt`), 27.000 Bilder.
- Am ersten Versuch lag falsch: ganzes Kartenbild statt nur Text, zu wenig Unschärfe beim Lernen, Wasserzeichen der koreanischen Bilder. Das Netz hatte sich die Bildquelle gemerkt.
- Karten ohne eigenes Originalbild haben keinen Fingerabdruck. Findet der Scanner das Motiv in einer anderen Sprache, leiht `leihen()` in `scan.js` die passende Karte über das Beispielbild oder den Namen (dann „Unsicher“).
- Offen: gleiche Motive innerhalb einer Sprache (Nachdrucke) unterscheidet der Scanner nicht, er weist nur darauf hin.
