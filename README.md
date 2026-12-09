<p align="center">
  <img src="assets/groovecast_banner.png" alt="GrooveCast — pronóstico de la envolvente de energía en jazz fusion" width="840">
</p>

# Laboratorio 2 — Visión, Secuencias y Agentes con Deep Learning

Curso: **Fundamentos de Aprendizaje Profundo y Aplicaciones** — Semestre 2-2026
Profesor: Francisco Muñoz (`francisco.munoz.b@usach.cl`)
Entrega: **15 de diciembre de 2026, 23:55**

| | |
|---|---|
| N° de grupo | **6** |
| Integrante | **Cristopher Angulo Ahumada** (trabajo individual) |
| Opción | **B — Modelado de Secuencias** (RNN, LSTM, GRU y Transformers) |
| Dataset | **MTG-Jamendo** → una pista continua, Creative Commons |
| Pista | *Menage A Trois*, John Russell — [jamendo.com/track/1373035](https://www.jamendo.com/track/1373035) |
| Serie | **36.517 pasos × 16 variables**, 0 faltantes (mínimo exigido: 10.000 × 2) |
| Extensiones | **1** (lo que corresponde a un grupo de 1 integrante) |
| Hardware | Local — NVIDIA RTX 4070 12 GB |
| Estado | 🚧 **En curso** — dataset y EDA cerrados, modelos en ejecución |

---

## El problema

Tomo una grabación de jazz fusion y mido su **energía**: cuán fuerte suena en cada
instante. Esa magnitud sube y baja a dos escalas distintas.

- Con los **golpes de la batería**, que es cuestión de décimas de segundo.
- Con las **secciones de la pieza**, que son sus partes estructurales —el tema, un solo, el
  retorno al tema, el cierre— y duran de decenas de segundos a minutos.

El problema es, parado en un instante cualquiera, **pronosticar cómo va a seguir esa curva
durante los próximos dos segundos**.

![El problema y las tres ventanas](reports/figures/problema_y_ventanas.png)

### Para qué sirve

Pensemos en una puesta en escena. Estoy tocando la guitarra y atrás hay una batería. Cuando
llega el estribillo el baterista pega más fuerte y la guitarra queda tapada, así que
alguien tiene que compensar: subir la guitarra o bajar la batería para que se siga
escuchando todo.

Hacer eso automáticamente choca con un problema de tiempo. Si el sistema espera a oír que
la batería subió, actúa cuando la guitarra **ya quedó tapada**. Y mover el volumen no es
instantáneo, así que el ajuste tiene que estar hecho cuando el golpe llega, no después.

```
ahora                        viene un pasaje fuerte en 2 s
  │                                     │
  ├── el modelo lo pronostica           │
  ├── se decide compensar               │
  ├── el volumen empieza a moverse      │
  │                                     │
  └─────────────────────────────────────┴── el pasaje llega con la mezcla
                                            ya equilibrada
```

Con un pronóstico la decisión se toma antes. Es lo mismo que **frenar antes de una curva**:
lo útil no es enterarse de que hay una curva, es poder frenar a tiempo. La predicción no
sirve para **saber** algo, sirve para **decidir** algo que tiene que estar hecho antes de
que el evento ocurra.

Que el problema es real lo confirma cómo se resuelve hoy en estudio: los compresores
**retrasan la señal** unos milisegundos, lo que se llama *lookahead*, para ver lo que viene
antes de que llegue al oyente. O sea que la solución existente también necesita conocer el
futuro, solo que lo consigue haciendo esperar. En vivo eso no se puede.

Acá no se construye ese sistema. El trabajo se queda en el problema de pronóstico que tiene
debajo: anticipar cuánta energía viene, a partir de la historia reciente.

### Lo que NO es

No genera música ni compone. Y no es un modelo general de jazz: es **una sola grabación**, y
lo que el modelo aprende es el *groove* de esa pieza.

### Por qué una sola grabación

**La razón es la partición cronológica**, que el enunciado exige. Al concatenar varias
pistas, el orden deja de ser el del tiempo y pasa a ser el que uno eligió al pegarlas, que
es arbitrario. Y en cada unión aparece un salto brusco que el modelo leería como un evento
musical real, cuando en realidad es solo la costura.

Con una sola grabación nada de eso ocurre. La grabación dura 14,13 minutos y la partición
es 70/15/15, de modo que cada tramo es un intervalo continuo de la pieza:

| Tramo | Pasos | Minutos | Desde → hasta |
|---|---|---|---|
| Entrenamiento | 25.561 | 9,89 | min 0,00 → 9,89 |
| Validación | 5.477 | 2,12 | min 9,89 → 12,01 |
| Prueba | 5.479 | 2,12 | min 12,01 → 14,13 |

El tramo de prueba son **los últimos 2,12 minutos de la grabación**, es decir literalmente
el futuro del tramo de entrenamiento.

**No es una excepción inventada para este caso.** Las series que sugiere el enunciado son
todas de una sola fuente —demanda eléctrica, caudales, calidad del aire, telemetría de un
sensor— y ninguna concatena mediciones de lugares distintos. El dataset de demostración del
código inicial tampoco: Jena Climate no es "el clima" en general, es una estación
meteorológica concreta, en Jena, registrando de forma continua entre 2009 y 2016.

Puesto al lado, el paralelo es exacto:

| | Jena Climate | Esta grabación |
|---|---|---|
| Fuente | una estación | una grabación |
| Tramo | continuo, 2009–2016 | continuo, 14 minutos |
| Muestreo | cada 10 minutos | cada 23,22 ms |
| Registros | ~420.000 | 36.517 |
| Variables | 14 del mismo instante | 16 del mismo instante |
| Objetivo | temperatura | energía |
| Exógenas | presión, humedad, viento | centroide, `zcr`, `rolloff` |

Lo único que cambia de verdad es la frecuencia de muestreo.

El precio es que los resultados describen esta grabación y no el jazz en general. Está
declarado como la limitación principal en la [ficha del dataset](docs/ficha_dataset.md).

---

## ¿Por qué es un problema de series de tiempo?

Verificado, no asumido. Si las observaciones fueran independientes entre sí, una línea base
ingenua temporal no serviría de nada: predecir *"el próximo compás suena como el anterior"*
daría lo mismo que predecir el promedio.

| Predictor | MAE / σ |
|---|---|
| Predecir siempre la media | 0,795 |
| **El compás anterior** | **0,558** |
| El compás anterior, sobre la serie **barajada** | **1,108** |

La ingenua temporal reduce el error un **30 %**. El control es barajar la misma serie, lo
que conserva media, varianza y distribución y **solo destruye el orden**: barajada, la
ingenua pasa a ser peor que la media. Toda la ventaja venía del orden temporal.

Hay dos indicios más que apuntan a lo mismo. La **autocorrelación** no decae sin más: tiene
picos en rezagos concretos, lo que significa que la dependencia con el pasado se concentra
en escalas determinadas y no es una suavidad general de la señal.

Y la prueba **ADF** rechaza la hipótesis de raíz unitaria en las cuatro variables (`rms`,
`centroide`, `zcr`, `rolloff`): la serie **no se aleja sin volver**, como haría el precio de
una acción, sino que su nivel se mantiene estable. Eso importa porque una serie que se aleja
así también *parece* depender de su pasado, pero por una razón falsa: cada valor se parece
al anterior solo porque el conjunto se desplaza despacio, sin que haya ninguna estructura
que se repita.

Se reproduce con `python -P scripts/08_prueba_serie_tiempo.py`.

---

## Las variables

Se extraen **16 descriptores** del audio y el modelo usa **4**. Los otros 12 son el croma y
quedan como candidatos a la extensión.

Las cuatro que entran al modelo **no son cuatro sensores distintos**: son cuatro formas de
medir **el mismo instante de audio**, igual que una estación meteorológica registra
temperatura, presión y humedad en el mismo momento. Cada frame de 23,22 ms se mide así:

| Variable | Qué mide, en concreto | Unidad | Rol |
|---|---|---|---|
| `rms` | Cuán fuerte suena. Sube con cada golpe, baja en los silencios. | amplitud, 0 a 1 | **objetivo** |
| `centroide` | Dónde está el centro de gravedad del espectro. Alto = brillante (platillos, piano agudo); bajo = oscuro (bajo, bombo). | Hz | exógena |
| `zcr` | Cuántas veces la onda cruza el cero. Alto en sonidos ruidosos o percusivos; bajo en notas sostenidas. | proporción | exógena |
| `rolloff` | Frecuencia bajo la cual está el 85 % de la energía. Hasta dónde llega el contenido agudo. | Hz | exógena |
| `croma_00`…`11` | Energía en cada clase de altura (do, do♯, re…). En la práctica, qué acorde suena. | proporción | candidato a la extensión |

El modelo recibe las cuatro y devuelve solo `rms`. Esa asimetría es lo que define el
reparto: `rms` entra como parte del pasado **y** sale como pronóstico, mientras que las
otras tres solo entran. Por eso son exógenas.

![Las cuatro variables](reports/figures/variables_explicadas.png)

En el **segundo 2,8** se ve por qué las exógenas aportan: la energía salta hacia arriba y
las otras tres caen al mismo tiempo, porque entra la base rítmica —bajo y bombo, que son
graves— y el centro de gravedad del espectro se desploma.

Eso no es casualidad, está medido: las tres correlacionan con la energía **a rezago**, hasta
|r| = 0,24 con casi cuatro segundos de adelanto, y la correlación es **negativa**. El brillo
funciona como aviso anticipado de una caída de intensidad. Si hubieran salido planas no se
habrían incluido.

---

## Las ventanas

> **Los largos van en PASOS, no en segundos.** La conversión es
> **1 paso = 23,22 ms**, o sea **43,0664 pasos = 1 segundo**.

El modelo recibe los últimos **L** pasos y devuelve los próximos **H**. El horizonte es
siempre el mismo; lo que cambia entre configuraciones es cuánto pasado mira.

| | Pasos | Segundos | Compases |
|---|---|---|---|
| Horizonte `H` | 86 | 2,00 | 1 |
| Ventana corta `L` | 86 | 2,00 | 1 |
| Ventana media `L` | 258 | 5,99 | 3 |
| Ventana larga `L` | 775 | 18,00 | 9 |

Los tres largos **no se eligieron a mano**: son los tres picos más prominentes de la
autocorrelación de la señal, exigiendo separación de al menos 3× entre ellos
(`scripts/06_elegir_ventanas.py`).

> **Qué es la autocorrelación.** Es un concepto de series de tiempo, no musical: se
> correlaciona la serie consigo misma desplazada *k* pasos, para todos los rezagos. Si hay
> un golpe cada 86 pasos, la energía de ahora se parece a la de hace 86 pasos y aparece un
> pico en ese rezago.
>
> Lo relevante es que **el cálculo no sabe nada de música**. Solo compara la serie consigo
> misma. Que sus picos caigan en uno, tres y nueve compases es la evidencia de que la
> estructura métrica está en los datos, no que se la haya impuesto al elegir los
> parámetros. Sus prominencias sobre el fondo local son +0,374, +0,346
y +0,359, casi iguales, lo que hace que los tres estén igual de bien sustentados.

Esa comparación **es** el experimento central. Con 2 segundos el modelo ve un compás: puede
aprender el patrón de la batería, pero no sabe en qué parte de la frase musical está. Con 18
ve la frase completa. La pregunta es si cada arquitectura aprovecha ese contexto o
simplemente lo arrastra, que es la pregunta del desvanecimiento del gradiente planteada
sobre un caso concreto.

---

## Un hallazgo del EDA: las secciones mueven la distribución

![Secciones y desplazamiento](reports/figures/secciones_y_desplazamiento.png)

La pieza cambia de sección en el **minuto 9,59**, con un salto de **0,93 σ** en la energía
media. La frontera entrenamiento/validación cae en el minuto 9,89, **18 segundos después**,
que en la unidad de la serie son 775 pasos.

La consecuencia es que de los 9,89 minutos de entrenamiento, solo los últimos 18 segundos
—un **3 %**— pertenecen a la sección fuerte. El modelo entrena con la parte tranquila y se
valida entera con la otra: un desplazamiento de **+1,60 σ**.

El tramo de prueba, además, cruza **otra** frontera de sección (−2,10 σ) y termina con el
fundido final, un régimen de energía casi nula que el modelo nunca vio entrenando.

No se corrige. Reubicar el corte para esquivar el quiebre sería elegir la partición mirando
los datos, que invalida la evaluación tanto como barajar. Se declara y se usa al
interpretar.

---

## Configuración

| Parámetro | Valor | De dónde sale |
|---|---|---|
| Frecuencia | 43,0664 Hz (sr 22.050, hop 512) | **1 paso = 23,22 ms**; 43 pasos = 1 s |
| `features` | `rms`, `centroide`, `zcr`, `rolloff` | las 3 exógenas anticipan al objetivo |
| `window_lengths` | **[86, 258, 775] pasos** = 2,00 / 5,99 / 18,00 s | los 3 picos más prominentes de la ACF |
| `period` / `horizon` | 86 / 86 (2,00 s) | el ciclo detectado por suma armónica |
| Partición | 70/15/15 cronológica | 25.561 / 5.478 / 5.478 pasos |
| Vara a batir | **0,558** (ingenua estacional) | muy por encima del 0,25 que indicaría un bucle |

La selección del dataset está en [`docs/plan_trabajo.md`](docs/plan_trabajo.md), y el
ranking completo de las 17 candidatas medidas, con sus `window_lengths` ya calculadas y el
motivo de cada descarte, en [`docs/ranking_candidatas.md`](docs/ranking_candidatas.md).

---

## Estructura

```
assets/      generador del banner y el fragmento de envolvente que usa
audio/       los mp3 (ignorados por git: 145 MB de terceros)
datos/       las series extraídas (ignoradas: se regeneran con el script 02)
docs/        ficha del dataset, plan de trabajo, ranking, referencias, enunciado
notebooks/   00 es el código base del profesor; 01 es el trabajo
reports/     figuras y tablas generadas
scripts/     la cadena de selección, extracción y análisis del dataset
```

## Reproducir

```bash
pip install -r requirements.txt
# torch con CUDA (la rueda de PyPI es la de CPU):
pip install torch==2.9.1+cu128 --index-url https://download.pytorch.org/whl/cu128

cd scripts
python -P 01_descargar_audio.py --todas --ronda2   # 17 pistas desde Jamendo, ~145 MB
python -P 03_comparar_candidatas.py                # mide y rankea las 17
python -P 02_extraer_serie.py ../audio/track_1373035.mp3   # genera el CSV
python -P 05_contenido_musical.py                  # armonía, timbre, correlación con rezago
python -P 06_elegir_ventanas.py                    # los 3 largos, desde la ACF
python -P 08_prueba_serie_tiempo.py                # la prueba del barajado
python -P 07_figura_variables.py                   # figuras explicativas
python -P 09_figura_ventanas.py
python -P 10_figura_secciones.py
```

Se usa `python -P` y no `-I`: `-P` evita cargar módulos desde el directorio de trabajo, que
es la protección que importa, sin excluir el *site-packages* de usuario donde vive
`decorator`, una dependencia de `librosa`.

### El audio no se versiona

Las 17 pistas son Creative Commons de Jamendo y la licencia de la elegida es **CC BY-NC-ND**,
cuya cláusula *nd* prohíbe distribuir obras derivadas. Ni el audio ni las series extraídas
se versionan: los scripts los regeneran desde la fuente.

---

## Cómo se eligió la pista: cinco criterios, cuatro corregidos

Se auditaron de oído y se midieron 17 candidatas. El criterio falló y se corrigió cuatro
veces, y cada corrección está documentada en el código:

1. **Oído** — descarta lo plano, pero no distingue "tiene batería" de "tiene batería
   métricamente regular".
2. **ACF cruda** — engañosa: premia señales sostenidas. Una pista salió primera con 0,776
   teniendo la ACF alta en *todos* los rezagos y ningún pico real.
3. **Prominencia sobre el fondo local** — mide estructura rítmica de verdad.
4. **Período por suma armónica** — corrige a `librosa.beat_track`, que erraba el compás por
   2 pasos y hacía caer la medición de la frase dentro de un valle.
5. **Tres picos prominentes separados ≥ 3×** — sin intentar nombrar el compás, que era la
   fuente del error de octava.

Coincidencia entre oído y medición: **5 de 5**. Las cinco pistas descartadas escuchando
quedaron todas en la mitad inferior del ranking.

## Referencias

En [`docs/REFERENCIAS.md`](docs/REFERENCIAS.md), 20 entradas con DOI y la indicación de
dónde se usa cada una.
