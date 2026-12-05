# -*- coding: utf-8 -*-
"""Primitivas para dibujar el pulpo baterista del banner.

Todo se construye con poligonos rellenos: los tentaculos son curvas de Bezier
cubicas a las que se les da grosor desplazando la curva segun su normal, con
el ancho decayendo hacia la punta. No hay imagenes externas ni trazados
copiados: la figura se genera.
"""
import numpy as np
from matplotlib.patches import Polygon, Circle, Ellipse, Rectangle


def bezier(p0, p1, p2, p3, n=160):
    """Curva de Bezier cubica."""
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.asarray, (p0, p1, p2, p3))
    return ((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1
            + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3)


def cinta(pts, w0, w1=1.2, decaimiento=0.85):
    """Convierte una curva en un poligono con grosor que decae hacia el final."""
    d = np.gradient(pts, axis=0)
    norm = np.linalg.norm(d, axis=1, keepdims=True)
    d = d / np.clip(norm, 1e-9, None)
    n = np.stack([-d[:, 1], d[:, 0]], axis=1)
    t = np.linspace(0, 1, len(pts))[:, None]
    w = (w0 * (1 - t) ** decaimiento + w1 * t) / 2
    return np.vstack([pts + n * w, (pts - n * w)[::-1]])


def tentaculo(ax, p0, p1, p2, p3, w0, color, zorder=5, suckers=False,
              color_sucker=None):
    pts = bezier(p0, p1, p2, p3)
    ax.add_patch(Polygon(cinta(pts, w0), closed=True, facecolor=color,
                         edgecolor="none", zorder=zorder))
    if suckers and color_sucker:
        for i in range(14, len(pts) - 12, 11):
            frac = i / len(pts)
            ax.add_patch(Circle(pts[i], max(1.3, w0 * 0.11 * (1 - frac)),
                                facecolor=color_sucker, edgecolor="none",
                                zorder=zorder + 1, alpha=0.9))
    return pts


def palillo(ax, x, y, ang, largo, color, grosor=5.0, zorder=9):
    a = np.radians(ang)
    dx, dy = np.cos(a) * largo, np.sin(a) * largo
    pts = np.array([[x, y], [x + dx, y + dy]])
    pts = np.linspace(pts[0], pts[1], 40)
    ax.add_patch(Polygon(cinta(pts, grosor, grosor * 0.55, 0.3), closed=True,
                         facecolor=color, edgecolor="none", zorder=zorder))


def tambor(ax, cx, cy, ancho, alto, tinta, parche, zorder=4, aros=None):
    """Tambor de perfil: cuerpo rectangular con elipses arriba y abajo."""
    ax.add_patch(Ellipse((cx, cy - alto / 2), ancho, ancho * 0.30,
                         facecolor=tinta, edgecolor="none", zorder=zorder))
    ax.add_patch(Rectangle((cx - ancho / 2, cy - alto / 2), ancho, alto,
                           facecolor=tinta, edgecolor="none", zorder=zorder))
    ax.add_patch(Ellipse((cx, cy + alto / 2), ancho, ancho * 0.30,
                         facecolor=parche, edgecolor=tinta, lw=2.2,
                         zorder=zorder + 1))
    if aros:
        for i in range(6):
            x = cx - ancho / 2 + ancho * (i + 0.5) / 6
            ax.add_patch(Rectangle((x - 2, cy - alto * 0.34), 4, alto * 0.68,
                                   facecolor=aros, edgecolor="none",
                                   zorder=zorder + 1))


def platillo(ax, cx, cy, radio, tinta, zorder=4, inclinacion=-9):
    """Platillo de perfil con su pie."""
    ax.add_patch(Rectangle((cx - 2.2, cy - 150), 4.4, 150, facecolor=tinta,
                           edgecolor="none", zorder=zorder - 1))
    for dx in (-radio * 0.62, radio * 0.62):
        pts = np.linspace([cx, cy - 150], [cx + dx, cy - 205], 20)
        ax.add_patch(Polygon(cinta(pts, 5.0, 3.0, 0.2), closed=True,
                             facecolor=tinta, edgecolor="none", zorder=zorder - 1))
    # Elipse baja: un platillo visto casi de canto. Mas alta leeria como disco.
    ax.add_patch(Ellipse((cx, cy), radio * 2, radio * 0.26, angle=inclinacion,
                         facecolor=tinta, edgecolor="none", zorder=zorder))
    # campana central, el detalle que lo distingue de una mancha ovalada
    ax.add_patch(Ellipse((cx, cy + 3), radio * 0.30, radio * 0.13,
                         angle=inclinacion, facecolor=tinta, edgecolor="none",
                         zorder=zorder + 1))


# ---------------------------------------------------------------------------
# Tipografia
# ---------------------------------------------------------------------------
def _avances(texto, fp, escala, ancho_espacio):
    """Avance real de cada caracter, incluido el kerning.

    matplotlib no expone letter-spacing ni metricas de avance. El truco es
    medir el ancho de tinta de cada prefijo y restar: la diferencia entre
    ancho(s[:i+1]) y ancho(s[:i]) ES el avance del caracter i, kerning
    incluido. Medir cada glifo por separado no sirve: pierde los espacios
    laterales y deja la I pegada a sus vecinas.

    La medicion se hace PALABRA POR PALABRA. Si se mide sobre la cadena
    entera, TextPath descarta los espacios finales al calcular la tinta, el
    avance del espacio sale cero y el hueco aparece despues de la letra
    siguiente en vez de antes: "D E L A E NVOLVENTE" en vez de "DE LA
    ENVOLVENTE".
    """
    from matplotlib.textpath import TextPath
    av = [0.0] * len(texto)
    i = 0
    while i < len(texto):
        if texto[i] == " ":
            av[i] = ancho_espacio
            i += 1
            continue
        j = i
        while j < len(texto) and texto[j] != " ":
            j += 1
        palabra, prev = texto[i:j], 0.0
        for k in range(1, len(palabra) + 1):
            w = TextPath((0, 0), palabra[:k], prop=fp).get_extents().x1 * escala
            av[i + k - 1] = w - prev
            prev = w
        i = j
    return av

def texto_tracking(ax, x, y, texto, size, familia, color, tracking=0.0,
                   dpi=100, ha="left", espacio=0.30, **kw):
    """Dibuja `texto` caracter a caracter con `tracking` pixeles extra."""
    from matplotlib.font_manager import FontProperties
    fp = FontProperties(family=familia, size=size)
    escala = dpi / 72.0
    av = _avances(texto, fp, escala, size * espacio * escala)
    total = sum(av) + tracking * (len(texto) - 1)
    cursor = x - (total if ha == "right" else (total / 2 if ha == "center" else 0))
    for ch, a in zip(texto, av):
        if ch != " ":
            ax.text(cursor, y, ch, fontsize=size, family=familia, color=color,
                    ha="left", va="center", **kw)
        cursor += a + tracking
    return total


# ---------------------------------------------------------------------------
# Diagrama de la red recurrente desplegada
# ---------------------------------------------------------------------------
def flecha(ax, p0, p1, color, lw=1.8, cabeza=6.0, zorder=14, discontinua=False):
    """Flecha recta con punta triangular, en el mismo registro plano del resto."""
    import numpy as np
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    largo = np.hypot(*d)
    if largo < 1e-6:
        return
    u = d / largo
    n = np.array([-u[1], u[0]])
    base = p1 - u * cabeza
    ax.plot([p0[0], base[0]], [p0[1], base[1]], color=color, lw=lw, zorder=zorder,
            solid_capstyle="butt", linestyle=(0, (3, 2.4)) if discontinua else "-")
    ax.add_patch(Polygon([p1, base + n * cabeza * 0.52, base - n * cabeza * 0.52],
                         closed=True, facecolor=color, edgecolor="none", zorder=zorder))


def red_desplegada(ax, x0, y_h, paso, n_ctx, n_pred, r, tinta, relleno, acento,
                   fuente, zorder=14, dy_x=40, dy_o=44):
    """Cadena recurrente desplegada: x -> h -> h -> ... -> o.

    Los `n_ctx` primeros estados son la ventana de contexto y los `n_pred`
    ultimos, el horizonte. Es el mismo esquema del diagrama canonico de RNN
    (U de la entrada al estado, W entre estados, V del estado a la salida),
    reducido a lo que se lee a este tamaño.
    """
    centros = [(x0 + i * paso, y_h) for i in range(n_ctx + n_pred)]

    # W: recurrencia entre estados
    for (xa, ya), (xb, yb) in zip(centros, centros[1:]):
        flecha(ax, (xa + r + 3, ya), (xb - r - 3, yb), tinta, zorder=zorder)

    # entrada del pasado lejano, en discontinua: la serie sigue antes del corte
    flecha(ax, (x0 - paso * 0.62, y_h), (x0 - r - 3, y_h), tinta, zorder=zorder,
           discontinua=True)

    for i, (cx, cy) in enumerate(centros):
        es_pred = i >= n_ctx
        if not es_pred:
            # x: entrada observada
            ax.add_patch(Rectangle((cx - r * 0.62, cy - dy_x - r * 0.62),
                                   r * 1.24, r * 1.24, facecolor=tinta,
                                   edgecolor="none", zorder=zorder))
            flecha(ax, (cx, cy - dy_x + r * 0.70), (cx, cy - r - 3), tinta,
                   lw=1.5, cabeza=5.0, zorder=zorder)
        else:
            # o: salida pronosticada
            ax.add_patch(Circle((cx, cy + dy_o), r * 0.68, facecolor=acento,
                                edgecolor="none", zorder=zorder))
            flecha(ax, (cx, cy + r + 3), (cx, cy + dy_o - r * 0.68 - 3), acento,
                   lw=1.5, cabeza=5.0, zorder=zorder)
        # h: estado oculto
        ax.add_patch(Circle((cx, cy), r, facecolor=relleno if not es_pred else "#FFFFFF",
                            edgecolor=tinta if not es_pred else acento,
                            lw=2.0, zorder=zorder + 1))
    return centros


def llave(ax, x0, x1, y, alto, color, lw=1.6, zorder=14):
    """Llave horizontal que abraza un tramo del diagrama."""
    ax.plot([x0, x0, x1, x1], [y + alto, y, y, y + alto], color=color, lw=lw,
            solid_capstyle="butt", solid_joinstyle="miter", zorder=zorder)
