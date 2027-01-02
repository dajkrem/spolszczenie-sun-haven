#!/usr/bin/env python3
"""Układa tekst w książkach: dzielenie słów, równe odstępy i ciągłe strony (#65).

Uruchom z głównego folderu repo po każdej zmianie tekstu książek:
  pip install pyphen
  python narzedzia/uklad_ksiazek.py

Stary układ jest najpierw zdejmowany, więc skrypt można uruchamiać wiele razy.
Łączników i znaczników układu nie trzeba pisać ręcznie.

Strony łączą się w ciągły tekst tylko w książkach z listy CIAGLE. Pozostałe mają
samo dzielenie słów i odstępy, a każda strona tekstu zaczyna się jak w oryginale.

Do testu w grze (wynik tylko lokalnie, nie dodawaj do repo):
  python narzedzia/uklad_ksiazek.py wszystkie [Ksiazka1,Ksiazka2]
wkłada wszystkie albo wybrane książki do jednej, EliosSunDragon.
"""
import json,re,glob,pyphen,collections,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sunhaven import UKLAD_STRONY
H=pyphen.Pyphen(lang='pl_PL',left=2,right=3); S='\u00ad'
LIT='A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż'
TAG=r'(</?(?:i|b|u|s|color|size|align|sprite|space|line-height|page|br)\b[^<>]*>|<#[^<>]*>)'
KL=re.compile(r'^(.+?)(?:\.Page|\.Book(?=[ABC]?\d)|(?<=DancesWithSlimes)Page)([ABC]?)(\d+)$')
OSOBNE={'ChildrensBook','PotioncraftTome'}   # kazda strona ma zostac osobna
# Ciągły tekst działa tylko wtedy, gdy gra znajduje tłumaczenie obu sąsiednich stron. Inaczej
# wstawia angielski tekst ze sceny, bez znacznika </line-height>, i linijki nachodzą na siebie.
# Dopisz tu książkę dopiero po obejrzeniu jej w grze na swoim miejscu (#65).
CIAGLE={'EliosSunDragon','HowToBeAMage','LuciusA','LuciusB','WesleyB','WesleyC','Catherine','Kai','Lucia','Miyeon','Shang','Wornhardt'}
ORG=re.compile(r"[vxqVXQ]|th|sh|ll|ee|oo|tt|gh|ck|ae|ph|ia$|ey$",re.I)
IMIONA=set('Catherine Gorwin Nivara Nivary Lutair Cordelia Cordelii Dahlia Iseron Minos Minosa Astera Lucius Miyeon Wesley Plato Elios Eliosa Dynus Dynusa Withergate Haven Snaccoon Darius Duizhang Morgan Hadley'.split())
def slowo(m):
    w=m.group(0)
    if w[0].isupper() and not w.isupper() and (ORG.search(w) or w in IMIONA): return w
    return zloz(w,H.positions(w.lower()))
SAM=re.compile('[aeiouyąęóAEIOUYĄĘÓ]')
def zloz(w,pos):
    # część bez samogłoski nie jest sylabą: dołącza do następnej, a na końcu słowa do poprzedniej
    w=''.join(c+(S if n+1 in pos else '') for n,c in enumerate(w)); cz=w.split(S); w=[]; g=''
    for c in cz:
        g+=c
        if SAM.search(g): w.append(g); g=''
    if g: w[-1:]=[(w[-1] if w else '')+g]
    return S.join(w)
def hy(t): return ''.join(x if re.fullmatch(TAG,x) else re.sub(f"(?<![{LIT}'])[{LIT}]{{6,}}(?!')",slowo,x) for x in re.split(TAG,t))
def para(t):
    i=t.rstrip().rfind(' ')
    if i>0:
        o=t[i:]; w=hy(o)
        # ostatnie slowo akapitu: tylko dlugie, i na nowa linie musi przejsc co najmniej 5 liter
        cz=w.split(S); g=''
        for n,c in enumerate(cz):
            g+=c
            if n<len(cz)-1 and len(re.findall(f'[{LIT}]',re.sub(TAG,'',''.join(cz[n+1:]))))>=5: g+=S
        t=hy(t[:i])+g
    return ''.join(x if re.fullmatch(TAG,x) else x.replace(' ','<space=0.1em> ') for x in re.split(TAG,t))
def main():
    P={}; b=collections.OrderedDict()
    for f in sorted(glob.glob('tlumaczenie/swiat/*.json'))+sorted(glob.glob('tlumaczenie/**/*.json',recursive=True)):
        if f in P: continue
        P[f]=json.load(open(f,encoding='utf-8'))
        for k in P[f]:
            m=KL.match(k)
            if m and not k.startswith('Quest.'): b.setdefault(m.group(1)+m.group(2),[]).append((int(m.group(3)),f,k))
    for l in b.values():
        for _,f,k in l: P[f][k]['pl']=UKLAD_STRONY.sub('',P[f][k]['pl'])
    ksiegi=collections.OrderedDict(); zm=set()
    for n,l in b.items():
        l=[x for x in sorted(l) if P[x[1]][x[2]]['pl'].strip()]; t=''
        for i,(_,f,k) in enumerate(l):
            o=P[f][k]['pl']; kon=len(o)-len(o.rstrip('\n')) if i<len(l)-1 else 0; o=o[:len(o)-kon]; x='\n'.join(para(z) for z in o.split('\n'))
            if i and n in CIAGLE: x='</line-height>'+x
            if i<len(l)-1 and n in CIAGLE:
                nast=P[l[i+1][1]][l[i+1][2]]['pl']
                x+=('<page>' if n in OSOBNE or nast.startswith('ROZDZIAŁ') else '\n')+'<line-height=0>'
            x+='\n'*kon
            P[f][k]['pl2']=x; zm.add(f); t+=x+('\n'*6 if i<len(l)-1 else '')
        ksiegi[n]=t
    for f in P:
        for v in P[f].values():
            if 'pl2' in v: v['pl']=v.pop('pl2')
    if len(sys.argv)>1:
        d=P['tlumaczenie/swiat/ksiegi.json']
        d['EliosSunDragon.Page01']['pl']='<page>'.join(f'## {n}\n{t}' for n,t in ksiegi.items() if len(sys.argv)<3 or n in sys.argv[2].split(',')); d['EliosSunDragon.Page02']['pl']='.'
    for f in zm: json.dump(P[f],open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
    print(len(ksiegi),list(ksiegi),sorted(zm))
if __name__=='__main__': main()
