"""Printable pieces are modelled in their export orientations."""
import build123d as bd
from cad import model

import dimensions as d


def block(x, y, z, w, depth, h, radius=0):
    shape = bd.Box(w, depth, h, align=(bd.Align.MIN,) * 3)
    if radius:
        shape = bd.fillet(shape.edges().filter_by(bd.Axis.Z), radius)
    return bd.Pos(x, y, z) * shape


def through_x(x, span, points):
    face = bd.Plane.YZ * bd.Polygon(*points, align=None)
    return bd.Pos(x, 0, 0) * bd.extrude(face, amount=span, dir=(1, 0, 0))


def finish(shape, label, color):
    assert len(shape.solids()) == 1 and shape.volume > 0 and shape.is_valid
    shape.label, shape.color = label, color
    return shape


def build_tray(depth):
    w, h, wall = d.TRAY_WIDTH, d.TRAY_HEIGHT, d.WALL
    assert w > d.TAG_WIDTH + 4 and d.FACE - d.POCKET >= wall
    assert depth > d.FACE + wall + 8 and h > d.TAG_BOTTOM + d.TAG_HEIGHT + 3
    # The broad collar bears against the two jambs, not the screws at the back.
    body = block(-w / 2, 0, 0, w, depth, h, 2)
    body -= block(-w / 2 + wall, d.FACE, wall, w - 2 * wall, depth - wall - d.FACE, h, 3)
    stop_width = d.BAY + 2
    collar = block(-stop_width / 2, -5, 0, stop_width, 5, d.PULL_HEIGHT)
    handle = block(-23, -d.PULL_DEPTH, 0, 46, d.PULL_DEPTH, d.PULL_HEIGHT, 6)
    slot = block(-18, -d.PULL_DEPTH + 4, -1, 36, d.PULL_DEPTH - 9, d.PULL_HEIGHT + 2, 5)
    body = (body + collar + handle) - slot
    # Shallow recess for a flexible LED tag. Sloping top prints without a long bridge.
    low, high = d.TAG_BOTTOM, d.TAG_BOTTOM + d.TAG_HEIGHT
    body -= through_x(-d.TAG_WIDTH / 2, d.TAG_WIDTH, [
        (-1, low), (d.POCKET, low), (d.POCKET, high), (0, high + 1.6), (-1, high + 1.6)
    ])
    return finish(body, "tray", "#cedbe1")


def build_frame(columns, depth, back):
    """Installed geometry. Keep side tabs outside the drawer stop shoulders."""
    s, t = d.SIDE, d.DECK
    width = 2 * s + columns * d.BAY + (columns - 1) * d.WEB
    h = d.HEIGHT
    assert d.CHEEK < s - 1 and d.WEB > 2
    shell = block(0, 0, 0, width, depth, h)
    for col in range(columns):
        left = s + col * d.PITCH
        shell -= block(left, -1, t, d.BAY, depth + 1 - back + (1 if not back else 0), d.OPENING)
    if back:
        # Four fastener holes through the rear web. Heads go in the service gap.
        for x in (18, width - 18):
            for z in (15, h - 15):
                shell -= bd.Pos(x, depth - back / 2, z) * bd.Cylinder(
                    2.75, back + 2, rotation=(90, 0, 0)
                )
        # Side windows are self-supporting when built on the rear face.
        for mid in (51, 122):
            z = h / 2
            shell -= through_x(-1, width + 2, [
                (mid - 31, z), (mid - 15, z - 15), (mid + 15, z - 15),
                (mid + 31, z), (mid + 15, z + 15), (mid - 15, z + 15)
            ])
    for x in (0, width - d.CHEEK):
        tab = through_x(x, d.CHEEK, [
            (0, 0), (-29, 0), (-36, 7), (-36, 13), (-29, 20), (0, 20)
        ])
        # The teardrop apex faces the front (-Y), up on the print bed.
        cy, cz, r = d.ROD_Y, d.ROD_Z, d.BORE_R
        hole = bd.Pos(x + d.CHEEK / 2, cy, cz) * bd.Cylinder(
            r, d.CHEEK + 2, rotation=(0, 90, 0)
        )
        roof = through_x(x - 1, d.CHEEK + 2, [
            (cy - 4.8, cz), (cy - 1.4, cz - r), (cy, cz - r),
            (cy, cz + r), (cy - 1.4, cz + r)
        ])
        shell += tab - (hole + roof)
    # Print on the flat rear face. The front openings now point upward.
    printed = bd.Rot(X=-90) * bd.Pos(Y=-depth) * shell
    return finish(printed, "frame", "#234254")


@model
def tray():
    return build_tray(d.TRAY_DEPTH)


@model
def frame():
    return build_frame(d.COLS, d.DEPTH, d.BACK)


@model
def fit_tray():
    return build_tray(d.SAMPLE_DEPTH)


@model
def fit_frame():
    return build_frame(1, d.SAMPLE_DEPTH, 0)


if __name__ == "__main__":
    tray()
    frame()
    fit_tray()
    fit_frame()
