import json, urllib.request, urllib.parse, re, glob, os, time, html
U='/mnt/user-data/uploads/LibroF1/'
mappa={}
for f in glob.glob(U+'urls*.txt'):
    for l in open(f, encoding='utf-8', errors='ignore'):
        if '|' in l and 'wikimedia' in l:
            n,u=l.strip().split('|',1); t=urllib.parse.unquote(u.split('/')[-1])
            if '/thumb/' in u: t=urllib.parse.unquote(u.split('/')[-2])
            mappa[n]=t
foto=[os.path.basename(p) for p in glob.glob(U+'foto_*/*.jpg') if os.path.basename(p) in mappa]
out={}
for i in range(0,len(foto),20):
    gr=foto[i:i+20]; titoli='|'.join('File:'+mappa[n] for n in gr)
    q=urllib.parse.urlencode(dict(action='query',titles=titoli,prop='imageinfo',iiprop='extmetadata|size',format='json'))
    req=urllib.request.Request('https://en.wikipedia.org/w/api.php?'+q,headers={'User-Agent':'TuttoF1-museo/1.0 (private gift project)'})
    for k in range(6):
        try: d=json.load(urllib.request.urlopen(req,timeout=30)); break
        except Exception as e: time.sleep(10+10*k)
    norm={x['to']:x['from'] for x in d['query'].get('normalized',[])}
    for p in d['query']['pages'].values():
        t=p['title']; t0=norm.get(t,t)
        ii=(p.get('imageinfo') or [{}])[0]; m=ii.get('extmetadata',{})
        g=lambda k: re.sub('<[^>]+>','',html.unescape(m.get(k,{}).get('value',''))).strip()
        for n in gr:
            if 'File:'+mappa[n]==t0 or 'File:'+mappa[n].replace('_',' ')==t0 or ('File:'+mappa[n]).replace('_',' ')==t:
                out[n]=dict(titolo=t, autore=g('Artist')[:120], licenza=g('LicenseShortName'), data=g('DateTimeOriginal')[:40], descr=g('ImageDescription')[:200], w=ii.get('width'), h=ii.get('height'))
    time.sleep(2)
json.dump(out,open('dati/crediti_foto_v1.json','w'),ensure_ascii=False,indent=1)
for n,v in sorted(out.items()): print(n,'|',v['autore'],'|',v['licenza'],'|',v['data'],'|',v['descr'][:90])
print(len(foto),len(out))
