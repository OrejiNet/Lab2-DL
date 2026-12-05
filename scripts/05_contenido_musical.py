"""Mide lo que el analisis de ritmo deja afuera: armonia, timbre y poder predictivo.

Uso:  python -P 05_contenido_musical.py

Los scripts 03 y 04 miden solo la ACF de `rms`: donde y cuanto golpea la bateria. Son
ciegos a la melodia, la armonia y el timbre. Este script completa el cuadro, y no por
prolijidad: las variables exogenas SOLO sirven si llevan informacion. Si el croma es
estatico (un acorde durante 14 minutos) son columnas de ruido y el pronostico queda
apoyado unicamente en la energia pasada.

Lo que mide, por pista:

  1) MOVIMIENTO ARMONICO. Distancia L1 media entre el croma de un compas y el del
     siguiente, con el croma normalizado por frame. Alto = la armonia se mueve.

  2) RIQUEZA ARMONICA. Entropia de Shannon del croma promediado en el tiempo, en bits.
     Maximo teorico log2(12) = 3,585 (las 12 clases de altura por igual). Bajo = la pista
     usa pocas notas; alto = vocabulario armonico amplio.

  3) PERIODICIDAD ARMONICA. ACF del croma (promedio de las 12 ACF). Responde si la
     progresion de acordes se repite, y con que periodo. Puede diferir del periodo
     ritmico: la bateria repite cada compas, los acordes cada 4 u 8.

  4) CORRELACION CON REZAGO exogena -> rms. Para cada variable, el rezago k > 0 que
     maximiza |corr(exogena[t], rms[t+k])|. Es la pregunta que la pauta pide en el EDA:
     el timbre o la armonia ANTICIPAN la energia? Si el centroide sube medio compas antes
     de que entre el bombo, el modelo tiene de donde agarrarse.
"""
import os
import sys
import glob

import numpy as np
import pandas as pd

FPS = 22050 / 512
CROMA = [f"croma_{i:02d}" for i in range(12)]


def acf1(x: np.ndarray, n: int) -> np.ndarray:
    z = x - x.mean()
    N = len(z)
    f = np.fft.rfft(z, 2 * N)
    a = np.fft.irfft(f * np.conj(f))[: n + 1]
    return a / a[0] if a[0] > 0 else a


def corr_rezagada(x: np.ndarray, y: np.ndarray, kmax: int) -> tuple:
    """Mejor rezago k>0 tal que x[t] informa sobre y[t+k]."""
    mejor_r, mejor_k = 0.0, 0
    for k in range(1, kmax + 1):
        a, b = x[:-k], y[k:]
        sa, sb = a.std(), b.std()
        if sa == 0 or sb == 0:
            continue
        r = float(((a - a.mean()) * (b - b.mean())).mean() / (sa * sb))
        if abs(r) > abs(mejor_r):
            mejor_r, mejor_k = r, k
    return mejor_r, mejor_k


def analizar(ruta: str, periodo: int) -> None:
    df = pd.read_csv(ruta, index_col=0)
    N = len(df)
    rms = df["rms"].to_numpy()
    C = df[CROMA].to_numpy()                      # (N, 12)
    Cn = C / np.clip(C.sum(axis=1, keepdims=True), 1e-9, None)

    print(f"=== {os.path.basename(ruta)}  ({N:,} pasos, periodo ritmico {periodo}) ===")

    # 1) movimiento armonico, de compas a compas
    paso = periodo
    if N > 2 * paso:
        flujo = float(np.abs(Cn[paso:] - Cn[:-paso]).sum(axis=1).mean())
    else:
        flujo = float("nan")
    print(f"  movimiento armonico (L1 entre compases) : {flujo:.3f}   "
          f"[0 = armonia congelada, ~1 = cambia mucho]")

    # 2) riqueza armonica
    prom = Cn.mean(axis=0)
    prom = prom / prom.sum()
    H = float(-(prom * np.log2(np.clip(prom, 1e-12, None))).sum())
    activas = int((prom > 1.0 / 12 * 0.75).sum())
    print(f"  riqueza armonica (entropia)             : {H:.3f} de 3,585 bits   "
          f"({activas}/12 clases activas)")

    # 3) periodicidad armonica
    nl = min(N // 3, 1600)
    ac = np.mean([acf1(C[:, i], nl) for i in range(12)], axis=0)
    cand = [periodo, 2 * periodo, 4 * periodo]
    txt = []
    for k in cand:
        if k < len(ac):
            w = max(8, periodo // 2)
            vec = np.concatenate([ac[max(1, k - w):k - 2], ac[k + 3:k + w]])
            txt.append(f"{k}:{ac[k] - np.median(vec):+.3f}")
    print(f"  periodicidad armonica (prom. ACF croma) : " + "  ".join(txt))

    # 4) correlacion con rezago: cada exogena -> rms
    print(f"  correlacion con rezago (exogena anticipa rms, k hasta {periodo}):")
    croma_pc = Cn @ np.arange(12)       # resumen escalar del croma: centro de masa tonal
    for nom, serie in [("centroide", df["centroide"].to_numpy()),
                       ("rolloff", df["rolloff"].to_numpy()),
                       ("zcr", df["zcr"].to_numpy()),
                       ("croma (centro tonal)", croma_pc)]:
        r, k = corr_rezagada(serie, rms, periodo)
        util = "SIRVE" if abs(r) > 0.15 else "aporta poco"
        print(f"    {nom:22s} r = {r:+.3f} en k = {k:3d} ({k/FPS:.2f} s)   {util}")
    print()


# Periodo fundamental de cada pista, detectado por suma armonica en 03_comparar_candidatas.
PERIODOS = {
    "track_1088103": 94,    # Sera d'Ottobre, Angus
    "track_1373035": 172,   # Menage A Trois, John Russell
    "track_1085219": 236,   # The Substance, CJ Shaman
    "track_1373037": 345,   # On The Take, John Russell
    "track_1086271": 138,   # Un Sabato Qualunque, Angus
    "track_1369712": 172,   # Bohemian Grove, John Russell
    "track_1369655": 230,   # Aurora Borealis, John Russell
    "track_1131486": 95,    # Open The Source, Paolo Pavan
}


def main() -> int:
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos")
    for c in sorted(glob.glob(os.path.join(carpeta, "track_*.csv"))):
        tid = os.path.splitext(os.path.basename(c))[0]
        analizar(c, PERIODOS.get(tid, 96))
    print("Las exogenas solo justifican su inclusion si alguna supera |r| ~ 0,15 con rezago.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
