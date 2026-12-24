# Contenuti della Biblioteca della F1. Testi veri: i tre volumi dell'opera e l'Alfa Romeo 158 (Farina, campione 1950).
LX, LZ = 19.0, 8.5
def ostacoli(posti):
    o = []
    for (tx, tz) in ((-12.0, -4.4), (-5.5, -4.4), (5.5, -4.4), (-12.0, 3.2), (-5.5, 3.2)): o.append({'x0': tx - 1.5, 'x1': tx + 1.5, 'z0': tz - 1.3, 'z1': tz + 1.3})
    o.append({'x0': -1.25, 'x1': 1.25, 'z0': -1.2, 'z1': 0.0})                   # vetrina dei tre volumi
    o.append({'x': 10.6, 'z': -1.6, 'r': 0.75})                                  # mappamondo
    o.append({'x0': 15.05, 'x1': 16.15, 'z0': 1.05, 'z1': 2.95})                 # vetrina dell'Alfa
    o.append({'x0': 9.9, 'x1': 13.9, 'z0': 3.5, 'z1': 4.7})                     # poltrone e tavolino
    XI, ZI = LX - 1.9, LZ - 1.9
    import numpy as np
    for x in np.arange(-16, 16.1, 4.0):
        for s in (-1, 1):
            if s > 0 and abs(x) < 2.0: continue
            o.append({'x': float(x), 'z': s * ZI, 'r': 0.36})
    for z in (-2.4, 2.4):
        for s in (-1, 1): o.append({'x': s * XI, 'z': z, 'r': 0.36})
    for l in posti.get('leggii', []): o.append({'x': l['x'], 'z': l['z'], 'r': 0.42})
    for m in posti['modelli']:
        if m['nome'].startswith('potted'): o.append({'x': m['x'], 'z': m['z'], 'r': 0.45})
    return o
LIBRI = ('<p>L\'opera <b>Tutto F1</b> è fatta di tre volumi.</p><ul><li><b>Volume 1</b>: i campioni del mondo, uno per capitolo, con la vita, la carriera, le curiosità e tutte le stagioni.</li>'
         '<li><b>Volume 2</b>: i piloti arrivati secondi e terzi nel Mondiale, i costruttori e le piste.</li><li><b>Volume 3</b>: le vittorie, una per una.</li></ul>'
         '<p class="ip-nota">Accanto a ogni pilota del libro c\'è un codice QR: porta ai video, ai podcast e a questo archivio.</p>')
CONF = {
 'versione': 'biblioteca-v2', 'piazza': '../../piazza/piazza-v24/', 'emi': [0.55, 0.45],
 'testi': {'titolo': 'Biblioteca della F1', 'entra': 'Entra nella Biblioteca', 'carica': 'BIBLIOTECA DELLA F1', 'sotto': 'Leggere la storia, vivere la passione'},
 'stile': {'fondo': '#2a1a10', 'titolo': '#f3e6c8', 'testo': '#eadcc0', 'testo2': '#b89d74', 'accento': '#c9a24a'},
 'colori': {'parquet': (0.78, 0.6, 0.44), 'noce': (0.42, 0.3, 0.22), 'libri': (1, 1, 1), 'pietra': (0.82, 0.79, 0.71), 'intonaco': (0.86, 0.82, 0.72), 'soffitto': (0.88, 0.85, 0.77),
            'ottone': (0.75, 0.55, 0.22), 'pelle': (1, 1, 1), 'pelle_verde': (0.05, 0.22, 0.12), 'verde': (0.04, 0.32, 0.16), 'tappeto': (0.19, 0.022, 0.022),
            'tappeto_or': (0.55, 0.38, 0.16), 'nero': (0.022, 0.022, 0.024), 'bianco': (0.82, 0.82, 0.8)},
 'metalli': {'ottone': [0.9, 0.32], 'nero': [0.5, 0.42], 'verde': [0.0, 0.3]},
 'emissivi': {'lampadina': [[1.4, 1.2, 0.85], [2.6, 2.1, 1.3]], 'lucernario': [[1.0, 1.06, 1.18], [0.018, 0.026, 0.065]], 'cielo': [[1.0, 1.06, 1.18], [0.012, 0.018, 0.05]],
              'schermo': [[0.05, 0.09, 0.2], [0.05, 0.09, 0.2]]},
 'trame': {'parquet': ('herringbone_parquet', 0), 'noce': ('walnut_veneer', 0), 'libri': ('libri', 0), 'pelle': ('brown_leather', 0)},
 'mat_trame': {'parquet': ('parquet', 0.45), 'noce': ('noce', 0.8), 'libri': ('libri', 1 / 1.68), 'pelle': ('pelle', 1.2)},
 'esposizione': {'giorno': 0.5, 'sera': 0.85},
 'lim': {'x': LX - 0.7, 'z0': -LZ + 0.7, 'z1': LZ - 0.45}, 'ostacoli': ostacoli,
 'ingresso': {'fuori': LZ + 2.6, 'dentro': LZ - 1.3}, 'cubo_y': 2.6,
 'crediti': ('<h2>Crediti</h2><p><b>Biblioteca della F1</b>: interno costruito in Blender per Tutto F1 seguendo la tavola di progetto; '
             'luce calcolata in Blender (Cycles) su scheda video e ripulita con OpenImageDenoise. I dorsi dei libri sono disegnati per Tutto F1.</p>'
             '<p><b>Trame e modelli</b> (Poly Haven, licenza CC0): Herringbone Parquet, Walnut Veneer, Brown Leather; Potted Plant 02 — Rico Cilliers · '
             '<a href="https://polyhaven.com" target="_blank" rel="noopener">polyhaven.com</a></p>'
             '<p><b>Mappamondo</b>: carta del mondo Natural Earth (pubblico dominio).</p>'
             '<p><b>Alfa Romeo 158</b>: mod per Assetto Corsa «Alfa Romeo 158» scaricato da assettoworld.com, autore indicato nel mod (non verificato); uso privato.</p>'
             '<p><b>Motore 3D</b>: three.js (MIT), postprocessing (Zlib), N8AO (CC0).</p>'),
 'pannelli': {
  'sez_anno': {'t': 'Anno per anno', 's': '77 stagioni, dal 1950 al 2026', 'n': 'Anno per anno', 'grande': True, 'link': '../../archivio/gare/index.html'},
  'sez_gare': {'t': 'Le gare', 's': '1.172 Gran Premi, ognuno con la sua scheda', 'n': 'Le gare', 'grande': True, 'link': '../../archivio/gare/index.html#gran-premi'},
  'sez_albo': {'t': "Albo d'oro", 's': 'Tutti i campioni, anno per anno', 'n': "Albo d'oro", 'grande': True, 'link': '../../archivio/record/albo-d-oro.html'},
  'sez_testa': {'t': 'Testa a testa', 's': 'Confronta fino a quattro piloti', 'n': 'Testa a testa', 'grande': True, 'link': '../../archivio/testa-a-testa/index.html'},
  'sez_piloti': {'t': 'I piloti', 's': 'Poster e ricerca per nome', 'n': 'I piloti', 'grande': True, 'link': '../../archivio/piloti/index.html'},
  'sez_scuderie': {'t': 'Le scuderie', 's': 'Le squadre del Mondiale, dal 1950', 'n': 'Le scuderie', 'grande': True, 'link': '../../archivio/squadre/index.html'},
  'sez_piste': {'t': 'Le piste', 's': 'I 78 circuiti del Mondiale', 'n': 'Le piste', 'grande': True, 'link': '../../archivio/piste/index.html'},
  'sez_rec_piloti': {'t': 'Record dei piloti', 's': 'Vittorie, pole, podi, giri in testa', 'n': 'Record dei piloti', 'grande': True, 'link': '../../archivio/record/piloti.html'},
  'sez_bagnato': {'t': 'Sul bagnato', 's': 'Le classifiche delle gare con la pioggia', 'n': 'Sul bagnato', 'grande': True, 'link': '../../archivio/record/piloti.html#cap27'},
  'sez_rec_scuderie': {'t': 'Record delle scuderie', 's': 'Titoli, vittorie, pole e doppiette', 'n': 'Record delle scuderie', 'grande': True, 'link': '../../archivio/record/squadre.html'},
  'sez_rec_gare': {'t': 'Gare e stagioni', 's': 'Distacchi, durate, medie', 'n': 'Gare e stagioni', 'grande': True, 'link': '../../archivio/record/gare.html'},
  'sez_nazioni': {'t': 'Le nazioni', 's': 'I paesi dei piloti, a confronto', 'n': 'Le nazioni', 'grande': True, 'link': '../../archivio/record/nazioni.html'},
  'sez_personaggi': {'t': 'I personaggi', 's': 'Gli uomini chiave delle scuderie', 'n': 'I personaggi', 'grande': True, 'link': '../../archivio/personaggi/index.html'},
  'libro1': {'t': 'Tutto F1', 's': 'Volume 1 · I campioni', 'fondo': '#6e0e12', 'n': 'Volume 1 · I campioni del mondo', 'link': '../../archivio/libri/index.html#volume-1'},
  'libro2': {'t': 'Tutto F1', 's': 'Volume 2 · Secondi e terzi', 'fondo': '#12305e', 'n': 'Volume 2 · Secondi, terzi, squadre e piste', 'link': '../../archivio/libri/index.html#volume-2'},
  'libro3': {'t': 'Tutto F1', 's': 'Volume 3 · Le vittorie', 'fondo': '#1f2a22', 'n': 'Volume 3 · Le vittorie', 'link': '../../archivio/libri/index.html#volume-3'},
  'targa_volumi': {'t': 'I tre volumi', 'n': 'I tre volumi di Tutto F1', 'link': '../../archivio/libri/index.html'},
  'targa_alfa': {'t': 'Alfa Romeo 158', 's': '1950 · la prima campione', 'n': 'Alfa Romeo 158',
                 'html': '<p>Con l\'<b>Alfa Romeo 158</b> Nino Farina vinse la prima gara del Mondiale, a Silverstone il 13 maggio 1950, e poi il primo titolo mondiale di Formula 1.</p>'
                         '<p class="ip-nota">Il modello 3D viene da una mod per Assetto Corsa scaricata da assettoworld.com; l\'autore è quello indicato nel mod.</p>'},
 },
}
