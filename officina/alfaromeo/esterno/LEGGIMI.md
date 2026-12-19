# Museo Alfa Romeo · esterno per la piazza (alfaromeo-esterno-v1)

Facciata del Museo Alfa Romeo dalla tavola 1 di Luca (19/12/2026): 30 m di larghezza, corpo centrale alto 9,8 m, ali alte 7,75 m, crema e rosso Alfa, portale rosso al centro, scritta «MUSEO ALFA ROMEO» in rilievo e logo Alfa Romeo del 1950 sopra la porta. Ci sono due vetrine illuminate con le foto d'epoca, siepi basse davanti (la regola della piazza), faretti a terra e due lampioni.

## File
- `facciata.cif`: il modello 3D (.glb cifrato), circa 1,6 MB (con le due vetture), compressione meshopt e trame webp. **Va caricato con `MeshoptDecoder`.**
- `verifica.cif`: serve per controllare la chiave. Decifrato contiene `tuttof1-musei`.
- `index.html`: pagina di prova che fa vedere la facciata da sola (giorno e sera). Si sblocca con la chiave dell'archivio.
- `foto_giorno.cif`, `foto_sera.cif`: le 2 foto di prova (jpg cifrati).

## Cifratura (come i musei a sale: Pionieri v2, Lotus v2)
- Chiave AES-GCM = SHA-256 della stringa `'tuttof1-musei:' + <hash dell'archivio>`. L'hash è quello che sta nel link del QR (`#staticrypt_pwd=…`) e in `localStorage['staticrypt_passphrase']`.
- Ogni file contiene: 12 byte di IV seguiti dal testo cifrato (senza intestazione).
- La password non è scritta in nessun file.
- Codice per decifrare (da `musei/officina/lotus/motore/motore_a_sale.js`):
  `const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('tuttof1-musei:' + h));`
  `const k = await crypto.subtle.importKey('raw', d, 'AES-GCM', false, ['decrypt']);`
  `crypto.subtle.decrypt({ name: 'AES-GCM', iv: new Uint8Array(buf, 0, 12) }, k, new Uint8Array(buf, 12))`

## Misure e orientamento
- Unità: **metri**.
- Origine (0, 0, 0): **a terra, al centro della porta**, sul piano dei vetri della porta.
- La facciata guarda verso **+Z**, l'edificio va verso −Z.
- Ingombro: x da −16,5 a +16,5 (con i lampioni), z da −20 a +3,4 (compresi gradini e lastricato davanti), y da 0 a 9,8.
- Pianta dell'edificio: x da −15 a +15, z da −20 a 0 (le ali). Il corpo centrale (x da −5 a +5) sporge fino a z = +0,6 e il portale rosso fino a z = +1,2.
- Pianerottolo davanti alla porta: +0,20 m (due gradini da 10 cm fino a z = +2,6). Lastricato davanti: y = 0,015, da z = 0 a z = 3,4.
- Per non attraversare i muri, i rettangoli da usare come ostacoli (x0, x1, z0, z1) sono: edificio (−15, 15, −20, 0,6), siepi (−14,6, −5,4, 0,35, 1,15) e (5,4, 14,6, 0,35, 1,15), fioriere (−4,0, −3,1, 1,0, 1,84) e (3,1, 4,0, 1,0, 1,84), lampioni (cerchio r = 0,25 in x = ±16,3, z = 2,2).

## Materiali (nomi nel glb)
- `facciata`: la pietra crema con le lastre. Ha una `emissiveMap` con le lame di luce dei faretti a terra: consiglio di intensità emissiva 0,3 di giorno e 1,5-2,2 di sera.
- `insegna`: pannello della scritta, leggermente retroilluminato. `luce`: globi dei lampioni e faretti (emissivi).
- `unlit_vetrine`: l'interno delle vetrine e dell'atrio dietro la porta (KHR_materials_unlit). Sono accesi anche di giorno.
- `vetro`: trasparente (alpha blend). `rosso`, `lettere`, `ottone`, `infissi`, `crema`, `pietra_scura`, `siepe`, `tetto`, `pavimento`, `logo`.
- Nelle vetrine: a sinistra l'Alfa Romeo 179, a destra la 182 (modelli dei musei alleggeriti: trame 512 px, metà dei triangoli).

## Fonti
- Vetture: 179 dalla stagione «F1 1979» v2.0 per Grand Prix 4 (Kerleyf1, base di btone, vetture di Kanino); 182 da un mod per Assetto Corsa di assettoworld.com (autore da verificare). Origine dubbia: solo per i musei, mai nel gioco.
- Trame: Poly Haven, `beige_wall_001` e `rectangular_paving` (CC0).
- Carattere della scritta: Cinzel (SIL Open Font License).
- Logo 1950: ritagliato dall'immagine dei loghi storici fornita da Luca.
- Foto nelle vetrine: «L'Alfetta n. 1 a Silverstone» e «Nino Farina con l'Alfa Romeo 158» (foto del Volume 2 di «Tutto F1», fonte non nota, già usate nel Museo dei Pionieri).
