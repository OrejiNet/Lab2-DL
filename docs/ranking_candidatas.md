# Ranking de candidatas — respaldo para cambiar de pista

**Medido el 5 de diciembre de 2026 sobre 17 pistas de MTG-Jamendo.**
Si la pista elegida da problemas durante el laboratorio, bajar a la siguiente de esta lista
y rehacer solo la extracción: `python -P 02_extraer_serie.py ../audio/<track_id>.mp3` y
cambiar `csv_path` y `window_lengths` en la Celda 7.1. Todos los mp3 están en `../audio/`.

## Método

Criterio final (`06_elegir_ventanas.py`): los tres picos de la ACF de `rms` con mayor
prominencia sobre el fondo local, exigiendo separación ≥ 3× entre largos consecutivos.
Puertas: ≥ 10.000 pasos, **vara ≥ 0,40**, ≥ 1.000 ventanas en el tramo de prueba.

- Los `window_lengths` están **en pasos**, no en segundos: 1 paso = 23,22 ms, 43 pasos = 1 s.
- `prom. mín` = la menor prominencia del trío (el cuello de botella).
- `vara` = MAE de la mejor línea base ingenua / σ(rms). Bajo 0,25 la pista es un loop y el
  skill score saldrá nulo.
- Las dos están **anticorrelacionadas** (Pearson −0,774 sobre las 17): más periodicidad
  implica una ingenua más certera. No hay óptimo que triangular.

## Viables, ordenadas

| # | Pista | Artista | pasos | `window_lengths` | span | prom. mín | vara | Vent. test |
|---|---|---|---|---|---|---|---|---|
| 1 | Sera d'Ottobre | Angus | 47.372 | [94, 376, 1128] | 12× | **+0,405** | **0,825** | 5.883 |
| 2 | **Menage A Trois** ← elegida | John Russell | 36.517 | **[86, 258, 775]** | 9× | +0,346 | 0,558 | 4.616 |
| 3 | The Substance | CJ Shaman | 23.273 | [59, 236, 709] | 12× | +0,319 | 0,548 | 2.545 |
| 4 | On The Take | John Russell | 39.937 | [172, 517, 1723] | 10× | +0,273 | 0,583 | 3.750 |
| 5 | Un Sabato Qualunque | Angus | 27.180 | [138, 551, 1654] | 12× | +0,224 | **0,856** | 1.872 |

## Descartadas, con el motivo

| Pista | Artista | pasos | Motivo |
|---|---|---|---|
| Bohemian Grove | John Russell | 36.166 | vara 0,380 < 0,40; movimiento armónico 0,592, el más bajo |
| Aurora Borealis | John Russell | 60.621 | vara 0,356; ACF alta en todos los rezagos (fondo 0,731) = señal sostenida, no rítmica |
| Go-Fast | Dr Hotlegs | 13.232 | vara 0,340: loop programado, prominencia +0,709 pero ingenua casi imbatible |
| Days Of The Forgotten | mGee | 17.976 | vara 0,318, mismo caso |
| The Circle Closes | John Russell | 44.130 | vara 0,314 |
| New Lady Of The Lake | John Russell | 32.091 | vara 0,242 → **MUY LOOPEADA**. Coincide con la audición: "muy plano" |
| And The Heavens Opened | John Russell | 30.011 | vara 0,234 → **MUY LOOPEADA** |
| Voodoo woman | RoeAudionews | 18.966 | prominencia +0,253 pero el período estimado caía en un valle (prom. −0,224 en la primera medición): tempo mal detectado |
| Piccola Oasi | Angus | 50.852 | prominencia mínima +0,141, la más baja de las que pasan la vara |
| Open The Source | Paolo Pavan | 22.767 | solo 3 escalas prominentes, la cuarta ya en +0,011 |
| Quiet | Paolo Pavan | 20.832 | prominencia +0,051, sin pico real en el compás |
| Seven | Paolo Pavan | 20.598 | **0 escalas** prominentes |

### Descartadas de oído, nunca descargadas

| Pista | Artista | Etiqueta | Veredicto |
|---|---|---|---|
| Blacberis Earthquake | Zeffon | lofi | plana, sin cambios |
| Jazoo - Back From Reality | Jazoo | nujazz | poco y nada |
| Midnight Horizons | JCRZ | chillout | rica, pero casi sin batería |

**Coincidencia oído / medición: 5 de 5.** Las cinco pistas descartadas escuchando quedaron
todas en la mitad inferior de la medición. La audición sirve para descartar lo plano; la
medición es la que distingue "tiene batería" de "tiene batería métricamente regular".

## Contenido musical, donde está medido

| Pista | Mov. armónico | Entropía (máx 3,585) | Exógenas útiles | ACF croma larga |
|---|---|---|---|---|
| **Menage A Trois** | **0,832** | **3,569** (12/12) | **4 de 4** | **+0,623** |
| Un Sabato Qualunque | 0,841 | 3,552 (10/12) | 3 de 4 | +0,073 |
| Open The Source | 0,802 | 3,522 (10/12) | 2 de 4 | +0,029 |
| Sera d'Ottobre | 0,783 | 3,554 (12/12) | 3 de 4 | +0,072 |
| Aurora Borealis | 0,683 | 3,522 (10/12) | 4 de 4 | +0,458 |
| Bohemian Grove | 0,592 | 3,536 (10/12) | 4 de 4 | +0,358 |
| On The Take | 0,527 | 3,555 (10/12) | 3 de 4 | +0,617 |
| The Substance | 0,430 | 3,540 (12/12) | 4 de 4 | +0,374 |

Ninguna tiene la armonía congelada, así que el croma nunca sería una columna de ruido.
*Menage A Trois* lidera esta dimensión, que es la razón por la que se eligió sobre la #1.
