# Integrazione Android — note per Antigravity

## Asset da importare

- Modello: `assets/models/finestra_nure_blockout.glb`
  (alternativa testuale: `finestra_nure_blockout.gltf` embedded).
- Sorgente modificabile: `blender/scenes/finestra_nure_blockout.blend`.
- Texture: `assets/textures/` (gia' incorporate nel GLB).
- Elenco oggetti e ruoli: `docs/OGGETTI.md` e `docs/scene_stats.json`.

## Convenzioni scena

- Unita': metri. Origine al suolo vicino al punto di ripresa.
- Blender: X destra, Y avanti, Z alto.
- glTF/Three.js (Y-up): la scena guarda verso **-Z**, destra **+X**.
- Camera `Camera_Portrait`: fissa, portrait 9:16, FOV verticale
  iniziale 72°, pitch iniziale -6°. Azimut geografico 202,5°
  (Sud-Sud-Ovest, incertezza ±11,25°). Tutti configurabili:
  la calibrazione verticale non e' definitiva.
- Osservatore: lat 44.9589608, lon 9.7330609, fuso Europe/Rome.

## Astronomia (non duplicare)

- Usare il motore esistente `FaroAstronomy.computeSkyState()` e
  l'adattatore gia' validato (`finestra-astro-adapter.js` nel
  prototipo di riferimento). Non riscrivere formule, non modificare
  il comportamento di Faro.
- **Posizione reale** (`direction`, `lightPosition`): luce direzionale,
  ombre, ambiente, cielo.
- **Posizione artistica** (`display.direction`, `display.discPosition`,
  `display.opacity`, `display.scale`): solo i dischi grafici
  `Sun_Disc_Display` e `Moon_Disc_Display`, sempre visibili in finestra.
- Luna: fase, illuminazione e orientamento del lembo reali;
  Luna nuova visibile con earthshine tenue.
- Aggiornare l'astronomia ogni 30-60 s; interpolare i dischi con lo
  smoother dell'adattatore per evitare movimenti improvvisi.
- Nessuna interazione al tocco sugli astri in questa fase.

## Materiali e runtime

- `River_Water`: materiale segnaposto semitrasparente. In Three.js
  sostituire con shader flusso/increspature/riflessi; UV.y cresce
  verso monte, flusso verso la camera.
- `Mat_FoliageAlpha` / `Mat_GrassAlpha`: alpha-card double-side,
  alphaTest consigliato ~0.4; per le ombre valutare
  `customDepthMaterial` con alpha test.
- `Sky_Dome`: gradiente segnaposto; in runtime preferire sky shader
  guidato dai pesi dawn/day/dusk/night dell'adattatore.
- Ombre: una shadow map direzionale solare (frustum stretto,
  1024 iniziale), niente shadow map lunare in v1.
- Qualita' scalabile: pixel ratio, densita' fogliame, ombre, riflessi.

## Preset di riferimento nel .blend

Frame 1 = giorno, 100 = tramonto, 200 = notte (luci reali
approssimate del 13 dicembre alla calibrazione Nure). Servono come
riferimento visivo, non come animazione da riprodurre: in runtime
governa l'adattatore astronomico.

## Limiti del blockout

Vedi `docs/LIMITAZIONI.md`.
