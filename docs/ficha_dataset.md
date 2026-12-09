# Ficha del dataset

## Origen

| Campo | Valor |
|---|---|
| Obra | **Menage A Trois** |
| Autor | **John Russell** |
| Álbum | *Neopolitan* (publicado el 09-02-2016) |
| Plataforma | Jamendo, indexada en **MTG-Jamendo** |
| Identificador | `track_1373035` |
| Enlace | https://www.jamendo.com/track/1373035 |
| **Licencia** | **Creative Commons BY-NC-ND** |
| Etiquetas del autor | `#strings #jazz #guitar #jazzfusion` |
| Etiquetas de MTG-Jamendo | género: `fusion, jazz, jazzfusion, jazzrock` · instrumento: `bass, drums, guitar, horns, piano` |
| Duración | 14 min 8 s |

### Qué implica la licencia para este trabajo

La licencia tiene tres cláusulas y conviene revisarlas una por una, porque la tercera no
es trivial.

**BY (atribución).** Obliga a acreditar al autor. Se cumple: John Russell aparece en la
ficha, en el README, en el pie del banner y en las referencias.

**NC (no comercial).** Un laboratorio de magíster no tiene uso comercial. Se cumple.

**ND (sin obras derivadas).** Prohíbe distribuir adaptaciones de la obra. Por eso **ni el
audio ni las series extraídas se versionan**: están excluidos por `.gitignore` y los
scripts los regeneran desde la fuente. Quien clone el repositorio baja el audio de Jamendo
por su cuenta.

El único dato derivado que sí se publica es `assets/envolvente_banner.csv`: 2.924 valores
de energía RMS, equivalentes a 68 segundos de la grabación a 43 Hz. No es una adaptación
de la obra sino una **medición sobre ella** —una curva de volumen—, y de 2.924 escalares no
se puede reconstruir audio alguno. Si se prefiriera evitar la discusión por completo,
`assets/generar_banner.py` ya sabe sintetizar una envolvente equivalente cuando ese archivo
no está.

## Recolección

La obra no se recolectó: se eligió. MTG-Jamendo publica los metadatos de 55.609 pistas
Creative Commons (`raw.tsv`, `raw.meta.tsv`), sobre los que se filtró por género,
instrumentación y duración. De ahí salieron 17 candidatas, que se descargaron desde Jamendo
y se midieron. La selección completa está en `docs/ranking_candidatas.md`.

El audio llega como MP3 a 22.050 Hz, mono. De él se extraen 16 descriptores con `librosa`
cada 512 muestras (23,22 ms), lo que da una serie regular de 43,0664 pasos por segundo.

## Unidad de observación

**Un frame de audio de 23,22 ms.** No es la canción: es el instante.

Esto es lo que distingue este dataset de uno de clasificación musical, donde la unidad
sería la pista y habría miles de filas independientes. Acá hay **una sola serie** de 36.517
observaciones ordenadas, cada una dependiente de las anteriores. Es la misma estructura de
Jena Climate, que es una estación meteorológica y no un promedio de varias.

| | Valor |
|---|---|
| Observaciones | **36.517** |
| Variables | **16** |
| Datos faltantes | **0** |
| Frecuencia | 43,0664 Hz (23,2199 ms por paso) |
| Mínimo exigido por el enunciado | 10.000 pasos y 2 variables |

### El índice temporal es sintético

Una grabación no tiene fecha ni hora. El índice se construye con
`pd.date_range(start="2026-01-01", periods=36517, freq="23220us")`, que solo cumple el rol
de eje temporal regular. El paso real es 23,2199 ms y el declarado 23,220 ms: la diferencia
es de etiquetado, no de datos, y a lo largo de la serie acumula 36 ms.

**Consecuencia para el EDA:** los perfiles estacionales por hora del día, día de la semana
y mes no significan nada acá. Se reemplazan por el **perfil de energía según la posición
dentro del compás**, que es el análogo musical: promediar `rms` agrupando por
`índice mod 86` debería mostrar el patrón rítmico.

## Variable objetivo

**`rms`** — la energía de la señal en cada frame, o sea la envolvente de intensidad.

Se eligió sobre las alternativas por tres razones. Es **genuinamente numérica**: la
distancia entre dos valores significa algo, a diferencia de la altura tonal, donde un
semitono de error suena horrible y doce suenan casi bien. Es **densa y continua**: 43
valores por segundo, sin huecos ni eventos esporádicos. Y **lleva el ritmo adentro**: la
envolvente de energía sube con cada golpe y baja entre golpes, así que pronosticarla bien
exige haber aprendido el patrón rítmico, sin necesidad de etiquetarlo a mano.

## Variables

Se extraen **16** descriptores y el modelo usa **4**. Los 12 restantes son el croma y
quedan fuera del conjunto inicial y son candidatos a la extensión (ver `plan_trabajo.md`,
sección 8).

Las cuatro que entran al modelo **no son cuatro sensores distintos**: son cuatro formas de
medir **el mismo instante de audio**. La analogía es una estación meteorológica, que en un
mismo momento registra temperatura, presión y humedad.

| Variable | Qué mide, en concreto | Unidad | Rol |
|---|---|---|---|
| `rms` | Cuán fuerte suena. Sube con cada golpe, baja en los silencios. | amplitud, 0 a 1 | **objetivo** |
| `centroide` | Dónde está el centro de gravedad del espectro. Alto = brillante (platillos, piano agudo); bajo = oscuro (bajo, bombo). | Hz | exógena |
| `zcr` | Cuántas veces la onda cruza el cero. Alto en sonidos ruidosos o percusivos; bajo en notas sostenidas. | proporción, 0 a 1 | exógena |
| `rolloff` | Frecuencia bajo la cual está el 85 % de la energía. Hasta dónde llega el contenido agudo. | Hz | exógena |
| `croma_00` … `croma_11` | Energía en cada clase de altura (do, do♯, re, …), sumando todas las octavas. Es, en la práctica, qué acorde suena. | proporción | candidato a la extensión |

![Las cuatro variables sobre un tramo de 8 segundos](../reports/figures/variables_explicadas.png)

La figura las muestra alineadas sobre los mismos 8 segundos. En el segundo 2,8 la energía
salta y las otras tres caen a la vez: entra la base rítmica —bajo y bombo, que son
graves— y el centro de gravedad del espectro se desploma. Se genera con
`scripts/07_figura_variables.py`.

Las tres exógenas no se incluyen por costumbre sino porque se verificó que **anticipan** al
objetivo. La correlación con rezago entre cada una y `rms` llega a |r| = 0,24 con
adelantos de hasta 3,85 s, lo que significa que un cambio de timbre precede a un cambio de
energía y el modelo tiene de dónde agarrarse.

El croma queda fuera de las features iniciales. Su ACF tiene
un pico de +0,623 en 688 pasos, ocho compases: la progresión armónica se repite en una
escala distinta a la de la batería.

## Sesgos y limitaciones

**Una sola obra, un solo intérprete.** Es la limitación principal y es deliberada: la
partición cronológica exige continuidad, y concatenar pistas volvería arbitrario el orden
e introduciría discontinuidades falsas. El precio es que los resultados describen *esta*
grabación. Nada permite extrapolarlos a otro tempo, otra instrumentación u otro género sin
repetir el experimento.

**Un solo tempo.** 120,2 BPM constantes. El modelo nunca ve un cambio de tempo, así que no
puede aprender a adaptarse a uno.

**Sesgo del catálogo.** MTG-Jamendo es música Creative Commons de artistas independientes,
mayoritariamente europeos. No es una muestra representativa del jazz grabado: el jazz
comercial no circula bajo estas licencias. Se documentó además que el catálogo carece por
completo de etiquetas de anime, J-pop y city pop, y que su material japonés y de
videojuegos es casi todo ambiente sin percusión.

**Sesgo de selección.** La pista se eligió maximizando la prominencia de los picos de la
ACF. Eso favorece deliberadamente la música métricamente regular, que es lo que el
experimento central necesita, pero significa que el dataset no es una muestra aleatoria del
jazz fusion sino el caso más favorable dentro de 17 candidatas.

**Compresión con pérdida.** El audio es MP3, no PCM sin comprimir. La compresión altera el
contenido espectral en las frecuencias altas, lo que afecta sobre todo al `rolloff` y al
`centroide`. El `rms`, que integra toda la banda, es el descriptor menos sensible a esto.

## Pregunta del problema

> Dada la evolución reciente de la energía y el timbre de una grabación de jazz fusion con
> batería en vivo, ¿se puede pronosticar su envolvente de energía durante el próximo ciclo
> de dos segundos, y cuánto pasado necesita cada arquitectura para lograrlo?

### Para qué sirve pronosticar esto

El problema de fondo es que **cualquier sistema que tenga que responder a la música en
tiempo real llega tarde si solo reacciona**:

- Un **sistema de acompañamiento automático** tiene que tocar junto al músico. Si espera a
  oír el golpe para responder, entra después de él. Es un problema clásico del área y la
  formulación habitual lo resume en tres etapas: escuchar, predecir y tocar. Sin la etapa
  intermedia la respuesta llega tarde.
- Un **control automático de ganancia** tiene que bajar el volumen antes de que llegue un
  pico fuerte, para que la señal no sature. Si espera a detectar el pico, lo baja cuando
  el pico ya salió. La industria lo resolvió con *lookahead*: los compresores de estudio
  retrasan la señal unos milisegundos para ver el pico antes de que llegue al oyente. Es
  una solución que requiere acceso al futuro de la señal, y por eso no sirve en vivo.

Los dos necesitan anticipar en vez de reaccionar, y anticipar la intensidad es exactamente
pronosticar esta curva. Estructuralmente es el mismo planteo que pronosticar la curva de
carga de una red eléctrica, donde hay que preparar la generación antes de que suba la
demanda.

**Este laboratorio no construye ninguna de esas aplicaciones.** Resuelve el núcleo común a
todas: dada la historia reciente, anticipar la intensidad.

La segunda mitad de la pregunta es la que da contenido al experimento central. Como la
música tiene estructura en escalas separadas —el pulso, el compás y la frase—, los tres
largos de ventana se leen de los picos de la autocorrelación en lugar de elegirse a dedo, y
comparar el rendimiento entre ellos mide directamente hasta dónde alcanza a aprovechar el
pasado cada arquitectura.

**Lo que este trabajo no es:** no genera música ni compone. Pronostica el *groove*, la forma
de la energía en el tiempo, que es pronóstico de series de tiempo.
