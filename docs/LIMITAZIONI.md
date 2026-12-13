# Limitazioni della scena v3.1

- Blockout riconoscibile, non asset definitivo: vegetazione con
  alpha-card procedurali, texture generate, niente fotogrammetria.
- Approvazione visiva di Gianluca ancora pendente: integrazione
  nell'app subordinata a quella.
- Pitch (-4°) e FOV verticale (72°) sono ipotesi: da calibrare
  confrontando render e fotografia e su dispositivi reali 9:19/9:20.
- Acqua: superficie con normale procedurale e alpha di riva; shader
  di flusso e riflessi da realizzare in integrazione Three.js.
- Cielo: cupola a gradiente segnaposto; atmosfera, nuvole e meteo
  non inclusi in questa fase.
- Sole/Luna: dischi segnaposto per la posizione artistica; shader
  disco/glow e fase lunare in runtime tramite adattatore.
- Vento sulla vegetazione, stagioni e meteo: non inclusi.
- Ombre nei render Cycles sono indicative; prestazioni e shadow map
  vanno misurate su Android WebView reale (device minimo da definire).
- Fotografia di riferimento a 899x1599: sufficiente per composizione
  e palette, non come texture definitiva del primo piano.
- Diritti d'uso della fotografia per distribuzione: da confermare
  prima di pubblicare asset derivati fuori dal progetto.
