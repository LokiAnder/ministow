"""CAD regression check for the reference assembly and short fit sample."""
from itertools import combinations

import build123d as bd
from cad.geometry import closest_points, overlap_volume

import dimensions as d
from assembly import cabinet, in_service, picking
from parts import fit_frame, fit_tray


def world_parts(node, parent=None):
    here = (bd.Location() if parent is None else parent) * node.location
    if node.children:
        for child in node.children:
            yield from world_parts(child, here)
    else:
        yield node.located(here)


def find_part(tree, label):
    matches = [part for part in world_parts(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def overlap(a, b):
    return sum(overlap_volume(sa, sb) for sa in a.solids() for sb in b.solids())


def clear(a, b):
    volume = overlap(a, b)
    assert volume < 1e-6, (a.label, b.label, volume)


def inspect_pairs(tree):
    parts = list(world_parts(tree))
    boxes = [p.bounding_box() for p in parts]
    assert len(set(p.label for p in parts)) == len(parts)
    for i, j in combinations(range(len(parts)), 2):
        a, b = boxes[i], boxes[j]
        if any(hi < lo - 1e-6 for hi, lo in zip(a.max, b.min)):
            continue
        if any(hi < lo - 1e-6 for hi, lo in zip(b.max, a.min)):
            continue
        clear(parts[i], parts[j])
    print(f"{len(parts)} solids checked: {len(parts)*(len(parts)-1)//2} pairs, no interference.")


def distance(a, b, target):
    measured = closest_points(a, b).distance
    assert abs(measured - target) < 1e-5, (a.label, b.label, measured, target)
    return measured


if __name__ == "__main__":
    kit = cabinet().shape
    inspect_pairs(kit)
    inspect_pairs(picking().shape)
    frame = find_part(kit, "frame-B")
    rod = find_part(kit, "rod-B")
    middle = find_part(kit, "B02")
    print("Handle-to-rod gap (mm)", distance(middle, rod, 1.5))
    print("Bore-to-rod gap (mm)", distance(frame, rod, 0.6))
    print("Adjacent handle gap (mm)", distance(middle, find_part(kit, "B03"), 1.0))
    distance(middle, frame, 0)
    assert overlap(bd.Pos(Y=-2) * middle, rod) > 0
    assert overlap(bd.Pos(Y=0.2) * middle, frame) > 0
    for col in range(d.COLS):
        tray = find_part(kit, f"B{col + 1:02}")
        for travel in (1, 24, 48, 96, 146, 168, 205):
            clear(bd.Pos(Y=-travel) * tray, frame)
        # With the stop collar disengaged, measure the lateral fit at mid height.
        centered = bd.Pos(Y=-8, Z=d.HEADROOM / 2) * tray
        distance(centered, frame, d.CLEARANCE)
        assert overlap(bd.Pos(X=d.CLEARANCE + 0.05) * centered, frame) > 0
        assert overlap(bd.Pos(X=-d.CLEARANCE - 0.05) * centered, frame) > 0
    sample = in_service(fit_frame().shape, d.SAMPLE_DEPTH)
    test = bd.Pos(d.center(0), 0, d.DECK) * fit_tray().shape
    clear(sample, test)
    distance(sample, test, 0)
    print("Stops, unlocked travel samples, lateral limits and fit sample OK.")
