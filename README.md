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
| Dataset | **MTG-Jamendo** → cuatro grabaciones de jazz fusion, Creative Commons |
| Pistas | tres de John Russell para entrenar y *Sera d'Ottobre* (Angus) reservada — ver [`audio/ATRIBUCION.md`](audio/ATRIBUCION.md) |
| Serie | **159.992 pasos × 16 variables** en cuatro series, 0 faltantes (mínimo exigido: 10.000 × 2) |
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

No genera música ni compone. Pronostica una magnitud continua, no notas.

### Por qué cuatro pistas y no una

La primera versión de este trabajo usaba **una sola grabación**. El argumento era que la
partición cronológica exige continuidad, y que concatenar pistas crea costuras falsas donde
el orden lo elige uno. Lo segundo sigue siendo cierto. Lo primero resultó ser un falso
dilema: **no hace falta concatenar**.

Las ventanas se arman *dentro* de cada pista y ninguna cruza de una a otra, así que el
modelo nunca ve una unión. Lo que se junta son las ventanas, no las series
([`scripts/12_dataset_multipista.py`](scripts/12_dataset_multipista.py)).

El cambio lo motivó una observación del profesor, y lo confirmaron dos mediciones.

#### Los picos no eran de la música, eran de la canción

Si la estructura métrica que justifica los largos de ventana fuera propia de una sola pista,
las conclusiones hablarían de esa canción y no de las arquitecturas. Medí la autocorrelación
en las ocho pistas extraídas
([`scripts/11_diagnostico_profesor.py`](scripts/11_diagnostico_profesor.py)):

| Pista | Picos (pasos) | Segundos | BPM |
|---|---|---|---|
| Menage A Trois | 86, **689, 2067** | 2,00 · **16,00 · 48,00** | 120,2 |
| On The Take | 172, **689, 2067** | 3,99 · **16,00 · 48,00** | 60,1 |
| Bohemian Grove | 172, **689, 2067** | 3,99 · **16,00 · 48,00** | 60,1 |

Tres pistas del mismo artista caen en **exactamente los mismos rezagos**, al paso, y no se
mueven al cambiar el rango de búsqueda. El primer pico difiere porque *Menage A Trois* va al
doble de tempo: 86 es el mismo pulso que 172 contado dos veces más rápido.

Esto **corrigió** el resultado anterior. Los largos `[86, 258, 775]` (razón 1:3:9) eran un
artefacto de buscar en un rango demasiado corto: 258 y 775 no aparecen como picos
prominentes. La estructura real es **1:4:12**, la frase de 4 compases y el chorus de 12.

#### El compás no medía un número entero de pasos

El perfil de energía por posición dentro del compás salía **plano**: contraste 0,107 en
*Menage A Trois*, donde un patrón rítmico claro debería dar más de 1. El profesor advirtió
que podía ser deriva de tempo. Resultó ser algo más simple.

**El compás mide 86,132 pasos, no 86.** Lo dicen dos estimadores que no comparten nada: la
posición de los armónicos 1 a 8 de la ACF afinada con una parábola da 86,132, y el ajuste
que maximiza el contraste del perfil da 86,130. El primero nunca mira el contraste.

Redondear cuesta 0,132 pasos por compás. En los 423 compases de la grabación son **55,8
pasos: el 65 % de un compás**, así que hacia el final la rejilla queda en contrafase y
promediar suma los golpes del principio con los silencios del final. Con el compás medido el
contraste pasa de 0,107 a **1,090**.

La prueba del mecanismo está en la Fase A del notebook: el contraste con el compás entero se
derrumba a medida que se promedian más compases (1,348 → 0,189 entre 4 y 256 compases) y con
el compás medido se mantiene (1,291 → 1,240). Las dos curvas arrancan juntas, porque en 4
compases el desfase acumulado es medio paso.

**`librosa.beat.beat_track` no sirvió para esto.** Sembrado con el tempo correcto coincide con
la ACF en tres pistas, pero en *Bohemian Grove* se engancha al nivel métrico equivocado
(148,7 pasos en vez de 172,3) y deja el contraste en 0,271, peor que el compás entero. Su
programación dinámica regulariza hacia un tempo constante con un *prior* en 120 BPM.

Las tres pistas de entrenamiento comparten el compás dentro de **0,007 pasos** (86,132 × 2 =
172,264, contra 172,266 y 172,259). Por eso los mismos tres largos enteros sirven para las
tres. Y no sirven para la reservada: *Sera d'Ottobre* mide 93,96, y ahí la ACF en 172 y 689
es **negativa**. Con su propio compás la razón 1:4:12 reaparece con prominencias de +0,455,
+0,434 y +0,408. **Lo que se repite entre pistas es la razón, no el número de pasos.**

El compás medido se propaga a la **vara estacional**, que retrocede exactamente un compás e
interpola entre los dos pasos vecinos. Medir si eso cambia algo da dos respuestas distintas:

| Tramo | periodo entero | periodo medido | RMSE |
|---|---|---|---|
| interno (3 pistas) | 172 | 172,263 | 0,0359 → 0,0355 (**−1,1 %**) |
| reservado | 172 | 93,965 | 0,0459 → **0,0334** (**−27,3 %**) |

Dentro del entrenamiento el redondeo da igual: una sola mirada atrás desalinea 0,26 pasos, 6
ms, y la envolvente no cambia en ese tiempo. El compás medido importa cuando el error se
**acumula**, como en el perfil de compás, no cuando se usa una vez.

En la reservada el problema era otro: 172 no es un redondeo de su compás, es el compás de
**otras pistas**, y la vara retrocedía a un punto en contrafase. Corregirlo la mejora un 27 %
y vuelve la comparación **más exigente** para los modelos — con el periodo equivocado
cualquiera la habría superado sin mérito.

#### El tramo de prueba repetía material del entrenamiento

En jazz la forma es cabeza–solos–cabeza, así que el final restituye el tema inicial. Comparé
cada trozo de 4 compases del tramo de prueba contra todas las posiciones del entrenamiento,
usando otra pista como control
([`scripts/13_fuga_por_repeticion.py`](scripts/13_fuga_por_repeticion.py)):

| Pista | vs. su propio train | vs. otra pista | Exceso |
|---|---|---|---|
| Menage A Trois | 0,754 | 0,556 | **+0,198** |
| On The Take | 0,771 | 0,558 | **+0,212** |
| Bohemian Grove | 0,727 | 0,537 | **+0,190** |

**Seis de 22 trozos superan 0,90**, y tres de ellos llegan a 0,99: no es parecido, es la
misma música. En *Menage A Trois* eso alcanza cerca del **43 %** del tramo de prueba. El
modelo no tenía que pronosticar ahí, le bastaba recordar.

Peor aún, esa región es además la **más fácil**: excluyéndola, la vara ingenua de esa pista
sube de 0,626 a **0,815**. El tramo de prueba era blando por dos razones independientes.

#### El reparto que resultó

| Pista | Pasos | Minutos | Papel |
|---|---|---|---|
| Menage A Trois | 36.517 | 14,13 | train 70 / val 15 / prueba interna 15 |
| On The Take | 39.937 | 15,46 | train 70 / val 15 / prueba interna 15 |
| Bohemian Grove | 36.166 | 14,00 | train 70 / val 15 / prueba interna 15 |
| **Sera d'Ottobre** (Angus) | 47.372 | 18,33 | **reservada entera para prueba externa** |

Cada pista se corta en orden cronológico, así que dentro de cada una el tramo de prueba
sigue siendo su futuro. *Sera d'Ottobre* no se usa nunca en entrenamiento, de modo que ahí
**no puede haber repetición**: la diferencia entre ambas pruebas mide la fuga en vez de solo
declararla.

La pista reservada es **de otro artista a propósito**. Si las conclusiones valieran solo
para John Russell, esta prueba lo mostraría. Y es la más rítmica de las 17 candidatas
medidas (prominencias +0,444 / +0,428 / +0,407, las tres parejas), así que si el modelo
aprendió estructura métrica, ahí tiene dónde demostrarlo.

Un detalle que conviene mirar antes de los resultados: su vara ingenua es **0,825**, muy
por encima de las internas. Ser rítmica no la hace fácil — repetir el compás anterior
funciona mal ahí, porque la pieza varía mucho de compás a compás. Es decir que hay
estructura que aprender *y* margen donde demostrarlo, que es exactamente lo que se busca
de una prueba externa.

El escalador se ajusta **solo con los tramos de entrenamiento** de las tres primeras, y la
pista reservada se escala con ese mismo escalador.

**El precio sigue existiendo**, y está declarado en la [ficha](docs/ficha_dataset.md): cuatro
pistas de un mismo artista no son "el jazz". Pero las conclusiones ya no dependen de una canción.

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

El modelo recibe las cuatro y pronostica solo `rms`. Las otras tres entran pero no se
predicen, y por eso son exógenas.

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
| Horizonte `H` | 86 | 2,00 | — |
| Ventana corta `L` | 172 | 3,99 | 1 |
| Ventana media `L` | 689 | 16,00 | 4 (la frase) |
| Ventana larga `L` | 2067 | 48,00 | 12 (el chorus) |

El **horizonte se fija en tiempo y no en compases**: pronosticar los próximos dos segundos.
Como las cuatro pistas tienen tempos distintos (120, 60, 60 y 110 BPM), definirlo en compases
haría que la tarea fuera literalmente distinta en cada una.

Los tres largos **no se eligieron a mano**: son los picos prominentes que
[las tres pistas comparten](#los-picos-no-eran-de-la-música-eran-de-la-canción), verificados
contra rangos de búsqueda de 2.500, 3.000 y 4.000 pasos sin que se muevan.

> **Qué es la autocorrelación.** Es un concepto de series de tiempo, no musical: se
> correlaciona la serie consigo misma desplazada *k* pasos, para todos los rezagos. Si hay
> un golpe cada 172 pasos, la energía de ahora se parece a la de hace 172 pasos y aparece un
> pico en ese rezago.
>
> Lo relevante es que **el cálculo no sabe nada de música**. Solo compara la serie consigo
> misma. Que sus picos caigan en 1, 4 y 12 compases —y que **tres pistas distintas coincidan
> al paso**— es la evidencia de que la estructura métrica está en los datos y no se la
> impuso al elegir los parámetros.

Esa comparación **es** el experimento central. Con 4 segundos el modelo ve un compás: puede
aprender el patrón de la batería, pero no sabe en qué parte de la frase está. Con 48 ve el
chorus completo. La pregunta es si cada arquitectura aprovecha ese contexto o simplemente lo
arrastra, que es la pregunta del desvanecimiento del gradiente planteada sobre un caso
concreto.

**Ventanas resultantes**, sin que ninguna cruce un borde de pista ni de tramo:

| L | Segundos | Train | Val | Prueba interna | Prueba externa |
|---|---|---|---|---|---|
| 172 | 3,99 | 78.061 | 16.120 | 16.126 | 47.115 |
| 689 | 16,00 | 76.510 | 14.569 | 14.575 | 46.598 |
| 2067 | 48,00 | 72.376 | 10.435 | 10.441 | 45.220 |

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
| `window_lengths` | **[172, 689, 2067] pasos** = 3,99 / 16,00 / 48,00 s | máximos de la ACF compartidos por las 3 pistas |
| `horizon` | 86 (2,00 s) | fijado en tiempo, no en compases |
| `period` | 172,263 (internas) / 93,965 (reservada) | el compás **medido**; los enteros 86/172/172/94 son la semilla |
| Partición | 70/15/15 cronológica **dentro de cada pista** | más una pista reservada entera |
| Datos | 112.620 pasos = 43,6 min (3 pistas) | antes: 36.517 = 14,1 min |
| Vara interna | 0,512 / 0,505 / 0,243 según la pista | la dificultad varía 2,1× entre ellas |
| Vara externa | **0,822** (Sera d'Ottobre) | otro artista, sin repetición posible |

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

### El audio y las series

Las cuatro pistas del trabajo están en `audio/`, sin modificar. Son **CC BY-NC-ND 3.0** las
tres de John Russell y **CC BY-ND 3.0** la de Angus, y todas las licencias Creative Commons
permiten redistribuir la obra tal cual con atribución, que está en
[`audio/ATRIBUCION.md`](audio/ATRIBUCION.md). Las series extraídas no se versionan, porque
podrían contar como obra derivada: se regeneran con `02_extraer_serie.py`, y para correr los
notebooks basta con extraer las cuatro:

```bash
cd scripts
for t in 1373035 1373037 1369712 1088103; do python -P 02_extraer_serie.py ../audio/track_$t.mp3; done
```

Las otras trece candidatas las baja `01_descargar_audio.py`.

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
