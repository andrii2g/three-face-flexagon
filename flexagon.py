"""Generate a printable net for one fixed trihexaflexagon."""

import argparse
import math
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from pathlib import Path

Point = tuple[int, int]
Triangle = tuple[Point, Point, Point]

# The two sides of the strip, read left to right with the same left end.
# See figures 1 and 2 in HackSpace issue 51, pages 23–24.
# None marks the two surfaces that touch when the ends are taped together.
FRONT = (None, 2, 3, 3, 1, 1, 2, 2, 3, None)
BACK = (3, 1, 1, 2, 2, 3, 3, 1, 1, 2)

# The index is the number of triangles to the left of the crease.
# The fold-over that joins the two sides of the strip is step 1.
ASSEMBLY_FOLDS = (7, 4, 1)

SIDE = 32
HEIGHT = SIDE * math.sqrt(3) / 2
NET_LEFT = 17
HINGE_Y = 83
MAX_LABEL_LENGTH = 12
FACE_COLORS = {1: "#fde6ae", 2: "#cce9de", 3: "#e2dcfa", None: "#f0f1f3"}

SVG_STYLE = """\
@page { size: A4 portrait; margin: 0; }
text { fill: #182539; font-family: system-ui, sans-serif; }
.cut, .crease, .fold, .guide, .divider { fill: none; }
.cut { stroke: #182539; stroke-width: .55; stroke-linejoin: round; }
.crease { stroke: #697484; stroke-width: .27; stroke-dasharray: 1.1 .9; }
.fold { stroke: #182539; stroke-width: .48; stroke-dasharray: 2.6 1.3; }
.guide, .divider { stroke: #929cab; stroke-width: .28; }
.patch-label { font-weight: 650; }
.face-number { fill: #425065; }
.preview-patch { stroke: #526075; stroke-width: .28; stroke-linejoin: round; }
.step-badge { fill: white; stroke: #182539; stroke-width: .35; }
"""


def strip_triangle(index: int) -> Triangle:
    """Return a triangle on a lattice of half-sides and whole heights."""
    base = index % 2
    return ((index, base), (index + 1, 1 - base), (index + 2, base))


def strip_crease(after: int) -> tuple[Point, Point]:
    """Return the shared edge after the given number of triangles."""
    _, start, end = strip_triangle(after - 1)
    return start, end


def patches() -> Iterator[tuple[str, int, int | None]]:
    """Yield the side, zero-based triangle index, and face for each patch."""
    for side, faces in (("front", FRONT), ("back", BACK)):
        for index, face in enumerate(faces):
            yield side, index, face


def page_point(point: Point) -> tuple[float, float]:
    x, y = point
    return NET_LEFT + x * SIDE / 2, HINGE_Y - y * HEIGHT


def svg_points(points):
    return " ".join(f"{x:.3f},{y:.3f}" for x, y in points)


def text(parent, x, y, value, size, **attributes):
    node = ET.SubElement(parent, "text", {"x": str(x), "y": str(y), "font-size": str(size), **attributes})
    node.text = value


def line(parent, start, end, style):
    ET.SubElement(parent, "polyline", {"points": svg_points((start, end)), "class": style})


def step_badge(parent, x, y, number):
    ET.SubElement(parent, "circle", {"cx": str(x), "cy": str(y), "r": "2.6", "class": "step-badge"})
    text(parent, x, y, str(number), 3, **{"text-anchor": "middle", "dominant-baseline": "central"})


def draw_patch(parent, vertices, face, labels, *, side, index, scale=1):
    patch = ET.SubElement(parent, "g", {
        "data-patch": f"{side}-{index + 1}",
        "data-face": str(face) if face else "tape",
    })
    polygon = {"points": svg_points(vertices), "fill": FACE_COLORS[face]}
    if scale < 1:
        polygon["class"] = "preview-patch"
    ET.SubElement(patch, "polygon", polygon)
    x = sum(x for x, _ in vertices) / 3
    y = sum(y for _, y in vertices) / 3
    label = labels[face - 1] if face else "TAPE"
    size = round(min(3.4, 19 / len(label)) * scale, 2)
    text(patch, x, y, label, size, **{"text-anchor": "middle", "class": "patch-label"})
    if face:
        text(patch, x, y + 3.25 * scale, str(face), 2.5 * scale,
             **{"text-anchor": "middle", "class": "face-number"})


def draw_net(page, labels):
    net = ET.SubElement(page, "g", {"id": "net"})
    for side, index, face in patches():
        sign = 1 if side == "front" else -1
        vertices = tuple(page_point((x, sign * y)) for x, y in strip_triangle(index))
        draw_patch(net, vertices, face, labels, side=side, index=index)

    for after in range(1, len(FRONT)):
        crease = strip_crease(after)
        style = "fold" if after in ASSEMBLY_FOLDS else "crease"
        for sign in (1, -1):
            start, end = (page_point((x, sign * y)) for x, y in crease)
            line(net, start, end, style)
    line(net, page_point((0, 0)), page_point((10, 0)), "fold")
    outline = ((0, 0), (1, 1), (11, 1), (10, 0), (11, -1), (1, -1))
    ET.SubElement(net, "polygon", {"points": svg_points(map(page_point, outline)), "class": "cut"})

    seam_end = page_point((10, 0))
    line(net, seam_end, (194.5, HINGE_Y), "guide")
    step_badge(net, 197, HINGE_Y, 1)
    for step, after in enumerate(ASSEMBLY_FOLDS, start=2):
        edge = next(point for point in strip_crease(after) if point[1] == 1)
        x, y = page_point(edge)
        line(net, (x, y), (x, y - 2.7), "guide")
        step_badge(net, x, y - 5.3, step)


def draw_instructions(page):
    text(page, 17, 124, "Fold and join", 5.3, **{"font-weight": "700"})
    steps = (
        ("Fold the long crease with print facing out. Use small tape loops between the layers.",
         "Pre-crease every diagonal both ways, then lay the strip with the TAPE marks up."),
        ("Hold the right end down. Fold the long left section toward you on crease 2.",),
        ("Fold the section with the left-end tab toward you on crease 3. Tuck the triangle next to the",
         "overhanging TAPE flap underneath the other TAPE tab."),
        ("Fold the overhanging flap on crease 4. Tape the two marked surfaces together.",),
    )
    for step, (y, lines) in enumerate(zip((135, 149, 158, 172), steps), start=1):
        step_badge(page, 19.6, y - 1, step)
        for row, instruction in enumerate(lines):
            text(page, 26, y + row * 4.8, instruction, 3.35)

    text(page, 17, 190, "Flex", 5.3, **{"font-weight": "700"})
    text(page, 17, 198, "Pinch three alternating corners and open from the center. If it stays closed,", 3.35)
    text(page, 17, 203, "flatten it, rotate it 60°, and try again.", 3.35)


def draw_previews(page, labels):
    previews = ET.SubElement(page, "g", {"id": "face-previews"})
    line(previews, (17, 214), (193, 214), "divider")
    text(previews, 17, 225, "Assembled faces", 5.3, **{"font-weight": "700"})
    for face, x in enumerate((43, 105, 167), start=1):
        center = (x, 254)
        radius = 22
        corners = tuple(
            (x + radius * math.cos(angle), center[1] + radius * math.sin(angle))
            for angle in (index * math.pi / 3 for index in range(6))
        )
        face_preview = ET.SubElement(previews, "g", {"id": f"face-{face}"})
        face_patches = ((side, index) for side, index, number in patches() if face == number)
        for sector, (side, index) in enumerate(face_patches):
            vertices = (center, corners[sector], corners[(sector + 1) % len(corners)])
            draw_patch(face_preview, vertices, face, labels, side=side, index=index, scale=radius / SIDE)


def render_svg(labels) -> bytes:
    page = ET.Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg", "width": "210mm", "height": "297mm",
        "viewBox": "0 0 210 297", "role": "img", "aria-labelledby": "title description",
    })
    ET.SubElement(page, "title", {"id": "title"}).text = "Three-Face Flexagon"
    ET.SubElement(page, "desc", {"id": "description"}).text = (
        "A printable cutout with assembly steps and previews of the three assembled faces."
    )
    ET.SubElement(page, "style").text = SVG_STYLE
    ET.SubElement(page, "rect", {"width": "210", "height": "297", "fill": "white"})
    text(page, 17, 24, "Three-Face Flexagon", 10, **{"font-weight": "750"})
    text(page, 17, 34, "Print one-sided on A4 at actual size (100%).", 3.6)
    line(page, (17, 43), (24, 43), "cut")
    text(page, 26, 44, "Cut", 3.2)
    line(page, (43, 43), (50, 43), "crease")
    text(page, 52, 44, "Crease", 3.2)
    line(page, (76, 43), (83, 43), "fold")
    text(page, 85, 44, "Assembly fold", 3.2)
    draw_net(page, labels)
    draw_instructions(page)
    draw_previews(page, labels)
    ET.indent(page)
    return ET.tostring(page, encoding="utf-8", xml_declaration=True) + b"\n"


def label_argument(value):
    label = value.strip()
    if not 1 <= len(label) <= MAX_LABEL_LENGTH or not label.isprintable():
        raise argparse.ArgumentTypeError(f"use 1 to {MAX_LABEL_LENGTH} printable characters per label")
    return label


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("labels", nargs=3, type=label_argument, metavar="LABEL")
    parser.add_argument("-o", "--output", type=Path, default=Path("flexagon.svg"), help="output SVG path")
    args = parser.parse_args()
    try:
        args.output.write_bytes(render_svg(args.labels))
    except OSError as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
