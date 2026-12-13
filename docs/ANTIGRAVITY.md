# Integrazione Android — note per Antigravity (aggiornate alla v3.1)

> Stato: correzione documentale pubblicata il 2026-12-13 su richiesta
> di Gianluca, **prima** della sua approvazione visiva della scena.
> Non autorizza l'integrazione nell'app Android: quella resta
> subordinata all'approvazione della v3.1.

## Asset da importare (dopo approvazione)

- Branch: `feature/blender-nure-scene-v3`
- Modello: `assets/models/finestra_nure_blockout_v31.glb`
  (alternativa testuale: `finestra_nure_blockout_v31.gltf` embedded).
  SHA-256 GLB:
  `5208ec11fbc248e4829ae5186a2e5e982ae6d887b85c5c53177f4585586ebebe`
  (1.495.192 byte, ~1,43 MiB, 19.036 triangoli, 15 mesh, 1 camera).
- Sorgente modificabile: `blender/scenes/finestra_nure_blockout_v31.blend`.
- Statistiche: `docs/scene_stats_v31.json`; checksum:
  `docs/CHECKSUMS_V31.sha256`.
- Le versioni checkpoint 1, v2 (`9c96c4f`) e v3 (`163cc88`) restano
  intatte e recuperabili; non vanno usate per l'integrazione.

## Convenzioni scena

- Unita': metri. Origine al suolo vicino al punto di ripresa.
- Blender: X destra, Y avanti, Z alto.
- glTF/Three.js (Y-up): la scena guarda verso **-Z**, destra **+X**.
- Camera `Camera_Portrait`: fissa, portrait smartphone **9:19**
  (render 720x1520, verifica compositiva 9:20 gia' fatta),
  pitch iniziale -4°, FOV verticale iniziale 72°. Azimut geografico
  202,5° (Sud-Sud-Ovest, incertezza ±11,25°). Tutti configurabili:
  calibrazione verticale non definitiva, da verificare su device.
- Osservatore: lat 44.9589608, lon 9.7330609, fuso Europe/Rome.

## Contratto GLB / runtime Three.js (verificato sul JSON del GLB)

- Nessuna animazione, nessuna luce esportata: il runtime possiede
  luci reali (posizione astronomica) e dischi artistici.
- `Mat_FoliageAlpha` e `Mat_GrassAlpha`: `alphaMode=MASK`,
  `alphaCutoff=0,45`, double-sided. In Three.js: `alphaTest=0,45`,
  `transparent=false`; valutare `customDepthMaterial` con alpha test
  per le ombre.
- `Mat_RiverWater`: unico materiale trasparente (`BLEND`,
  double-sided), `normalTexture` procedurale tileable
  (`water_normal_v31.png`); alpha 0 ai margini, max ~0,72 al centro.
  Shader di flusso/riflessi resta lavoro runtime; UV.y cresce verso
  monte, flusso verso la camera.
- Solo attributo `COLOR_0` (niente `COLOR_1` duplicato).
- `Sky_Dome`: gradiente segnaposto; in runtime preferire sky shader
  guidato dai pesi dawn/day/dusk/night dell'adattatore.
- Ombre: una shadow map direzionale solare (frustum stretto,
  1024 iniziale), niente shadow map lunare in v1.
- Qualita' scalabile: pixel ratio, densita' fogliame, ombre, riflessi.

## Astronomia (non duplicare)

- Usare il motore esistente `FaroAstronomy.computeSkyState()` e
  l'adattatore gia' validato (`finestra-astro-adapter.js` nel
  prototipo di riferimento). Non riscrivere formule, non modificare
  il comportamento di Faro.
- **Posizione reale** (`direction`, `lightPosition`): luce direzionale,
  ombre, ambiente, cielo.
- **Posizione artistica** (`display.direction`, `display.discPosition`,
  `display.opacity`, `display.scale`): solo i dischi grafici
  `Sun_Disc_Display` (r=4,0) e `Moon_Disc_Display` (r=3,3), sempre
  visibili in finestra.
- Luna: fase, illuminazione e orientamento del lembo reali;
  Luna nuova visibile con earthshine tenue.
- Aggiornare l'astronomia ogni 30-60 s; interpolare i dischi con lo
  smoother dell'adattatore per evitare movimenti improvvisi.
- Nessuna interazione al tocco sugli astri in questa fase.

## Preset di riferimento nel .blend

Frame 1 = giorno, 100 = tramonto, 200 = notte (luci reali
approssimate del 13 dicembre alla calibrazione Nure; emissione dischi
coerente: Sole notte 0,10 tenue, Luna notte 1,6). Servono come
riferimento visivo, non come animazione da riprodurre: in runtime
governa l'adattatore astronomico.

## Difetti D-01..D-08

Chiusi: D-01..D-04 in v3, D-05..D-08 in v3.1. Dettagli in
`docs/VERIFICA_D01_D08_V3.md` e `docs/REVISIONE_V31.md`.

## Limiti

Vedi `docs/LIMITAZIONI.md`.
