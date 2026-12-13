"""Skin the cuff openings and let the knuckles turn around the grip."""

import math

from mesh_grid import attachment_grid


def glove_grid(item, bind, *, spacing=14, edge=None):
    """Trace the hull first so Spine can follow the outside of the sleeve."""
    w, h = item["rect"][2:]
    cols, rows = math.ceil(w / spacing), math.ceil(h / spacing)
    if edge:
        rows = len(edge) - 1

    def project(r, c):
        u, v = c / cols, r / rows
        if edge:
            start, y = edge[r]
            u = (start + u * (w - start)) / w
            v = y / h
        return u, v, bind(w * u, h * v)

    return {"image": item["path"], **attachment_grid(rows, cols, project)}


def cuff_attachment(canvas, item):
    """Let the fur follow the elbow without bending the metal rim."""
    elbow = canvas.bones["forearm_l"]["pivot"]
    dx, dy = 913 - elbow[0], 989 - elbow[1]
    length_squared = dx * dx + dy * dy
    x, y = item["rect"][:2]
    angle = math.radians(canvas.rotation["forearm_l"])
    cs, sn = math.cos(angle), math.sin(angle)

    def bind(u, v):
        sx, sy = x + u - elbow[0], elbow[1] - y - v
        along = (sx * dx - sy * dy) / length_squared
        fur = min(1, max(0, (.46 - along) / .35))
        fur = fur * fur * (3 - 2 * fur)
        return [{"bone": bone, "x": sx * cs + sy * sn, "y": -sx * sn + sy * cs, "weight": mass}
                for bone, mass in (("forearm_l", 1 - fur), ("sleeve_l", fur)) if mass]

    return glove_grid(item, bind, spacing=18)
