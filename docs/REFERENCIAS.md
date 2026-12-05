# Referencias

Bibliografía del Laboratorio 2, Opción B — *Fundamentos de Aprendizaje Profundo y
Aplicaciones*, 2-2026. Grupo 6 · Cristopher Angulo Ahumada.

Cada entrada indica **dónde se usa**. Las marcadas con ✓ fueron verificadas contra la
fuente durante la preparación; las demás son citas canónicas que conviene confirmar contra
la página editorial antes de la entrega final.

---

## 1. Alcance

Este trabajo **no genera música**: pronostica una serie de tiempo extraída de audio. Por eso
la bibliografía se reparte en dos mitades que rara vez se citan juntas —modelado de
secuencias y recuperación de información musical— y una tercera, corta, sobre jazz, que
sirve para situar el dominio y para interpretar un hallazgo concreto del EDA (el *swing*).

Las referencias de la sección 5 **no son modelos que este trabajo reproduzca**. Se citan
porque definen el estado del arte en aprendizaje profundo sobre jazz y permiten ubicar por
contraste qué hace y qué no hace este laboratorio.

---

## 2. Dataset y herramientas

**[1]** ✓ Bogdanov, D., Won, M., Tovstogan, P., Porter, A. y Serra, X. (2019). *The
MTG-Jamendo Dataset for Automatic Music Tagging*. **Machine Learning for Music Discovery
Workshop, ICML 2019**, Long Beach, EE. UU.
Preprint: [hdl.handle.net/10230/42015](http://hdl.handle.net/10230/42015) ·
Repositorio: [github.com/MTG/mtg-jamendo-dataset](https://github.com/MTG/mtg-jamendo-dataset)

> Define el dataset del que sale la pista: 55.000+ pistas completas con licencia Creative
> Commons y 195 etiquetas de género, instrumento y mood. Sus archivos `raw.tsv` y
> `raw.meta.tsv` son la fuente de los metadatos con los que se filtraron las candidatas.
>
> *Se usa en:* ficha del dataset; filtrado de candidatas (`scripts/01`); sección 4 del plan
> de trabajo.

**[2]** ✓ McFee, B., Raffel, C., Liang, D., Ellis, D. P. W., McVicar, M., Battenberg, E. y
Nieto, O. (2015). *librosa: Audio and Music Signal Analysis in Python*. **Proceedings of the
14th Python in Science Conference (SciPy 2015)**, 18–25.
DOI: [10.25080/Majora-7b98e3ed-003](https://doi.org/10.25080/Majora-7b98e3ed-003)

> La biblioteca con la que se extraen las 16 variables: `rms`, `spectral_centroid`,
> `spectral_rolloff`, `zero_crossing_rate` y `chroma_stft`.
>
> *Se usa en:* `scripts/02_extraer_serie.py`; descripción de las variables en la ficha.

---

## 3. Arquitecturas de secuencias

**[3]** Hochreiter, S. y Schmidhuber, J. (1997). *Long Short-Term Memory*. **Neural
Computation 9**(8), 1735–1780.
DOI: [10.1162/neco.1997.9.8.1735](https://doi.org/10.1162/neco.1997.9.8.1735)

> La celda con compuertas y estado aditivo que permite al gradiente viajar sin desvanecerse.
>
> *Se usa en:* fundamento de la hipótesis H1 (la LSTM aguanta L = 775 donde la RNN simple no).

**[4]** Cho, K., van Merriënboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H.
y Bengio, Y. (2014). *Learning Phrase Representations using RNN Encoder–Decoder for
Statistical Machine Translation*. **EMNLP 2014**.
Preprint: [arXiv:1406.1078](https://arxiv.org/abs/1406.1078)

> Introduce la GRU: dos compuertas en vez de tres, sin estado de celda separado.
>
> *Se usa en:* comparación de arquitecturas, Fase B.

**[5]** Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N.,
Kaiser, Ł. y Polosukhin, I. (2017). *Attention Is All You Need*. **NeurIPS 30**.
Preprint: [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)

> La atención conecta dos posiciones cualesquiera en un paso, sin recorrer la secuencia.
>
> *Se usa en:* hipótesis H3 (el perfil de gradiente del Transformer se mantiene plano);
> extensión (atención contra autocorrelación).

**[6]** Bengio, Y., Simard, P. y Frasconi, P. (1994). *Learning long-term dependencies with
gradient descent is difficult*. **IEEE Transactions on Neural Networks 5**(2), 157–166.
DOI: [10.1109/72.279181](https://doi.org/10.1109/72.279181)

> El resultado original sobre el desvanecimiento del gradiente. **Es la referencia central
> del experimento central de este laboratorio**: explica por qué se espera que la RNN simple
> se degrade al pasar de L = 86 a L = 775.
>
> *Se usa en:* hipótesis H1 y H3; discusión de la Fase D.

**[7]** Pascanu, R., Mikolov, T. y Bengio, Y. (2013). *On the difficulty of training
recurrent neural networks*. **ICML 2013**, PMLR 28(3), 1310–1318.
Preprint: [arXiv:1211.5063](https://arxiv.org/abs/1211.5063)

> Distingue desvanecimiento de explosión e introduce el recorte de la norma del gradiente,
> que el código base aplica con `max_grad_norm = 1.0` y registra antes de recortar.
>
> *Se usa en:* interpretación de la norma del gradiente por época, Fase D.

---

## 4. Pronóstico de series de tiempo

**[8]** Hyndman, R. J. y Athanasopoulos, G. (2021). *Forecasting: Principles and Practice*,
3.ª edición. OTexts. [otexts.com/fpp3](https://otexts.com/fpp3/)

> Define las líneas base ingenuas (persistencia y estacional), el *skill score* y las
> métricas de error en escala original. Es el marco con el que se interpreta que la vara a
> batir sea 0,558 y no cero.
>
> *Se usa en:* diagnóstico de `scripts/02`; hipótesis H4; evaluación final.

**[9]** ✓ Zeng, A., Chen, M., Zhang, L. y Xu, Q. (2023). *Are Transformers Effective for
Time Series Forecasting?* **Proceedings of the AAAI Conference on Artificial Intelligence
37**(9), 11121–11128.
DOI: [10.1609/aaai.v37i9.26317](https://doi.org/10.1609/aaai.v37i9.26317) ·
preprint [arXiv:2205.13504](https://arxiv.org/abs/2205.13504)

> Muestra que un modelo lineal de una capa supera a los Transformers en nueve datasets de
> pronóstico a largo plazo, y atribuye las ventajas reportadas previamente a la estrategia
> multipaso directa y no a la atención. **Es la referencia obligada de la discusión**: si el
> Transformer no gana en este laboratorio, el resultado no es anómalo.
>
> *Se usa en:* discusión del experimento central; conclusiones.

**[10]** Makridakis, S., Spiliotis, E. y Assimakopoulos, V. (2020). *The M4 Competition:
100,000 time series and 61 forecasting methods*. **International Journal of Forecasting
36**(1), 54–74.
DOI: [10.1016/j.ijforecast.2019.04.014](https://doi.org/10.1016/j.ijforecast.2019.04.014)

> Evidencia a gran escala de que los métodos complejos no superan sistemáticamente a los
> simples. Sustenta que comparar contra la ingenua no es un trámite.
>
> *Se usa en:* justificación de H4.

---

## 5. Procesamiento musical

**[11]** Müller, M. (2015). *Fundamentals of Music Processing: Audio, Analysis, Algorithms,
Applications*. Springer.
DOI: [10.1007/978-3-319-21945-5](https://doi.org/10.1007/978-3-319-21945-5)

> El manual del área. Cubre el croma, las curvas de novedad, la autocorrelación aplicada a
> tempo y métrica, y el tempograma. Es la fuente del criterio de usar la ACF de la
> envolvente para detectar la estructura métrica.
>
> *Se usa en:* `scripts/03`, `04` y `06`; interpretación de la ACF en el EDA.

**[12]** Ellis, D. P. W. (2007). *Beat Tracking by Dynamic Programming*. **Journal of New
Music Research 36**(1), 51–60.
DOI: [10.1080/09298210701653344](https://doi.org/10.1080/09298210701653344)

> El algoritmo detrás de `librosa.beat.beat_track`. Se cita no solo por usarlo sino por
> **documentar su límite**: su estimación de tempo erraba el compás lo suficiente como para
> desalinear las mediciones de los múltiplos, lo que motivó el detector por suma armónica.
>
> *Se usa en:* `scripts/02`; sección 2 del plan de trabajo (iteración 4 del criterio).

**[13]** Foote, J. (1999). *Visualizing Music and Audio using Self-Similarity*. **ACM
Multimedia '99**, 77–80.
DOI: [10.1145/319463.319472](https://doi.org/10.1145/319463.319472)

> Introduce la matriz de autosimilitud para analizar estructura musical. Es el antecedente
> conceptual de medir periodicidad armónica con la ACF del croma.
>
> *Se usa en:* `scripts/05_contenido_musical.py`; justificación armónica de L = 775.

---

## 6. Jazz y aprendizaje profundo

**[14]** ✓ Friberg, A. y Sundström, A. (2002). *Swing Ratios and Ensemble Timing in Jazz
Performance: Evidence for a Common Rhythmic Pattern*. **Music Perception 19**(3), 333–349.

> Mide empíricamente la proporción de *swing* en el patrón de ride de bateristas de jazz: la
> corchea larga dura hasta el doble que la corta, acercándose a un tresillo.
>
> *Se usa en:* interpretación de los picos de subdivisión de la ACF, que aparecen entre la
> corchea recta y la swingueada. **Pendiente de confirmar con análisis de onsets antes de
> afirmarlo en el informe.**

**[15]** ✓ Hakimi, S., Bhonker, N. y El-Yaniv, R. (2020). *BebopNet: Deep Neural Models for
Personalized Jazz Improvisations*. **ISMIR 2020**. Premio a la mejor investigación.
[shunithaviv.github.io/bebopnet](https://shunithaviv.github.io/bebopnet)

> Genera solos de bebop con un modelo de lenguaje sobre notas, aprendizaje de preferencias y
> búsqueda en haz.
>
> *Se usa en:* contexto del dominio. Sirve para delimitar por contraste: BebopNet genera
> notas simbólicas, este trabajo pronostica una envolvente continua de audio.

**[16]** ✓ Wu, S.-L. y Yang, Y.-H. (2020). *The Jazz Transformer on the Front Line:
Exploring the Shortcomings of AI-composed Music through Quantitative Measures*. **ISMIR
2020**. Preprint: [arXiv:2008.01307](https://arxiv.org/abs/2008.01307)

> Entrena un Transformer-XL sobre *lead sheets* de jazz y, sobre todo, **mide
> cuantitativamente en qué falla**, en vez de presentar solo ejemplos favorables.
>
> *Se usa en:* contexto del dominio; modelo de cómo reportar las limitaciones del propio
> resultado en las conclusiones.

---

## 7. Cómo citar la pista

> Russell, J. (2016). *Menage A Trois* [grabación], del álbum *Neopolitan*. Jamendo.
> [jamendo.com/track/1373035](https://www.jamendo.com/track/1373035)
> Licencia Creative Commons: **pendiente de anotar desde la página de la pista.**

La ficha del dataset exige fuente, enlace y licencia. **Este es el único dato del dataset
que todavía falta** y hay que tomarlo de la página de Jamendo antes de la entrega.
