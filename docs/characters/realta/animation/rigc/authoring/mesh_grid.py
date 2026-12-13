"""Spine hull ordering for cutout strips and painted mesh patches."""


def attachment_grid(rows, cols, project, *, rising=False):
    """Emit the outside loop before interior vertices, preserving each material's diagonal."""
    rim = (
        [(0, c) for c in range(cols + 1)]
        + [(r, cols) for r in range(1, rows + 1)]
        + [(rows, c) for c in reversed(range(cols))]
        + [(r, 0) for r in reversed(range(1, rows))]
    )
    grid = rim + [(r, c) for r in range(1, rows) for c in range(1, cols)]
    index = {key: i for i, key in enumerate(grid)}
    uvs, weights, triangles = [], [], []
    for row, col in grid:
        u, v, influences = project(row, col)
        uvs.extend((u, v))
        weights.append(influences)
    for r in range(rows):
        for c in range(cols):
            a, b = index[r, c], index[r, c + 1]
            d, e = index[r + 1, c], index[r + 1, c + 1]
            triangles.extend((a, b, d, b, e, d) if rising else (a, b, e, a, e, d))
    return {"type": "mesh", "uvs": uvs, "weights": weights, "triangles": triangles, "hull": len(rim)}
