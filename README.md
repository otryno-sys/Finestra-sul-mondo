# Finestra sul mondo

Ambiente naturale 3D di **Un Passo Alla Volta**, ricostruito dal
paesaggio del torrente Nure a San Giorgio Piacentino.

## Divisione del lavoro

- **Muse**: paesaggio 3D in Blender, blockout e asset esportabili GLB.
- **Antigravity**: integrazione nell'app Android tramite Three.js,
  riutilizzando il motore astronomico Faro e l'adattatore validato.
- Il repository ufficiale Android `Un-passo-alla-volta-` non viene
  modificato da questo lavoro.

## Struttura

```text
blender/
  scenes/    sorgenti .blend modificabili
  scripts/   script Python per ricostruire la scena
assets/
  models/    esportazioni .glb (e .gltf embedded)
  textures/  texture e materiali
renders/     render giorno / tramonto / notte e confronto con la foto
reference/   fotografia di riferimento del Nure
docs/        documentazione tecnica per Antigravity
tools/       generazione texture e utilita'
```

## Checkpoint attuale: blockout Blender del Nure

Branch `feature/blender-nure-scene`.

- Scena portrait 9:16, camera fissa.
- Riva ghiaiosa diagonale, torrente, parete alberata sinistra,
  sponda destra, fondo bosco, colline e ampio cielo.
- Sole e Luna sempre visibili in finestra tramite posizione artistica;
  luce e ombre dalla posizione astronomica reale.
- Azimut camera 202,5° (Sud-Sud-Ovest), pitch e FOV configurabili:
  la calibrazione verticale non e' ancora definitiva.
- Nessun meteo, nessuna animazione complessa, nessuna interazione
  al tocco sugli astri in questa fase.

Documentazione: `docs/ANTIGRAVITY.md`, `docs/OGGETTI.md`,
`docs/CALIBRAZIONE.md`.

## Ricostruzione

```bash
python3 tools/make_textures.py
blender -b --python blender/scripts/build_nure_blockout.py
```

Lo script rigenera `.blend`, `.glb`, `.gltf` embedded, statistiche
e render. Con `-- --no-render` salta i render Cycles.

## Nota sui file binari

Alcuni canali di pubblicazione accettano solo contenuti testuali:
in quel caso `.blend`, `.glb`, texture e render sono presenti anche
come file `.b64` (base64) con checksum SHA-256 in
`docs/CHECKSUMS.sha256`. Per ripristinarli:

```bash
python3 tools/decode_binaries.py
```

Il file `assets/models/finestra_nure_blockout.gltf` e' invece un
glTF embedded testuale gia' utilizzabile direttamente da Three.js.
