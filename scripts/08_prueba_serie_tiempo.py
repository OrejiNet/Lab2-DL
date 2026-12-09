# -*- coding: utf-8 -*-
"""Prueba empírica de que el orden temporal lleva información.

Uso:  python -P 08_prueba_serie_tiempo.py

Si las observaciones fueran independientes, una línea base ingenua temporal no
le ganaria a predecir el promedio. El control es barajar la serie: eso destruye
el orden y conserva todo lo demás (media, varianza, distribución). Si la ventaja
de la ingenua desaparece al barajar, la ventaja venia del orden.
"""
import os
import sys

import numpy as np
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERIODO = 86          # un compás


def main() -> int:
    csv = os.path.join(RAIZ, "datos", "track_1373035.csv")
    if not os.path.exists(csv):
        print("Falta el CSV. Corre antes scripts/02_extraer_serie.py")
        return 1
    y = pd.read_csv(csv, index_col=0)["rms"].to_numpy()
    s = float(y.std())
    P = PERIODO

    def mae_media(v):
        return float(np.abs(v - v.mean()).mean()) / s

    def mae_estacional(v):
        return float(np.abs(v[P:] - v[:-P]).mean()) / s

    rng = np.random.default_rng(0)
    yb = rng.permutation(y)

    print(f"serie: {len(y):,} pasos   sigma = {s:.5f}   periodo = {P} pasos")
    print()
    print(f"{'':34} {'MAE/sigma':>10}")
    print(f"{'predecir siempre la media':34} {mae_media(y):10.3f}")
    print(f"{'el compás anterior':34} {mae_estacional(y):10.3f}")
    print(f"{'el compás anterior, BARAJADA':34} {mae_estacional(yb):10.3f}")
    print()
    mejora = 100 * (1 - mae_estacional(y) / mae_media(y))
    print(f"Sobre la serie real, la ingenua temporal reduce el error un {mejora:.0f} %")
    print(f"respecto de predecir la media.")
    print()
    print(f"Barajada, la misma ingenua da {mae_estacional(yb):.3f}: peor que la media")
    print(f"({mae_media(yb):.3f}). Barajar conserva media, varianza y distribución, y solo")
    print(f"destruye el orden, así que toda la ventaja venía del orden temporal.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
