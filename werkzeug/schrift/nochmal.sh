cd /tmp/claude-0/s/866578010529/scratchpad/spr; export NODE_PATH=$(npm root -g)
# dieselbe Karte bleibt nach dem Eintragen im Bild: das Fenster darf nicht wieder aufgehen
run(){ WARTE=20000 timeout 45 node e2e.js $1 $3 $2 417 2>&1 | grep -o "offen: .*\|ERR.*\|nichts.*" | sed "s/^/$1 $2 /"; }
run $1 $2 $3
