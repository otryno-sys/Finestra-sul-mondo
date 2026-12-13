# Oggetti della scena — Nure revisione v3

Triangoli totali: **18.516** · GLB: **1257 KiB** · .blend: **2200 KiB**

Camera portrait 9:19 (720x1520), verifica 9:20. GLB senza luci ne animazioni: runtime Three.js possiede luci reali e dischi artistici.

| Oggetto | Tipo | Vertici | Triangoli | Materiali | Ruolo |
|---|---|---:|---:|---|---|
| `Terrain_GravelBank` | MESH | 2205 | 4224 | Mat_Gravel | riva ghiaiosa e alveo; riceve ombre |
| `River_Water` | MESH | 145 | 224 | Mat_RiverWater | superficie torrente; shader flusso/riflessi da integrare in Three.js |
| `Trees_LeftBank_Trunks` | MESH | 1932 | 1932 | Mat_Trunks | tronchi parete alberata sinistra |
| `Trees_LeftBank_Foliage` | MESH | 1656 | 828 | Mat_FoliageAlpha | chiome alpha-card sinistra; vento in runtime |
| `Trees_RightBank_Trunks` | MESH | 1596 | 1596 | Mat_Trunks | tronchi sponda destra |
| `Trees_RightBank_Foliage` | MESH | 1368 | 684 | Mat_FoliageAlpha | chiome alpha-card destra |
| `Trees_Background_Trunks` | MESH | 1008 | 1008 | Mat_Trunks | tronchi fondo bosco |
| `Trees_Background_Foliage` | MESH | 864 | 432 | Mat_FoliageAlpha | chiome fondo bosco |
| `Bushes_Riverbank` | MESH | 600 | 300 | Mat_FoliageAlpha | cespugli ai margini della riva |
| `Grass_Tufts` | MESH | 960 | 480 | Mat_GrassAlpha | ciuffi d'erba alpha-card sulla ghiaia e ai margini |
| `Rocks_Pebbles` | MESH | 3600 | 6000 | Mat_Rocks | ciottoli e rocce in primo piano; istanziabili in runtime |
| `Hills_Distant` | MESH | 63 | 60 | Mat_DistantHills | colline di fondo, nebbia atmosferica in runtime |
| `Sky_Dome` | MESH | 364 | 672 | Mat_SkyDome | cupola cielo gradiente; shader atmosfera in runtime |
| `Sun_Disc_Display` | MESH | 40 | 38 | Mat_Sun_Disc_Display | disco Sole: posizione artistica da adattatore, NON usare per la luce |
| `Moon_Disc_Display` | MESH | 40 | 38 | Mat_Moon_Disc_Display | disco Luna: fase/orientamento reali, posizione artistica da adattatore |
| `Camera_Portrait` | CAMERA | — | — | — |  |
| `Sun_Light_Real` | LIGHT | — | — | — | luce solare da posizione astronomica reale (adattatore) |
| `Moon_Light_Real` | LIGHT | — | — | — | luce lunare debole da posizione reale; niente ombre in v1 |
