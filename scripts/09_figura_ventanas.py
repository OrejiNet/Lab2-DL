# -*- coding: utf-8 -*-
"""Figura explicativa: cual es el problema y que son los tres largos de ventana.

Dibuja un tramo real de 22 segundos. Marca el instante de corte, pinta en coral
el horizonte que hay que pronosticar, y debajo dibuja las tres ventanas A ESCALA
terminando todas en el mismo punto. Asi se ve de un vistazo que L=775 no es
"un numero mas grande" sino nueve veces mas contexto.

Salida: reports/figures/problema_y_ventanas.png
"""
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 22050 / 512
COMPAS, H = 86, 86
LARGOS = [86, 258, 775]

TINTA, CORAL, AMBAR, AZUL = "#17120F", "#DC4A22", "#C98A2E", "#1F5F8B"


def main() -> int:
    csv = os.path.join(RAIZ, "datos", "track_1373035.csv")
    if not os.path.exists(csv):
        print("Falta el CSV. Corre antes scripts/02_extraer_serie.py")
        return 1
    y = pd.read_csv(csv, index_col=0)["rms"].to_numpy()

    # Se dibujan 4 s extra de futuro para dejar aire a la derecha: la
    # anotacion del horizonte no entra pegada al borde del eje.
    N = max(LARGOS) + H + int(4 * FPS)
    mejor, ini = -1.0, 0
    for s in range(0, len(y) - N, COMPAS):
        v = float(y[s:s + N].std())
        if v > mejor:
            mejor, ini = v, s
    seg = y[ini:ini + N]
    t = (np.arange(N) - max(LARGOS)) / FPS      # t=0 en el instante de corte

    fig, (ax, bx) = plt.subplots(2, 1, figsize=(14, 7),
                                 gridspec_kw={"height_ratios": [3, 1.5]}, sharex=True)

    # --- arriba: la serie, el corte y el horizonte ---------------------------
    corte, fin_h = 0.0, H / FPS
    ax.axvspan(corte, fin_h, color=CORAL, alpha=0.16, zorder=0)
    ax.fill_between(t[t <= 0], 0, seg[t <= 0], color=AMBAR, alpha=0.26, lw=0)
    ax.plot(t[t <= 0], seg[t <= 0], color=AMBAR, lw=1.3)
    m = (t >= 0) & (t <= fin_h)
    ax.fill_between(t[m], 0, seg[m], color=CORAL, alpha=0.38, lw=0)
    ax.plot(t[m], seg[m], color=CORAL, lw=1.8)
    # el futuro mas alla del horizonte se dibuja apagado: existe, pero no es
    # lo que el modelo tiene que acertar
    ax.plot(t[t >= fin_h], seg[t >= fin_h], color=TINTA, lw=0.8, alpha=0.22)
    ax.axvline(0, color=TINTA, ls="--", lw=1.6)

    ax.annotate("ahora", xy=(0, seg.max() * 1.02), ha="center", va="bottom",
                fontsize=11, fontweight="bold", color=TINTA)
    ax.annotate(f"lo que hay que pronosticar\nH = {H} pasos = {H/FPS:.2f} s = 1 compás",
                xy=(fin_h + 0.4, seg.max() * 0.86), ha="left", va="center",
                fontsize=10.5, color=CORAL, fontweight="bold",
                bbox=dict(fc="white", ec=CORAL, lw=0.8, alpha=0.93, pad=4))
    ax.annotate("pasado observado", xy=(-11, seg.max() * 0.93), ha="center",
                fontsize=10.5, color=AMBAR, fontweight="bold",
                bbox=dict(fc="white", ec="none", alpha=0.80, pad=3))
    ax.set_ylabel("energía  (rms)", fontsize=11)
    ax.set_title("El problema: desde el pasado observado, pronosticar la energía del próximo compás",
                 fontsize=13, fontweight="bold", loc="left")
    ax.grid(axis="y", ls="--", alpha=0.3)
    ax.margins(x=0, y=0.06)
    ax.set_ylim(bottom=0)

    # --- abajo: las tres ventanas a escala -----------------------------------
    for i, (L, color) in enumerate(zip(LARGOS, [AZUL, AMBAR, "#6B7A3A"])):
        yy = len(LARGOS) - 1 - i
        bx.add_patch(Rectangle((-L / FPS, yy - 0.30), L / FPS, 0.60,
                               facecolor=color, alpha=0.55, edgecolor=color, lw=1.4))
        bx.add_patch(Rectangle((0, yy - 0.30), H / FPS, 0.60,
                               facecolor=CORAL, alpha=0.60, edgecolor=CORAL, lw=1.4))
        n_c = L // COMPAS
        etq = f"{L/FPS:.2f} s · {n_c} " + ("compases" if n_c > 1 else "compás")
        # Las barras cortas no pueden llevar el texto adentro: se lo come. Por
        # debajo de ~4 s la etiqueta se fusiona con el rotulo de la izquierda.
        if L / FPS >= 4.0:
            bx.text(-L / FPS - 0.25, yy, f"L = {L}", ha="right", va="center",
                    fontsize=11, fontweight="bold", color=color)
            bx.text(-L / FPS / 2, yy, etq, ha="center", va="center",
                    fontsize=10, color="white", fontweight="bold")
        else:
            bx.text(-L / FPS - 0.25, yy, f"L = {L} · {etq}", ha="right",
                    va="center", fontsize=11, fontweight="bold", color=color)
    bx.text(H / FPS + 0.45, len(LARGOS) - 1, f"H = {H} · {H/FPS:.2f} s · 1 compás",
            ha="left", va="center", fontsize=10.5, fontweight="bold", color=CORAL)
    bx.axvline(0, color=TINTA, ls="--", lw=1.6)
    bx.set_ylim(-0.75, len(LARGOS) - 0.1)
    bx.set_yticks([])
    bx.set_xlabel("segundos respecto del instante de pronóstico", fontsize=11)
    bx.set_title("Los tres largos de ventana que compara el experimento, dibujados a escala",
                 fontsize=12, fontweight="bold", loc="left")
    bx.grid(axis="x", ls="--", alpha=0.3)
    bx.margins(x=0)

    fig.suptitle("«Menage A Trois» (John Russell) · 43 pasos por segundo · compás = 86 pasos = 2,00 s",
                 fontsize=10, color=TINTA, alpha=0.75, y=0.985)
    plt.tight_layout(rect=(0, 0, 1, 0.965))

    destino = os.path.join(RAIZ, "reports", "figures")
    os.makedirs(destino, exist_ok=True)
    salida = os.path.join(destino, "problema_y_ventanas.png")
    fig.savefig(salida, dpi=110, facecolor="white")
    plt.close(fig)
    print(f"[OK] {salida}  ({os.path.getsize(salida)/1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
