"""One mechanical assembly. The LED patches and retaining rods are purchase envelopes."""
import build123d as bd
from cad import model

import dimensions as d
from parts import block, frame, tray


def in_service(part, depth):
    return bd.Pos(Y=depth) * bd.Rot(X=90) * part


def rod():
    bar = bd.Pos(d.WIDTH / 2, d.ROD_Y, d.ROD_Z) * bd.Cylinder(
        d.ROD_D / 2, d.ROD_LENGTH, rotation=(0, 90, 0)
    )
    for x in (-5, d.WIDTH + 5):
        bar -= bd.Pos(x, d.ROD_Y, d.ROD_Z) * bd.Cylinder(1, d.ROD_D + 2)
    return bar


def compose(show_open=False):
    rack = in_service(frame().shape, d.DEPTH)
    drawer, bar = tray().shape, rod()
    layer_parts = []
    for row, letter in enumerate(d.ROWS):
        z = (len(d.ROWS) - row - 1) * d.HEIGHT
        level = bd.Pos(Z=z) * rack
        level.label = f"frame-{letter}"
        layer_parts.append(level)
        open_row = show_open and letter == "B"
        if not open_row:
            lock = bd.Pos(Z=z) * bar
            lock.label, lock.color = f"rod-{letter}", "#8398a7"
            layer_parts.append(lock)
        for col in range(d.COLS):
            name = f"{letter}{col + 1:02}"
            opened = open_row and col == 1
            loc = bd.Pos(d.center(col), -96 if opened else 0, z + d.DECK)
            item = loc * drawer
            item.label = name
            if opened:
                item.color = "#f29945"
            # Dummy adhesive envelope. Does not imply any validated read range.
            tag = loc * block(-27, d.POCKET - 1.2, d.TAG_BOTTOM + 1, 54, 1.2, 16)
            tag.label, tag.color = f"tag-{name}", "#385366"
            led = loc * block(19, d.POCKET - 1.4, d.TAG_BOTTOM + 6, 6, 0.2, 6)
            led.label = f"led-{name}"
            led.color = "#afff5e" if opened else "#a5bebf"
            layer_parts.extend([item, tag, led])
    return bd.Compound(children=layer_parts, label="MiniStow")


@model
def cabinet():
    return compose()


@model
def picking():
    return compose(show_open=True)


if __name__ == "__main__":
    cabinet()
    picking()
