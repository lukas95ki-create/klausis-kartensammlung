# Klausis Kartensammlung

Web-App zum Abhaken von Pokémon-Karten in sechs Sprachlisten. Installierbar auf Handy und PC.

- `index.html`: die ganze App
- `katalog/<sprache>.js`: Kartenlisten, eine Karte ist `[Nr, Name, Bild, Originalname, Ersatzbild-Sprache, Variante, Zweitbild, feste ID]`
- `sw.js`, `manifest.webmanifest`: Installation und Offline-Start

Der Bestand liegt nur im Browser des Nutzers (`localStorage`, Schlüssel `klausi_sammlung_v1`, Einträge `sprache|set|karte`).
Set-IDs und Kartennummern deshalb nie umbenennen, sonst gehen Häkchen verloren.
