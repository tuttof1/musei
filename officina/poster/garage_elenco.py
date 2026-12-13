# Legge il garage di tutte le pagine pilota dell'archivio (decifrate in memoria) -> elenco vetture uniche
import sys,re,json,gzip,glob,os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import decifra_archivio as dec
SITO='/home/claude/sito/archivio'
out={}
for p in sorted(glob.glob(SITO+'/piloti/*.html')):
    slug=os.path.basename(p)[:-5]
    try: h=dec.pagina(p)
    except Exception as e: print('salto',slug,e); continue
    m=re.search(r'TF1_AVVIA_SCRIPT\((\[.*?\])\)',h)
    if not m or 'const IMG=' not in h: continue
    blocchi=json.loads(m.group(1))
    i=h.find('const IMG='); j=h.find('};',i); IMG=json.loads(h[i+10:j+1])
    for b in blocchi:
        raw=b''.join(dec.binf(open(SITO+'/dati/'+n.rsplit('.',2)[0]+'.bin','rb').read()) for n in b['p'])
        D=json.loads(gzip.decompress(raw))
        for g in D.get('garage',[]):
            img=g.get('img'); media=None
            if img and img in IMG: media=IMG[img].split('#tf1=')[-1]
            chiave=media or ('manca:'+str(g.get('nome'))+':'+str(g.get('anno')))
            r=out.setdefault(chiave,{'media':media,'nome':g.get('nome'),'anni':set(),'piloti':set(),'campi':{k:v for k,v in g.items() if k not in('img',)}})
            r['anni'].add(str(g.get('anno'))); r['piloti'].add(slug)
res=[dict(v,anni=sorted(v['anni']),piloti=sorted(v['piloti'])) for v in out.values()]
json.dump(res,open('/home/claude/lp/garage_elenco.json','w'),ensure_ascii=False,indent=1)
print('voci',len(res),'con immagine',sum(1 for r in res if r['media']))
print(json.dumps(res[:3],ensure_ascii=False)[:1500])
