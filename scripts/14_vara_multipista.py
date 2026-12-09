"""La vara a batir, recalculada sobre el diseno nuevo.

La anterior (0,558) estaba medida sobre un tramo de prueba del que casi la
mitad era repeticion de material de entrenamiento, asi que estaba inflada.
Aca se recalcula de tres formas:

  1. por pista, sobre su propio tramo de prueba interno
  2. sobre la pista reservada, donde no puede haber repeticion
  3. sobre el tramo interno EXCLUYENDO los trozos contaminados, para ver
     cuanto favorecia la fuga
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from importlib import import_module
m = import_module("12_dataset_multipista") if False else None

SR, HOP = 22050, 512
FPS = SR / HOP
DATOS = Path(__file__).resolve().parent.parent / "datos"
H = 86
COMPAS = {"track_1373035": 86, "track_1373037": 172,
          "track_1369712": 172, "track_1369655": 230}
NOMBRE = {"track_1373035": "Menage A Trois", "track_1373037": "On The Take",
          "track_1369712": "Aurora Borealis", "track_1369655": "Bohemian Grove"}
CONTAMINADOS = {"track_1373035": [(13.08, 14.13)], "track_1369712": [(11.89, 12.70)]}


def mae_norm(real, pred, sigma):
    return np.abs(real - pred).mean() / sigma


def varas(rms, periodo, desde, hasta, sigma, excluir=None):
    """Compara las dos ingenuas AL MISMO horizonte H."""
    pers, est, n = [], [], 0
    for t in range(desde, hasta - H):
        if excluir is not None and excluir[t]:
            continue
        real = rms[t : t + H]
        pers.append(np.abs(real - rms[t - 1]).mean())
        if t - periodo >= 0:
            est.append(np.abs(real - rms[t - periodo : t - periodo + H]).mean())
        n += 1
    return (np.mean(pers) / sigma if pers else np.nan,
            np.mean(est) / sigma if est else np.nan, n)


if __name__ == "__main__":
    print("=" * 78)
    print("VARA POR PISTA, AL MISMO HORIZONTE (H = 86 pasos = 2,00 s)")
    print("=" * 78)
    print(f"{'pista':18} {'tramo':10} {'persist.':>9} {'estacional':>11} {'ventanas':>9}")
    print("-" * 78)

    filas = []
    for p in ["track_1373035", "track_1373037", "track_1369712"]:
        rms = pd.read_csv(DATOS / f"{p}.csv", index_col=0)["rms"].values
        n = len(rms); sigma = rms.std()
        a, b = int(0.70 * n), int(0.85 * n)
        pe, es, k = varas(rms, COMPAS[p], b, n, sigma)
        print(f"{NOMBRE[p]:18} {'interno':10} {pe:9.3f} {es:11.3f} {k:9,}")
        filas.append(min(pe, es))

        if p in CONTAMINADOS:
            mask = np.zeros(n, bool)
            for ini, fin in CONTAMINADOS[p]:
                mask[int(ini * 60 * FPS) : int(fin * 60 * FPS)] = True
            pe2, es2, k2 = varas(rms, COMPAS[p], b, n, sigma, excluir=mask)
            print(f"{'':18} {'sin fuga':10} {pe2:9.3f} {es2:11.3f} {k2:9,}"
                  f"    <- {min(pe2,es2)-min(pe,es):+.3f}")

    print()
    p = "track_1369655"
    rms = pd.read_csv(DATOS / f"{p}.csv", index_col=0)["rms"].values
    sigma = rms.std()
    pe, es, k = varas(rms, COMPAS[p], COMPAS[p], len(rms), sigma)
    print(f"{NOMBRE[p]:18} {'EXTERNO':10} {pe:9.3f} {es:11.3f} {k:9,}")

    print()
    print("=" * 78)
    print(f"  vara interna (promedio de las tres)  {np.mean(filas):.3f}")
    print(f"  vara externa (Bohemian Grove)        {min(pe, es):.3f}")
    print(f"  la anterior, sobre una sola pista    0,558")
