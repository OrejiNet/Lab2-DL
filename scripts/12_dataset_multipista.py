"""Ventaneo que respeta los limites de cada pista.

El codigo base arma las ventanas sobre UNA serie continua. Con varias pistas
eso crearia ventanas que empiezan en una y terminan en otra, que es justo lo
que hay que evitar. Aca cada ventana vive dentro de un unico tramo de una
unica pista.

Reparto, siguiendo lo que propuso el profesor:
  - cada pista se corta 70/15/15 en orden cronologico
  - las ventanas se arman DENTRO de cada tramo
  - despues se juntan las ventanas de todas las pistas
  - el escalador se ajusta solo con los tramos de entrenamiento
"""
from pathlib import Path
import numpy as np
import pandas as pd

SR, HOP = 22050, 512
FPS = SR / HOP
DATOS = Path(__file__).resolve().parent.parent / "datos"

OBJETIVO = "rms"
EXOGENAS = ["centroide", "zcr", "rolloff"]
COLUMNAS = [OBJETIVO] + EXOGENAS

# Las tres que comparten estructura metrica: de aca salen entrenamiento,
# validacion y la prueba interna.
PISTAS = {
    "track_1373035": "Menage A Trois",
    "track_1373037": "On The Take",
    "track_1369712": "Bohemian Grove",
}

# Pista reservada entera para la prueba externa. El modelo no la ve nunca,
# asi que aca no puede haber repeticion desde el entrenamiento.
#
# Es de OTRO artista a proposito: si las conclusiones valieran solo para John
# Russell, esta prueba lo mostraria. Es ademas la mas ritmica de las 17
# candidatas medidas (prominencias +0,444 / +0,428 / +0,407), asi que si el
# modelo aprendio estructura metrica, aca tiene donde demostrarlo.
RESERVADA = {"track_1088103": "Sera d'Ottobre (Angus)"}

# Compas medido en cada pista (primer pico prominente de su autocorrelacion).
# Son distintos porque los tempos lo son: 120, 60, 60 y 45 BPM.
COMPAS = {
    "track_1373035": 86,
    "track_1373037": 172,
    "track_1369712": 172,
    "track_1088103": 94,
}

# El horizonte se fija en TIEMPO, no en compases: pronosticar los proximos
# dos segundos. Asi la tarea no depende del tempo de cada pista.
HORIZONTE = 86   # 2,00 s

REPARTO = (0.70, 0.15, 0.15)


def cargar(pista):
    df = pd.read_csv(DATOS / f"{pista}.csv", index_col=0)
    return df[COLUMNAS].to_numpy(np.float32)


def tramos(n, reparto=REPARTO):
    """Los tres cortes cronologicos de una pista, como rangos."""
    a = int(reparto[0] * n)
    b = a + int(reparto[1] * n)
    return {"train": (0, a), "val": (a, b), "test": (b, n)}


def indices_ventanas(ini, fin, L, H):
    """Inicios validos de ventana dentro de [ini, fin).

    Una ventana ocupa [t, t+L) y predice [t+L, t+L+H). Las dos partes tienen
    que caber enteras dentro del tramo, asi que ninguna cruza un borde.
    """
    ultimo = fin - L - H
    if ultimo < ini:
        return np.empty(0, np.int64)
    return np.arange(ini, ultimo + 1, dtype=np.int64)


class DatosMultipista:
    def __init__(self, pistas=PISTAS, reparto=REPARTO):
        self.pistas = dict(pistas)
        self.series, self.cortes = {}, {}
        for p in self.pistas:
            s = cargar(p)
            self.series[p] = s
            self.cortes[p] = tramos(len(s), reparto)
        self.mu = self.sigma = None

    # -- escalador ajustado SOLO con los tramos de entrenamiento -------------
    def ajustar_escalador(self):
        trozos = [self.series[p][slice(*self.cortes[p]["train"])] for p in self.pistas]
        train = np.concatenate(trozos, axis=0)
        self.mu = train.mean(axis=0)
        self.sigma = train.std(axis=0)
        self.sigma[self.sigma == 0] = 1.0
        return self

    def escalar(self, x):
        if self.mu is None:
            raise RuntimeError("hay que ajustar el escalador primero")
        return (x - self.mu) / self.sigma

    # -- construccion de ventanas ------------------------------------------
    def ventanas(self, tramo, L, H):
        """Devuelve X (n, L, 4), y (n, H) y de que pista vino cada ventana."""
        X, Y, origen = [], [], []
        for p in self.pistas:
            s = self.escalar(self.series[p])
            ini, fin = self.cortes[p][tramo]
            idx = indices_ventanas(ini, fin, L, H)
            for t in idx:
                X.append(s[t : t + L])
                Y.append(s[t + L : t + L + H, 0])
                origen.append(p)
        if not X:
            return (np.empty((0, L, len(COLUMNAS)), np.float32),
                    np.empty((0, H), np.float32), [])
        return np.stack(X), np.stack(Y), origen

    # -- la pista reservada -------------------------------------------------
    def externa(self, L, H):
        """Ventanas de la pista reservada, escalada con el MISMO escalador."""
        X, Y, origen = [], [], []
        for p in RESERVADA:
            s = self.escalar(cargar(p))
            for t in indices_ventanas(0, len(s), L, H):
                X.append(s[t : t + L])
                Y.append(s[t + L : t + L + H, 0])
                origen.append(p)
        return np.stack(X), np.stack(Y), origen

    def resumen(self):
        filas = []
        for p, nombre in self.pistas.items():
            n = len(self.series[p])
            c = self.cortes[p]
            filas.append({
                "pista": nombre,
                "pasos": n,
                "minutos": n / FPS / 60,
                "train": c["train"][1] - c["train"][0],
                "val": c["val"][1] - c["val"][0],
                "test": c["test"][1] - c["test"][0],
            })
        return pd.DataFrame(filas)


if __name__ == "__main__":
    d = DatosMultipista().ajustar_escalador()

    print("=" * 72)
    print("LAS TRES PISTAS")
    print("=" * 72)
    r = d.resumen()
    print(r.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    print(f"\n  total {r['pasos'].sum():,} pasos = {r['minutos'].sum():.1f} min"
          f"   (antes: 36.517 pasos = 14,1 min)")

    print()
    print("=" * 72)
    print("VENTANAS POR LARGO, SIN CRUZAR NINGUN BORDE")
    print("=" * 72)
    H = 86
    print(f"{'L':>6} {'segundos':>9} {'train':>9} {'val':>8} {'test':>8}")
    print("-" * 72)
    for L in (172, 689, 2067):
        f = []
        for tramo in ("train", "val", "test"):
            X, Y, _ = d.ventanas(tramo, L, H)
            f.append(len(X))
        print(f"{L:6d} {L/FPS:9.2f} {f[0]:9,} {f[1]:8,} {f[2]:8,}")

    print()
    print("  comprobacion: ninguna ventana cruza de una pista a otra")
    X, Y, origen = d.ventanas("train", 689, H)
    import collections
    for p, c in collections.Counter(origen).items():
        print(f"    {d.pistas[p]:18} {c:7,} ventanas")
    print(f"    X {X.shape}   Y {Y.shape}")

    print()
    print("  pista reservada (prueba externa, nunca vista en entrenamiento):")
    for L in (172, 689, 2067):
        Xe, Ye, _ = d.externa(L, H)
        print(f"    L {L:5d}  ->  {len(Xe):7,} ventanas")
