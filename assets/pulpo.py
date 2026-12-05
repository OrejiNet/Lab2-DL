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
