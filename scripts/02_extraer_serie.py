"""Convierte un mp3 en la serie de tiempo multivariada que consume el notebook.

Uso:  python -P 02_extraer_serie.py ../audio/track_1283034.mp3

Salida: ../datos/<track_id>.csv con columnas
        tiempo, rms, centroide, rolloff, zcr, croma_00..croma_11

Muestreo: sr = 22.050 Hz, hop = 512 muestras -> 43,0664 frames/s (23,2199 ms por paso).
A 23 ms el transiente de un golpe de bateria queda resuelto; a 50 ms se emborrona.
El indice de fecha-hora se construye a 23.220 us exactos (eje temporal sintetico y
perfectamente regular). La diferencia con 23,2199 ms reales es de etiquetado, no de
datos, y queda declarada en la ficha del dataset.
"""
import os
import sys

import numpy as np
import pandas as pd
import librosa

SR = 22050
HOP = 512
N_FFT = 2048


def extraer(ruta_mp3: str) -> tuple[pd.DataFrame, float]:
    print(f"[INFO] Cargando {os.path.basename(ruta_mp3)} ...")
    y, sr = librosa.load(ruta_mp3, sr=SR, mono=True)
    print(f"[INFO] {len(y)/sr/60:.2f} min de audio a {sr} Hz")

    kw = dict(hop_length=HOP)
    rms = librosa.feature.rms(y=y, frame_length=N_FFT, **kw)[0]
    cen = librosa.feature.spectral_centroid(y=y, sr=sr, n_fft=N_FFT, **kw)[0]
    rol = librosa.feature.spectral_rolloff(y=y, sr=sr, n_fft=N_FFT, roll_percent=0.85, **kw)[0]
    zcr = librosa.feature.zero_crossing_rate(y=y, frame_length=N_FFT, **kw)[0]
    cro = librosa.feature.chroma_stft(y=y, sr=sr, n_fft=N_FFT, **kw)

    n = min(len(rms), len(cen), len(rol), len(zcr), cro.shape[1])
    datos = {"rms": rms[:n], "centroide": cen[:n], "rolloff": rol[:n], "zcr": zcr[:n]}
    for k in range(12):
        datos[f"croma_{k:02d}"] = cro[k, :n]

    idx = pd.date_range("2026-01-01", periods=n, freq="23220us", name="tiempo")
    df = pd.DataFrame(datos, index=idx)

    tempo = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=sr)[0])[0])
    return df, tempo


def _acf(x: np.ndarray, n: int) -> np.ndarray:
    z = x - x.mean()
    N = len(z)
    f = np.fft.rfft(z, 2 * N)
    a = np.fft.irfft(f * np.conj(f))[: n + 1]
    return a / a[0] if a[0] > 0 else a


def _prom(a: np.ndarray, k: int, w: int) -> float:
    if k + w >= len(a) or k - 3 < 1:
        return float('nan')
    vec = np.concatenate([a[max(1, k - w):max(2, k - 2)], a[k + 3:k + w]])
    return float(a[k] - np.median(vec)) if len(vec) else float('nan')


def periodo_fundamental(rms: np.ndarray, lo: int = 20, hi: int = 400) -> int:
    """Compas por suma armonica de la ACF, NO por librosa.beat_track.

    librosa estima el tempo y puede errar por un factor 2, o por un 2 % que basta para
    desalinear los multiplos: con su valor el compas de Menage A Trois daba 88 pasos
    cuando el real es 86, y medir la frase de 4 compases en 352 en vez de 344 cayo dentro
    de un valle. Este detector maximiza prominencia(F)+prominencia(2F)+3F+4F, que es
    robusto a que el pico mas alto sea 2F o 3F y a que el primer pico sea una subdivision.
    """
    a = _acf(rms, min(len(rms) // 3, 2200))
    mejor, mejor_f = -9e9, lo
    for F in range(lo, min(hi, len(a) // 5)):
        suma = 0.0
        for m in (1, 2, 3, 4):
            pr = _prom(a, F * m, max(8, F // 2))
            if pr == pr:
                suma += pr
        if suma > mejor:
            mejor, mejor_f = suma, F
    return mejor_f

def informar(df: pd.DataFrame, tempo: float) -> None:
    fps = SR / HOP
    print(f"\n[INFO] {len(df):,} pasos  ({len(df)/fps/60:.2f} min a {fps:.4f} pasos/s)")
    print(f"[INFO] Minimo exigido por la pauta: 10.000 pasos -> "
          f"{'CUMPLE' if len(df) >= 10000 else 'NO CUMPLE'}")
    print(f"[INFO] Faltantes: {int(df.isna().sum().sum())}")
    print(f"\n[INFO] Tempo estimado: {tempo:.1f} BPM")
    pulso = 60.0 / tempo * fps
    print(f"       pulso   ~{pulso:6.1f} pasos  ({60/tempo:.2f} s)")
    print(f"       compas  ~{4*pulso:6.1f} pasos  (4/4)")
    print(f"       frase   ~{16*pulso:6.1f} pasos  (4 compases)")

    try:
        from statsmodels.tsa.stattools import acf
    except ImportError:
        return
    a = acf(df["rms"].to_numpy(), nlags=min(600, len(df)//4), fft=True)
    interior = a[1:-1]
    picos = [i + 1 for i in range(1, len(a) - 1)
             if a[i] > a[i - 1] and a[i] > a[i + 1] and a[i] > 0.15][:12]
    print("\n[INFO] Picos locales de la ACF de rms (candidatos a largo de ventana):")
    if not picos:
        print("       ninguno sobre 0,15 -> la pista no tiene pulso claro, probar otra candidata")
    for p in picos:
        print(f"       rezago {p:4d}  ({p/fps:5.2f} s)  acf = {a[p]:.3f}")


def diagnostico_loop(rms: np.ndarray, compas: int, horizonte: int = 86) -> None:
    """
    Mide la VARA A BATIR: el error de la mejor linea base ingenua, normalizado.

    Las dos ingenuas se comparan al MISMO horizonte, que es como las evalua el
    notebook del laboratorio. Compararlas a horizontes distintos es un error: a un paso
    la persistencia gana siempre, porque dos frames contiguos de 23 ms son casi
    identicos (acf(1) ~ 0,96), y eso no dice nada sobre el compas.

      - persistencia : y(t+h) = y(t)              promediada sobre h = 1..H
      - estacional   : y(t+h) = y(t+h-compas)     "el proximo compas suena igual"

    Se divide por sigma(rms) para que el numero no dependa del volumen de la grabacion.
    Referencia: si la vara queda por debajo de 0,25 la pista es un loop y el skill score
    de los modelos saldra cerca de cero (riesgo H4 del plan).
    """
    sigma = float(rms.std())
    if sigma == 0 or len(rms) <= compas + horizonte:
        print()
        print("[WARN] serie demasiado corta para el diagnostico")
        return
    H = horizonte
    mae_p = float(np.mean([np.abs(rms[h:] - rms[:-h]).mean() for h in range(1, H + 1)]))
    mae_e = float(np.abs(rms[compas:] - rms[:-compas]).mean())
    r_p, r_e = mae_p / sigma, mae_e / sigma
    vara = min(r_p, r_e)
    cual = "estacional" if r_e <= r_p else "persistencia"

    print()
    print(f"[INFO] Lineas base ingenuas al horizonte H = {H} ({H/(SR/HOP):.2f} s)")
    print(f"       sigma(rms)                  = {sigma:.5f}")
    print(f"       persistencia / sigma        = {r_p:.3f}")
    print(f"       estacional (compas) / sigma = {r_e:.3f}")
    print(f"       VARA A BATIR: la {cual}, con {vara:.3f}")
    if vara < 0.25:
        print("       riesgo H4 ALTO: la pista es un loop, el skill score saldra cerca de 0")
    elif vara < 0.45:
        print("       riesgo H4 moderado: hay margen, pero acotado")
    else:
        print("       riesgo H4 BAJO: hay margen amplio para que los modelos ganen")

def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    ruta = sys.argv[1]
    df, tempo = extraer(ruta)
    informar(df, tempo)
    rms = df["rms"].to_numpy()
    compas_librosa = max(2, int(round(4 * 60.0 / tempo * SR / HOP)))
    compas = periodo_fundamental(rms)
    print()
    print(f"[INFO] Compas por suma armonica de la ACF : {compas} pasos "
          f"({compas/(SR/HOP):.3f} s -> {60*(SR/HOP)/(compas/4):.1f} BPM en 4/4)")
    print(f"       Compas segun el tempo de librosa   : {compas_librosa} pasos")
    if compas != compas_librosa:
        print(f"       DIFIEREN en {abs(compas-compas_librosa)} pasos: se usa el de la ACF, "
              f"que es el criterio de 03 y 04.")
    print(f"       Largos de ventana propuestos: "
          f"[{compas}, {4*compas}, {8*compas}]  (1, 4 y 8 compases)")
    diagnostico_loop(rms, compas, horizonte=compas)
    destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos")
    os.makedirs(destino, exist_ok=True)
    salida = os.path.join(destino, os.path.splitext(os.path.basename(ruta))[0] + ".csv")
    df.to_csv(salida)
    print(f"\n[OK] {salida}  ({os.path.getsize(salida)/1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
