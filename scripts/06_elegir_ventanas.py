"""Elige los TRES largos de ventana de cada candidata directamente de la ACF.

Uso:  python -P 06_elegir_ventanas.py

Por que este script reemplaza al detector de "periodo fundamental" de 03 y 04:

  Intentar nombrar el compas falla por el error de octava. librosa.beat_track daba 88
  pasos para Menage A Trois cuando el pico real esta en 86; la suma armonica, que corrige
  eso, se va al otro extremo y devuelve 172 (2 compases) o 345 (4 compases, "30 BPM en
  4/4", musicalmente absurdo). El pico mas prominente de una ACF musical suele ser un
  MULTIPLO del compas, no el compas.

  Pero la pauta no pide nombrar el compas: pide tres largos de ventana justificados con la
  ACF. Asi que se eligen los tres picos mas prominentes que esten bien separados entre si,
  y se reporta a cuantos segundos corresponde cada uno. El nombre musical es interpretacion
  posterior, no un requisito del metodo.

Restricciones que se respetan:
  - separacion >= 3x entre largos consecutivos, para que el experimento central mida algo
    (tres largos parecidos darian normas de gradiente casi iguales);
  - period de la ingenua estacional = el largo MAS CORTO, porque NaiveForecaster exige
    L >= period y se construye para cada largo;
  - el largo mas grande debe dejar suficientes ventanas en el tramo de prueba (15 %).
"""
import os
import sys
import glob

import numpy as np
import pandas as pd

FPS = 22050 / 512
MIN_PROM = 0.05
SEPARACION = 3.0


def acf(x: np.ndarray, n: int) -> np.ndarray:
    z = x - x.mean()
    N = len(z)
    f = np.fft.rfft(z, 2 * N)
    a = np.fft.irfft(f * np.conj(f))[: n + 1]
    return a / a[0] if a[0] > 0 else a


def prom(a: np.ndarray, k: int) -> float:
    w = max(8, k // 2)
    if k + w >= len(a) or k - 3 < 1:
        return float("nan")
    vec = np.concatenate([a[max(1, k - w):max(2, k - 2)], a[k + 3:k + w]])
    return float(a[k] - np.median(vec)) if len(vec) else float("nan")


def picos_prominentes(a: np.ndarray, lo: int = 15) -> list:
    out = []
    for k in range(lo, len(a) - 1):
        if a[k] > a[k - 1] and a[k] > a[k + 1]:
            p = prom(a, k)
            if p == p and p > MIN_PROM:
                out.append((k, p, float(a[k])))
    return out


def elegir_tres(picos: list, nmax: int) -> list:
    """Trio de picos con separacion >= 3x que maximiza la prominencia minima."""
    mejor, mejor_trio = -1.0, []
    for i, (k1, p1, _) in enumerate(picos):
        for j in range(i + 1, len(picos)):
            k2, p2, _ = picos[j]
            if k2 < SEPARACION * k1:
                continue
            for m in range(j + 1, len(picos)):
                k3, p3, _ = picos[m]
                if k3 < SEPARACION * k2 or k3 > nmax:
                    continue
                score = min(p1, p2, p3)
                if score > mejor:
                    mejor, mejor_trio = score, [(k1, p1), (k2, p2), (k3, p3)]
    return mejor_trio


def analizar(ruta: str) -> dict:
    y = pd.read_csv(ruta, index_col=0)["rms"].to_numpy()
    N = len(y)
    test = int(0.15 * N)
    a = acf(y, min(N // 4, 2600))
    picos = picos_prominentes(a)
    # el mas largo debe dejar al menos 1.000 ventanas en test
    nmax = max(100, test - 1000)
    trio = elegir_tres(picos, nmax)
    nombre = os.path.splitext(os.path.basename(ruta))[0]
    if not trio:
        print(f"=== {nombre} ===  sin trio viable ({len(picos)} picos prominentes)")
        return {}
    L = [k for k, _ in trio]
    P = [p for _, p in trio]
    sigma = float(y.std())
    per = L[0]
    H = L[1]           # horizonte = el largo intermedio
    mae_e = float(np.abs(y[per:] - y[:-per]).mean()) / sigma
    mae_p = float(np.mean([np.abs(y[h:] - y[:-h]).mean() for h in range(1, H + 1)])) / sigma
    print(f"=== {nombre} ===  {N:,} pasos")
    print(f"  {len(picos)} picos con prominencia > {MIN_PROM}")
    for k, p in trio:
        print(f"    L = {k:5d}  ({k/FPS:6.2f} s)  prominencia {p:+.3f}  acf {a[k]:+.3f}")
    print(f"  window_lengths = {L}   span {L[2]/L[0]:.0f}x")
    print(f"  period = {per} (el mas corto, asi L >= period siempre)   horizon = {H}")
    print(f"  vara: estacional {mae_e:.3f}  persistencia {mae_p:.3f}  -> "
          f"{min(mae_e, mae_p):.3f}")
    print(f"  ventanas en test con L={L[2]}: {test - L[2] - H:,}")
    print()
    return dict(nombre=nombre, L=L, prom_min=min(P), vara=min(mae_e, mae_p),
                pasos=N, vent=test - L[2] - H)


def main() -> int:
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos")
    res = [analizar(c) for c in sorted(glob.glob(os.path.join(carpeta, "track_*.csv")))]
    res = [r for r in res if r]
    print("RANKING: prominencia minima del trio, exigiendo vara >= 0,40 y >= 1.000 ventanas")
    print(f"{'pista':16s} {'pasos':>7} {'window_lengths':>22} {'prom.min':>9} {'vara':>6} {'vent.test':>10}")
    ok = [r for r in res if r["vara"] >= 0.40 and r["vent"] >= 1000]
    for r in sorted(ok, key=lambda r: -r["prom_min"]):
        print(f"{r['nombre']:16s} {r['pasos']:7,} {str(r['L']):>22} "
              f"{r['prom_min']:+9.3f} {r['vara']:6.3f} {r['vent']:10,}")
    for r in sorted((r for r in res if r not in ok), key=lambda r: -r["prom_min"]):
        why = "vara baja" if r["vara"] < 0.40 else "pocas ventanas"
        print(f"{r['nombre']:16s} {r['pasos']:7,} {str(r['L']):>22} "
              f"{r['prom_min']:+9.3f} {r['vara']:6.3f} {r['vent']:10,}  <- {why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
