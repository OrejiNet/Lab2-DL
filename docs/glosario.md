# Glosario — GrooveCast

Los conceptos que aparecen en los tres notebooks, agrupados por tema. Cada
entrada dice qué es y, cuando corresponde, cómo se usa en este trabajo.

**Temas:** [Audio y música](#audio-y-música) ·
[La serie y su preparación](#la-serie-y-su-preparación) ·
[Análisis exploratorio](#análisis-exploratorio) ·
[Modelos](#modelos) · [Entrenamiento](#entrenamiento) ·
[Evaluación](#evaluación) ·
[Experimento central y extensión](#experimento-central-y-extensión) ·
[Herramientas y reproducibilidad](#herramientas-y-reproducibilidad)

---

## Audio y música

**Frecuencia de muestreo.** Cuántas muestras por segundo tiene el audio. Las
grabaciones se leen a 22.050 Hz.

**Hop.** Cuántas muestras de audio se avanza entre un valor de la serie y el
siguiente. Acá son 512 muestras, que dan un **paso** de 23,22 ms, o sea 43
pasos por segundo.

**Paso.** La unidad de tiempo de la serie: 23,22 ms. Todas las distancias del
trabajo se miden en pasos.

**Envolvente de energía (`rms`).** La energía de la señal en cada paso, como un
volumen que sube con cada golpe y baja entre golpes. Es la **variable objetivo**,
la que se pronostica.

**Centroide espectral.** El «centro de masa» de las frecuencias en un instante.
Sube cuando el sonido es más brillante. Es una de las tres variables exógenas.

**Rolloff.** La frecuencia bajo la cual queda el 85 % de la energía. Se parece
mucho al centroide: correlacionan entre 0,94 y 0,97.

**ZCR (tasa de cruces por cero).** Cuántas veces la onda cruza el cero. Es alta
en sonidos ruidosos, como los platillos y la caja.

**Croma.** La energía en cada una de las 12 notas de la escala (do, do♯, re…),
sin importar la octava. Describe la armonía. Son 12 variables que quedaron
reservadas, fuera de los modelos.

**BPM.** Golpes por minuto, el tempo. Las pistas van a 120, 60, 60 y 110 BPM.

**Tiempo (musical).** Cada golpe del pulso. A 120 BPM dura medio segundo, unos
21,5 pasos.

**Compás.** El grupo de tiempos que se repite, por lo general cuatro. En las
pistas internas mide unos 172 pasos, cuatro segundos.

**Frase.** Cuatro compases (689 pasos, 16 s). Es la escala en la que se repite
la armonía.

**Chorus.** Una vuelta completa a la forma del tema, doce compases en este caso
(2067 pasos, 48 s).

**Compás fraccionario o medido.** El hallazgo central del EDA: el compás no
mide un número entero de pasos. En *Menage A Trois* son 86,132, no 86. Si se
redondea, el error se acumula compás tras compás.

**Fundido.** La bajada gradual de volumen al final de una pieza. En *On The
Take* es el tramo donde más fallan los modelos.

**MP3.** El formato comprimido del audio original. La compresión altera sobre
todo las frecuencias altas, así que afecta más al centroide y al rolloff que al
`rms`.

**MTG-Jamendo.** El catálogo de música Creative Commons de donde salen las
cuatro grabaciones.

**Creative Commons BY-NC-ND.** La licencia que se asume para las cuatro pistas:
hay que atribuir (BY), el uso no puede ser comercial (NC) y no se pueden
distribuir obras derivadas (ND). Por eso ni el audio ni las series extraídas
se suben al repositorio.

---

## La serie y su preparación

**Serie de tiempo.** Valores ordenados en el tiempo, donde cada uno depende de
los anteriores.

**Variable objetivo.** La que se quiere pronosticar: el `rms`.

**Variables exógenas.** Las que entran al modelo para ayudar a pronosticar el
objetivo sin ser el objetivo: centroide, zcr y rolloff.

**Rezago.** Cuántos pasos hacia atrás se mira. El rezago 172 compara cada
instante con lo que sonaba 172 pasos antes.

**Ventana (L).** El tramo de pasado que el modelo ve para pronosticar. El
experimento central compara L = 172, 689 y 2067.

**Horizonte (H).** Cuántos pasos hacia adelante se pronostican. H = 86, unos dos
segundos. Con *h* (minúscula) se indica un paso puntual dentro de ese horizonte.

**Ventana deslizante.** La forma de convertir la serie en ejemplos: cada ejemplo
es una ventana de L pasos de entrada y los H pasos que siguen como salida.

**Partición cronológica.** Separar entrenamiento, validación y prueba en orden de
tiempo, sin barajar. Acá es 70/15/15 dentro de cada pista interna.

**Pista reservada (`test_externo`).** *Sera d'Ottobre*, de otro artista, que
nunca entra al entrenamiento. Mide si lo aprendido sirve fuera de las
grabaciones de John Russell.

**Escalador (estandarización).** Restar la media y dividir por la desviación
para que todas las variables queden en escalas parecidas. Se ajusta solo con el
entrenamiento.

**Fuga de información.** Que el modelo vea, al entrenar, algo del futuro que
después se le pide pronosticar. Hace que el error de prueba salga optimista.

**Ventaneo multipista.** La adaptación propia del código inicial para que
ninguna ventana mezcle pasos de dos grabaciones distintas.

**Auditoría de repetición.** La comprobación de que el tramo de prueba no repite
el entrenamiento. En jazz sí lo repite, porque el tema vuelve al final: 6 de 22
trozos se parecen más de 0,90 a su propio entrenamiento.

**Imputación.** Rellenar datos faltantes. Acá no hace falta, porque la serie no
tiene faltantes.

---

## Análisis exploratorio

**EDA.** Análisis exploratorio de datos: mirar la serie antes de modelar para
decidir cómo modelarla.

**ACF (autocorrelación).** Cuánto se parece la serie a sí misma desplazada k
pasos. Sus máximos marcan los períodos. De ahí salieron los tres largos de
ventana.

**PACF (autocorrelación parcial).** Lo mismo que la ACF, pero descontando el
efecto de los rezagos intermedios. Muestra qué información aporta cada rezago
de forma **directa**. Acá llega hasta el rezago 87 a 90, casi el horizonte.

**Prominencia.** Cuánto sobresale un máximo de la ACF por encima de su entorno.
La ACF cruda engaña, porque una señal sostenida tiene autocorrelación alta en
todos los rezagos sin tener ritmo.

**Perfil de compás.** La energía promedio según la posición dentro del compás.
Reemplaza a los perfiles por hora, día y mes del código inicial, que no tienen
sentido en una grabación.

**Contraste del perfil.** Qué tan marcado es el perfil de compás. Con el compás
redondeado a 86 pasos da 0,107, y con el medido, 1,090.

**Estacionalidad.** Un patrón que se repite con un período fijo. Acá el período
es el compás.

**STL.** Una descomposición que separa la serie en tendencia, estacionalidad y
residuo.

**Estacionariedad.** Que la media y la varianza de la serie se mantengan estables
en el tiempo. Las dieciséis series del trabajo lo son.

**ADF (Dickey-Fuller aumentada).** La prueba de estacionariedad. Su hipótesis
nula es que la serie tiene **raíz unitaria**, o sea que se va a la deriva como un
paseo aleatorio. Un p-valor bajo la rechaza.

**Correlación de Pearson.** Cuánto se mueven juntas dos variables en línea recta,
de −1 a 1.

**Correlación con rezago.** La correlación entre una variable desplazada k pasos
y el objetivo. Si es más alta con k > 0, la variable **anticipa** al objetivo.

**Atípico.** Un valor muy alejado del resto, acá a más de cuatro desviaciones. En
estas series son golpes de batería reales, así que no se eliminan.

**Cambio de distribución.** Que la serie tenga otro nivel o variabilidad en un
tramo que en otro. Pasa entre entrenamiento y prueba porque las secciones de una
pieza suenan distinto.

---

## Modelos

**Línea base, o vara.** Un pronóstico trivial contra el que se compara todo. Si
un modelo no le gana, no aporta.

**Persistencia.** La vara que repite el último valor observado. A un paso de
distancia es casi imbatible.

**Vara estacional.** La que repite lo que sonaba un compás atrás. Acá usa el
compás medido, no el redondeado, y por eso interpola entre dos pasos.

**Constante oráculo.** Pronosticar siempre el nivel medio real del tramo. No es
un modelo usable, porque exige conocer ese nivel de antemano, pero sirve de
referencia: en la pista reservada da un MAE/σ de 0,795.

**MLP.** Red neuronal densa. Trata la ventana como un vector plano y no sabe en
qué orden vienen los pasos. Su número de parámetros crece con el largo de la
ventana.

**RNN simple.** Red recurrente: procesa la ventana paso a paso y lleva un estado
que resume lo visto. Sufre de desvanecimiento del gradiente.

**LSTM.** Recurrente con una celda de memoria y tres compuertas (olvido, entrada
y salida). La actualización de la celda es aditiva, y eso deja viajar el
gradiente más lejos.

**GRU.** Una versión simplificada de la LSTM, con dos compuertas y menos
parámetros.

**Compuerta.** Un valor entre 0 y 1 que decide cuánto se borra, se escribe o se
deja pasar en la memoria de una red recurrente.

**Transformer.** Red que reemplaza la recurrencia por atención: cada paso de la
ventana se compara directamente con todos los demás.

**Atención (self-attention).** El mecanismo con que el Transformer decide cuánto
mirar cada posición de la ventana. Sus pesos suman 1.

**Cabeza de atención.** Cada una de las atenciones que corren en paralelo dentro
de una capa. El modelo de este trabajo tiene 4 cabezas por capa y 2 capas.

**Codificación posicional.** Lo que se le suma a cada paso para que el
Transformer sepa en qué posición está, porque la atención por sí sola no conoce
el orden.

**Máscara causal.** Impide que una posición mire posiciones posteriores. El
modelo la usa.

**Pronóstico directo (multipaso).** El modelo entrega los 86 valores del
horizonte de una vez, en lugar de predecir uno y realimentarlo.

**Softplus.** Una función que deja la salida siempre positiva. Queda propuesta
como trabajo futuro, porque algunos modelos pronostican energía negativa.

---

## Entrenamiento

**Época.** Una pasada completa por los datos de entrenamiento.

**Lote (batch).** Los ejemplos que se procesan juntos antes de actualizar los
pesos. La búsqueda eligió 64.

**Learning rate (`lr`).** El tamaño del paso con que se ajustan los pesos. La
búsqueda eligió 3,3e-3.

**Dropout.** Apagar neuronas al azar durante el entrenamiento para que el modelo
no dependa de unas pocas. Se usa 0,2.

**Weight decay.** Una penalización que empuja los pesos hacia valores chicos. Es
una forma de regularización.

**AdamW.** El optimizador que usa el motor del código inicial.

**Early stopping.** Detener el entrenamiento cuando la pérdida de validación deja
de mejorar, acá después de 8 épocas sin mejora.

**Sobreajuste.** Que el modelo memorice el entrenamiento y generalice mal. Se lee
en el cociente entre la pérdida de validación y la de entrenamiento: la GRU llega
a 4,9 y la LSTM a 4,6.

**Subajuste.** Que el modelo no logre aprender ni siquiera el entrenamiento. Le
pasa a la RNN y al MLP.

**Norma del gradiente.** El tamaño del vector de ajuste de los pesos en una
actualización. Se registra en cada lote.

**Desvanecimiento del gradiente.** Que el gradiente se haga cero al propagarse
hacia los pasos lejanos de la ventana, porque es un producto de muchos factores
menores que 1. La red no aprende entonces dependencias largas. La RNN recibe
gradiente cero de los 172 pasos más antiguos.

**Explosión del gradiente.** Lo contrario: el gradiente crece sin control. La
norma de la RNN llega a 1,19 × 10⁴ en un lote.

**Gradient clipping (recorte).** Limitar la norma del gradiente, acá a 1. Mitiga
la explosión, pero no resuelve el desvanecimiento.

**BPTT.** Retropropagación a través del tiempo: cómo se entrena una red
recurrente, desenrollándola paso a paso.

**Perfil de gradiente de entrada.** Cuánto influye cada posición de la ventana en
el error, medido por el gradiente. Muestra hasta dónde llega de verdad la
memoria de cada modelo.

**Precisión mixta (AMP).** Hacer parte de los cálculos en 16 bits para entrenar
más rápido y con menos memoria.

**Checkpoint reanudable.** Un archivo con los pesos, el optimizador y la época,
para retomar el entrenamiento si se corta.

**Búsqueda de hiperparámetros.** Probar configuraciones (`lr`, lote, dropout,
weight decay) sobre una parte de los datos y con pocas épocas antes del
entrenamiento completo.

**Optuna.** La librería que hizo la búsqueda.

**TPE.** El algoritmo de Optuna que modela qué regiones dieron buenos resultados
y concentra ahí los intentos siguientes.

**Poda (MedianPruner).** Cortar un intento a mitad de camino cuando ya va peor
que la mediana de los anteriores.

**Importancia de hiperparámetros.** Cuánto de la variación del resultado explica
cada hiperparámetro. Aquí el `lr` explica el 47 % y el lote el 33 %.

---

## Evaluación

**MAE.** El error absoluto promedio, en las unidades del `rms`.

**RMSE.** La raíz del error cuadrático medio. Penaliza más los errores grandes.

**sMAPE.** Un error porcentual simétrico. Pesa más los pasajes de poca energía,
donde un error chico es grande en proporción.

**Escala original (des-normalizada).** Las métricas se calculan después de
deshacer la estandarización, en unidades de `rms`.

**Skill score.** 1 − RMSE del modelo / RMSE de la vara. Si es positivo, el modelo
le gana a la vara. El Transformer llega a 0,26 contra la estacional.

**MAE/σ.** El MAE dividido por la desviación del tramo. Permite comparar pistas
con niveles de energía distintos.

**Error por horizonte.** La métrica calculada por separado para cada paso del
horizonte, de 1 a 86. Muestra cómo crece el error al pronosticar más lejos.

**Sesgo.** El error promedio con signo. Si es positivo, el modelo sobreestima.
Los siete modelos sobreestiman un poco.

**Tramo interno.** El 15 % final de cada una de las tres pistas de
entrenamiento, usado como prueba.

**Inversión del orden.** El resultado central: el mejor modelo en el tramo
interno (el Transformer) es el peor en la pista reservada, y el peor adentro (la
RNN) es el mejor afuera.

**Correlación de rangos (Spearman, ρ).** Una correlación que compara el orden de
los modelos y no sus valores. Entre el desempeño interno y el externo da
ρ = −0,90.

**p-valor.** La probabilidad de ver un resultado tan extremo si en realidad no
hubiera ningún efecto.

**Prueba exacta por permutaciones.** Calcula el p-valor recorriendo todos los
órdenes posibles (120 con cinco modelos). Da p = 0,083 para la inversión del
orden, así que con cinco modelos no alcanza a ser significativa al 5 %.

---

## Experimento central y extensión

**Hipótesis previa.** Una predicción escrita antes de ejecutar el experimento.
Acá son cinco, H1 a H5, fechadas en un commit anterior a cualquier
entrenamiento.

**Experimento central.** Entrenar todos los modelos con tres largos de ventana y
comparar la norma del gradiente entre la RNN, la LSTM y la GRU.

**Instantes objetivo alineados.** Para que los tres largos sean comparables, se
evalúan sobre los mismos pasos pronosticados, descartando el comienzo de cada
tramo de prueba.

**Extensión propia.** El código nuevo elegido del menú de la Opción B: comparar
la atención del Transformer con la ACF y la PACF.

**Vía rápida (fastpath).** Una implementación fusionada de PyTorch para el
Transformer en evaluación. Se salta el paso donde se capturan los pesos de
atención, así que hay que desactivarla para medirlos.

**Sumidero de atención.** Un fenómeno conocido en los Transformers: masa de
atención acumulada en las primeras posiciones sin que haya información ahí. Fue
la primera explicación para lo que mostró la extensión, y el perfil de gradiente
la descartó.

**Realce métrico.** Cuánto más mira la atención los múltiplos del compás que un
rezago cualquiera. 1,0 significa que no los distingue.

**Masa de atención.** La proporción de la atención total que cae en un grupo de
rezagos.

---

## Herramientas y reproducibilidad

**Huella de configuración.** Un código corto calculado a partir de la
arquitectura, los hiperparámetros, la ventana y los datos. Nombra cada
checkpoint, así que cualquier cambio obliga a entrenar de nuevo.

**Huella de datos (`huella_datos.json`).** La deja el `01`, y el `02` y el `03`
la comprueban para asegurar que los tres notebooks parten de los mismos datos.

**Semilla (`set_seed`).** Fija el azar para que los resultados se puedan repetir.
En GPU no lo garantiza del todo, y por eso la búsqueda no da lo mismo dos veces.

**nbconvert.** La herramienta que ejecuta un notebook entero de principio a fin
sin abrirlo. Así quedaron las salidas definitivas.

**librosa.** La librería que extrae del audio los 16 descriptores.

**`[REUTILIZADO]`.** El mensaje del motor cuando encuentra en el CSV una variante
ya entrenada con la misma huella, y la usa en vez de entrenarla otra vez.
