"""Los dos diagnosticos que pidio el profesor.

  A) Deriva de tempo: el perfil de compas calculado con el inicio de la pista
     contra el calculado con el final. Si los picos se corren, los bloques
     fijos de 86 pasos se desalinean de la musica.

  B) Estructura metrica entre pistas: donde caen los picos prominentes de la
     autocorrelacion en cada pista, y si la razon entre ellos se repite.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

SR, HOP = 22050, 512
FPS = SR / HOP
DATOS = Path(__file__).resolve().parent.parent / "datos"

NOMBRES = {
    "track_1373035": "Menage A Trois     (John Russell)",
    "track_1373037": "On The Take        (John Russell)",
    "track_1369655": "Bohemian Grove     (John Russell)",
    "track_1369712": "Aurora Borealis    (John Russell)",
    "track_1085219": "Sera d'Ottobre     (Angus)",
    "track_1086271": "Un Sabato Qualunque(Angus)",
    "track_1088103": "The Substance      (CJ Shaman)",
    "track_1131486": "The Circle Closes  (John Russell)",
}


def acf(x, maxlag):
    x = np.asarray(x, float)
    x = x - x.mean()
    n = len(x)
    f = np.fft.rfft(x, 2 * n)
    r = np.fft.irfft(f * np.conj(f))[: maxlag + 1]
    return r / r[0]


def prominencia(r, lag, ancho=None):
    """Cuanto sobresale el pico sobre su fondo local."""
    ancho = ancho or max(5, lag // 4)
    a, b = max(1, lag - ancho), min(len(r), lag + ancho + 1)
    fondo = np.median(np.r_[r[a:lag], r[lag + 1 : b]])
    return r[lag] - fondo


def picos_prominentes(r, lag_min=20, n=3, separacion=2.5):
    """Los n picos mas prominentes, exigiendo separacion multiplicativa."""
    cand = []
    for k in range(lag_min, len(r) - 1):
        if r[k] >= r[k - 1] and r[k] >= r[k + 1]:
            cand.append((prominencia(r, k), k))
    cand.sort(reverse=True)
    elegidos = []
    for p, k in cand:
        if all(max(k, j) / min(k, j) >= separacion for j in elegidos):
            elegidos.append(k)
        if len(elegidos) == n:
            break
    return sorted(elegidos)


def perfil_compas(rms, compas):
    """Energia media segun la posicion dentro del compas."""
    n = len(rms) // compas
    if n < 4:
        return None
    return rms[: n * compas].reshape(n, compas).mean(axis=0)


# ---------------------------------------------------------------- A) deriva
def diagnostico_deriva(pista, compas):
    rms = pd.read_csv(DATOS / f"{pista}.csv", index_col=0)["rms"].values
    tercio = len(rms) // 3
    ini, fin = rms[:tercio], rms[-tercio:]

    p_ini, p_fin = perfil_compas(ini, compas), perfil_compas(fin, compas)
    p_tot = perfil_compas(rms, compas)

    pico_ini, pico_fin = int(np.argmax(p_ini)), int(np.argmax(p_fin))
    corrim = pico_fin - pico_ini
    if corrim > compas / 2:
        corrim -= compas
    if corrim < -compas / 2:
        corrim += compas

    r = np.corrcoef(p_ini, p_fin)[0, 1]

    def contraste(p):
        return (p.max() - p.min()) / p.mean()

    print(f"  pico del perfil  inicio: posicion {pico_ini:3d} de {compas}")
    print(f"                   final:  posicion {pico_fin:3d} de {compas}")
    print(f"  corrimiento      {corrim:+d} pasos = {abs(corrim)/compas*100:.0f} % del compas"
          f" = {abs(corrim)/FPS*1000:.0f} ms")
    print(f"  correlacion entre los dos perfiles  r = {r:+.3f}")
    print(f"  contraste del perfil   inicio {contraste(p_ini):.3f}"
          f"   final {contraste(p_fin):.3f}   completo {contraste(p_tot):.3f}")
    return corrim, r


# ------------------------------------------------- B) estructura entre pistas
def diagnostico_pistas():
    filas = []
    for pista in sorted(NOMBRES):
        f = DATOS / f"{pista}.csv"
        if not f.exists():
            continue
        rms = pd.read_csv(f, index_col=0)["rms"].values
        r = acf(rms, min(3000, len(rms) // 4))
        picos = picos_prominentes(r)
        if len(picos) < 3:
            continue
        base = picos[0]
        razones = [p / base for p in picos]
        filas.append({
            "pista": NOMBRES[pista],
            "pasos": len(rms),
            "picos": picos,
            "seg": [p / FPS for p in picos],
            "razon": razones,
            "prom": [prominencia(r, p) for p in picos],
        })
    return filas


if __name__ == "__main__":
    print("=" * 74)
    print("A)  DERIVA DE TEMPO EN MENAGE A TROIS   (compas = 86 pasos)")
    print("=" * 74)
    diagnostico_deriva("track_1373035", 86)

    print()
    print("=" * 74)
    print("B)  DONDE CAEN LOS PICOS DE LA ACF EN CADA PISTA")
    print("=" * 74)
    filas = diagnostico_pistas()
    print(f"{'pista':36} {'picos (pasos)':>20} {'razon':>14}")
    print("-" * 74)
    for d in filas:
        pk = ", ".join(str(p) for p in d["picos"])
        rz = ":".join(f"{x:.0f}" for x in d["razon"])
        print(f"{d['pista']:36} {pk:>20} {rz:>14}")
    print()
    print(f"{'pista':36} {'picos (segundos)':>22}")
    print("-" * 74)
    for d in filas:
        sg = ", ".join(f"{s:.2f}" for s in d["seg"])
        print(f"{d['pista']:36} {sg:>22}")
