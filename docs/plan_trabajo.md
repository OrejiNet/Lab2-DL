# Lab 2 — Opción B: pronóstico de la envolvente de energía en jazz fusion

**Grupo 6 (individual) — Cristopher Angulo Ahumada**
Entrega: **lunes 15 de diciembre de 2026, 23:55**. Extensiones requeridas: **una**.

> **Encuadre.** El estudio arrancó apuntando a lo-fi hip hop y terminó en **jazz fusion
> instrumental**. El cambio lo forzó la evidencia: las pistas de lo-fi y chillout auditadas
> resultaron planas o sin percusión, y el catálogo Creative Commons de lo-fi largo es casi
> todo ambient.

---

## 1. Configuración final

| Campo | Valor |
|---|---|
| Fuente | MTG-Jamendo / Jamendo |
| Pista | `track_1373035` — **Menage A Trois**, John Russell |
| Enlace | https://www.jamendo.com/track/1373035 |
| Etiquetas | `genre---jazz`, `jazzfusion`, `jazzrock`, `instrument---drums`, `bass`, `horns`, `guitar`, `piano` |
| Duración | 14,13 min |
| Licencia | **pendiente de anotar** (requisito de la ficha) |
| Serie | **36.517 pasos × 16 variables**, 0 faltantes |
| Archivo | `datos/track_1373035.csv` (7,6 MB) |

| Parámetro | Valor | Origen |
|---|---|---|
| Frecuencia | 43,0664 Hz (sr 22.050, hop 512) | 23 ms/paso: resuelve el transiente de un golpe |
| `features` | `rms`, `centroide`, `zcr`, `rolloff` | las 3 exógenas tienen correlación con rezago significativa |
| `target` | `rms` | envolvente de energía |
| `window_lengths` | **[86, 258, 775] pasos** = 2,00 / 5,99 / 18,00 s | los 3 picos más prominentes de la ACF, separación ≥ 3× |
| Prominencias | **+0,374 / +0,346 / +0,359** | verificadas sobre el fondo local |
| ACF en esos rezagos | +0,730 / +0,652 / +0,626 | |
| Equivalente temporal | 2,00 s / 5,99 s / 18,00 s | span 9× |
| `period` | **86** | el largo más corto, así `L >= period` se cumple siempre |
| `horizon` | **86** (2,00 s) | pronosticar el próximo ciclo completo |
| `split` | 0,70 / 0,15 / 0,15 cronológica | 25.561 / 5.477 / 5.477 pasos |
| Ventanas en test con L=775 | **4.616** | |
| **Vara a batir** | **0,558** (estacional) contra 0,826 (persistencia) | riesgo de loop BAJO |
| Entrenamiento | local, RTX 4070 12 GB | |

Mínimo de la pauta: 10.000 pasos y 2 variables. Se cumple **3,7×** y **8×**.

### Por qué esta y no la primera del ranking

*Sera d'Ottobre* mide mejor en ritmo (prominencia +0,405 contra +0,346), vara (0,825 contra
0,558) y datos (47.372 contra 36.517). Se eligió *Menage A Trois* por el **contenido
musical**, donde lidera las 17:

| Medida | Menage A Trois | Sera d'Ottobre |
|---|---|---|
| Movimiento armónico | **0,832** | 0,783 |
| Riqueza armónica | **3,569** de 3,585 (12/12 clases) | 3,554 (12/12) |
| Exógenas informativas | **4 de 4** | 3 de 4 |
| ACF del croma a 8 compases | **+0,623** | +0,072 |

Las cuatro exógenas aportan: `centroide` r = −0,233, `rolloff` r = −0,215 en k = 166
(3,85 s de anticipación), `zcr` r = −0,240, croma r = −0,207 en k = 82.

**El hallazgo que lo justifica:** la batería se repite cada 2 compases pero la progresión
armónica abarca 8 (pico de ACF del croma de +0,623 en 688 pasos, contra +0,055 en 172). Son
dos periodicidades en escalas distintas, así que la ventana larga tiene una justificación
**armónica independiente** de la rítmica. Dos argumentos de naturaleza distinta en vez de
uno. *Sera d'Ottobre* no tiene eso: su periodicidad armónica es casi nula.

La diferencia en vara (0,558 contra 0,825) es la concesión real, pero 0,558 está muy por
encima del 0,25 que indicaría un loop, así que el skill score tiene margen amplio.

### Respaldo

El ranking completo de las 17 está en **`docs/ranking_candidatas.md`**, con las
`window_lengths` ya calculadas para cada una y el motivo del descarte. Si *Menage A Trois*
da problemas, la siguiente es *Sera d'Ottobre* (`track_1088103`, ya extraída) y el cambio
cuesta dos líneas de `CONFIG`.

### Pregunta del problema (ficha)

> *Dada la evolución reciente de la energía y el timbre de una grabación de jazz fusion con
> batería en vivo, ¿se puede pronosticar su envolvente de energía durante el próximo ciclo
> de 2 segundos, y cuánto pasado necesita cada arquitectura para lograrlo?*

**Lo que NO es:** no genera música ni compone. Pronostica el *groove* — la forma de la
energía —, que es pronóstico de series de tiempo, exactamente lo que pide la Opción B.

---

## 2. Cómo se eligió: tres iteraciones del criterio

Se auditaron de oído y se midieron 17 candidatas. El criterio de selección se corrigió
**tres veces**, y las tres correcciones son contenido del EDA porque cada una revela algo
sobre qué significa "tener ritmo" en una serie de energía.

### Iteración 1 — oído

Descartó lo plano, que es mucho, pero no distingue *"tiene batería"* de *"tiene batería
métricamente regular"*. Evidencia: *Sera d'Ottobre* fue la primera aprobada de oído y salió
última de 17 en la medición.

### Iteración 2 — ACF cruda: `min(ACF_pulso, ACF_compás)`

**Engañosa.** *Aurora Borealis* salió primera de 17 con 0,776, pero su ACF vale ~0,73 en
*todos* los rezagos: es una señal sostenida que varía despacio, no una con ritmo marcado.
Su pulso tenía prominencia de +0,021, o sea ningún pico real. La ACF alta medía suavidad,
no periodicidad.

### Iteración 3 — prominencia sobre el fondo local

Altura del pico menos la mediana de su vecindad. Mide estructura rítmica de verdad.
Reordenó por completo el ranking y devolvió el primer puesto a *Menage A Trois*,
coincidiendo con el oído del grupo.

### Corrección adicional — el período sale de la ACF, no de librosa

Con `librosa.beat.beat_track` el compás de *Menage A Trois* daba 88 pasos. El verdadero es
**86**. Medir la frase de 4 compases en 352 en vez de 344 —8 pasos de error— cayó dentro de
un valle, y concluí erróneamente que la pista no tenía estructura de frase. Un error del
2 % en el período invalida todas las mediciones de los múltiplos.

La solución es `fundamental()` en `04_escalas.py`: **suma armónica (filtro de peine)**. Para
cada período candidato F suma la prominencia en F, 2F, 3F y 4F y toma el máximo. Es robusto
donde fallan las alternativas: el primer pico de la ACF suele caer en una subdivisión, el
pico más alto suele ser 2F o 3F, y el tempo de librosa puede errar por un factor 2.

### Salvedad del método

La prominencia se mide en el rezago estimado. Si el período está mal, el número no
significa nada: *Voodoo woman* dio prominencia de **−0,224**, negativa, porque el rezago
estimado caía en un valle. La protección es exigir que **varios múltiplos** sean prominentes
a la vez — cuando el período está mal, la consistencia entre múltiplos se derrumba.

### Resultado final de las 17

| Pista | Período | Prom. 1× | Prom. 2× | Escalas útiles | Vara |
|---|---|---|---|---|---|
| **Menage A Trois**, John Russell | 172 | **+0,374** | +0,381 | 6 | **0,564** |
| **Bohemian Grove**, John Russell | 172 | +0,238 | +0,227 | 6 | 0,303 |
| Aurora Borealis, John Russell | 230 | +0,181 | +0,186 | 6 | **0,264** ⚠ |
| Open The Source, Paolo Pavan | 95 | +0,119 | +0,078 | 3 | 0,705 |
| New Lady Of The Lake, John Russell | — | +0,097 | — | — | 0,657 |

Las otras doce fallan por pulso o compás sin pico real. **John Russell ocupa los cuatro
primeros puestos**: la búsqueda por artista resultó mucho más predictiva que por etiqueta.
Las tres pistas de Angus tenían las etiquetas correctas (`jazz`, `jazzfunk`, `jazzfusion`,
`drum`) y midieron 0,100 / 0,118 / 0,172, las últimas del ranking.

**Coincidencia oído / medición: 4 de 4.** El grupo descartó de oído *Blacberis Earthquake*,
*Jazoo*, *Midnight Horizons* y *New Lady Of The Lake*, y las cuatro quedaron en la mitad
inferior de la medición.

---

## 3. Por qué el jazz resultó mejor que el lo-fi

1. **Riesgo de loop controlado.** El lo-fi se construye sobre repetición de 4 compases, lo
   que hace casi imbatible a la ingenua estacional. En *Menage A Trois* la vara quedó en
   0,558, con margen amplio.
2. **Seis escalas prominentes.** Hay estructura medible en 1, 2, 3, 4, 6 y 8 compases, así
   que los tres largos de ventana se justifican con la ACF y no con aritmética de tempo.
3. **La estructura de largo plazo es musical de verdad.** Hay tema, solo y retorno, así que
   "cuánto pasado puede aprovechar cada arquitectura" tiene contenido musical.

### Las dos métricas no son ejes independientes

Sobre las 17 candidatas, la correlación entre la calidad de los picos y la vara a batir es
**Pearson −0,774, Spearman −0,748**. Tiene sentido: más periodicidad implica que *"el
próximo compás sonará como el anterior"* acierta más, lo que baja el `MAE/sigma`.

Consecuencia: **no hay un punto óptimo que triangular**. Lo único que se elige es cuánta
periodicidad se quiere, cuidando que la vara no baje de 0,25. *Aurora Borealis* quedó en
0,264, apenas sobre el límite, lo que confirma por qué su ACF era tan alta.

---

## 4. Géneros y datasets evaluados y descartados

Se barrieron las 692 etiquetas de MTG-Jamendo buscando ángulos alternativos.

| Ángulo buscado | Etiquetas | Sobreviven al filtro | Veredicto |
|---|---|---|---|
| anime, j-pop, city pop, vocaloid, idol | **ninguna** | — | no existe en el dataset |
| japonés / asiático (`japan`, `taiko`, `koto`, `shamisen`, `zen`, `oriental`) | 422 pistas | **1** | catálogo casi todo zen/ambient |
| j-rock | 23 pistas | **0** | 1 pasa los 6 min, sin percusión |
| videojuegos / chiptune (`game`, `videogame`, `8bit`, `chiptune`) | 579 pistas | 62 con ≥ 3,9 min | descartado por diseño, ver abajo |
| lo-fi | 246 pistas | 6 con ≥ 10 min | 3 auditadas, todas planas o sin batería |
| **jazz con percusión** (`jazz`, `jazzfunk`, `jazzfusion`, `acidjazz`, `jazzrock`) | — | **97** con ≥ 6 min | ← **elegido** |

**Por qué se descarta videojuegos aunque haya 62 candidatas.** La mediana de duración del
pozo es 2,5 min y el 84 % está bajo el mínimo de 3,9 min. No es un accidente del catálogo:
la música de videojuegos se compone como loop corto porque debe repetirse sin costura
durante el juego. Esa es exactamente la propiedad que agrava el riesgo de loop — daría
picos de ACF hermosos a costa de un skill score nulo.

Hay una simetría útil para la discusión: el **free jazz** se vetó por *demasiado libre*
(métrica no isócrona, ACF sin picos de compás) y el **chiptune** por *demasiado rígido*
(loop perfecto, skill score nulo). El jazz fusion está en el medio, y no por casualidad:
es música con grilla, tocada por humanos.

### Filtro final aplicado

Positivo obligatorio: `instrument---drum|drums|drummachine|percussion|percussions|beats|beat`
Género: familia jazz (`jazz`, `jazzfunk`, `jazzfusion`, `jazzrock`, `acidjazz`, `nujazz`)
Veto: `ambient|darkambient|drone|newage|classical|orchestral|soundtrack|chillout|lounge|`
`easylistening|experimental|freejazz` y `mood/theme---meditative|relaxing|ambiental`
Duración ≥ 6 min (el mínimo duro son 3,9 min, pero el test se queda solo con el 15 %).

### Dataset externo evaluado

**`ayousanz/japanese-music-emotion`** (HuggingFace, cc-by-4.0, 8.180 filas) — descartado.
Es la salida de Music2Emotion sobre música japonesa de YouTube: una fila por canción con
`valence`, `arousal` y etiquetas de ánimo. No tiene audio ni serie temporal; la unidad de
observación es la canción, no el instante; `download_date` es la fecha de scrapeo, así que
ordenar por ella daría una cronología falsa. Además es circular: valencia, activación y
moods salen todos del mismo modelo, no hay variable de entrada independiente. La licencia
cc-by-4.0 cubre el archivo de anotaciones, **no la música**, que es material comercial con
derechos reservados.

**MTG-Jamendo `raw_30s`** — descartado: recortes de 30 s (1.292 pasos a 43 Hz). El audio
completo solo viene en tars de cientos de GB; la descarga directa por pista desde Jamendo
lo vuelve innecesario.

---

## 5. Variables de la serie

Todas salen del mismo audio, una por frame de 23 ms.

| Variable | Qué es | Rol |
|---|---|---|
| `rms` | energía RMS del frame | **objetivo** |
| `centroide` | centroide espectral (Hz) | exógena — brillo del timbre |
| `rolloff` | roll-off espectral 85 % (Hz) | exógena |
| `zcr` | tasa de cruces por cero | exógena — proxy de percusión |
| `croma_00` … `croma_11` | energía por clase de altura | exógenas — armonía |

Mínimo de la pauta: ≥ 2 variables. Hay 16. Se parte con 4 (`rms`, `centroide`, `zcr`,
`rolloff`) y el croma queda fuera, como candidato a la extensión (sección 8).

---

## 5 bis. Entorno de ejecución: local, no Colab

| Recurso | Valor |
|---|---|
| GPU | NVIDIA GeForce RTX 4070, 12.282 MiB, driver 610.88 |
| CPU | 16 núcleos lógicos (torch usa 8 hilos) |
| RAM | 31,8 GB |
| Python | 3.12.0 |
| torch instalado | **2.9.1+cpu** — rueda sin CUDA |

La 4070 es bastante más rápida que la T4 que asume el enunciado, y entrenar local elimina
los cortes de sesión y el montaje de Drive. Pero hay que resolver una cosa y cuidar dos.

### Pendiente: instalar la rueda con CUDA

La GPU y el driver están bien; torch no la ve porque está instalada la compilación sin
CUDA. Ruedas disponibles para torch 2.9.1 / Python 3.12 / Windows: `cu126` (2,4 GB),
`cu128` (2,7 GB) y `cu130` (1,7 GB). Se elige **cu128**: es la compilación estándar de
torch 2.9 y la más probada; `cu130` es más nueva y más chica, pero con 10 días de plazo no
conviene estrenar.

```
pip install torch==2.9.1+cu128 --index-url https://download.pytorch.org/whl/cu128
```

No hay `torchvision` ni `torchaudio` instalados, así que no hay versiones que coordinar.
`torchcodec 0.8.1` depende de torch pero el notebook no lo usa; si se queja, se reinstala.
La compilación con CUDA también corre en CPU, así que no se pierde nada.

**El notebook funciona igual sin esto.** Se verificó que `torch.backends.cudnn.flags`,
que usa `input_gradient_profile`, no falla en CPU. Instalar CUDA es solo velocidad.

### Cuidado 1: `NUM_WORKERS` en Windows

La Celda 1 hace `NUM_WORKERS = 2 if DEVICE.type == 'cuda' else 0`. En Windows los procesos
lectores del DataLoader se crean con *spawn* y reimportan el módulo principal, que en un
notebook no existe como archivo: suele colgarse o fallar al serializar las clases
definidas en celdas. **Después de ejecutar la Celda 1, forzar `NUM_WORKERS = 0`.** La serie
son 22.767 × 4 flotantes, cabe entera en memoria y los lectores paralelos no aportan nada.

### Cuidado 2: dónde caen los checkpoints

`setup_storage()` intenta montar Google Drive, falla localmente (lo informa y sigue) y usa
`./lab2_opcionB` relativo al directorio del notebook. Conviene pasarle una ruta absoluta
dentro de `OpcionB/` para que los checkpoints y resultados queden junto al resto.

### Lo que esto habilita

Con la 4070 el costo de las 15 corridas entrenables (5 modelos × 3 largos de ventana) deja
de ser una restricción, y las pistas más largas vuelven a ser viables: *Menage A Trois*
con 36.517 pasos o *Aurora Borealis* con 60.625 no son un problema de cómputo. En CPU sí
lo habrían sido, porque una RNN sobre L=384 es inherentemente secuencial.

---
## 6. Qué hay que adaptar del código inicial

El notebook inicial trae mucho más de lo esperado: limpieza, regularización de frecuencia,
imputación, partición cronológica, escalado ajustado solo con train, ventanas deslizantes,
las 7 arquitecturas (2 líneas base + MLP + RNN + LSTM + GRU + Transformer), motor de
entrenamiento con registro de la norma del gradiente, perfil de gradiente respecto de la
entrada, experimento de largo de ventana, skill score y métricas por horizonte.

La adaptación es acotada. Celda 7.1:

```python
QUICK_DEMO = False
CONFIG = {
    "dataset_source": "csv",
    "dataset_name": "OpenTheSource",
    "csv_path": ".../datos/track_1131486.csv",
    "datetime_col": "tiempo",
    "features": ["rms", "centroide", "zcr", "rolloff"],
    "target": "rms",
    "units": "",
    "invalid_rules": {},          # no hay valores imposibles: todo sale de librosa
    "freq": "23220us",            # 43,0664 Hz
    "max_gap": 0,                 # 0 faltantes verificados
    "split": (0.70, 0.15, 0.15),
    "window": 96,                 # el compás
    "horizon": 86,                # 2,00 s
    "period": 96,                 # compás, para la línea base estacional
    "window_lengths": [24, 96, 384],
    "batch_size": 256,
}
```

**Truco del índice de fecha-hora:** el audio no tiene reloj. Se construye un índice
sintético regular a 23.220 us, que solo cumple el rol de eje temporal. Hay que declararlo
en la ficha: el tiempo es el del track, no una fecha del calendario. El paso real es
23,2199 ms, así que la diferencia es de etiquetado, no de datos.

**Consecuencia para el EDA:** los perfiles estacionales por hora/día/mes no aplican. Se
reemplazan por **perfil de energía por posición dentro del compás** (promediar el rms por
`índice mod 96`), que es el análogo musical y debería mostrar los golpes del patrón.

---

## 7. Hipótesis del experimento central (escribir ANTES de ejecutar)

Largos a comparar: **L = 24 (pulso), 96 (compás), 384 (frase de 4 compases)**, separados
por factor 4 y cada uno en una escala musical distinta. Tres o cuatro compases (288 y 384)
serían demasiado parecidos y el experimento no mediría nada.

- **H1 — memoria.** Al pasar de L=24 a L=384, la RNN simple se estanca o empeora mientras
  LSTM, GRU y Transformer mejoran: la RNN no puede propagar el gradiente 384 pasos.
- **H2 — parámetros.** El MLP mejora de 24 a 96 y empeora en 384, porque su entrada es un
  vector plano de L×4 y sobreajusta.
- **H3 — gradientes.** El perfil `|∂pérdida/∂x_t|` de la RNN cae exponencialmente hacia el
  pasado lejano; el del Transformer se mantiene casi plano, porque la atención conecta el
  paso 1 con el 384 en un salto.
- **H4 — margen sobre la ingenua.** *Reformulada con datos.* La vara a batir es la línea
  base estacional con MAE/sigma = 0,713 al horizonte H=86, lejos del 0,25 que indicaría un
  loop. Se espera por tanto **skill score positivo** para LSTM, GRU y Transformer. El
  riesgo original —que la repetición hiciera imbatible a la ingenua— quedó descartado por
  medición antes de entrenar.

---

## 8. Extensión (una, por ser grupo de 1)

Hay dos candidatas. La decisión está pendiente y depende del cómputo disponible.

### Opción A — El croma como contexto armónico  *(recomendada)*

Añadir las 12 variables de croma a las exógenas, pasando de 4 a 16 features, y medir si el
pronóstico de energía mejora.

Lo que hace fuerte a esta opción es que **la hipótesis no es «más variables ayudan»**, que
sería trivial y probablemente falsa, sino una predicción específica que sale del EDA:

> La ACF del croma tiene su pico en el rezago **688** (ocho compases), mientras la de `rms`
> los tiene en 86, 258 y 775 pasos. La armonía y la batería se repiten en escalas
> distintas.
> Por lo tanto el croma debería ayudar **solo cuando la ventana alcanza a contener su
> ciclo**: con L = 86 y L = 258 el ciclo armónico no entra, con L = 775 sí.

**Predicción falsable:** el croma mejora el RMSE en L = 775 y no hace nada en L = 86 ni en
L = 258. Si mejora parejo en los tres, la explicación no es armónica sino simple aumento de
capacidad; si no mejora en ninguno, la armonía no informa a la energía en esta pieza.

La extensión queda así atada al eje del experimento central, el largo de ventana, en vez de
ser un añadido lateral. Y justifica haber extraído el croma.

**Costo:** no hace falta repetir las 15 corridas. Basta la arquitectura ganadora de la Fase
B en los tres largos, con y sin croma: **6 entrenamientos**. En CPU son unas 3,2 h; en GPU,
minutos.

### Opción B — Atención contra autocorrelación

Extraer los pesos de atención del Transformer (`self_attn(..., need_weights=True)`) y
superponerlos sobre la ACF de la serie. Hipótesis: la atención se concentra en los rezagos
donde la ACF tiene picos, **86, 258 y 775 pasos**, es decir que el modelo redescubre por su
cuenta
la estructura métrica de la pieza.

**Costo: cero entrenamientos.** Reutiliza el Transformer ya entrenado en la Fase B, y el
código base ya calcula la ACF.

**Debilidad:** es descriptiva. Produce una figura que se interpreta sola, pero no un número
ni una decisión. Confirmar que el modelo aprendió la periodicidad es satisfactorio y no
cambia nada de lo que sigue.

### Cómo decidir

| | A — croma | B — atención |
|---|---|---|
| Entrenamientos extra | 6 | 0 |
| Costo en CPU | ~3,2 h | minutos |
| Resultado | una cifra y una hipótesis que se confirma o se refuta | una figura |
| Justifica el croma extraído | sí | no |
| Atada al experimento central | sí, por el largo de ventana | tangencialmente |

Si se instala CUDA, **A** sin discusión. Si hay que quedarse en CPU y el presupuesto de
cómputo queda ajustado después de la Fase E, **B** es la salida honesta y en ese caso hay
que corregir las cinco menciones que prometen el croma para la extensión.

*Suplente si ambas se complican:* intervalos de predicción con pérdida por cuantiles y su
cobertura real sobre el tramo de prueba.

---
## 9. Calendario

| Día | Fecha | Tarea | Estado |
|---|---|---|---|
| 1 | vie 5 dic | Elegir dataset: auditar, bajar 9, medir, extraer la serie | ✅ **hecho** |
| 2 | sáb 6 dic | Ficha del dataset + EDA completo con interpretaciones | |
| 3 | dom 7 dic | Adaptar Celda 7.1, correr `QUICK_DEMO = True` en Colab | |
| 4 | lun 8 dic | Escribir hipótesis en el notebook, lanzar Fase B | |
| 5 | mar 9 dic | Fase C: error por horizonte, tramos de mayor error | |
| 6 | mié 10 dic | Fases D y E: gradientes y experimento de ventanas | |
| 7–8 | jue 11 – vie 12 dic | Extensión: atención vs. ACF | |
| 9 | sáb 13 dic | Evaluación final en test, conclusiones, redacción | |
| 10 | dom 14 dic | Margen: reejecutar de principio a fin y revisar salidas | |
| — | lun 15 dic | **Entrega antes de 23:55** | |

El margen del día 10 no es opcional: el notebook debe llegar **ejecutado**, porque no se
vuelve a correr al corregir.

---

## 10. Riesgos y mitigación

| Riesgo | Señal temprana | Mitigación |
|---|---|---|
| ~~La pista no tiene batería~~ | — | **resuelto**: ACF pulso 0,576 y compás 0,561 |
| ~~Skill score ≈ 0~~ | — | **resuelto**: la vara quedó en 0,713, no en 0,25 |
| L=384 deja pocas ventanas | test de 3.415 pasos | 3.415 − 470 = 2.945 ventanas en test: suficiente |
| `NUM_WORKERS>0` cuelga en Windows | el entrenamiento no arranca | forzar `NUM_WORKERS = 0` tras la Celda 1 |
| 15 corridas entrenables tardan demasiado | épocas lentas | la RTX 4070 lo absorbe; si hiciera falta, `train_stride` > 1 solo en la búsqueda de hiperparámetros |

---

## 11. Pendientes

1. ~~Cómo se baja el audio~~ **resuelto**: `https://prod-1.storage.jamendo.com/?trackid=<n>&format=mp31`
2. ~~Tempo real y largos de ventana~~ **resuelto**: 107,7 BPM → L = [24, 96, 384]
3. **Licencia exacta y atribución de Open The Source.** Obtenerla de
   https://www.jamendo.com/track/1131486 — la ficha exige fuente, enlace y licencia, y hay
   que acreditar a Paolo Pavan.
4. **Instalar `torch==2.9.1+cu128`** para que la RTX 4070 se use. Sin esto todo corre en
   CPU, más lento pero funcional.
5. **Verificar el swing.** Los picos de ACF en 14 y 18 superan al del pulso (24). Confirmar
   con análisis de *onsets* si corresponden a la subdivisión swingueada 2:1 antes de
   afirmarlo en el EDA.
