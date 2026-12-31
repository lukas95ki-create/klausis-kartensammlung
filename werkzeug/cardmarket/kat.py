# Gemeinsames: Katalog, Seltenheiten und Logos lesen und schreiben
import json,re,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
LANGS=['de','en','ja','ko','zh','tw','xx']
def katalog(l):
    t=open(R+f'katalog/{l}.js',encoding='utf8').read(); i=t.index(f'KATALOG.{l}=')+len(f'KATALOG.{l}='); return json.loads(t[i:].strip().rstrip(';'))
def selten(l):
    p=R+f'selten/{l}.js'
    if not os.path.exists(p): return {}
    t=open(p,encoding='utf8').read(); i=t.index(f'SELTEN.{l}=')+len(f'SELTEN.{l}='); return json.loads(t[i:].strip().rstrip(';'))
J=lambda x: json.dumps(x,ensure_ascii=False,separators=(',',':'))
def schreib(l,K,S):
    open(R+f'katalog/{l}.js','w',encoding='utf8').write(f'window.KATALOG=window.KATALOG||{{}};KATALOG.{l}=[\n'+',\n'.join(J(s) for s in K)+'\n];\n')
    open(R+f'selten/{l}.js','w',encoding='utf8').write(f'window.SELTEN=window.SELTEN||{{}};SELTEN.{l}={J(S)};\n')
nn=lambda x: re.sub(r'^([A-Za-z]*)0*(?=\d)',r'\1',str(x)).lower()
low=lambda x: re.sub(r'[\W_]+','',x.lower().replace('é','e').replace('♀','f').replace('♂','m'))
fest=lambda c: str(c[7]) if len(c)>7 and c[7] else str(c[0])
