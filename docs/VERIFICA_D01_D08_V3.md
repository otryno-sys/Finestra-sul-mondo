# Verifica indipendente D-01..D-08 sulla v2 e correzioni v3

Base: checkpoint v2 `9c96c4f`. La relazione Antigravity non e' presente
nel repository: i difetti sono stati riverificati direttamente su
geometria, materiali e JSON interno al GLB v2, senza applicare
parametri suggeriti alla cieca.

## Risultati della verifica sul GLB v2

- `Mat_FoliageAlpha` e `Mat_GrassAlpha`: `alphaMode=BLEND`, nessun
  `alphaCutoff` → confermato: in Three.js causano ordinamento
  trasparenze e overdraw. **v3: alpha clip → `MASK`, cutoff 0.45.**
- Animazioni: **2** nel GLB (keyframe luci dei preset) → superflue per
  un modello statico. **v3: `export_animations=False`.**
- Attributi: `COLOR_0` **e** `COLOR_1` duplicati su ogni mesh.
  **v3: post-elaborazione rimuove `COLOR_1`, resta `COLOR_0`.**
- Luci esportate (`KHR_lights_punctual`, Sole intensita' ~2869):
  conflitto con le luci runtime dell'adattatore.
  **v3: `export_lights=False`; le luci restano solo nei preset .blend.**
- `doubleSided` su tutti i materiali, anche opachi.
  **v3: solo dove serve (fogliame, erba, acqua, cielo).**
- Battigia: alveo a -0,55 m con gradino netto e acqua opaca 0,90 →
  linea scura al margine. **v3: discesa graduale a -0,34 m, banda
  bagnata morbida, alpha acqua 0 ai margini.**
- Acqua: superficie unica semitrasparente su fondo scuro → effetto
  lago. **v3: torrente basso, alpha max 0,72, fondo ghiaioso chiaro
  visibile ai margini.**
- Ciottoli ottaedrici → piramidi. **v3: icosfere schiacciate, smooth.**
- Erba distribuita sulla ghiaia centrale. **v3: solo margini
  (battigia, piede parete alberata, sponda opposta).**
- Parete sinistra invade il cielo in primo piano.
  **v3: arretrata, finestra celeste piu' aperta.**
- Camera/render 9:16. **v3: portrait smartphone 9:19 (720x1520),
  verifica compositiva anche 9:20.**

## Contratto GLB statico / runtime Three.js

- Il GLB contiene solo geometria, materiali, camera di riferimento ed
  extras di calibrazione. Niente luci, niente animazioni.
- FaroAstronomy resta l'unica fonte astronomica; l'adattatore crea
  luci reali (Sole/Luna) e dischi artistici sempre visibili.
- `Sun_Disc_Display`/`Moon_Disc_Display` nel GLB sono segnaposto di
  posizione/dimensione: il runtime li sostituisce o li riposiziona
  con la proiezione artistica, mai per l'illuminazione.
- Fogliame/erba `MASK` + `doubleSided`: niente sorting trasparenze;
  vento runtime via shader sui vertici se desiderato.
- Acqua `BLEND` con vertex alpha: unico materiale trasparente.
