"""Baja las pistas candidatas de Jamendo a OpcionB/audio/.

Uso:  python -P 01_descargar_audio.py            # solo las aprobadas
      python -P 01_descargar_audio.py --todas    # aprobadas + jazz por auditar

Fuente: Jamendo (pistas Creative Commons). Las URLs son publicas, sin API key.
Minimo de duracion: 3,9 min = 10.000 pasos a 43,07 Hz. Recomendado: >= 6 min.
"""
import os
import sys
import urllib.request

# Aprobadas de oido por el grupo (5 dic 2026): tienen bateria audible.
APROBADAS = {
    "track_1088103": ("Sera d'Ottobre", "Angus", "jazzfunk", 1100),
    "track_1085219": ("The Substance", "CJ Shaman", "breakbeat", 540),
    "track_1011648": ("Days Of The Forgotten", "mGee", "triphop", 420),
    "track_1127768": ("Go-Fast", "Dr Hotlegs", "instrumentalhiphop", 306),
}

# Candidatas de jazz con percusion anotada, >= 6 min, sin ambient ni freejazz.
# Prioridad a Angus: su "Sera d'Ottobre" ya fue aprobada, el estilo es consistente.
JAZZ_POR_AUDITAR = {
    "track_1086271": ("Un Sabato Qualunque", "Angus", "jazzfunk+fusion", 630),
    "track_1087746": ("Piccola Oasi", "Angus", "jazz+fusion", 1182),
    "track_1373035": ("Menage A Trois", "John Russell", "jazzfusion+jazzrock", 846),
    "track_1131486": ("Open The Source", "Paolo Pavan", "jazzrock+percussion", 528),
    "track_1190790": ("Voodoo woman", "RoeAudionews", "acidjazz+percussions", 438),
}

# Ronda 2: busqueda por ARTISTA en vez de por etiqueta. Las tres pistas de Angus tenian
# las etiquetas correctas y midieron 0,100 / 0,118 / 0,172 (ultimas de 9), mientras John
# Russell midio 0,607 (primera). La etiqueta no predice la calidad metrica; el artista si.
# Las mas largas de los dos artistas mejor medidos, todas con percusion anotada.
RONDA2_ARTISTAS = {
    "track_1369655": ("Aurora Borealis", "John Russell", "jazz+perc", 1407),
    "track_1414090": ("The Circle Closes", "John Russell", "jazz+perc", 1024),
    "track_1373037": ("On The Take", "John Russell", "jazz+perc", 927),
    "track_1369712": ("Bohemian Grove", "John Russell", "jazz+perc", 839),
    "track_1370877": ("New Lady Of The Lake", "John Russell", "jazz+perc", 745),
    "track_1369681": ("And The Heavens Opened", "John Russell", "jazz+perc", 696),
    "track_1131493": ("Quiet", "Paolo Pavan", "jazz+jazzrock+perc", 483),
    "track_1131487": ("Seven", "Paolo Pavan", "jazz+jazzrock+perc", 478),
}

# Descartadas de oido, documentadas para la seccion de seleccion del EDA:
#   track_1283034  Blacberis Earthquake, Zeffon  (lofi, 20,4 min)  -> plana, sin cambios
#   track_0715127  Midnight Horizons, JCRZ    (chillout, 18,5 min) -> rica, casi sin bateria
#   track_1072574  Jazoo - Back From Reality     (nujazz, 16,9 min) -> poco y nada
#   Por el mismo criterio quedan fuera las demas pistas de Jazoo del catalogo.

DESTINO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio")
URL = "https://prod-1.storage.jamendo.com/?trackid={}&format=mp31"
MIN_SEG = 234  # 10.000 pasos a 43,07 Hz


def bajar(tabla: dict, titulo: str) -> None:
    print(f"--- {titulo} ---")
    for tid, (nombre, artista, etiqueta, dur) in tabla.items():
        aviso = "" if dur >= 360 else ("  [CORTA]" if dur >= MIN_SEG else "  [NO ALCANZA]")
        num = tid.split("_")[1].lstrip("0")
        salida = os.path.join(DESTINO, f"{tid}.mp3")
        if os.path.exists(salida):
            print(f"[SKIP] {tid}  ya existe ({os.path.getsize(salida)/1e6:.1f} MB)")
            continue
        print(f"[GET ] {tid}  {nombre} - {artista}  [{etiqueta}]  "
              f"{dur/60:.1f} min = {int(dur*43.07):,} pasos{aviso}")
        try:
            urllib.request.urlretrieve(URL.format(num), salida)
            print(f"       -> {os.path.getsize(salida)/1e6:.1f} MB")
        except Exception as e:
            print(f"       ERROR: {e}")


def main() -> int:
    os.makedirs(DESTINO, exist_ok=True)
    bajar(APROBADAS, "aprobadas de oido")
    if "--todas" in sys.argv or "--ronda2" in sys.argv:
        if "--todas" in sys.argv:
            bajar(JAZZ_POR_AUDITAR, "jazz por auditar")
        bajar(RONDA2_ARTISTAS, "ronda 2: John Russell y Paolo Pavan")
    print()
    print("Siguiente paso: python -P 02_extraer_serie.py ../audio/<track_id>.mp3")
    print("Licencia y atribucion de la elegida: https://www.jamendo.com/track/<num>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
