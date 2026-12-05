# Candidatas — enlaces para escuchar

`calidad` = `min(ACF_pulso, ACF_compás)`. Hacen falten **ambas** escalas visibles para
justificar tres largos de ventana, así que manda el cuello de botella, no el promedio.

## Páginas de artista (lo más rápido para explorar)

- **John Russell** — https://www.jamendo.com/artist/459669/john-russell
  Catálogo enorme de jazz fusion largo. Su *Menage A Trois* dio la mejor medición.
- **Paolo Pavan** — https://www.jamendo.com/artist/337503/paolo-pavan
  25 pistas, 9 con percusión y ≥ 6 min. De acá salió la pista elegida.

---

## Las 9 bajadas y medidas

Están en `OpcionB/audio/`, así que reproducirlas local es más rápido que el streaming.

| # | Pista | Artista | Duración | Pasos | Calidad | Escuchar |
|---|---|---|---|---|---|---|
| 1 | Menage A Trois | John Russell | 14,1 min | 36.517 | **0,607** | https://www.jamendo.com/track/1373035 |
| 2 | **Open The Source** ← elegida | Paolo Pavan | 8,8 min | 22.767 | **0,561** | https://www.jamendo.com/track/1131486 |
| 3 | The Substance | CJ Shaman | 9,0 min | 23.273 | 0,337 | https://www.jamendo.com/track/1085219 |
| 4 | Days Of The Forgotten | mGee | 7,0 min | 17.976 | 0,317 | https://www.jamendo.com/track/1011648 |
| 5 | Un Sabato Qualunque | Angus | 10,5 min | 27.180 | 0,172 | https://www.jamendo.com/track/1086271 |
| 6 | Go-Fast | Dr Hotlegs | 5,1 min | 13.232 | 0,139 | https://www.jamendo.com/track/1127768 |
| 7 | Voodoo woman | RoeAudionews | 7,3 min | 18.966 | 0,129 | https://www.jamendo.com/track/1190790 |
| 8 | Piccola Oasi | Angus | 19,7 min | 50.852 | 0,118 | https://www.jamendo.com/track/1087746 |
| 9 | Sera d'Ottobre | Angus | 18,3 min | 47.372 | 0,100 | https://www.jamendo.com/track/1088103 |

Solo las dos primeras pasan el criterio (ambas escalas por encima de 0,25).

Las tres de **Angus** ocupan los puestos 5, 8 y 9 pese a tener las etiquetas correctas
(`jazz`, `jazzfunk`, `jazzfusion`, `drum`). Es la evidencia de que la etiqueta no predice
la calidad métrica: el artista sí.

### Reproducir local

    start "C:\Users\Admin\Desktop\Magister Informatica\Aprendizaje Profundo\Lab2-DL\OpcionB\audio\track_1373035.mp3"

---

## Las 8 propuestas, sin bajar todavía

Las más largas de los dos artistas que midieron mejor, todas con percusión anotada.

| Pista | Artista | Duración | Pasos | Escuchar |
|---|---|---|---|---|
| Aurora Borealis | John Russell | 23,5 min | 60.625 | https://www.jamendo.com/track/1369655 |
| The Circle Closes | John Russell | 17,1 min | 44.133 | https://www.jamendo.com/track/1414090 |
| On The Take | John Russell | 15,5 min | 39.943 | https://www.jamendo.com/track/1373037 |
| Bohemian Grove | John Russell | 14,0 min | 36.170 | https://www.jamendo.com/track/1369712 |
| New Lady Of The Lake | John Russell | 12,4 min | 32.095 | https://www.jamendo.com/track/1370877 |
| And The Heavens Opened | John Russell | 11,6 min | 30.015 | https://www.jamendo.com/track/1369681 |
| Quiet | Paolo Pavan | 8,1 min | 20.832 | https://www.jamendo.com/track/1131493 |
| Seven | Paolo Pavan | 8,0 min | 20.600 | https://www.jamendo.com/track/1131487 |

*On The Take* es del mismo álbum que *Menage A Trois*, la mejor medición hasta ahora.
*Quiet* y *Seven* comparten las etiquetas exactas de la pista elegida.

**Aviso sobre *Aurora Borealis*:** apareció en la primera búsqueda etiquetada `chillout`,
la categoría que ya falló tres veces. Tiene percusión anotada, así que vale medirla, pero
no sería raro que salga plana.

---

## Qué escuchar primero

1. **Menage A Trois** (#1) — gana a la elegida en las dos métricas y ya está en disco.
   Si convence musicalmente, es un upgrade gratis: correr `02_extraer_serie.py` y cambiar
   una línea del plan.
2. **On The Take** — mismo álbum que la anterior.
3. **Quiet** y **Seven** — mismas etiquetas que la elegida, mismo artista.

Y si ninguna supera a *Open The Source*, el dataset ya está resuelto y se cierra el tema:
ACF 0,576 y 0,561, vara en 0,713, cero faltantes, serie extraída.
