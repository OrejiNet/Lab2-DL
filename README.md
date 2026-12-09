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
| Tarea | Pronóstico multipaso de la envolvente de energía RMS |
| Serie | **36.517 pasos × 16 variables**, 0 faltantes (mínimo exigido: 10.000 × 2) |
| Extensiones | **1** (lo que corresponde a un grupo de 1 integrante) |
| Hardware | Local — NVIDIA RTX 4070 12 GB |
| Estado | 🚧 **En curso** — dataset cerrado, EDA y modelos pendientes |

> **Pregunta del problema.** Dada la evolución reciente de la energía y el timbre de una
> grabación de jazz fusion con batería en vivo, ¿se puede pronosticar su envolvente de
> energía durante el próximo ciclo de 2 segundos, y cuánto pasado necesita cada
> arquitectura para lograrlo?

**Lo que este trabajo NO es:** no genera música ni compone. Pronostica el *groove* —la forma
de la energía en el tiempo—, que es pronóstico de series de tiempo, que es lo que pide la
Opción B.

## El dataset en una línea

Un track de 14 minutos convertido en una serie de tiempo multivariada: cada 23 ms se
extraen 16 descriptores de audio con `librosa`. El objetivo es `rms` (energía); las
exógenas son `centroide`, `rolloff` y `zcr`, elegidas porque **anticipan** la energía con
correlaciones de hasta |r| = 0,24 a rezago.

| Parámetro | Valor | De dónde sale |
|---|---|---|
| Frecuencia | 43,0664 Hz (sr 22.050, hop 512) | **1 paso = 23,22 ms**; 43 pasos = 1 s |
| `window_lengths` | **[86, 258, 775] pasos** = 2,00 / 5,99 / 18,00 s | los 3 picos más prominentes de la ACF, separación ≥ 3× |
| Prominencias | +0,374 / +0,346 / +0,359 | sobre el fondo local de la ACF |
| `period` / `horizon` | 86 / 86 (2,00 s) | el ciclo detectado por suma armónica |
| Partición | 70/15/15 cronológica | 25.561 / 5.477 / 5.477 pasos |
| Vara a batir | **0,558** (ingenua estacional) | muy por encima del 0,25 que indicaría un loop |

La selección del dataset está documentada en [`docs/plan_trabajo.md`](docs/plan_trabajo.md),
y el ranking completo de las 17 candidatas medidas, con sus `window_lengths` ya calculadas
y el motivo de cada descarte, en [`docs/ranking_candidatas.md`](docs/ranking_candidatas.md).

## Estructura

```
assets/      generador del banner y el fragmento de envolvente que usa
audio/       los mp3 (ignorados por git: 145 MB de terceros)
datos/       las series extraídas (ignoradas: se regeneran con 02)
docs/        plan de trabajo, ranking de candidatas, referencias, enunciado
notebooks/   00 es el código base del profesor; el resto es el trabajo
reports/     figuras y tablas generadas
scripts/     la cadena de selección y extracción del dataset
```

## Reproducir la cadena del dataset

```bash
pip install -r requirements.txt
# torch con CUDA (la rueda de PyPI es la de CPU):
pip install torch==2.9.1+cu128 --index-url https://download.pytorch.org/whl/cu128

cd scripts
python -P 01_descargar_audio.py --todas --ronda2   # 17 pistas desde Jamendo, ~145 MB
python -P 03_comparar_candidatas.py                # mide y rankea las 17
python -P 02_extraer_serie.py ../audio/track_1373035.mp3   # genera el CSV
python -P 05_contenido_musical.py                  # armonía, timbre, correlación con rezago
python -P 06_elegir_ventanas.py                    # los 3 largos de ventana desde la ACF
```

Se usa `python -P` y no `-I`: `-P` evita cargar módulos desde el directorio de trabajo, que
es la protección que importa, sin excluir el *site-packages* de usuario donde vive
`decorator`, una dependencia de `librosa`.

### El audio no se versiona

Las 17 pistas son Creative Commons de Jamendo y no nos corresponde redistribuirlas. El
script las vuelve a bajar desde la fuente. Lo mismo con los CSV: se regeneran.

## Cómo se eligió la pista: cinco criterios, cuatro corregidos

Se auditaron de oído y se midieron 17 candidatas. El criterio falló y se corrigió cuatro
veces, y cada corrección está escrita en el código:

1. **Oído** — descarta lo plano, pero no distingue "tiene batería" de "tiene batería
   métricamente regular".
2. **ACF cruda** — engañosa: premia señales sostenidas. *Aurora Borealis* salió primera con
   0,776 teniendo la ACF alta en *todos* los rezagos y ningún pico real.
3. **Prominencia sobre el fondo local** — mide estructura rítmica de verdad.
4. **Período por suma armónica** — corrige a `librosa.beat_track`, que erraba el compás por
   2 pasos y hacía caer la medición de la frase dentro de un valle.
5. **Tres picos prominentes separados ≥ 3×** — sin intentar nombrar el compás, que era la
   fuente del error de octava.

Coincidencia entre oído y medición: **5 de 5**. Las cinco pistas descartadas escuchando
quedaron todas en la mitad inferior del ranking.

## Referencias

En [`docs/REFERENCIAS.md`](docs/REFERENCIAS.md), con la indicación de dónde se usa cada una.
