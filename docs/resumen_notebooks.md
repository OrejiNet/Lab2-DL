# GrooveCast — resumen de los tres notebooks

Guía para leer la entrega sin abrir las 150 celdas. Va en el orden en que se leen
los notebooks, y cada punto dice en qué sección está.

**La pregunta.** Con la energía y el timbre de los últimos segundos de una
grabación de jazz fusion, ¿se puede pronosticar su envolvente de energía (`rms`)
para los próximos dos segundos? ¿Cuánto pasado necesita cada arquitectura? ¿Y lo
aprendido con unas grabaciones sirve en otra que el modelo nunca vio?

---

## 01 — Datos y EDA

### El dataset (ficha)

- Cuatro grabaciones de MTG-Jamendo. Tres son de John Russell (*Menage A Trois*,
  *On The Take*, *Bohemian Grove*) y se usan para entrenar, cortadas 70/15/15
  **dentro de cada pista**. La cuarta, *Sera d'Ottobre*, es de otro artista y se
  **reserva entera**: nunca entra al entrenamiento.
- Un paso son 23,22 ms (43 pasos por segundo). En total hay 159.992 pasos; las
  tres internas suman 112.620, que son 43,6 minutos.
- El objetivo es el `rms`. Las exógenas son el centroide, el zcr y el rolloff. El
  croma (12 variables) queda reservado.
- Se pasó de una grabación a cuatro porque el profesor señaló que con una sola no
  se distingue el género de la canción. Tres diagnósticos le dieron la razón.

### Qué se cambió del código inicial

- Las celdas de biblioteca del profesor (modelos, motor de entrenamiento, métricas,
  gradientes y EDA) están **idénticas**. La única función que se reemplaza es
  `make_window_loaders`, por una versión multipista con la misma firma.
- Se adaptaron las celdas de ejecución: configuración, carga, Fase A, B, C y E. La
  de la Fase E tenía un problema con varias pistas: su alineación borraba pistas
  enteras en vez de recortar pasos.
- Todo está en la sección «Qué cambiamos del código inicial, y por qué», al
  comienzo del código base del `01`.

### La preparación (7.2 a, 7.2 b y las comprobaciones)

- El ventaneo multipista mantiene la interfaz del código inicial y nunca arma una
  ventana con pasos de dos grabaciones. Una celda lo verifica, ventana por ventana.
- El escalador se ajusta solo con el entrenamiento. El `01` deja una huella de los
  datos, y el `02` y el `03` la comprueban antes de seguir.
- **Auditoría de repetición.** El tramo de prueba de cada pista interna es el
  final de la pieza, donde vuelve el tema. Su parecido con su propio
  entrenamiento es 0,745, contra 0,548 con otras pistas, y 6 de 22 trozos pasan de
  0,90. La pista reservada da 0,386, sin ningún trozo sobre 0,90.
- Dos prácticas exigidas se cumplen a su manera, y está explicado: `num_workers`
  queda en 0 por Windows, y los checkpoints se guardaron en el repositorio y no
  en Drive.

### El EDA (Fase A, A.1 a A.11 y A.8 bis)

- **El hallazgo principal: el compás no mide un número entero de pasos.** En
  *Menage A Trois* mide 86,132 y no 86. Dos métodos independientes coinciden en la
  tercera cifra decimal. Al redondear, el error se acumula: en 423 compases son
  56 pasos, el 65 % de un compás, y el perfil de energía se aplana (contraste
  0,107 con el compás entero contra 1,090 con el medido). A.5 prueba que el
  mecanismo es la acumulación, y la medición fuera de muestra lo confirma.
- **Los tres largos de ventana salen de la ACF**: 172, 689 y 2067 pasos (4, 16 y
  48 s), en razón 1:4:12. Corresponden al compás, la frase de cuatro compases y el
  chorus de doce, y aparecen en las tres pistas internas. La pista reservada tiene
  otro compás (94 pasos), y en ella la razón reaparece pero los números no.
- **PACF:** la información directa llega hasta el rezago 87 a 90, que es casi el
  horizonte.
- **Exógenas:** anticipan a la energía (|r| hasta 0,44), pero el signo cambia de
  una pista a otra. El centroide y el rolloff son casi la misma variable (r entre
  0,94 y 0,97).
- **ADF:** las dieciséis series son estacionarias. **STL:** hay tendencia y
  estacionalidad en magnitudes parecidas. **Entre tramos:** hay cambio de
  distribución, pero dentro del rango que se vio al entrenar.

### Tres mediciones que vienen después del EDA

- **Croma:** su rezago más prominente es 689 en las tres internas. La armonía se
  repite cada frase y el `rms` cada compás.
- **7.3 ter, la vara estacional con el compás medido:** baja el RMSE un 1,1 % en
  las pistas internas y un **27 %** en la reservada, porque ahí 172 era el compás
  de otras pistas.
- **Pronosticar una constante:** si se acierta el nivel exacto de la pista
  reservada (un oráculo), el MAE/σ es 0,795. Con la media del entrenamiento es
  1,517. Esas dos cifras son las referencias para leer la pista reservada.

---

## 02 — Modelos

### La búsqueda con Optuna (7.3 bis)

- 25 intentos sobre el 12,5 % de las ventanas, 4 épocas cada uno, con TPE y poda.
- Eligió `lr` 3,3e-3, `dropout` 0,2, lote 64 y `weight_decay` 4e-4. El `lr` explica
  el 47 % de la variación y el tamaño de lote el 33 %.
- Dos limitaciones quedaron documentadas. Con la misma semilla, la búsqueda no da
  lo mismo dos veces, porque el entrenamiento en GPU no es determinista. Y como el
  presupuesto se fija en épocas, parte de la importancia del lote mide cuántas
  actualizaciones caben en ese presupuesto.

### Fase B, los siete modelos con L = 689

L = 689 es la frase de cuatro compases: el largo que más sobresale en la ACF de las
tres pistas internas, y bastante más barato que 2067. Se eligió antes de la Fase E.

| modelo | RMSE | val/train |
|---|---|---|
| Transformer | **0,0262** | 1,32 |
| GRU | 0,0277 | 4,9 (sobreajusta) |
| MLP | 0,0311 | 1,02 (subajusta) |
| LSTM | 0,0330 | 4,6 (sobreajusta) |
| Estacional | 0,0355 | — |
| RNN | 0,0405 | 1,24 (subajusta) |

La RNN es el único modelo neuronal peor que la vara estacional.

### Fase C, dónde falla

- **Por horizonte.** A un paso la persistencia es imbatible. Su error oscila cada
  21,5 pasos, que es un tiempo musical. El Transformer es el que menos se degrada
  hacia los dos segundos.
- **Peores tramos.** En las tres pistas internas el peor tramo es un cambio de
  sección: una entrada más rala, el fundido final o un corte seco. Ningún modelo
  lo anticipa a dos segundos, y algunos pronostican **energía negativa**.
- **La pista reservada invierte el orden.** La correlación de rangos entre el
  desempeño interno y el externo es ρ = −0,90 (p exacta 0,083 con cinco modelos).
  El Transformer pasa de primero a último y la RNN de última a primera; es la única
  que supera a la vara (0,813 contra 0,822). **Ninguno baja de la constante
  oráculo** (0,795).

---

## 03 — Experimento central, extensión y conclusiones

### Hipótesis

H1 a H5 se escribieron antes de entrenar (commit `487082b`) y se revisaron cuando
cambió el diseño. Cada una tiene su discusión después de la medición que la
decide.

- **H5, sesgo:** predije subestimación y los siete modelos **sobreestiman**,
  porque el nivel del tramo de prueba conjunto está 0,25 σ por debajo del de
  entrenamiento. El sesgo es chico, entre el 1 % y el 23 % del MAE.

### Fase D, gradientes (H3)

- La RNN saca el **95,3 %** del gradiente de los últimos 10 pasos y recibe
  **cero** de los 172 más antiguos: de 689 pasos de historia aprende de unos diez.
- Al mismo tiempo su norma explota (hasta 1,19 × 10⁴ en un lote), y todas sus
  épocas tienen algún lote recortado. Es lo que dice el marco teórico del
  enunciado: el recorte mitiga la explosión pero no el desvanecimiento.
- La LSTM y la GRU quedan en medio. El Transformer no queda plano como predije:
  el **53,9 %** de su gradiente sale de los primeros 172 pasos de la ventana.

### Fase E, largo de ventana (H1, H2, H4)

| modelo | L = 172 | L = 689 | L = 2067 |
|---|---|---|---|
| Transformer | 0,0273 | 0,0280 | **0,0252** |
| LSTM | 0,0301 | 0,0298 | 0,0284 |
| GRU | 0,0272 | 0,0285 | 0,0296 |
| MLP | 0,0288 | 0,0295 | 0,0383 |
| RNN | 0,0354 | 0,0381 | 0,0415 |

- El Transformer es el único que mejora claramente con más historia, y la RNN
  empeora con cada largo. La GRU también empeora, y eso no estaba previsto. El MLP
  colapsa en 2067: H2 acertó el colapso, pero no la mejora intermedia que
  predecía.
- Las quince variantes se entrenaron desde cero en la ejecución entregada (93
  minutos). Comparada con una corrida anterior, todo dio igual salvo el Transformer,
  que cambió en el tercer o cuarto decimal porque su atención en GPU no es
  determinista.

### Extensión: atención contra autocorrelación

- La atención del último paso **no sigue a la ACF** (realce en los múltiplos del
  compás: 0,19 y 0,99) **ni a la PACF** (5,0 % de la masa en los rezagos con
  información directa, contra 2,6 % si fuera pareja).
- La primera capa pone el 47,5 % de su masa en las primeras posiciones de la
  ventana. Lo atribuí a un sumidero de atención, pero el gradiente de la Fase D lo
  descarta: esas posiciones sí influyen en el pronóstico.
- En resumen, el Transformer aprovecha el pasado lejano, pero no por donde el EDA
  decía que estaba la información.

### Fase F y lo que se agregó al final

- La tabla del código inicial y otra con los 20 modelos y variantes: parámetros,
  tiempo y memoria (746 MB como máximo, el 6 % de la tarjeta).
- **Métricas por horizonte completas.** Con sMAPE, a dos segundos, solo el
  Transformer les gana a las dos varas.
- **Cuánto infla la repetición.** Favorece a la LSTM (*skill* contra la vara de
  0,25 en los trozos repetidos y 0,04 en el resto) y a la GRU, que son las que más
  se sobreajustan. El Transformer rinde **mejor** sin los trozos repetidos.

### Conclusiones (7.10)

- **Qué funcionó:** dentro del dominio, el Transformer, con un *skill* de 26 %
  sobre la vara estacional. Fuera del dominio ninguno: la capacidad de ajuste y la
  de transferencia van en direcciones opuestas.
- **¿Se justificó la complejidad?** Contra la LSTM, dentro del dominio, sí: 21 %
  menos error. Contra la GRU con L = 172, poco: unas doce veces más cómputo para
  8 % de mejora. Fuera del dominio, no.
- **Costo:** unas dos horas de GPU en total (búsqueda 11 min, Fase B 19 min,
  Fase E 93 min).
- **Limitaciones:** tres pistas de un mismo artista, una sola pista reservada, la
  repetición entre particiones, la búsqueda no reproducible y el audio en MP3.
- **Trabajo futuro:** más artistas, remuestrear cada grabación para que su compás
  mida un número entero de pasos, una salida que no pueda ser negativa, y usar el
  croma.

---

## Lo que conviene tener claro si preguntan

1. **Por qué cuatro pistas y una reservada.** Con una sola no se distingue el
   género de la canción. La reservada es la única medición que no puede tener
   repetición desde el entrenamiento.
2. **El compás fraccionario.** Es el hallazgo del EDA, y se propaga a la vara
   estacional (−27 % de error en la reservada).
3. **La inversión del orden.** El mejor modelo adentro es el peor afuera, y ninguno
   supera a una constante bien ubicada en la pista reservada. Puede ser por el
   artista o por el tempo: la reservada cambia las dos cosas, y su compás no calza
   con las ventanas. El modelo que más usa el pasado lejano es el que más cae.
4. **El desvanecimiento, medido.** La RNN recibe gradiente cero del pasado lejano,
   aunque su norma total explote.
5. **El Transformer usa el pasado lejano, pero no la estructura métrica.** Lo
   muestran la extensión y los gradientes, y eso es coherente con que transfiera
   mal.
