# -*- coding: utf-8 -*-
"""Banner lo-fi del repositorio: la envolvente de energia y la ventana deslizante.

La imagen muestra el objeto real del laboratorio en vez de una ilustracion: la
envolvente de energia RMS de 21 compases de "Menage A Trois" (John Russell), con
la ventana de contexto en ambar y el horizonte a pronosticar en coral. Las lineas
verticales tenues marcan los compases de 86 pasos detectados en la ACF.

Paleta calida de vinilo ---ambar, coral, sepia--- con grano de pelicula, vineta y
lineas de barrido. Es la contraparte del banner indigo del Laboratorio 1.

Los datos vienen de envolvente_banner.csv (18 KB, el unico .csv versionado), un
fragmento desde el minuto 9,33 del track elegido por ser el de mayor dinamica.
Si el archivo no esta, se sintetiza una envolvente con la misma estructura.

Salida: groovecast_banner.png (1200x627, el formato de portada de LinkedIn).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import matplotlib.patheffects as pe
from pathlib import Path

W, H = 1200, 627
DPI = 100
SEED = 42
COMPAS = 86                      # pasos, detectado por suma armonica de la ACF
PASOS = 1806                     # 21 compases = 41,9 s

# --- paleta -----------------------------------------------------------------
FONDO_HONDO = "#140d08"          # marron casi negro, esquinas
FONDO_MEDIO = "#3a2414"          # sepia calido en el centro

AMBAR = "#e8a33d"                # la ventana de contexto
AMBAR_CLARO = "#f5c877"
CORAL = "#e8593c"                # el horizonte a pronosticar
CORAL_CLARO = "#f08a6e"
HUMO = "#f0e3d0"
BRONCE = "#8a6a3f"

rng = np.random.default_rng(SEED)


def cargar_envolvente() -> np.ndarray:
    """La envolvente real; si falta el csv, una sintetica con la misma forma."""
    ruta = Path(__file__).with_name("envolvente_banner.csv")
    if ruta.exists():
        import csv
        with open(ruta, encoding="utf-8") as f:
            r = csv.reader(f)
            next(r)
            return np.array([float(x[0]) for x in r])
    print("[INFO] envolvente_banner.csv no esta: se sintetiza una equivalente.")
    t = np.arange(PASOS)
    pulso = COMPAS / 4
    golpe = np.abs(np.sin(np.pi * t / pulso)) ** 8
    acento = 1 + 0.5 * (np.cos(2 * np.pi * t / COMPAS) > 0.7)
    forma = 1 + 0.35 * np.sin(2 * np.pi * t / (6 * COMPAS))
    ruido = np.abs(rng.normal(0, 0.012, PASOS))
    return 0.11 * golpe * acento * forma + ruido


env = cargar_envolvente()[:PASOS]
env = env / env.max()

fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

# --- fondo: degradado radial calido hacia la izquierda ----------------------
CX, CY = W * 0.26, H * 0.46
yy, xx = np.mgrid[0:H, 0:W]
dist = np.sqrt(((xx - CX) / W) ** 2 + ((yy - CY) / H) ** 2)
campo = np.clip(1 - dist / 0.88, 0, 1) ** 1.5

c_hondo = np.array(matplotlib.colors.to_rgb(FONDO_HONDO))
c_medio = np.array(matplotlib.colors.to_rgb(FONDO_MEDIO))
fondo = c_hondo[None, None, :] + campo[..., None] * (c_medio - c_hondo)[None, None, :]
ax.imshow(fondo, extent=[0, W, 0, H], origin="lower", zorder=0,
          interpolation="bilinear")

# --- geometria de la envolvente ---------------------------------------------
# Ocupa todo el ancho; el texto va sobre la mitad derecha con un velo encima.
X0, X1 = -20.0, W + 20.0
BASE_Y, ALTO = H * 0.17, H * 0.52
px = np.linspace(X0, X1, PASOS)
py = BASE_Y + env * ALTO

# la ventana de contexto termina donde arranca el horizonte
# El corte va bien a la izquierda a proposito: asi se leen las TRES zonas
# ---contexto, horizonte, futuro desconocido--- antes de que empiece el velo
# del texto, y el futuro se apaga literalmente dentro de la penumbra.
I_CORTE = int(PASOS * 0.30)
I_FIN_H = int(PASOS * 0.385)

# --- lineas de compas: cada 86 pasos ----------------------------------------
for b in range(0, PASOS, COMPAS):
    x = px[b]
    vis = 0.34 if b < I_FIN_H else 0.16    # se desvanecen con el futuro
    ax.plot([x, x], [BASE_Y - 14, BASE_Y + ALTO * 1.02], color=BRONCE,
            lw=0.9, alpha=vis, zorder=1, solid_capstyle="butt")

# --- franja de la ventana de contexto ---------------------------------------
ax.add_patch(Rectangle((px[0], BASE_Y - 16), px[I_CORTE] - px[0], ALTO * 1.05,
                       facecolor=AMBAR, alpha=0.07, edgecolor="none", zorder=1))
# --- franja del horizonte ---------------------------------------------------
ax.add_patch(Rectangle((px[I_CORTE], BASE_Y - 16), px[I_FIN_H] - px[I_CORTE],
                       ALTO * 1.05, facecolor=CORAL, alpha=0.13,
                       edgecolor="none", zorder=1))

# --- la envolvente: relleno mas linea, en dos tramos ------------------------
def tramo(a, b, color, color_claro, alpha_relleno, lw, zorder):
    ax.fill_between(px[a:b], BASE_Y, py[a:b], color=color,
                    alpha=alpha_relleno, linewidth=0, zorder=zorder)
    ax.plot(px[a:b], py[a:b], color=color_claro, lw=lw * 3.0, alpha=0.10,
            solid_capstyle="round", zorder=zorder + 1)
    ax.plot(px[a:b], py[a:b], color=color_claro, lw=lw, alpha=0.92,
            solid_capstyle="round", zorder=zorder + 2)


tramo(0, I_CORTE + 1, AMBAR, AMBAR_CLARO, 0.34, 1.5, 2)
tramo(I_CORTE, I_FIN_H + 1, CORAL, CORAL_CLARO, 0.40, 1.7, 2)
# el futuro mas alla del horizonte queda apagado: no se pronostica
ax.fill_between(px[I_FIN_H:], BASE_Y, py[I_FIN_H:], color=BRONCE,
                alpha=0.20, linewidth=0, zorder=2)
ax.plot(px[I_FIN_H:], py[I_FIN_H:], color="#b89066", lw=1.1, alpha=0.52,
        zorder=3)
ax.text(px[int(PASOS * 0.46)], BASE_Y - 34, "futuro desconocido",
        color="#9c7a52", fontsize=10.5, family="DejaVu Sans", ha="left",
        va="center", zorder=9)

# --- linea base y marca del instante de corte -------------------------------
ax.plot([X0, X1], [BASE_Y, BASE_Y], color=HUMO, lw=0.9, alpha=0.22, zorder=4)
xc = px[I_CORTE]
ax.plot([xc, xc], [BASE_Y - 20, BASE_Y + ALTO * 1.06], color=CORAL_CLARO,
        lw=1.6, alpha=0.75, zorder=5, linestyle=(0, (5, 4)))

# --- etiquetas sobre la envolvente ------------------------------------------
SOMBRA = "#120b06"


def halo(ancho):
    return [pe.withStroke(linewidth=ancho, foreground=SOMBRA)]


ax.text((px[0] + xc) / 2, BASE_Y - 34, "ventana de contexto    L", color=AMBAR_CLARO,
        fontsize=11.5, family="DejaVu Sans", ha="center", va="center",
        zorder=9, path_effects=halo(4))
ax.text((xc + px[I_FIN_H]) / 2, BASE_Y + ALTO * 1.14, "horizonte  H",
        color=CORAL_CLARO, fontsize=11.5, family="DejaVu Sans", ha="center",
        va="center", zorder=9, path_effects=halo(4))

# --- velo degradado bajo el texto -------------------------------------------
rampa = np.clip((xx / W - 0.40) / 0.34, 0, 1) ** 1.15
velo = np.zeros((H, W, 4))
velo[..., 0] = 0.055
velo[..., 1] = 0.035
velo[..., 2] = 0.020
velo[..., 3] = rampa * 0.86
ax.imshow(velo, extent=[0, W, 0, H], origin="lower", zorder=7,
          interpolation="bilinear")

# --- texto ------------------------------------------------------------------
TX = W * 0.565

ax.text(TX, H * 0.70, "GrooveCast", color="#fdf6ec", fontsize=52,
        fontweight="bold", family="DejaVu Sans", ha="left", va="center",
        zorder=9, path_effects=halo(7))

ax.plot([TX, TX + 178], [H * 0.575, H * 0.575], color=AMBAR, lw=3.0,
        alpha=0.95, zorder=9, solid_capstyle="round",
        path_effects=[pe.withStroke(linewidth=6, foreground=SOMBRA)])

ax.text(TX, H * 0.495, "Pronóstico de la envolvente", color="#f2e4d2",
        fontsize=15.5, family="DejaVu Sans", ha="left", va="center",
        zorder=9, path_effects=halo(4.5))
ax.text(TX, H * 0.415, "de energía en jazz fusion", color="#f2e4d2",
        fontsize=15.5, family="DejaVu Sans", ha="left", va="center",
        zorder=9, path_effects=halo(4.5))
ax.text(TX, H * 0.305, "RNN  ·  LSTM  ·  GRU  ·  Transformer", color=AMBAR_CLARO,
        fontsize=12, family="DejaVu Sans", ha="left", va="center",
        zorder=9, path_effects=halo(4))
ax.text(TX, H * 0.225, "36.517 pasos  ·  43 Hz  ·  L = 86 / 258 / 775",
        color="#c9a87a", fontsize=10.5, family="DejaVu Sans", ha="left",
        va="center", zorder=9, path_effects=halo(4))

# --- grano de pelicula, vineta y barrido: la firma lo-fi --------------------
grano = rng.normal(0, 1, (H, W, 1)).repeat(3, axis=2)
grano = (grano - grano.min()) / (grano.max() - grano.min())
ax.imshow(grano, extent=[0, W, 0, H], origin="lower", alpha=0.052, zorder=10,
          interpolation="nearest")

vineta = np.clip(dist / 0.95, 0, 1) ** 2.0
negro = np.zeros((H, W, 4))
negro[..., 3] = vineta * 0.40
ax.imshow(negro, extent=[0, W, 0, H], origin="lower", zorder=11,
          interpolation="bilinear")

barrido = np.zeros((H, W, 4))
barrido[::3, :, 3] = 0.032
ax.imshow(barrido, extent=[0, W, 0, H], origin="lower", zorder=12,
          interpolation="nearest")

SALIDA = Path(__file__).with_name("groovecast_banner.png")
fig.savefig(SALIDA, dpi=DPI, facecolor=FONDO_HONDO, pad_inches=0)
plt.close(fig)

# El grano arruina la compresion PNG. Cuantizar a 256 colores con difuminado
# deja el archivo a la mitad sin diferencia apreciable.
from PIL import Image

im = Image.open(SALIDA).convert("RGB")
im.quantize(colors=256, method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.FLOYDSTEINBERG).save(SALIDA, optimize=True)
print(f"banner generado: {SALIDA}  ({SALIDA.stat().st_size/1024:.0f} KB)")
