# -*- coding: utf-8 -*-
"""Figura explicativa: que mide cada variable, sobre un tramo real de la pista.

Nombrar las variables ("descriptores espectrales") no basta para quien no trabaja
con audio. Esta figura las dibuja alineadas sobre los mismos 8 segundos, de modo
que se vea que son cuatro formas distintas de medir EL MISMO instante, igual que
una estacion meteorologica mide temperatura, presion y humedad a la vez.

Salida: reports/figures/variables_explicadas.png
"""
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 22050 / 512
COMPAS = 86

TINTA, BERMELLON, AZUL, OCRE = "#17120F", "#DC4A22", "#1F5F8B", "#C98A2E"

VARS = [
    ("rms", "Energía  —  OBJETIVO", BERMELLON,
     "cuán fuerte suena.  Sube con cada golpe, baja en los silencios."),
    ("centroide", "Centroide espectral  —  exógena", AZUL,
     "dónde está el centro de gravedad del espectro, en Hz.\n"
     "Alto = brillante (platillos, piano agudo).  Bajo = oscuro (bajo, bombo)."),
    ("zcr", "Cruces por cero  —  exógena", OCRE,
     "cuántas veces la onda cruza el cero.\n"
     "Alto = ruidoso o percusivo.  Bajo = tonal, notas sostenidas."),
    ("rolloff", "Roll-off al 85 %  —  exógena", "#6B7A3A",
     "la frecuencia bajo la cual está el 85 % de la energía.\n"
     "Mide hasta dónde llega el contenido agudo."),
]


def main() -> int:
    csv = os.path.join(RAIZ, "datos", "track_1373035.csv")
    if not os.path.exists(csv):
        print("Falta el CSV. Corre antes scripts/02_extraer_serie.py")
        return 1
    df = pd.read_csv(csv, index_col=0)

    # tramo de 8 s con buena dinamica, alineado al inicio de un compas
    N = int(8 * FPS)
    mejor, ini = -1.0, 0
    for s in range(0, len(df) - N, COMPAS):
        v = float(df["rms"].iloc[s:s + N].std())
        if v > mejor:
            mejor, ini = v, s
    seg = df.iloc[ini:ini + N]
    t = np.arange(N) / FPS

    fig, axes = plt.subplots(len(VARS), 1, figsize=(14, 9), sharex=True)
    for ax, (col, titulo, color, desc) in zip(axes, VARS):
        y = seg[col].to_numpy()
        ax.fill_between(t, y.min(), y, color=color, alpha=0.22, linewidth=0)
        ax.plot(t, y, color=color, lw=1.4)
        ax.set_ylabel(col, fontsize=11, fontweight="bold", color=color)
        ax.set_title(titulo, fontsize=12, fontweight="bold", loc="left", color=TINTA)
        ax.text(0.998, 0.93, desc, transform=ax.transAxes, ha="right", va="top",
                fontsize=9, color=TINTA, alpha=0.78,
                bbox=dict(fc="white", ec="none", alpha=0.72, pad=3))
        for b in range(0, N, COMPAS):
            ax.axvline(b / FPS, color=TINTA, ls="--", lw=0.7, alpha=0.28)
        ax.grid(axis="y", ls="--", alpha=0.3)
        ax.margins(x=0)

    axes[-1].set_xlabel("segundos   (las líneas de puntos marcan los compases, 86 pasos = 2,00 s)",
                        fontsize=10)
    fig.suptitle("Las cuatro variables miden el MISMO instante de audio, cada una un aspecto distinto\n"
                 "Tramo de 8 segundos de «Menage A Trois» (John Russell)",
                 fontsize=13, fontweight="bold")
    plt.tight_layout(rect=(0, 0, 1, 0.955))

    destino = os.path.join(RAIZ, "reports", "figures")
    os.makedirs(destino, exist_ok=True)
    salida = os.path.join(destino, "variables_explicadas.png")
    fig.savefig(salida, dpi=110, facecolor="white")
    plt.close(fig)
    print(f"[OK] {salida}  ({os.path.getsize(salida)/1024:.0f} KB)")
    print(f"     tramo desde el paso {ini:,} ({ini/FPS/60:.2f} min del track)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
