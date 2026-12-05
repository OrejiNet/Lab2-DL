# -*- coding: utf-8 -*-
"""Banner del repositorio: un vinilo cuyo surco es la envolvente real del track.

El nombre del proyecto ya pedia la metafora. "Groove" es el ritmo y es el surco
del disco, asi que el surco ES la señal: una espiral de 34 vueltas ---34 compases
de 86 pasos--- cuyo radio se modula con la energia RMS de "Menage A Trois"
(John Russell). Donde la musica golpea, el surco se ensancha y se enciende.

Sobre esa espiral se marca en coral la cuña del horizonte: el compas que los
modelos tienen que pronosticar. Todo lo que viene despues se apaga.

Paleta calida de vinilo con grano de pelicula, viñeta y lineas de barrido, en
contraste con el banner indigo del Laboratorio 1.

Datos: envolvente_banner.csv (el unico .csv versionado), tomado del tramo de
mayor dinamica del track. Si falta, se sintetiza una envolvente equivalente.

Salida: groovecast_banner.png (1200x627, formato de portada de LinkedIn).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.patheffects as pe
from pathlib import Path

W, H = 1200, 627
DPI = 100
SEED = 42
COMPAS = 86
VUELTAS = 34

FONDO_HONDO = "#0d0805"
FONDO_MEDIO = "#38210f"
AMBAR = "#e8a33d"
AMBAR_CLARO = "#f7d08a"
CORAL = "#ef5f3c"
CORAL_CLARO = "#ff9470"
CREMA = "#fdf2e0"
BRONCE = "#7d5c34"

rng = np.random.default_rng(SEED)

def _primera(*familias):
    """La primera familia instalada; DejaVu Sans si no hay ninguna."""
    import matplotlib.font_manager as fm
    hay = {f.name for f in fm.fontManager.ttflist}
    for f in familias:
        if f in hay:
            return f
    return "DejaVu Sans"


DISPLAY = _primera("Franklin Gothic Medium", "Segoe UI", "Arial")
CUERPO = _primera("Segoe UI", "Corbel", "Calibri", "Arial")
MONO = _primera("Consolas", "DejaVu Sans Mono")


# --- datos ------------------------------------------------------------------
def cargar_envolvente() -> np.ndarray:
    ruta = Path(__file__).with_name("envolvente_banner.csv")
    n = COMPAS * VUELTAS
    if ruta.exists():
        import csv
        with open(ruta, encoding="utf-8") as f:
            r = csv.reader(f); next(r)
            v = np.array([float(x[0]) for x in r])
        if len(v) >= n:
            return v[:n]
    print("[INFO] sin csv: se sintetiza una envolvente equivalente.")
    t = np.arange(n)
    golpe = np.abs(np.sin(np.pi * t / (COMPAS / 4))) ** 8
    acento = 1 + 0.5 * (np.cos(2 * np.pi * t / COMPAS) > 0.7)
    forma = 1 + 0.35 * np.sin(2 * np.pi * t / (6 * COMPAS))
    return 0.11 * golpe * acento * forma + np.abs(rng.normal(0, 0.012, n))


env = cargar_envolvente()
env = (env - env.min()) / (env.max() - env.min() + 1e-12)
N = len(env)

fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

CX, CY = W * 0.275, H * 0.50
yy, xx = np.mgrid[0:H, 0:W]
dist = np.sqrt(((xx - CX) / W) ** 2 + ((yy - CY) / H) ** 2)

# --- fondo ------------------------------------------------------------------
campo = np.clip(1 - dist / 0.80, 0, 1) ** 1.5
c0 = np.array(matplotlib.colors.to_rgb(FONDO_HONDO))
c1 = np.array(matplotlib.colors.to_rgb(FONDO_MEDIO))
ax.imshow(c0[None, None, :] + campo[..., None] * (c1 - c0)[None, None, :],
          extent=[0, W, 0, H], origin="lower", zorder=0, interpolation="bilinear")

# --- cuerpo del disco: un circulo oscuro bajo el surco ----------------------
R_EXT, R_INT = H * 0.455, H * 0.145
ax.add_patch(plt.Circle((CX, CY), R_EXT * 1.045, facecolor="#120b06",
                        edgecolor="#2a1a0e", lw=1.6, zorder=1))

# --- el surco: espiral con el radio modulado por la energia -----------------
t = np.linspace(0, VUELTAS, N)
ang = 2 * np.pi * t - np.pi / 2
r_base = R_EXT - (R_EXT - R_INT) * (t / VUELTAS)
paso = (R_EXT - R_INT) / VUELTAS
r = r_base + (env - 0.5) * paso * 0.82          # el surco se ensancha al golpear
sx = CX + r * np.cos(ang)
sy = CY + r * np.sin(ang)

segs = np.stack([np.column_stack([sx[:-1], sy[:-1]]),
                 np.column_stack([sx[1:], sy[1:]])], axis=1)
cmap = LinearSegmentedColormap.from_list(
    "vinilo", ["#4a3venue" if False else "#4a3a22", BRONCE, AMBAR, AMBAR_CLARO, CREMA])
e = env[:-1]
# el horizonte: la ultima vuelta y media se marca en coral
I_H = int(N * 0.955)
colores = cmap(np.clip(e * 1.15, 0, 1))
colores[I_H:] = matplotlib.colors.to_rgba(CORAL_CLARO)
alfas = 0.30 + 0.70 * e
alfas[I_H:] = 0.98
colores[:, 3] = alfas

ax.add_collection(LineCollection(segs, colors=colores, linewidths=0.8 + 1.7 * e,
                                 capstyle="round", zorder=3))
# halo tenue del surco, para el brillo
ax.add_collection(LineCollection(segs, colors=colores, linewidths=(0.8 + 1.7 * e) * 3.4,
                                 alpha=0.045, capstyle="round", zorder=2))

# --- etiqueta central del disco ---------------------------------------------
for rr, al, tono in [(R_INT * 1.5, 0.05, AMBAR), (R_INT * 1.22, 0.10, AMBAR)]:
    ax.add_patch(plt.Circle((CX, CY), rr, facecolor=tono, alpha=al,
                            edgecolor="none", zorder=4))
ax.add_patch(plt.Circle((CX, CY), R_INT * 0.95, facecolor="#c9832c",
                        edgecolor="#f0b460", lw=1.2, zorder=5))
ax.add_patch(plt.Circle((CX, CY), R_INT * 0.95, facecolor="#120b06",
                        alpha=0.18, edgecolor="none", zorder=5))
ax.add_patch(plt.Circle((CX, CY), 5.5, facecolor="#0d0805", edgecolor="none", zorder=7))
ax.text(CX, CY + R_INT * 0.42, "43 Hz", color="#33200c", fontsize=10,
        family=MONO, ha="center", va="center", zorder=6, alpha=0.82)
ax.text(CX, CY - R_INT * 0.46, "36 517 pasos", color="#33200c", fontsize=8.5,
        family=MONO, ha="center", va="center", zorder=6, alpha=0.72)

# --- destello especular: la luz resbalando sobre el vinilo ------------------
luz = np.exp(-(((xx - (CX - R_EXT * 0.42)) * 0.9 + (yy - (CY + R_EXT * 0.52)) * 1.5) ** 2)
             / (2 * (R_EXT * 0.52) ** 2))
dentro = (((xx - CX) ** 2 + (yy - CY) ** 2) < (R_EXT * 1.045) ** 2).astype(float)
brillo = np.zeros((H, W, 4))
brillo[..., 0], brillo[..., 1], brillo[..., 2] = 1.0, 0.88, 0.70
brillo[..., 3] = luz * dentro * 0.13
ax.imshow(brillo, extent=[0, W, 0, H], origin="lower", zorder=6,
          interpolation="bilinear")

# --- polvo ambar alrededor ---------------------------------------------------
n_p = 260
rad = R_EXT * (1.05 + np.abs(rng.normal(0, 0.55, n_p)))
a_p = rng.uniform(0, 2 * np.pi, n_p)
for x, y_, s in zip(CX + rad * np.cos(a_p), CY + rad * np.sin(a_p),
                    rng.uniform(1.0, 3.0, n_p)):
    if -30 < x < W + 30 and -30 < y_ < H + 30:
        ax.add_patch(plt.Circle((x, y_), s, facecolor=rng.choice([AMBAR, CORAL, CREMA]),
                                alpha=rng.uniform(0.10, 0.42), edgecolor="none", zorder=2))

# --- velo bajo el texto ------------------------------------------------------
rampa = np.clip((xx / W - 0.44) / 0.30, 0, 1) ** 1.15
velo = np.zeros((H, W, 4))
velo[..., 0], velo[..., 1], velo[..., 2] = 0.051, 0.031, 0.018
velo[..., 3] = rampa * 0.88
ax.imshow(velo, extent=[0, W, 0, H], origin="lower", zorder=8, interpolation="bilinear")

# --- texto ---------------------------------------------------------------
# Tipografia en clave Blue Note: Franklin Gothic ---lo mas cercano a la News
# Gothic que Reid Miles uso en las portadas del sello--- para el titulo en
# versales, Segoe UI para el texto corrido y Consolas para la linea de datos.
# El contraste entre la gotica de display y la monoespaciada es deliberado:
# separa el nombre del proyecto de las cifras que lo describen.
#
# matplotlib no tiene letter-spacing, asi que el tracking se consigue
# intercalando espacios finos (U+2009) o de pelo (U+200A) entre caracteres.
TX = W * 0.575
SOMBRA = "#0b0603"
FINO = " "   # Franklin Gothic no trae el de pelo (U+200A): solo este


def halo(a):
    return [pe.withStroke(linewidth=a, foreground=SOMBRA)]


def tracking(texto, sep):
    return sep.join(texto)


# antetitulo
ax.text(TX, H * 0.790, tracking("LABORATORIO 2 · OPCIÓN B", FINO), color=AMBAR,
        fontsize=10.5, family=CUERPO, ha="left", va="center", zorder=10,
        alpha=0.92, path_effects=halo(3.5))

# titulo
# El titulo va sin tracking: Franklin Gothic en versales a 55 pt ya tiene
# suficiente presencia, y el font carece del espacio de pelo que haria falta.
ax.text(TX, H * 0.665, "GROOVECAST", color=CREMA, fontsize=55,
        family=DISPLAY, ha="left", va="center", zorder=10, path_effects=halo(7))

ax.plot([TX, TX + 196], [H * 0.545, H * 0.545], color=AMBAR, lw=2.4, alpha=0.95,
        zorder=10, solid_capstyle="butt",
        path_effects=[pe.withStroke(linewidth=5, foreground=SOMBRA)])

# bajada
ax.text(TX, H * 0.462, "Pronóstico de la envolvente de energía", color="#f6ebda",
        fontsize=16, family=CUERPO, ha="left", va="center", zorder=10,
        path_effects=halo(4.5))
ax.text(TX, H * 0.384, "en una grabación de jazz fusion", color="#f6ebda",
        fontsize=16, family=CUERPO, ha="left", va="center", zorder=10,
        path_effects=halo(4.5))

# arquitecturas
ax.text(TX, H * 0.278, tracking("RNN · LSTM · GRU · TRANSFORMER", FINO),
        color=AMBAR_CLARO, fontsize=11, family=CUERPO, ha="left", va="center",
        zorder=10, alpha=0.95, path_effects=halo(3.5))

# cifras, en monoespaciada
ax.text(TX, H * 0.196, "L = 86 / 258 / 775   ·   H = 86   ·   14 min", color="#b8976c",
        fontsize=10, family=MONO, ha="left", va="center", zorder=10,
        path_effects=halo(3.5))
# --- grano, viñeta y barrido -------------------------------------------------
grano = rng.normal(0, 1, (H, W, 1)).repeat(3, axis=2)
grano = (grano - grano.min()) / (grano.max() - grano.min())
ax.imshow(grano, extent=[0, W, 0, H], origin="lower", alpha=0.050, zorder=11,
          interpolation="nearest")
negro = np.zeros((H, W, 4)); negro[..., 3] = np.clip(dist / 0.95, 0, 1) ** 2.0 * 0.42
ax.imshow(negro, extent=[0, W, 0, H], origin="lower", zorder=12, interpolation="bilinear")
barrido = np.zeros((H, W, 4)); barrido[::3, :, 3] = 0.030
ax.imshow(barrido, extent=[0, W, 0, H], origin="lower", zorder=13, interpolation="nearest")

SALIDA = Path(__file__).with_name("groovecast_banner.png")
fig.savefig(SALIDA, dpi=DPI, facecolor=FONDO_HONDO, pad_inches=0)
plt.close(fig)

from PIL import Image
im = Image.open(SALIDA).convert("RGB")
im.quantize(colors=256, method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.FLOYDSTEINBERG).save(SALIDA, optimize=True)
print(f"banner generado: {SALIDA}  ({SALIDA.stat().st_size/1024:.0f} KB)")
