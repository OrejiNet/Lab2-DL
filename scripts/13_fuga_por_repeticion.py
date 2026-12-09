"""La tercera objecion del profesor: si la pieza repite partes, el tramo de
prueba puede contener material casi identico al de entrenamiento, y entonces
el modelo recuerda en vez de pronosticar.

En jazz esto es esperable: la forma cabeza-solos-cabeza hace que el final
repita el tema inicial.

Metodo: cada trozo del tramo de prueba se compara contra TODAS las posiciones
del tramo de entrenamiento, y se guarda la mejor correlacion. El control es
hacer lo mismo contra el entrenamiento de OTRA pista, donde no puede haber
repeticion: eso dice cuanto sube la correlacion por puro azar.
"""
from pathlib import Path
import numpy as np
import pandas as pd

SR, HOP = 22050, 512
FPS = SR / HOP
DATOS = Path(__file__).resolve().parent.parent / "datos"
PISTAS = {
    "track_1373035": "Menage A Trois",
    "track_1373037": "On The Take",
    "track_1369712": "Aurora Borealis",
}
TROZO = 689      # 4 compases = 16 s
SALTO = 8        # submuestreo para que la busqueda sea barata


def normalizar(v):
    v = v - v.mean()
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


def mejor_coincidencia(trozo, serie):
    """Mayor correlacion del trozo contra cualquier posicion de la serie."""
    L = len(trozo)
    if len(serie) < L:
        return np.nan
    t = normalizar(trozo)
    vistas = np.lib.stride_tricks.sliding_window_view(serie, L)
    v = vistas - vistas.mean(axis=1, keepdims=True)
    n = np.linalg.norm(v, axis=1)
    n[n == 0] = 1.0
    return float((v @ t / n).max())


def analizar():
    series = {p: pd.read_csv(DATOS / f"{p}.csv", index_col=0)["rms"].values[::SALTO]
              for p in PISTAS}
    L = TROZO // SALTO
    filas = []
    for p, nombre in PISTAS.items():
        s = series[p]
        n = len(s)
        a, b = int(0.70 * n), int(0.85 * n)
        train, test = s[:a], s[b:]
        otras = [q for q in PISTAS if q != p]

        for i in range(0, len(test) - L + 1, L):
            trozo = test[i : i + L]
            propia = mejor_coincidencia(trozo, train)
            ajena = max(mejor_coincidencia(trozo, series[q][: int(0.70 * len(series[q]))])
                        for q in otras)
            filas.append({
                "pista": nombre,
                "min": (b + i) * SALTO / FPS / 60,
                "vs_su_train": propia,
                "vs_otra_pista": ajena,
                "exceso": propia - ajena,
            })
    return pd.DataFrame(filas)


if __name__ == "__main__":
    df = analizar()
    print("=" * 74)
    print("CADA TROZO DE PRUEBA (4 compases), CONTRA SU PROPIO ENTRENAMIENTO")
    print("=" * 74)
    print(df.to_string(index=False, float_format=lambda x: f"{x:.3f}"))

    print()
    print("=" * 74)
    print("RESUMEN")
    print("=" * 74)
    g = df.groupby("pista")[["vs_su_train", "vs_otra_pista", "exceso"]].mean()
    print(g.to_string(float_format=lambda x: f"{x:.3f}"))
    print()
    print(f"  media global   contra su train {df['vs_su_train'].mean():.3f}"
          f"   contra otra pista {df['vs_otra_pista'].mean():.3f}")
    print(f"  exceso medio   {df['exceso'].mean():+.3f}")
    print(f"  trozos con correlacion > 0,90 contra su propio train: "
          f"{(df['vs_su_train'] > 0.90).sum()} de {len(df)}")
    print(f"  trozos cuyo exceso supera 0,10: {(df['exceso'] > 0.10).sum()} de {len(df)}")
