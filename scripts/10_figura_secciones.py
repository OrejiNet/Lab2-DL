# -*- coding: utf-8 -*-
"""Figura: las secciones de la pieza y el desplazamiento entre particiones.

La escala mas grande de la musica esta por encima del compas y de la frase: son
las secciones, o sea tema, solo, retorno. En los datos aparecen como cambios
lentos del nivel medio de energia, y son la causa del desplazamiento de
distribucion que el EDA midio entre entrenamiento, validacion y prueba.

Esta figura lo muestra: la envolvente completa suavizada a escala de ocho
compases, con las tres particiones marcadas y su media.

Salida: reports/figures/secciones_y_desplazamiento.png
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

TINTA, AMBAR, AZUL, CORAL = "#17120F", "#C98A2E", "#1F5F8B", "#DC4A22"


def suavizar(y, n):
    k = np.ones(n) / n
    return np.convolve(y, k, mode="same")


def main() -> int:
    csv = os.path.join(RAIZ, "datos", "track_1373035.csv")
    if not os.path.exists(csv):
        print("Falta el CSV. Corre antes scripts/02_extraer_serie.py")
        return 1
    y = pd.read_csv(csv, index_col=0)["rms"].to_numpy()
    N = len(y)
    t = np.arange(N) / FPS / 60                      # minutos
    tr, va = int(0.70 * N), int(0.85 * N)

    fig, ax = plt.subplots(figsize=(14, 5.2))

    ax.plot(t, y, color=TINTA, lw=0.35, alpha=0.20)
    # suavizado a 8 compases: por debajo se ve el ritmo, por encima la forma
    ax.plot(t, suavizar(y, COMPAS * 8), color=TINTA, lw=2.0,
            label="energía suavizada a 8 compases (16 s)")

    cortes = [(0, tr, "entrenamiento", AMBAR), (tr, va, "validación", AZUL),
              (va, N, "prueba", CORAL)]
    for ini, fin, nombre, color in cortes:
        ax.axvspan(t[ini], t[fin - 1], color=color, alpha=0.10, lw=0)
        m = y[ini:fin].mean()
        ax.hlines(m, t[ini], t[fin - 1], color=color, lw=2.6, ls="--")
        ax.text((t[ini] + t[fin - 1]) / 2, m + 0.016, f"{nombre}\nmedia {m:.3f}",
                ha="center", va="bottom", fontsize=10, fontweight="bold", color=color,
                bbox=dict(fc="white", ec="none", alpha=0.80, pad=2))
    for ini, fin, _, _ in cortes[1:]:
        ax.axvline(t[ini], color=TINTA, ls=":", lw=1.4, alpha=0.7)

    sd = y[:tr].std()
    salto = (y[tr:va].mean() - y[:tr].mean()) / sd
    ax.set_xlabel("minutos de la grabación", fontsize=11)
    ax.set_ylabel("energía  (rms)", fontsize=11)
    ax.set_title("Las secciones de la pieza producen el desplazamiento entre particiones\n"
                 f"La validación está {salto:+.2f} desviaciones estándar por encima del entrenamiento",
                 fontsize=12.5, fontweight="bold")
    ax.legend(loc="upper left", fontsize=9.5, framealpha=0.9)
    ax.grid(axis="y", ls="--", alpha=0.3)
    ax.margins(x=0)
    ax.set_ylim(bottom=0)
    plt.tight_layout()

    destino = os.path.join(RAIZ, "reports", "figures")
    os.makedirs(destino, exist_ok=True)
    salida = os.path.join(destino, "secciones_y_desplazamiento.png")
    fig.savefig(salida, dpi=110, facecolor="white")
    plt.close(fig)
    print(f"[OK] {salida}  ({os.path.getsize(salida)/1024:.0f} KB)")
    print(f"     medias: train {y[:tr].mean():.4f}  val {y[tr:va].mean():.4f}  test {y[va:].mean():.4f}")
    print(f"     desplazamiento val-train = {salto:+.2f} sigmas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
