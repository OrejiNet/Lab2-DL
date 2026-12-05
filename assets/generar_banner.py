# -*- coding: utf-8 -*-
"""Banner del repositorio: un pulpo baterista, en clave de poster de jazz.

La referencia son los posters del Tokyo Jazz Club: fondo hueso, silueta plana
en tinta, bermellon de acento y tipografia pesada en versales.

El pulpo no es un adorno. Es la metafora del experimento central: ocho brazos
que alcanzan hacia atras distancias distintas, igual que las arquitecturas
sostienen ventanas de 86, 258 y 775 pasos. Tres tentaculos llevan rotulado
cuanto pasado alcanzan.

Y el parche del bombo lleva la envolvente de energia REAL de "Menage A Trois"
(John Russell) dibujada en circulo: la señal que el laboratorio pronostica,
puesta donde el pulpo golpea.

Datos: envolvente_banner.csv, el unico .csv versionado. Si falta, se sintetiza.

Salida: groovecast_banner.png (1200x627).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Rectangle, Polygon
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from pulpo import (bezier, cinta, tentaculo, palillo, tambor, platillo,
                   texto_tracking, red_desplegada, llave, flecha)

W, H = 1200, 627
DPI = 100
COMPAS, VUELTAS = 86, 34

HUESO = "#F1E7D3"
TINTA = "#17120F"
BERMELLON = "#DC4A22"
CREMA = "#F8F1E2"
OCRE = "#E3B263"

rng = np.random.default_rng(42)


def _primera(*familias):
    import matplotlib.font_manager as fm
    hay = {f.name for f in fm.fontManager.ttflist}
    for f in familias:
        if f in hay:
            return f
    return "DejaVu Sans"


DISPLAY = _primera("Franklin Gothic Medium", "Impact", "Segoe UI", "Arial")
# Una sola familia para todo el texto, diferenciada por tamaño, color y
# tracking. Es el movimiento clasico de cartel: tres familias compitiendo se
# ven como una plantilla, una sola bien graduada se ve como un sistema.
# Consolas queda solo para las cifras, que es donde la monoespaciada aporta.
CUERPO = _primera("Franklin Gothic Medium", "Bahnschrift", "Segoe UI", "Arial")
MONO = _primera("Consolas", "DejaVu Sans Mono")
FINO = "\u2009"


def cuerpo_para_ancho(texto, familia, ancho_px, ref=100.0):
    """Tamaño que hace que `texto` mida `ancho_px`. Las familias se resuelven
    por cascada, asi que en otra maquina el ancho cambia: hay que medir."""
    w = TextPath((0, 0), texto, prop=FontProperties(family=familia, size=ref)).get_extents().width
    return ref * ancho_px / (w * DPI / 72.0)


def cargar_envolvente():
    ruta = Path(__file__).with_name("envolvente_banner.csv")
    n = COMPAS * VUELTAS
    if ruta.exists():
        import csv
        with open(ruta, encoding="utf-8") as f:
            r = csv.reader(f); next(r)
            v = np.array([float(x[0]) for x in r])
        if len(v) >= n:
            return v[:n]
    t = np.arange(n)
    return 0.11 * np.abs(np.sin(np.pi * t / (COMPAS / 4))) ** 8 + np.abs(rng.normal(0, .012, n))


env = cargar_envolvente()
env = (env - env.min()) / (env.max() - env.min() + 1e-12)

fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
ax.add_patch(Rectangle((0, 0), W, H, facecolor=HUESO, edgecolor="none", zorder=0))

# ============================ LA BATERIA ====================================
BX = W * 0.300                       # eje del kit
platillo(ax, BX - 222, 344, 84, TINTA, zorder=3, inclinacion=-10)
# El platillo derecho se mantiene a la izquierda de TX: si invade el bloque
# de texto, la pieza deja de tener dos zonas y pasa a ser un amontonamiento.
platillo(ax, BX + 172, 372, 66, BERMELLON, zorder=3, inclinacion=8)
tambor(ax, BX - 150, 196, 128, 92, TINTA, OCRE, zorder=4)
tambor(ax, BX + 158, 206, 112, 80, TINTA, OCRE, zorder=4)

# bombo: el parche lleva la envolvente real en circulo
BOMBO_C, BOMBO_R = (BX, 150), 118
ax.add_patch(Circle(BOMBO_C, BOMBO_R, facecolor=TINTA, edgecolor="none", zorder=5))
ax.add_patch(Circle(BOMBO_C, BOMBO_R * 0.84, facecolor=CREMA, edgecolor="none", zorder=6))
ang = np.linspace(0, 2 * np.pi, len(env), endpoint=False) - np.pi / 2
r_in = BOMBO_R * 0.30
rr = r_in + env * (BOMBO_R * 0.50)
for i in range(0, len(env), 3):
    x0 = BOMBO_C[0] + r_in * np.cos(ang[i]); y0 = BOMBO_C[1] + r_in * np.sin(ang[i])
    x1 = BOMBO_C[0] + rr[i] * np.cos(ang[i]); y1 = BOMBO_C[1] + rr[i] * np.sin(ang[i])
    ax.plot([x0, x1], [y0, y1], color=BERMELLON if env[i] > 0.42 else TINTA,
            lw=1.5, alpha=0.95, zorder=7, solid_capstyle="butt")
ax.add_patch(Circle(BOMBO_C, r_in * 0.55, facecolor=TINTA, edgecolor="none", zorder=8))

# ============================ EL PULPO ======================================
PX, PY = BX, 436                     # centro del manto
# tentaculos: cuatro hacia la bateria, cuatro al aire con palillos
T = [
    # (p0, c1, c2, p3, grosor, suckers)
    ((PX - 52, PY - 40), (PX - 190, PY - 10), (PX - 268, PY - 120), (PX - 232, PY - 215), 36, True),
    ((PX - 30, PY - 56), (PX - 108, PY - 150), (PX - 66, PY - 236), (PX - 148, PY - 282), 34, True),
    ((PX + 30, PY - 56), (PX + 112, PY - 152), (PX + 78, PY - 240), (PX + 168, PY - 276), 34, True),
    ((PX + 52, PY - 40), (PX + 196, PY - 14), (PX + 262, PY - 118), (PX + 226, PY - 206), 36, True),
    ((PX - 62, PY - 6), (PX - 170, PY + 54), (PX - 132, PY + 142), (PX - 226, PY + 118), 30, False),
    ((PX + 62, PY - 6), (PX + 168, PY + 58), (PX + 132, PY + 146), (PX + 222, PY + 114), 30, False),
    ((PX - 40, PY - 48), (PX - 96, PY - 108), (PX - 40, PY - 150), (PX - 16, PY - 212), 26, True),
    ((PX + 40, PY - 48), (PX + 98, PY - 110), (PX + 44, PY - 152), (PX + 22, PY - 208), 26, True),
]
for p0, c1, c2, p3, w, su in T:
    tentaculo(ax, p0, c1, c2, p3, w, TINTA, zorder=9, suckers=su, color_sucker=HUESO)

# palillos en los dos tentaculos levantados
# Los palillos arrancan en la punta de los brazos levantados. El angulo y el
# largo estan elegidos para que la punta quede dentro del cuadro: un palillo
# cortado por el borde lee como error de encuadre.
palillo(ax, PX - 226, PY + 118, 26, 96, BERMELLON)
palillo(ax, PX + 222, PY + 114, 154, 96, BERMELLON)

# manto y cabeza
ax.add_patch(Ellipse((PX, PY + 18), 186, 212, facecolor=TINTA, edgecolor="none", zorder=10))
ax.add_patch(Ellipse((PX, PY - 34), 196, 128, facecolor=TINTA, edgecolor="none", zorder=10))
for s in (-1, 1):
    ax.add_patch(Ellipse((PX + s * 42, PY - 16), 34, 46, angle=s * 10,
                         facecolor=OCRE, edgecolor="none", zorder=11))
    ax.add_patch(Ellipse((PX + s * 42, PY - 18), 13, 30, angle=s * 10,
                         facecolor=TINTA, edgecolor="none", zorder=12))

# ============================ TIPOGRAFIA ====================================
TX, MD = W * 0.515, 56
ANCHO = W - MD - TX

TITULO = "GROOVECAST"
TRACK_TIT = 3.0
cuerpo_tit = cuerpo_para_ancho(TITULO, DISPLAY, ANCHO - TRACK_TIT * (len(TITULO) - 1))
texto_tracking(ax, TX, H * 0.775, TITULO, cuerpo_tit, DISPLAY, BERMELLON,
               tracking=TRACK_TIT, dpi=DPI, zorder=15)

ax.add_patch(Rectangle((TX, H * 0.668), ANCHO, 6, facecolor=TINTA,
                       edgecolor="none", zorder=15))

texto_tracking(ax, TX, H * 0.592, "PRONÓSTICO DE LA ENVOLVENTE DE ENERGÍA", 16,
               CUERPO, TINTA, tracking=1.9, dpi=DPI, zorder=15)
texto_tracking(ax, TX, H * 0.520, "EN UNA GRABACIÓN DE JAZZ FUSION", 16,
               CUERPO, TINTA, tracking=1.9, dpi=DPI, zorder=15, alpha=0.58)

texto_tracking(ax, TX, H * 0.432, "RNN · LSTM · GRU · TRANSFORMER", 12.5,
               CUERPO, BERMELLON, tracking=2.4, dpi=DPI, zorder=15)

# --- el metodo: la red recurrente desplegada --------------------------------
# Reemplaza a tres cajas con los largos de ventana que quedaban sueltas en la
# maqueta: no se relacionaban con nada. Colgadas de la cadena, en cambio,
# dicen lo que son: cuantos pasos hacia atras alcanza cada ventana.
N_CTX, N_PRED = 6, 2
R_NODO, PASO = 13.5, 56
X0_RED = TX + 30
Y_H = 170.0      # medido en pixeles: el diagrama tiene que caber
                 # entre la barra del pie (y=45) y la linea de modelos
centros = red_desplegada(ax, X0_RED, Y_H, PASO, N_CTX, N_PRED, R_NODO,
                         TINTA, OCRE, BERMELLON, CUERPO, zorder=14)

# llave bajo la ventana de contexto
x_ini = centros[0][0] - R_NODO - 6
x_fin = centros[N_CTX - 1][0] + R_NODO + 6
llave(ax, x_ini, x_fin, Y_H - 64, 8, TINTA, zorder=15)
texto_tracking(ax, (x_ini + x_fin) / 2, Y_H - 80, "VENTANA L", 9.5, CUERPO, TINTA,
               tracking=2.0, dpi=DPI, ha="center", zorder=15)
texto_tracking(ax, (x_ini + x_fin) / 2, Y_H - 101, "86 · 258 · 775 PASOS", 11,
               CUERPO, TINTA, tracking=1.4, dpi=DPI, ha="center", zorder=15)

# llave sobre el horizonte
xp_ini = centros[N_CTX][0] - R_NODO - 6
xp_fin = centros[-1][0] + R_NODO + 6
llave(ax, xp_ini, xp_fin, Y_H + 74, -8, BERMELLON, zorder=15)
texto_tracking(ax, (xp_ini + xp_fin) / 2, Y_H + 91, "H = 86", 10.5, CUERPO,
               BERMELLON, tracking=1.6, dpi=DPI, ha="center", zorder=15)

# rotulos del esquema canonico
ax.text(centros[0][0] - PASO * 0.34, Y_H + 13, "W", color=TINTA, fontsize=9,
        family=CUERPO, ha="center", va="center", zorder=15, style="italic")
ax.text(centros[0][0] - 14, Y_H - 26, "U", color=TINTA, fontsize=9, family=CUERPO,
        ha="center", va="center", zorder=15, style="italic")
ax.text(centros[-1][0] + 15, Y_H + 27, "V", color=BERMELLON, fontsize=9,
        family=CUERPO, ha="center", va="center", zorder=15, style="italic")
ax.text(W - MD, H * 0.098, "36 517 pasos · 43 Hz", color=TINTA, fontsize=9.5,
        family=MONO, ha="right", va="center", zorder=15, alpha=0.55)

# pie: la firma a la izquierda, el credito de la pista a la derecha
ax.add_patch(Rectangle((0, 0), W, H * 0.072, facecolor=TINTA, edgecolor="none", zorder=15))
texto_tracking(ax, 56, H * 0.036, "CRISTOPHER ANGULO AHUMADA", 12, CUERPO,
               CREMA, tracking=2.8, dpi=DPI, zorder=16)
ax.text(W - MD, H * 0.036, "Menage A Trois · John Russell · CC · MTG-Jamendo",
        color=OCRE, fontsize=10, family=MONO, ha="right", va="center", zorder=16,
        alpha=0.78)
SALIDA = Path(__file__).with_name("groovecast_banner.png")
fig.savefig(SALIDA, dpi=DPI, facecolor=HUESO, pad_inches=0)
plt.close(fig)
from PIL import Image
Image.open(SALIDA).convert("RGB").quantize(colors=96).save(SALIDA, optimize=True)
print(f"banner generado: {SALIDA}  ({SALIDA.stat().st_size/1024:.0f} KB)")
