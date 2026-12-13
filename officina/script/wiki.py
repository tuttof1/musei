import json, urllib.request, urllib.parse, re, sys, os, time
D='/home/claude/lavoro/dati/wikipedia_en/'
def wt(page):
    f=D+page.replace('/','_')+'.wikitext'
    if os.path.exists(f): return open(f).read()
    u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',page=page,prop='wikitext',format='json',redirects=1))
    req=urllib.request.Request(u,headers={'User-Agent':'TuttoF1-museo/1.0 (private gift project)'})
    for k in range(6):
        try:
            d=json.load(urllib.request.urlopen(req,timeout=30)); break
        except Exception as e:
            time.sleep(8+10*k)
    time.sleep(2)
    if 'error' in d: print('ERR',page,d['error'].get('info')); return ''
    t=d['parse']['wikitext']['*']; open(f,'w').write(t); return t
CAMPI=['name','designer','designers','engine','engine name','length','races','wins','poles','fastest laps','debut','last race','last event','first race','first win','last win','cons champ','constructors championships','drivers champ','drivers championships','notable drivers','drivers']
def infobox(t):
    out={}
    for line in t.split('\n'):
        m=re.match(r'\s*\|\s*([A-Za-z \']+?)\s*=\s*(.*)',line)
        if m and m.group(1).lower().strip() in CAMPI and m.group(1).lower().strip() not in out:
            v=re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>','',m.group(2)); v=re.sub(r'\{\{(?:flagicon|flag)\|[^}]*\}\}','',v)
            v=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',v); out[m.group(1).lower().strip()]=v.strip()[:300]
    return out
if __name__=='__main__':
    for p in sys.argv[1:]:
        t=wt(p); ib=infobox(t)
        print('==',p, len(t)); 
        for k,v in ib.items(): print('  ',k,':',v)
def blocco(t):
    tl=t.lower(); i=min([x for x in (tl.find('{{infobox'),tl.find('{{racing car')) if x>=0] or [-1]); 
    if i<0: return ''
    d=0; j=i
    while j<len(t):
        if t.startswith('{{',j): d+=1; j+=2; continue
        if t.startswith('}}',j):
            d-=1; j+=2
            if d==0: break
            continue
        j+=1
    b=t[i:j]; b=re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>','',b,flags=re.S)
    return b
