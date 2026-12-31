import json,sys,re,collections as C; sys.path[:0]=['/home/user/klausis-kartensammlung/werkzeug/cardmarket']
from kat import *
alt={l:set(v) for l,v in json.load(open('/tmp/claude-0/s/866578010529/scratchpad/gap/keys_vorher.json')).items()}
for l in LANGS:
    K=katalog(l); S=selten(l); k=[f"{s['id']}|{fest(c)}" for s in K for c in s['c']]; ids=[s['id'] for s in K]
    r={f"{s}|{n}" for s,x in S.items() for v in x.values() for n in v.split(',') if n}
    print(l,'Sets',len(K),'Karten',len(k),'verloren',len(alt.get(l,set())-set(k)),'doppelt',len(k)-len(set(k)),[x for x,n in C.Counter(k).items() if n>1][:3],'Set doppelt',len(ids)-len(set(ids)),'Seltenheit ohne Karte',len(r-set(k)),list(r-set(k))[:3],'ohne Bild',sum(1 for s in K for c in s['c'] if not c[2]),'Reihen',set(s['s'] for s in K)-set("Mega-Entwicklung|Karmesin & Purpur|Gem Packs|Collect 151|Schwert & Schild|Sonne & Mond|XY|Schwarz & Weiß|HeartGold & SoulSilver|Platin|Diamant & Perl|EX-Reihe|E-Karten (2001–2003)|Klassik (1996–2002)|Promos & Boxen".split('|')))
