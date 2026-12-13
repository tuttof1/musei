# Officina · motore a piani con il «salto di qualità» (Renault v2, Vincitrici v3, ...)

Questi attrezzi portano nel motore a piani (quello di Renault, Vincitrici, Brawn, Mai vincitrici) quello che c'è nella Sala 1 del Williams v4.
I file comuni di `officina/` non sono stati toccati: qui ci sono copie adattate.

- `blender/`
  - `lib.py`: costruisce le sale in Blender e cuoce la luce (Cycles, 128 campioni, mappe fino a 2048 px, OpenImageDenoise). Nuovo: `cuoci_arredo()` cuoce l'arredo di ogni piano con la luce della sala ed esporta `arredo_L<n>.glb`.
  - `renault.py`, `vincitrici.py`: la sala di ogni museo (geometria, pedane, luci). Uso: `python3 renault.py <cartella> 128`.
  - `arredo_renault.py`, `arredo_vincitrici.py`: l'arredo di ogni museo. I pezzi base vengono da `officina/script/arredo_williams.py` (solo letto).
- `motore/`
  - `motore_a.js`, `motore_b.js`: il motore a piani. Nuovo: ostacoli dell'arredo anche per i voli della visita guidata (strada calcolata su una griglia), vista che gira intorno alle auto sulle pedane a parete.
  - `qualita_piani.js`: come `officina/motore/qualita.js`, ma per i piani (riflesso sul pavimento del piano dove sei, arredo per piano, vista HD per piano).
  - `museo_<nome>.js`: collezione e configurazione (stendardi con numeri verificati su Jolpica-F1).
  - `build.py`: monta il museo. Uso: `python3 build.py renault <cartella cotta> <uscita> 6.0`.
  - `prova.py`, `prova_guida.py`: foto di prova e controllo dei voli della visita guidata.
- `pano/`
  - `esporta_piani.mjs`: esporta la scena dal sito (tutti i piani). Uso: `LIVELLO=0 LIVELLI=0,1 node esporta_piani.mjs <museo> scena.glb`.
  - `panorama_piani.py`: panorami a 360° in Cycles con le stesse luci della cottura. Uso: `LUCE=6.0 ESP=0.2 python3 panorama_piani.py -- scena.glb renault <uscita> 3072 32 id:x:y:z ...`.

Regole di sempre: nuove versioni, mai sovrascrivere; niente a pagamento; metallo non oltre 0,5; mai la password nei file.
