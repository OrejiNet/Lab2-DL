"""Decide los TRES largos de ventana de cada candidata, leidos de su ACF.

Uso:  python -P 04_escalas.py

Lee los CSV ya extraidos de ../datos/ y para cada uno reporta:

  1) PROMINENCIA en las escalas musicales (pulso, 1/2/4/8 compases). La prominencia es
     la altura del pico sobre el fondo local, no la ACF cruda: una senal sostenida tiene
     ACF alta en todos los rezagos sin tener ritmo alguno.

  2) Los picos MAS PROMINENTES de toda la ACF, sin suponer que caen en multiplos del
     compas. Son los candidatos honestos a largo de ventana.

  3) Cuantas escalas separadas superan el umbral. La pauta exige TRES largos justificados
     con la ACF, asi que una pista con estructura solo en el compas no alcanza, por buena
     que sea esa estructura.

Restriccion del codigo inicial: NaiveForecaster con kind="estacional" exige L >= period,
o lanza ValueError y tumba la Fase E. Por eso se reporta tambien el largo minimo viable.
"""
import os
import sys
import glob

import numpy as np
import pandas as pd

FPS = 22050 / 512
UMBRAL = 0.03


def acf(y: np.ndarray, n: int) -> np.ndarray:
    x = y - y.mean()
    N = len(x)
    f = np.fft.rfft(x, 2 * N)
    a = np.fft.irfft(f * np.conj(f))[: n + 1]
    return a / a[0] if a[0] > 0 else a


def prominencia(a: np.ndarray, k: int, w: int) -> tuple:
    if k + w >= len(a) or k - 3 < 1:
        return float("nan"), float("nan")
    vec = np.concatenate([a[max(1, k - w):k - 2], a[k + 3:k + w]])
    if not len(vec):
        return float("nan"), float("nan")
    return float(a[k]), float(a[k] - np.median(vec))


def fundamental(a: np.ndarray, lo: int = 20, hi: int = 400) -> int:
    """
    Periodo fundamental por SUMA ARMONICA (filtro de peine).

    Para cada periodo candidato F suma la prominencia en F, 2F, 3F y 4F, y devuelve el F
    que maximiza esa suma. Es robusto donde fallan las dos alternativas:
      - el primer pico de la ACF cae en una subdivision (corchea, swing) y no en el compas;
      - el pico mas alto suele ser 2F o 3F, no F;
      - el tempo de librosa puede errar y desalinear todas las mediciones siguientes.

    Esto importa de verdad: usando compas = 88 (de librosa) en vez de 86 (de la ACF), el
    rezago de 4 compases cayo en un valle y parecia que la pista no tenia estructura de
    frase. Un error de 8 pasos en 344 basta para eso.
    """
    mejor, mejor_f = -9e9, lo
    for F in range(lo, min(hi, len(a) // 5)):
        suma = 0.0
        for m in (1, 2, 3, 4):
            _, pr = prominencia(a, F * m, max(8, F // 2))
            if pr == pr:
                suma += pr
        if suma > mejor:
            mejor, mejor_f = suma, F
    return mejor_f


def analizar(ruta: str) -> None:
    y = pd.read_csv(ruta, index_col=0)['rms'].to_numpy()
    N = len(y)
    a = acf(y, min(N // 3, 2200))
    F = fundamental(a)
    print(f'=== {os.path.basename(ruta)} ===')
    print(f'  {N:,} pasos ({N/FPS/60:.2f} min)   periodo fundamental = {F} pasos '
          f'({F/FPS:.2f} s)   pulso 4/4 = {F/4:.1f} pasos -> {60*FPS/(F/4):.1f} BPM')
    print(f"  {'multiplo':10s} {'rezago':>7} {'seg':>6} {'acf':>7} {'promin.':>8}")
    buenas = []
    for m in (1, 2, 3, 4, 6, 8):
        k = F * m
        v, pr = prominencia(a, k, max(8, F // 2))
        if v != v:
            continue
        marca = '  <- sirve' if pr > UMBRAL else ''
        print(f'  {str(m)+chr(120)+" compas":10s} {k:7d} {k/FPS:6.2f} {v:7.3f} {pr:+8.3f}{marca}')
        if pr > UMBRAL:
            buenas.append(k)
    sigma = float(y.std())
    mae_e = float(np.abs(y[F:] - y[:-F]).mean()) / sigma
    print(f'  escalas utiles: {len(buenas)}  ->  '
          f"{'SIRVE para 3 ventanas' if len(buenas) >= 3 else 'NO alcanza'}")
    if len(buenas) >= 3:
        tri = [buenas[0], buenas[1], buenas[-1] if buenas[-1] >= 4*F else buenas[2]]
        print(f'  largos de ventana = {tri}   span {tri[2]/tri[0]:.0f}x')
        print(f'  period = {F} para la ingenua estacional; exige L >= {F}: '
              f"{'SE CUMPLE' if min(tri) >= F else 'NO SE CUMPLE'}")
    print(f'  vara a batir (estacional en period={F}) = {mae_e:.3f}   '
          f"{'riesgo loop BAJO' if mae_e > 0.45 else 'riesgo loop a vigilar'}")
    print()

def main() -> int:
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos")
    csvs = sorted(glob.glob(os.path.join(carpeta, "track_*.csv")))
    if not csvs:
        print("No hay CSV en ../datos/. Corre primero 02_extraer_serie.py")
        return 1
    for c in csvs:
        analizar(c)
    print(f"Umbral de prominencia: {UMBRAL}. Hacen falta TRES escalas separadas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
