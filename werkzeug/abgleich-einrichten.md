# Abgleich einrichten: Anleitung für Claude mit Zugriff auf Chrome

Ziel: Eine Google-Tabelle, über die Klausis Kartensammlung Handy und Laptop abgleicht. Am Ende muss nur noch ein Link an Klausi geschickt werden. Antworte auf Deutsch, kurz und ohne Fachwörter. Arbeite in einem eigenen neuen Tab.

1. https://sheets.new öffnen, Tabelle „Klausis Kartensammlung Abgleich“ nennen. Bei mehreren Google-Konten das nehmen, das sich von selbst öffnet, und am Ende sagen, welches es war.
2. Erweiterungen > Apps Script: In diesem neuen Projekt den Inhalt von Code.gs komplett ersetzen durch den Text von https://raw.githubusercontent.com/lukas95ki-create/klausis-kartensammlung/main/werkzeug/Abgleich.gs und speichern. Prüfen, dass er vollständig und unverändert drin ist.
3. Funktion `einrichten` ausführen. Google fragt dann nach einer Erlaubnis, sie gilt nur für diese eine Tabelle. Diese Erlaubnis nicht selbst erteilen, sondern den Nutzer bitten: Konto wählen, bei „Google hat diese App nicht überprüft“ auf „Erweitert“ und „Weiter zu …“, dann „Zulassen“. Passwörter und Codes gibt nur der Nutzer ein. Danach prüfen, dass es die Blätter „Bestand“ und „Einrichtung“ gibt.
4. Bereitstellen > Neue Bereitstellung > Web-App. Ausführen als: Ich. Zugriff: Jeder (nicht „Jeder mit Google-Konto“). Vor dem letzten Klick kurz bestätigen lassen. Die Adresse kopieren, sie endet auf `/exec`.
5. Die Adresse im Blatt „Einrichtung“ in B1 einfügen. In B2 steht dann der Link für Klausi.
6. Prüfen, ohne etwas zu verändern: Die `/exec`-Adresse aufrufen, es muss `"ok":true` kommen. Den Link aus B2 nicht im Browser des Nutzers öffnen, sonst landen dessen eigene Karten in Klausis Sammlung.

Grenzen: Die Tabelle nicht freigeben. Keine anderen Dateien, Tabs, Konten oder Einstellungen anfassen, nichts löschen, niemandem etwas schicken. Der Link ist geheim: nur im Chat zeigen, nirgends speichern, auch nicht in diesem öffentlichen Projekt. Hängt ein Schritt, kurz sagen woran, statt Umwege zu bauen.

Zum Schluss den Link aus B2 zum Kopieren zeigen, dazu diesen Text für Klausi: „Öffne diesen Link einmal am Handy und einmal am Laptop, danach gleicht sich deine Sammlung von selbst ab. Bitte nicht weitergeben.“
