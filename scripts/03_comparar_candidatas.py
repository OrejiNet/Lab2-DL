"""Triaje de las candidatas: decide cual pista se convierte en la serie del laboratorio.

Uso:  python -P 03_comparar_candidatas.py

Para cada mp3 de ../audio/ calcula solo lo necesario para decidir (rms + tempo), que es
rapido, y deja la extraccion completa de 02_extraer_serie.py para la pista ganadora.

Criterio principal: PROMINENCIA de los picos de la ACF, no su altura cruda.

  Corregido el 5 dic. La version anterior rankeaba por min(ACF_pulso, ACF_compas) y se
  dejo enganar: 'Aurora Borealis' salio primera de 17 con 0,776, pero su ACF vale ~0,73
  en TODOS los rezagos — es una senal sostenida que varia despacio, no una con ritmo
  marcado. Su pulso tiene prominencia +0,021, o sea ningun pico real.

  La PROMINENCIA mide la altura del pico sobre el fondo local (mediana de la vecindad a
  +/- medio compas). Es lo que de verdad indica estructura ritmica, y es lo que hace falta
  para justificar tres largos de ventana leidos de la ACF.

  Secundario, RIESGO DE LOOP: MAE de la linea base estacional / sigma(rms). Solo vigila el
  extremo repetitivo (<0,25). Ojo: esta anticorrelacionada con la periodicidad
  (Pearson -0,77 sobre las 17 candidatas), asi que no es un criterio independiente — mas
  ritmo implica una ingenua mas certera. No hay punto optimo que triangular: se elige
  cuanta periodicidad se quiere, cuidando que la vara quede sobre 0,25.
"""
import os
import sys
import glob

import numpy as np
import librosa

SR = 22050
HOP = 512
N_FFT = 2048
FPS = SR / HOP
MIN_PASOS = 10000


def acf(x: np.ndarray, nlags: int) -> np.ndarray:
    x = x - x.mean()
    n = len(x)
    f = np.fft.rfft(x, 2 * n)
    a = np.fft.irfft(f * np.conj(f))[: nlags + 1]
    return a / a[0] if a[0] > 0 else a


def prominencia(a: np.ndarray, k: int, w: int) -> float:
    if k + w >= len(a) or k - 3 < 1:
        return float('nan')
    vec = np.concatenate([a[max(1, k - w):max(2, k - 2)], a[k + 3:k + w]])
    return float(a[k] - np.median(vec)) if len(vec) else float('nan')


def fundamental(a: np.ndarray, lo: int = 20, hi: int = 400) -> int:
    """Periodo por suma armonica: maximiza prominencia(F)+prominencia(2F)+3F+4F."""
    mejor, mejor_f = -9e9, lo
    for F in range(lo, min(hi, len(a) // 5)):
        suma = 0.0
        for m in (1, 2, 3, 4):
            pr = prominencia(a, F * m, max(8, F // 2))
            if pr == pr:
                suma += pr
        if suma > mejor:
            mejor, mejor_f = suma, F
    return mejor_f


def analizar(ruta: str) -> dict:
    y, sr = librosa.load(ruta, sr=SR, mono=True)
    rms = librosa.feature.rms(y=y, frame_length=N_FFT, hop_length=HOP)[0]
    n = len(rms)
    a = acf(rms, min(n // 3, 2200))
    F = fundamental(a)
    w = max(8, F // 2)
    proms = [prominencia(a, F * m, w) for m in (1, 2, 3, 4, 6, 8)]
    proms = [x for x in proms if x == x]
    utiles = sum(1 for x in proms if x > 0.03)
    sigma = float(rms.std())
    mae_e = float(np.abs(rms[F:] - rms[:-F]).mean()) / sigma if n > F and sigma else float('nan')
    return dict(
        nombre=os.path.splitext(os.path.basename(ruta))[0],
        min=n / FPS / 60, pasos=n, periodo=F, bpm=60 * FPS / (F / 4),
        p1=proms[0] if proms else float('nan'),
        p2=proms[1] if len(proms) > 1 else float('nan'),
        p4=proms[3] if len(proms) > 3 else float('nan'),
        utiles=utiles, r_est=mae_e,
        fondo=float(np.median(a[F:min(4 * F, len(a))])) if len(a) > F else float('nan'),
    )

def veredicto(d: dict) -> str:
    fallas = []
    if d['pasos'] < MIN_PASOS:
        fallas.append('pasos<10k')
    if d['utiles'] < 3:
        fallas.append(f"solo {d['utiles']} escalas")
    if not (d['p1'] > 0.03):
        fallas.append('sin pico en el compas')
    if d['r_est'] < 0.25:
        fallas.append('MUY LOOPEADA')
    return 'OK' if not fallas else ' + '.join(fallas)


def calidad(d: dict) -> float:
    """Prominencia minima entre el compas y sus multiplos 2x y 4x: el cuello de botella."""
    v = [d['p1'], d['p2'], d['p4']]
    if any(x != x for x in v):
        return -1.0
    return min(v)

def main() -> int:
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio")
    mp3s = sorted(glob.glob(os.path.join(carpeta, "*.mp3")))
    if not mp3s:
        print("No hay mp3 en ../audio/ . Corre primero 01_descargar_audio.py")
        return 1
    res = []
    for i, m in enumerate(mp3s, 1):
        print(f"[{i}/{len(mp3s)}] {os.path.basename(m)} ...", flush=True)
        try:
            res.append(analizar(m))
        except Exception as e:
            print(f"        ERROR: {e}")
    print()
    cab = (f"{'pista':16s} {'min':>5} {'pasos':>7} {'per':>4} {'BPM':>6} {'fondo':>6} "
           f"{'prom1x':>7} {'prom2x':>7} {'prom4x':>7} {'esc':>4} {'vara':>6} {'CALIDAD':>8}  veredicto")
    print(cab)
    print('-' * len(cab))

    def clave(d):
        return (veredicto(d) != 'OK', -calidad(d))

    for i, d in enumerate(sorted(res, key=clave), 1):
        print(f"{d['nombre']:16s} {d['min']:5.1f} {d['pasos']:7,} {d['periodo']:4d} "
              f"{d['bpm']:6.1f} {d['fondo']:6.3f} {d['p1']:+7.3f} {d['p2']:+7.3f} "
              f"{d['p4']:+7.3f} {d['utiles']:4d} {d['r_est']:6.3f} {calidad(d):+8.3f}  {veredicto(d)}")
    print()
    print("per = periodo fundamental en pasos, por suma armonica de la ACF (no de librosa).")
    print("CALIDAD = min(prom1x, prom2x, prom4x): el cuello de botella de las tres escalas.")
    print("fondo alto + prominencia baja = senal sostenida sin ritmo. esc = escalas con prom > 0,03.")
    print("vara = MAE de la ingenua estacional / sigma. Bajo 0,25 = loop, el skill score saldra nulo.")
    print("Siguiente paso: python -P 02_extraer_serie.py ../audio/<ganadora>.mp3")
    return 0


if __name__ == "__main__":
    sys.exit(main())
