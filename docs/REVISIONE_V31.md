# Revisione v3.1 mirata D-05, D-06, D-07, D-08

Base v3 (`163cc88` sul branch `feature/blender-nure-scene-v3`);
file separati `_v31`, versioni precedenti intatte.

- **D-05** Texture fogliame rifatta: 9.000 foglioline allungate e
  ruotate con ombreggiatura radiale, niente effetto pois.
  Sottobosco fitto aggiunto al piede della parete sinistra e sulla
  sponda destra per coprire i tronchi e ricostruire il muro verde.
- **D-06** Disco Sole da r=7,5 a r=4,0 e Luna r=3,3, in scala
  naturale e dentro la finestra celeste 9:19. Emissione dei dischi
  animata nei preset: Sole 2,4 giorno / 1,3 tramonto / 0,10 notte
  (tenue, sempre visibile per scelta artistica), Luna 0,30 / 0,75 /
  1,6. In runtime l'adattatore resta padrone di opacita' e posizione.
- **D-07** Texture ghiaia tileable con disegno avvolto ai bordi:
  cucitura UV eliminata. Mappa normale acqua procedurale
  (`water_normal_v31.png`, tileable) collegata al materiale:
  esportata come `normalTexture` in glTF.
- **D-08** Coni collinari sostituiti da dorsale morbida a due
  strati con picchi fuori dall'asse del fiume, come nella foto.

Verifiche: JSON GLB (MASK/cutoff, attributi, zero animazioni/luci),
caricamento Three.js, render portrait 9:19 giorno/tramonto/notte.
