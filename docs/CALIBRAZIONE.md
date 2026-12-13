# Calibrazione geografica e camera

- Osservatore: latitudine **44.9589608**, longitudine **9.7330609**,
  fuso `Europe/Rome` (punto di ripresa sul torrente Nure,
  San Giorgio Piacentino).
- Camera: direzione **Sud-Sud-Ovest**, azimut nominale **202,5°**,
  precisione iniziale **±11,25°**. Azimut configurabile.
- Pitch: ipotesi iniziale **-6°**, da calibrare separatamente.
  Non presumere zero, non considerarla definitiva.
- FOV verticale: ipotesi iniziale **72°**, formato portrait 9:16.
  Da calibrare sul blockout e sui dispositivi reali.
- Coordinate osservatore, orientamento camera e orientamento scena
  sono conservati separatamente (proprieta' custom su scena e camera
  nel file .blend).

## Sole e Luna rispetto alla camera (13 dicembre)

- Alba 07:50 azimut 122,8° (fuori campo a sinistra);
  mezzogiorno solare 12:15 azimut 180°, altitudine 21,9°
  (davanti-sinistra); tramonto 16:39 azimut 237,2° (a destra).
- Luna crescente serale davanti alla camera.
- In estate il Sole di mezzogiorno raggiunge 68,5°: sopra il campo.
  Per questo i dischi usano la proiezione artistica sempre visibile,
  mentre luce e ombre seguono la posizione reale.

## Cielo

La composizione lascia circa il terzo superiore libero per il
percorso artistico di Sole e Luna (altitudine visualizzata
6°-24° con i parametri provvisori dell'adattatore).
