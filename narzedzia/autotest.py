#!/usr/bin/env python3
"""Automatyczny test całego spolszczenia: wszystkie teksty gry naraz, bez uruchamiania gry.

Najpierw zbuduj plik (sunhaven.py buduj), potem:
  python narzedzia/autotest.py REPO FOLDER_GRY [local/stan.json]

Z plikiem stanu kolejny przebieg pokazuje tylko nowe problemy i liczbę naprawionych.
Wynik i plik stanu zawierają fragmenty oryginału, więc nie dodawaj ich do repozytorium.
Wyniki to podejrzenia do sprawdzenia, a nie pewne błędy.
"""
import sys,re,json,collections,difflib
from pathlib import Path
REPO,GRA=Path(sys.argv[1]),Path(sys.argv[2]); STAN=Path(sys.argv[3]) if len(sys.argv)>3 else None
sys.path.insert(0,str(REPO/'narzedzia')); import sunhaven as s
g0=GRA/s.PACZKI
en=s.teksty(s.wczytaj_paczke(g0/s.PLIK_EN)); pl=s.teksty(s.wczytaj_paczke(REPO/'dist'/s.PLIK_PL)); tl,_=s.wczytaj_tlumaczenie()
W=collections.defaultdict(dict)   # kategoria -> klucz -> opis
TAG=re.compile(r'<[^>]*>'); czysty=lambda x:TAG.sub('',x).replace('[]',' ')
STOP=set('the and you your this that with for are was have from what they their will not but his her can would there about been our who how when which'.split())
M2=re.compile(r'\b(?!jesteś)\w+(?:łeś|łbyś)\b|\b(?:powinieneś|musiałbyś)\b',re.I)
M1=re.compile(r'\b\w{2,}(?:łem|łbym)\b|\bpowinienem\b',re.I)
NIE1={'całem','przykładem','małem','ciałem','dziełem','kołem','stołem','czołem','aniołem','kościołem','tyłem','pyłem','piłem','zapałem','działem','krzesłem','źródłem','masłem','szkłem','hasłem','mydłem','wieczorem','rzemiosłem','ostrzem','światłem','tłem','ziołem','wosk','tytułem','metalem','udziałem','materiałem','kryształem','kanałem','osłem','orłem','popiołem','żywiołem','zespołem','pomysłem','przemysłem','bełem','węzłem','kotłem','bydłem','siodłem','skrzydłem','upałem','strzałem','podziałem','oddziałem','zawałem','wałem','ideałem','rytuałem','generałem','personelem','cymbałem','diabłem','dołem','stadłem','godłem','prawidłem','wiosłem','cudem','jabłem','jabłkiem','sygnałem','artykułem'}
def dodaj(kat,k,o): W[kat][k]=o
def krotko(x,n=150): x=x.replace('\n','/'); return x[:n]+('…' if len(x)>n else '')
odw=collections.defaultdict(list); sl=collections.defaultdict(lambda: collections.defaultdict(list))
for g in pl:
  for k,p in pl[g].items():
    e=en[g].get(k); p=s.bez_wyrownania(k,p)
    if not e or not e.strip(): continue
    z='repo' if k in tl else 'stare'; c=czysty(p).strip(); ce=czysty(e).strip()
    if not c and ce: dodaj('1 puste',k,ce[:80]); continue
    if s.znaczniki(e)!=s.znaczniki(p):
        a,b=s.znaczniki(e),s.znaczniki(p); dodaj('2 znaczniki sie nie zgadzaja',k,f'brak {dict(a-b)} nadmiar {dict(b-a)}')
    ne=sorted(re.findall(r'\d+',ce)); np=sorted(re.findall(r'\d+',c))
    if len(ne)>0 and set(ne)-set(np) and not re.search(r'1st|2nd|3rd|\d ?[ap]\.?m\b|\d,\d{3}|:\d\d|\bby \d|feet|foot|\bft|pound|\blbs?|mile|inch|gallon',ce,re.I) and set(ne)-set(np)-{'1','2','3'}: dodaj('3 liczby sie nie zgadzaja',k,f'{ne} -> {np}: {krotko(c,90)}')
    we,wp=len(ce.split()),len(c.split())
    zd=bool(re.search(r'[.!?]$',c)) and not re.search(r'[.!?]$',ce)
    if (we<=3 and (wp>=we*2+3 or len(c)>3*len(ce)+12)) or (k.startswith('NPCName') and (zd or wp>we+2)): dodaj('4 nazwa zamieniona na inny tekst',k,f'{ce} -> {krotko(c,90)}')
    if we>=8 and wp<=max(2,we*0.25): dodaj('5 tekst urwany albo cudzy',k,f'{krotko(ce,90)} -> {c}')
    w=re.findall(r"[a-z']+",c.lower())
    if len(w)>=5 and sum(x in STOP for x in w)/len(w)>.18: dodaj('6 zostal angielski',k,krotko(c))
    zs=[x.strip() for x in re.split(r'(?<=[.!?])\s+|\[\]',TAG.sub('',p)) if len(x.strip())>18]; ze=[x.strip() for x in re.split(r'(?<=[.!?])\s+|\[\]',TAG.sub('',e)) if len(x.strip())>18]
    if len(zs)-len(set(zs))>len(ze)-len(set(ze)) or (len(c)>80 and len(c)>2*len(ce)): dodaj('7 tekst sklejony albo powtorzony',k,krotko(c))
    if len(c)>28: odw[c].append((k,ce))
    gracz=bool(re.search(r'\.O\d',k))
    m=M1.findall(c) if gracz else M2.findall(c)
    m=[x for x in m if x.lower() not in NIE1]
    if m: dodaj('8 meska forma wobec gracza'+('' if z=='repo' else ' (stary tekst)'),k,f'{", ".join(m[:3])}: {krotko(c,110)}')
    if g in('UIAndMail','Quests','Items') and 2<len(ce)<=24 and len(c)>1.9*len(ce) and len(c)>20: dodaj('9 moze sie nie zmiescic',k,f'{ce} -> {c}')
    if g in('UIAndMail','Items','World') and len(ce)<=30 and not re.search(r'[.!?]$',ce): sl[ce.lower()][c.lower()].append(k)
    if re.search(r'\w  +\w',c) or re.search(r'\w ,',c): dodaj('10 zbedne spacje'+('' if z=='repo' else ' (stary tekst)'),k,krotko(c,90))
for c,l in odw.items():
    u={re.sub(r'\W+',' ',e.lower()).strip() for _,e in l}
    if len(u)>1:
        u=sorted(u); r=min(difflib.SequenceMatcher(None,u[0],x).ratio() for x in u[1:])
        if r<.45: 
            for k,e in l: dodaj('5 tekst urwany albo cudzy',k,f'to samo PL przy roznych EN ({len(l)}x): {krotko(e,70)} -> {krotko(c,70)}')
for e,d in sl.items():
    if len(d)>1: dodaj('11 rozne tlumaczenia tej samej nazwy',e,' / '.join(f'{x} ({v[0]}{"…" if len(v)>1 else ""})' for x,v in list(d.items())[:4]))
stan={}
if STAN and STAN.exists(): stan=json.loads(STAN.read_text())
razem=sum(len(x) for x in pl.values()); print(f'# Automatyczny test: {razem} tekstow')
for kat in sorted(W,key=lambda x:(int(x.split()[0]),x)):
    st=stan.get(kat,{}); nowe={k:o for k,o in W[kat].items() if st.get(k)!=o}
    repo=sum(k in tl for k in W[kat])
    print(f'\n## {kat}: {len(W[kat])} (z repo {repo}), nowe {len(nowe)}, naprawione {len([k for k in st if k not in W[kat]])}')
    for k,o in sorted(nowe.items(),key=lambda x:(x[0] not in tl,x[0])): print(f'- {k} [{"repo: "+tl[k][1] if k in tl else "stare"}] {o}')
if STAN: STAN.write_text(json.dumps(W,ensure_ascii=False))
