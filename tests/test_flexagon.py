from collections import Counter
from unittest import TestCase

from flexagon import ASSEMBLY_FOLDS, BACK, FRONT, patches, strip_crease, strip_triangle


def fold_left(triangles, after):
    """Flatten the left flap across the crease in the current lattice."""
    _, (ax, ay), (bx, by) = triangles[after - 1]
    dx, dy = bx - ax, by - ay
    # One lattice unit vertically is sqrt(3) times one horizontally.
    length_squared = dx * dx + 3 * dy * dy

    def reflect(point):
        x, y = point
        scale = ((x - ax) * dx + 3 * (y - ay) * dy) / length_squared
        return round(2 * (ax + scale * dx) - x), round(2 * (ay + scale * dy) - y)

    folded = [tuple(map(reflect, triangle)) for triangle in triangles[:after]]
    return folded + triangles[after:]


class NetTests(TestCase):
    def test_each_face_has_six_patches_and_only_the_end_tabs_are_blank(self):
        self.assertEqual(Counter(face for _, _, face in patches()), {1: 6, 2: 6, 3: 6, None: 2})
        self.assertEqual(
            [(side, index) for side, index, face in patches() if face is None],
            [("front", 0), ("front", 9)],
        )

    def test_crease_joins_the_neighboring_triangles(self):
        for after in range(1, 10):
            shared = set(strip_triangle(after - 1)) & set(strip_triangle(after))
            self.assertEqual(set(strip_crease(after)), shared)

    def test_assembly_creases_make_six_stacks_with_the_expected_surfaces(self):
        triangles = [strip_triangle(index) for index in range(10)]
        for after in ASSEMBLY_FOLDS:
            triangles = fold_left(triangles, after)

        # Bottom to top, with triangle 2 tucked below triangle 10. The
        # Boolean records whether the front of the strip faces up.
        stacks = (
            ((1, True), (9, True), (0, False)),
            ((2, True),),
            ((4, False), (3, True)),
            ((5, False),),
            ((7, True), (6, False)),
            ((8, True),),
        )
        sectors = set()
        hidden = []
        for stack in stacks:
            positions = {frozenset(triangles[index]) for index, _ in stack}
            self.assertEqual(len(positions), 1)
            sectors.update(positions)
            sides = [(BACK[i], FRONT[i]) if up else (FRONT[i], BACK[i]) for i, up in stack]
            self.assertEqual((sides[0][0], sides[-1][1]), (1, 3))
            hidden.extend((below[1], above[0]) for below, above in zip(sides, sides[1:]))

        self.assertEqual(len(sectors), 6)
        self.assertEqual(len(set.intersection(*(set(sector) for sector in sectors))), 1)
        self.assertEqual(Counter(hidden), {(2, 2): 3, (None, None): 1})
