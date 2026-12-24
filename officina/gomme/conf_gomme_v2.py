# Contenuti del Museo delle gomme: i fatti vengono da claude/GOMME_storia_v1.md (fonti e certezze lì).
# Le vittorie sono contate per gara (calcolate da gomme_vittorie_v1.csv), dal 1950 al 2026.
LX, LZ = 11.0, 8.0
def ostacoli(posti):
    o = []
    for g in posti['gomme']:
        o.append({'x': g['x'], 'z': g['z'], 'r': 0.52})
        sx = -1 if g['x'] > 0 else 1; o.append({'x': g['x'] + sx * 0.75, 'z': g['z'], 'r': 0.2})
    o.append({'x0': -1.15, 'x1': 1.15, 'z0': -1.98, 'z1': -0.42})                 # vetrina dello spaccato
    o.append({'x': 1.75, 'z': -1.1, 'r': 0.3})                                     # pannello «Dentro la gomma»
    o.append({'x0': -LX, 'x1': -LX + 1.25, 'z0': -5.5, 'z1': 5.5})                 # parete delle mescole
    o.append({'x0': -1.3, 'x1': 1.3, 'z0': 3.6, 'z1': 4.2})                       # panca
    for (x, z) in ((-LX + 0.7, -LZ + 0.7), (LX - 0.7, -LZ + 0.7), (-LX + 0.7, LZ - 0.7), (LX - 0.7, LZ - 0.7)): o.append({'x': x, 'z': z, 'r': 0.5})
    return o
M = '#d8141c'
CONF = {
 'versione': 'gomme-v2', 'piazza': '../../piazza/piazza-v24/', 'emi': [0.55, 0.45],
 'testi': {'titolo': 'Museo delle gomme', 'entra': 'Entra nel Museo delle gomme', 'carica': 'MUSEO DELLE GOMME', 'sotto': 'Un viaggio nella storia della gomma in Formula 1'},
 'stile': {'fondo': '#16171a', 'titolo': '#ffffff', 'testo': '#e6e6e6', 'testo2': '#9a9ca3', 'accento': '#e10600'},
 'colori': {'resina': (0.78, 0.78, 0.8), 'grafite': (0.105, 0.105, 0.11), 'grafite_ch': (0.2, 0.2, 0.21), 'nero': (0.022, 0.022, 0.024), 'nero_opaco': (0.03, 0.03, 0.032),
            'bianco': (0.82, 0.82, 0.8), 'gomma': (0.03, 0.03, 0.032), 'cerchio': (0.6, 0.6, 0.62), 'carcassa': (0.62, 0.5, 0.32), 'cintura': (0.55, 0.55, 0.57),
            'm_rosso': (0.75, 0.04, 0.03), 'm_giallo': (0.9, 0.7, 0.02), 'm_bianco': (0.85, 0.85, 0.85), 'm_verde': (0.05, 0.55, 0.12), 'm_blu': (0.02, 0.2, 0.75), 'rosso': (0.75, 0.04, 0.03)},
 'metalli': {'nero': [0.5, 0.42], 'cerchio': [0.85, 0.3], 'cintura': [0.7, 0.4], 'gomma': [0.0, 0.72]},
 'emissivi': {'lucernario': [[1.0, 1.06, 1.18], [0.018, 0.026, 0.065]], 'faretto': [[2.4, 2.2, 1.9], [2.6, 2.3, 1.9]], 'schermo': [[0.05, 0.09, 0.2], [0.05, 0.09, 0.2]]},
 'trame': {'resina': ('smooth_concrete_floor_g', 0)}, 'mat_trame': {'resina': ('resina', 0.18)},
 'esposizione': {'giorno': 1.05, 'sera': 1.1},
 'lim': {'x': LX - 0.4, 'z0': -LZ + 0.45, 'z1': LZ - 0.4}, 'ostacoli': ostacoli,
 'ingresso': {'fuori': LZ + 2.2, 'dentro': LZ - 1.4}, 'cubo_y': 2.2,
 'crediti': ('<h2>Crediti</h2><p><b>Museo delle gomme</b>: interno costruito in Blender per Tutto F1 seguendo la tavola di progetto; '
             'luce calcolata in Blender (Cycles) su scheda video e ripulita con OpenImageDenoise. Le gomme sono disegnate qui, a forma semplificata.</p>'
             '<p><b>Trame e modelli</b> (Poly Haven, licenza CC0): Smooth Concrete Floor; Potted Plant 02 — Rico Cilliers · '
             '<a href="https://polyhaven.com" target="_blank" rel="noopener">polyhaven.com</a></p>'
             '<p><b>I fatti</b>: Wikipedia (voci «Formula One tyres», «Tire war» e le stagioni), archivio di Motor Sport, FIA, Pirelli. '
             'Le vittorie sono contate gara per gara dai risultati del Mondiale, 1950-2026.</p>'
             '<p><b>Motore 3D</b>: three.js (MIT), postprocessing (Zlib), N8AO (CC0).</p>'),
 'pannelli': {
  'titolo': {'t': 'Museo delle gomme', 's': 'Dagli anni \'50 a oggi: innovazione, tecnologia, prestazioni', 'n': 'Museo delle gomme'},
  'titolo_mescole': {'t': 'La parete delle mescole', 's': 'Dal 2019, in ogni Gran Premio', 'n': 'La parete delle mescole'},
  'p_marchi': {'t': 'I 9 marchi del Mondiale', 's': 'Vittorie, gara per gara, 1950-2026',
               'barre': [['Pirelli', 377, '#f4c600'], ['Goodyear', 368, '#1f5bd6'], ['Bridgestone', 175, '#e10600'], ['Michelin', 102, '#3a6fd8'], ['Dunlop', 84, '#f0b400'],
                         ['Firestone', 48, '#c81e1e'], ['Continental', 10, '#f39c12'], ['Englebert', 8, '#8e8e8e'], ['Avon', 0, '#8e8e8e']],
               'html': '<p>Nove marchi hanno corso nel Mondiale. Le vittorie sono contate per gara: una vittoria condivisa vale una gara sola.</p>'
                       '<ul><li><b>Pirelli</b> (Italia): 377. La prima è il GP di Gran Bretagna 1950, Farina su Alfa Romeo.</li>'
                       '<li><b>Goodyear</b> (USA, 1964-1998): 368. Prima vittoria al GP del Messico 1965, con la Honda di Ginther.</li>'
                       '<li><b>Bridgestone</b> (Giappone): 175, dal 1998 al 2010.</li>'
                       '<li><b>Michelin</b> (Francia): 102, in due periodi, 1978-84 e 2001-06.</li>'
                       '<li><b>Dunlop</b> (Regno Unito): 84. Su una gara, Belgio 1966, le fonti non sono d\'accordo.</li>'
                       '<li><b>Firestone</b> (USA): 48, contando le 11 vittorie alla 500 Miglia di Indianapolis.</li>'
                       '<li><b>Continental</b> (Germania): 10. <b>Englebert</b> (Belgio): 8. <b>Avon</b> (Regno Unito): nessuna.</li></ul>'},
  'p_guerre': {'t': 'Le guerre delle gomme', 's': 'Quando i marchi erano più di uno',
               'righe': [['1965-1975', 'Goodyear contro Firestone e Dunlop'], ['1977-1984', 'Goodyear contro Michelin, che porta la gomma radiale'], ['1981-1986 e 1989-1991', 'Goodyear contro Pirelli'],
                         ['1997-1998', 'Bridgestone contro Goodyear'], ['2001-2006', 'Bridgestone contro Michelin']],
               'html': '<ul><li><b>1965-1975</b>: la Goodyear vince la prima gara in Messico nel 1965. Nel 1970 la Firestone vince 10 gare; dal 1973 al 1975 vince solo la Goodyear.</li>'
                       '<li><b>1977-1984</b>: la Michelin porta in F1 la gomma radiale con la Renault turbo, nel 1977. Vince 59 gare prima di ritirarsi a fine 1984.</li>'
                       '<li><b>1981</b>: la Goodyear lascia e torna a metà stagione, al GP di Francia, con Williams e Brabham.</li>'
                       '<li><b>1997-1998</b>: arriva la Bridgestone. Nel 1998 vince 9 gare contro 7, poi la Goodyear si ritira dopo 30 anni.</li>'
                       '<li><b>2001-2006</b>: Bridgestone contro Michelin. Nel 2005 la Michelin vince 18 gare su 19; nel 2006 finisce 9 a 9.</li></ul>'},
  'p_slick': {'t': 'Slick e scanalate', 's': 'Come è cambiato il battistrada',
              'righe': [['1971', 'Arrivano le slick, le gomme lisce'], ['1998', 'Tornano le scanalature: 3 davanti e 4 dietro'], ['1999-2008', 'Almeno 4 scanalature su ogni gomma'],
                        ['2005', 'Vietato cambiare le gomme in gara'], ['2009', 'Tornano le slick']],
              'html': '<p>Le prime slick in F1 le porta la Firestone, secondo le fonti al GP di Spagna 1971. Quella gara la vince Stewart su Tyrrell, con le Goodyear.</p>'
                      '<p>Nel 1998 le slick spariscono per la prima volta dal 1970: le gomme hanno 3 scanalature davanti e 4 dietro. Dal 1999 al 2008 ne servono almeno 4, da 14 mm.</p>'
                      '<p>Nel 2005 era vietato cambiare le gomme ai box, salvo foratura o pioggia. Nel 2009 tornano le slick.</p>'},
  'p_fornitori': {'t': 'Un solo fornitore', 's': 'Gli anni con una marca sola per tutti',
                  'righe': [['1961-1963', 'Dunlop'], ['1987-1988 e 1992-1996', 'Goodyear'], ['1999-2000 e 2007-2010', 'Bridgestone'], ['Dal 2011', 'Pirelli, fino a tutto il 2028']],
                  'html': '<p>La Pirelli è stata scelta dalla FIA nel giugno 2010 e corre da sola dal 2011. L\'11 giugno 2026 la FIA ha confermato la Pirelli fornitore unico fino a tutto il 2028, anche per la F2 e la F3.</p>'},
  'p_senna': {'t': 'Senna: 41 vittorie', 's': 'Tutte con le Goodyear',
              'righe': [['Lotus, 1985-1987', '6 vittorie'], ['McLaren, 1988-1993', '35 vittorie'], ['La prima', 'Portogallo 1985'], ['L\'ultima', 'Australia 1993']],
              'html': '<p>Ayrton Senna ha vinto 41 Gran Premi, tutti su gomme Goodyear: 6 con la Lotus e 35 con la McLaren.</p>'
                      '<p>Nel 1987-88 e nel 1992-93 la Goodyear era l\'unico fornitore; nel 1985-86 e nel 1989-91 la concorrente era la Pirelli.</p>'},
  'p_curiosita': {'t': 'Prime e ultime', 's': 'Le vittorie che hanno fatto storia',
                  'righe': [['Messico 1965', 'Prima vittoria Goodyear (Ginther, Honda)'], ['Argentina 1958', 'Ultima vittoria Continental (Moss, Cooper)'],
                            ['Brasile 1978', 'Prima vittoria di una gomma radiale (Michelin, Reutemann, Ferrari)'], ['Belgio 1970', 'Ultima vittoria Dunlop'], ['Italia 1972', 'Ultima vittoria Firestone']],
                  'html': '<p>Argentina 1958: Moss vince con la Cooper di Rob Walker, su Continental. È anche la prima vittoria di un\'auto a motore posteriore e di una squadra privata.</p>'
                          '<p>Brasile 1978: Reutemann vince con la Ferrari su Michelin, la prima vittoria in F1 di una gomma radiale.</p>'},
  'p_indy': {'t': 'Indianapolis 2005', 's': 'La gara con sei macchine',
             'righe': ['Nelle prove Ralf Schumacher esce di pista per una gomma che cede.', 'La Michelin dichiara le sue gomme non sicure per i suoi 7 clienti.',
                       'Partono solo le 3 squadre Bridgestone: Ferrari, Jordan e Minardi, cioè 6 auto.', 'Vince Michael Schumacher: unica vittoria Bridgestone del 2005.'],
             'html': '<p>Venerdì 17 giugno 2005, nelle prove, Ralf Schumacher (Toyota) esce alla curva 13 per la gomma posteriore sinistra ceduta. La Michelin dichiara le sue gomme non sicure.</p>'
                     '<p>In gara partono solo le 3 squadre con le Bridgestone: Ferrari, Jordan e Minardi, 6 auto in tutto. Vince Michael Schumacher.</p>'},
  'p_silverstone': {'t': 'Silverstone 2013', 's': 'Le gomme che esplodono',
                    'righe': ['Al GP di Gran Bretagna cedono le posteriori sinistre di Hamilton, Massa, Vergne e Pérez.', 'Le forature in tutto sono sei. Vince Rosberg.',
                              'La Pirelli cambia le gomme già dal GP di Germania.'],
                    'html': '<p>Nel GP di Gran Bretagna 2013 cedono le gomme posteriori sinistre di Hamilton, Massa, Vergne e Pérez: in tutto le forature sono sei. Vince Nico Rosberg.</p>'
                            '<p>La Pirelli modifica le gomme già dal GP di Germania e ne porta di nuove in Ungheria.</p>'},
  'p_record': {'t': 'Il 2005 della Michelin', 's': '18 vittorie su 19 gare',
               'righe': ['Nel 2005 non si potevano cambiare le gomme in gara: dovevano durare tutto il Gran Premio.', 'La Michelin vince 18 gare su 19.',
                         'L\'unica che perde è Indianapolis, dove le sue squadre non partono.'],
               'html': '<p>Nel 2005 il regolamento vietava di cambiare le gomme ai box, salvo foratura o pioggia. La Michelin vince 18 gare su 19; l\'unica che le sfugge è Indianapolis.</p>'},
  'legenda_mescole': {'t': 'Mescole per ogni condizione', 's': 'I colori di oggi',
                      'colori': [['#e10600', 'Rossa: morbida'], ['#f4c600', 'Gialla: media'], ['#f2f2f2', 'Bianca: dura'], ['#1fa83a', 'Verde: intermedia'], ['#1f4fd8', 'Blu: bagnato']],
                      'html': '<p>Dal 2019, in ogni Gran Premio, la Pirelli porta tre mescole da asciutto: bianco per la dura, giallo per la media, rosso per la morbida. Per la pioggia ci sono le intermedie verdi e le gomme da bagnato blu.</p>'
                              '<p>Nel 2026 le mescole da asciutto sono cinque, dalla C1 alla C5.</p>'},
  'colori_storia': {'t': 'I colori nella storia', 's': 'Come si riconoscevano le gomme',
                    'righe': [['2007', 'Bridgestone: striscia bianca sulla gomma più morbida'], ['2009', 'Bridgestone: fianco verde sulla più morbida'],
                              ['2011', 'Pirelli: scritte argento, bianche, gialle e rosse'], ['2018', 'Pirelli: arrivano il rosa e l\'arancione']],
                    'html': '<p>Nel 2007 la Bridgestone segna la gomma più morbida con una striscia bianca in una scanalatura; al GP del Giappone 2008 le scanalature sono dipinte di verde. Nel 2009, con le slick, il fianco verde.</p>'
                            '<p>La Pirelli nel 2011 usa scritte argento (dura), bianche (media), gialle (morbida) e rosse (supermorbida); nel 2018 aggiunge il rosa (hypersoft) e l\'arancione (superhard).</p>'},
  'dentro': {'t': 'Dentro la gomma', 's': 'Com\'è fatta',
             'righe': [['Battistrada', 'La gomma che tocca l\'asfalto'], ['Cinture', 'Rinforzano la parte che lavora'], ['Carcassa', 'Le tele che danno la forma'], ['Tallone', 'Tiene la gomma sul cerchio']],
             'html': '<p>Lo spaccato mostra gli strati di una gomma: fuori il <b>battistrada</b>, la gomma che tocca l\'asfalto; sotto le <b>cinture</b>, che rinforzano la parte che lavora; poi la <b>carcassa</b> di tele, che dà la forma; ai lati il <b>tallone</b>, che tiene la gomma sul cerchio.</p><p class="ip-nota">Il modello è semplificato, non è una gomma di una marca precisa.</p>'},
  'targa_anni50': {'t': 'Anni \'50', 's': 'Pirelli', 'righe': ['Pirelli vince la prima gara del Mondiale, Silverstone 1950.'], 'n': 'Anni \'50 · Pirelli',
                   'html': '<p>La prima gara del Mondiale, il GP di Gran Bretagna del 1950, la vince Farina con l\'Alfa Romeo su gomme Pirelli. Le gomme sono strette e scolpite.</p>'},
  'targa_anni60': {'t': 'Anni \'60', 's': 'Dunlop', 'righe': ['Dal 1961 al 1963 la Dunlop è l\'unico fornitore.'], 'n': 'Anni \'60 · Dunlop',
                   'html': '<p>Dal 1961 al 1963 tutte le squadre corrono con le Dunlop. La Dunlop vince la sua ultima gara al GP del Belgio 1970.</p>'},
  'targa_slick71': {'t': '1971', 's': 'Le slick', 'righe': ['Gomma liscia e larga, senza disegno.'], 'n': '1971 · Le slick',
                    'html': '<p>Le slick sono lisce: tutta la gomma tocca l\'asfalto. Secondo le fonti arrivano in F1 con la Firestone al GP di Spagna 1971.</p>'},
  'targa_radiale78': {'t': '1978', 's': 'Michelin radiale', 'righe': ['Prima vittoria di una radiale: Brasile 1978.'], 'n': '1978 · Michelin radiale',
                      'html': '<p>La Michelin porta in F1 la gomma radiale nel 1977, con la Renault turbo. Vince la prima volta al GP del Brasile 1978, con Reutemann su Ferrari.</p>'},
  'targa_scanalata98': {'t': '1998-2008', 's': 'Le scanalate', 'righe': ['Gomme con le scanalature al posto delle slick.'], 'n': '1998-2008 · Le scanalate',
                        'html': '<p>Dal 1998 le slick sono vietate: 3 scanalature davanti e 4 dietro. Dal 1999 al 2008 ne servono almeno 4 su ogni gomma.</p>'},
  'targa_oggi': {'t': 'Oggi', 's': 'Pirelli', 'righe': ['Fornitore unico dal 2011, fino al 2028.'], 'n': 'Oggi · Pirelli',
                 'html': '<p>Dal 2022 le F1 hanno cerchi da 18 pollici. La Pirelli è fornitore unico dal 2011 e lo resterà fino a tutto il 2028.</p>'},
 },
}
