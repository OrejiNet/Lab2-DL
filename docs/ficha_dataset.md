# Ficha del dataset

## Origen

Cuatro grabaciones de jazz fusion del catálogo **MTG-Jamendo**, de **dos artistas** y
**tres álbumes** distintos.

| | Obra | Artista | Álbum (fecha) | Identificador | Pasos | Duración |
|---|---|---|---|---|---|---|
| 1 | **Menage A Trois** | John Russell | *Neopolitan* (03-09-2016) | `track_1373035` | 36.517 | 14,13 min |
| 2 | **On The Take** | John Russell | *Neopolitan* (03-09-2016) | `track_1373037` | 39.937 | 15,46 min |
| 3 | **Bohemian Grove** | John Russell | *Silver* (20-08-2016) | `track_1369712` | 36.166 | 14,00 min |
| 4 | **Sera d'Ottobre** *(reservada)* | Angus | *revised & corrected vol.3* (18-12-2013) | `track_1088103` | 47.372 | 18,33 min |

Enlaces: [1373035](https://www.jamendo.com/track/1373035) ·
[1373037](https://www.jamendo.com/track/1373037) ·
[1369712](https://www.jamendo.com/track/1369712) ·
[1088103](https://www.jamendo.com/track/1088103)

Etiquetas de MTG-Jamendo:

| Obra | Género | Instrumentación |
|---|---|---|
| Menage A Trois | `fusion, jazz, jazzfusion, jazzrock` | `bass, drums, guitar, horns, piano` |
| On The Take | `fusion, jazz, jazzfusion` | `bass, drums, guitar, horns, piano` |
| Bohemian Grove | `pop, progressiverock, rock` | `bass, drums, guitar, keyboards` |
| Sera d'Ottobre | `jazz, jazzfunk, jazzfusion` | `bass, drum, mandolin, piano` |

> **Las etiquetas del catálogo tienen ruido.** *Bohemian Grove* aparece como
> `pop, progressiverock, rock`, pese a ser del mismo artista y del mismo período que las
> otras dos de John Russell. No se seleccionó por su etiqueta sino por su autocorrelación,
> y el EDA confirma que comparte estructura métrica con ellas. Es un recordatorio de que
> las etiquetas de MTG-Jamendo son de los propios artistas y no de un criterio uniforme.

### Licencias

Las cuatro son **Creative Commons 3.0**, y la licencia exacta de cada una viene dentro
del propio MP3, en su etiqueta de copyright:

| Obra | Licencia |
|---|---|
| Menage A Trois | CC BY-NC-ND 3.0 |
| On The Take | CC BY-NC-ND 3.0 |
| Bohemian Grove | CC BY-NC-ND 3.0 |
| Sera d'Ottobre | CC BY-ND 3.0 |

Las dos permiten copiar y redistribuir la obra **sin modificar**, con atribución; la NC
agrega que el uso no sea comercial, y un laboratorio de magíster no lo es. Lo que la
cláusula **ND** prohíbe es distribuir obras derivadas. Eso define qué se publica:

**El audio está en el repositorio**, en `audio/`, sin modificar y con la atribución de
cada pista en `audio/ATRIBUCION.md`. Jamendo acredita la cuarta a *Angus & Friends*.

**Las series extraídas no se versionan.** Si una serie de descriptores calculada del
audio cuenta como obra derivada es una zona gris, y para no depender de esa lectura no
se publican. `scripts/02_extraer_serie.py` las regenera desde los MP3, y la regeneración
es exacta: difiere de las series que usaron los notebooks en el orden de 10⁻⁸.

El único dato derivado que se publica es `assets/envolvente_banner.csv`: 2.924 valores de
energía, 68 segundos a 43 Hz. No es una adaptación de la obra sino una **medición sobre
ella** —una curva de volumen—, y de 2.924 escalares no se reconstruye audio alguno.

## Recolección

Las obras no se recolectaron: se eligieron. MTG-Jamendo publica los metadatos de 55.609
pistas (`raw.tsv`, `raw.meta.tsv`), sobre los que se filtró por género, instrumentación y
duración. De ahí salieron 17 candidatas, que se descargaron y se midieron. La selección
completa está en `docs/ranking_candidatas.md`.

**Por qué cuatro y no una.** La primera versión de este trabajo usaba una sola grabación,
argumentando que la partición cronológica exige continuidad. El profesor advirtió que con
una sola pista no hay forma de distinguir la estructura del género de las particularidades
de esa canción, y tres diagnósticos le dieron la razón:

1. Los tres largos de ventana que se habían elegido resultaron ser un artefacto del rango
   de búsqueda. Solo al comparar varias grabaciones aparecieron los que se repiten.
2. El tramo de prueba repetía material del entrenamiento. En jazz el tema se toca al
   principio, vienen los solos y al final se repite el tema, y el tramo de prueba era el
   final: el parecido con su propio entrenamiento da 0,75 contra 0,56 con otra grabación
   usada como control.
3. La relación entre las variables exógenas y el objetivo, que parecía estable, cambia de
   signo entre grabaciones.

El audio llega como MP3 a 22.050 Hz, mono. De él se extraen 16 descriptores con `librosa`
cada 512 muestras (23,22 ms), lo que da series regulares de 43,0664 pasos por segundo.

## Unidad de observación

**Un frame de audio de 23,22 ms.** No es la canción: es el instante.

Esto distingue el problema de uno de clasificación musical, donde la unidad sería la pista
y habría miles de filas independientes. Acá hay **cuatro series** de observaciones
ordenadas, cada una dependiente de las anteriores **dentro de su grabación**. Entre
grabaciones no hay continuidad alguna, y de ahí sale la exigencia central del
preprocesamiento: ninguna ventana puede cruzar de una pista a otra.

| | Valor |
|---|---|
| Series | **4** |
| Observaciones totales | **159.992** (61,9 min) |
| De las que entran al modelo | **112.620** (43,6 min, las tres primeras) |
| Variables | **16** por serie |
| Datos faltantes | **0** |
| Frecuencia | 43,0664 Hz (23,2199 ms por paso) |
| Mínimo exigido por el enunciado | 10.000 pasos y 2 variables |

### El índice temporal es sintético

Una grabación no tiene fecha ni hora. Cada serie recibe su propio índice con
`pd.date_range(start="2026-01-01", periods=n, freq="23220us")`, que solo cumple el rol de
eje temporal regular. El paso real es 23,2199 ms y el declarado 23,220 ms: la diferencia es
de etiquetado, no de datos, y acumula 2,1 ms en la grabación más larga.

**Consecuencia para el EDA:** los perfiles estacionales por hora del día, día de la semana
y mes no significan nada acá. Se reemplazan por el **perfil de energía según la posición
dentro del compás**, que es el análogo musical. Y ese reemplazo trajo el hallazgo
principal del EDA: el compás **no mide un número entero de pasos**, así que agrupar por
`índice mod 172` desalinea el promedio y aplana el perfil.

## Variable objetivo

**`rms`** — la energía de la señal en cada frame, o sea la envolvente de intensidad.

Se eligió sobre las alternativas por tres razones. Es **genuinamente numérica**: la
distancia entre dos valores significa algo, a diferencia de la altura tonal, donde un
semitono de error suena horrible y doce suenan casi bien. Es **densa y continua**: 43
valores por segundo, sin huecos ni eventos esporádicos. Y **lleva el ritmo adentro**: la
envolvente sube con cada golpe y baja entre golpes, así que pronosticarla bien exige haber
aprendido el patrón rítmico, sin necesidad de etiquetarlo a mano.

Su nivel difiere bastante entre grabaciones, y eso es parte del problema:

| Obra | media | sd | tempo | compás medido |
|---|---|---|---|---|
| Menage A Trois | 0,106 | 0,049 | 120 BPM | 86,132 pasos |
| On The Take | 0,130 | 0,052 | 60 BPM | 172,266 pasos |
| Bohemian Grove | 0,180 | 0,086 | 60 BPM | 172,259 pasos |
| Sera d'Ottobre | 0,093 | 0,032 | 110 BPM | 93,965 pasos |

## Variables

| Variable | Qué mide | Rol |
|---|---|---|
| `rms` | energía de la señal en el frame | **objetivo** |
| `centroide` | centroide espectral, el "brillo" del timbre | exógena |
| `rolloff` | frecuencia bajo la cual está el 85 % de la energía | exógena |
| `zcr` | tasa de cruces por cero, proxy de contenido percusivo | exógena |
| `croma_00` … `croma_11` | energía por clase de altura (do, do♯, re, …) | disponibles |

Las tres exógenas se incluyen porque **anticipan** al objetivo: la correlación con rezago
llega a |r| = 0,44 con adelantos de hasta 3,85 s, de modo que un cambio de timbre precede a
un cambio de energía.

> **Pero la relación no es fija.** Con una sola grabación parecía negativa y estable. Con
> las cuatro, la magnitud se repite —|r| entre 0,21 y 0,44 en las doce combinaciones— pero
> **el signo cambia**: `rolloff` da −0,215 en una grabación y +0,374 en otra. Las exógenas
> aportan información, pero el modelo no puede dar por supuesta una dirección. El detalle
> está en A.8.

El croma queda fuera de las variables iniciales y disponible para la extensión. Su
autocorrelación tiene su máximo más prominente en **689 pasos** en las tres grabaciones de
entrenamiento (+0,790, +0,738 y +0,507), o sea la frase de cuatro compases: la progresión
armónica se repite en una escala distinta a la de la batería.

## Sesgos y limitaciones

**Tres de las cuatro son del mismo artista.** John Russell aporta tres grabaciones y dos de
ellas son del mismo álbum. Es la limitación principal: lo que se repita entre esas tres
puede ser del género o puede ser de su forma de tocar. Por eso la cuarta, de otro artista,
se reserva entera y nunca entra al entrenamiento: es la única medición que distingue
"aprendió jazz fusion" de "aprendió este disco".

**Las ventanas no están alineadas con la métrica de la pista reservada.** Los tres largos
—172, 689 y 2067 pasos— salen del compás de las grabaciones de entrenamiento. *Sera
d'Ottobre* tiene un compás de 94 pasos, y en 172 y 689 su autocorrelación es **negativa**.
Con su propio compás la razón 1:4:12 reaparece, así que lo que generaliza es la razón y no
el número de pasos. Una ventana es un tramo de historia y no una rejilla de promediado, de
modo que el modelo puede funcionar igual, pero es una razón para esperar que la prueba
externa sea la difícil.

**Poca variedad de tempo.** 120, 60, 60 y 110 BPM. Las tres de entrenamiento comparten el
compás dentro de 0,007 pasos, porque la primera va exactamente al doble de tempo que las
otras dos. El modelo prácticamente no ve variedad métrica al entrenar.

**Sesgo del catálogo.** MTG-Jamendo es música Creative Commons de artistas independientes,
mayoritariamente europeos. No es una muestra representativa del jazz grabado: el jazz
comercial no circula bajo estas licencias. El catálogo carece además por completo de
etiquetas de anime, J-pop y city pop, y su material japonés y de videojuegos es casi todo
ambiente sin percusión.

**Sesgo de selección.** Las pistas se eligieron maximizando la prominencia de los máximos
de la autocorrelación. Eso favorece deliberadamente la música métricamente regular, que es
lo que el experimento central necesita, pero significa que el dataset no es una muestra
aleatoria del jazz fusion sino el caso más favorable dentro de 17 candidatas.

**Compresión con pérdida.** El audio es MP3, no PCM sin comprimir. La compresión altera el
contenido espectral en las frecuencias altas, lo que afecta sobre todo al `rolloff` y al
`centroide`. El `rms`, que integra toda la banda, es el descriptor menos sensible a esto.

## Pregunta del problema

> Dada la evolución reciente de la energía y el timbre de una grabación de jazz fusion con
> batería en vivo, ¿se puede pronosticar su envolvente de energía durante los próximos dos
> segundos; cuánto pasado necesita cada arquitectura para lograrlo; y lo aprendido en unas
> grabaciones, ¿sirve en otra que el modelo nunca vio?

Las tres partes se miden por separado. La primera contra dos varas ingenuas. La segunda es
el experimento central: como la música tiene estructura en escalas separadas —el compás, la
frase y el chorus—, los tres largos de ventana se leen de los máximos de la autocorrelación
en lugar de elegirse a dedo, y comparar el rendimiento entre ellos mide hasta dónde alcanza
a aprovechar el pasado cada arquitectura. La tercera es la pista reservada, y es la que la
primera versión de este trabajo no podía responder.

**Para qué sirve.** Pronosticar la energía dos segundos hacia adelante es lo que necesita
cualquier sistema que deba responder a música en vivo: si el baterista pega más fuerte en
el estribillo, algo tiene que compensar el volumen antes de que el golpe llegue, porque un
ajuste que espera a oírlo ya llegó tarde.

**Lo que este trabajo no es:** no genera música ni compone. Pronostica el *groove*, la
forma de la energía en el tiempo, que es pronóstico de series de tiempo.
