"""Generate a printable net for one fixed trihexaflexagon."""

from collections.abc import Iterator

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
