# Revisione visiva v2 del blockout Nure

Il checkpoint 1 (commit `feb77cd` sul branch
`feature/blender-nure-scene`) resta conservato come riferimento:
nessun suo file viene eliminato o sovrascritto. La revisione vive in
file separati con suffisso `_v2`.

## Correzioni richieste e applicate

1. **Vegetazione meno geometrica**: chiome con silhouette irregolare
   a lobi multipli, 9 card per albero con dimensioni, inclinazioni e
   posizioni variate, rami inclinati, tono che si attenua con la
   distanza per maggiore profondita' del bosco.
2. **Torrente piu' naturale**: larghezza rastremata con la distanza
   (circa 15,5 m in primo piano, 8,5 m in lontananza), linea di riva
   piu' diagonale e leggermente sinuosa, sponda destra piu' vicina
   come nella fotografia.
3. **Riva ghiaiosa piu' varia**: macchie cromatiche ampie nella
   texture e nei vertex color, variazione calda/fredda, erba a
   grappoli irregolari invece che uniforme.
4. **Composizione conservata**: stessa disposizione degli elementi,
   camera portrait fissa, ampio cielo per Sole e Luna artistici.

Nessun meteo, nessuna animazione, nessun effetto runtime aggiunto.

## File v2

- `blender/scenes/finestra_nure_blockout_v2.blend`
- `blender/scripts/build_nure_blockout_v2.py`
- `assets/models/finestra_nure_blockout_v2.glb` (+ `.gltf` embedded)
- `assets/textures/*_v2.png`
- `renders/render_*_v2.png`, `renders/confronto_foto_render_v2.png`
- `docs/scene_stats_v2.json`, `docs/OGGETTI_V2.md`

In attesa del controllo di Gianluca prima della rifinitura di
materiali e vegetazione.
