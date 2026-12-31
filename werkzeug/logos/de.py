import subprocess
L=[l.split()[0] for l in open('pl.txt')]
M={'de':{'me06':'Delta-Herrschaft-Logo.png','30th':'30-Jahre-30th-Celebration-Logo-J','me05':'Dunkelnacht-Logo','mep':'MEP-Mega','sv10.5b':'Schwarze-Blitze-Logo','sv10.5w':'Purpur-Weisse-Flammen-Logo','sm12':'Welten_Im_Wandel_Sonne-Mond_Logo.png','sm11':'Bund-der-G','sm10':'Kraefte-im','sm9':'Teams-sind','sm8':'Echo-des','sm7':'Sturm-am-F','sm6':'Grauen-der','sm5':'Ultra-Prisma','sm3':'Nacht-in-F','xy12':'XY-Evolution','xy11':'Dampfkessel','xy10':'Schicksalss','g1':'Generationen_L','xy9':'TURBOfieber','xy8':'TURBOstart','xy7':'Ewiger-A','xy6':'Drachenleuchten','xy5':'Protoschock','xy4':'Phantomk','xy2':'Flammenmeer','neo4':'Neo-Destiny','neo3':'Neo-Revelation','neo2':'Neo-Entd','neo1':'Neo_Genesis','base5':'TCG_Team_Rocket','base3':'Pokemon-Fossil-Logo','base2':'Jungle-Dsch','bw11':'Legendary-Treas','bw10':'Plasma-Blaster','bw9':'Plasma-Frost','bw8':'Plasma-Sturm','bw7':'Ueberschr','bw6':'Hoheit_der','bw5':'Erforscher','bw4':'Kommende','bw3':'Koenigliche','bw1':'Basis-Set-Logo','col1':'Ruf-der-L','hgss4':'HS-Triumph','hgss3':'HS-Uners','hgss2':'HS-Entf','hgss1':'Heartgold-Soulsilver-Logo-Set','dp7':'Sturmtief','ex16':'Power-Keepers','ex14':'Crystal-G','ex13':'EX-Holon','ex12':'Legend-Maker','ex11':'Delta-Species','ex10':'EX-Verborgene','ex8':'EX-Deoxys','ex3':'EX_Drache','ex1':'EX-Rubin','ecard3':'Skyridge','ecard2':'Aquapolis','ecard1':'Expedition-Logo'},
'zh':{'CBB1C':'Card-Gem-Pack-VOL.1','CBB2C':'CBB2C-Gem','CBB3C':'CBB3C-Card','CBB4C':'CBB4C-Card','CBB5C':'CBB5C-Card','CBB6C':'CCB6C','CBB7C':'Gem-Pack-Vol-7','CSV3C':'CSV3C-Fear','151C':'Collect-151-Logo'}}
J=[]
for l in M:
    for k,p in M[l].items():
        c=[u for u in L if p in u]
        if len(c)!=1: print(l,k,p,len(c))
        if c: J.append((l,k,c[0]))
if __name__=='__main__':
    open('dld.txt','w').write(''.join(f'{l}_{k} {u}\n' for l,k,u in J)); print(len(J))
