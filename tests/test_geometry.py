import unittest
import trimesh

from workshop import block, walls, check_solid, thickness


class GeometryTests(unittest.TestCase):
    def test_nominal_limit(self):
        walls(floor=1.2)
        with self.assertRaises(ValueError):
            walls(floor=1.19)

    def test_measured_limit(self):
        mesh = trimesh.creation.box([6, 8, 1.1])
        with self.assertRaisesRegex(ValueError, "thin wall"):
            thickness(mesh)
        self.assertAlmostEqual(thickness(trimesh.creation.box([6, 8, 1.5])), 1.5, places=5)

    def test_bed(self):
        check_solid(block(0, 0, 0, 220, 220, 2))
        with self.assertRaises(ValueError):
            check_solid(block(0, 0, 0, 100, 221, 2))

    def test_disconnected(self):
        with self.assertRaises(ValueError):
            check_solid(block(0, 0, 0, 3, 3, 3).union(block(5, 0, 0, 3, 3, 3)))

    def test_interference(self):
        from workshop import check_assembly
        cube = block(0, 0, 0, 2, 2, 2)
        parts = dict(a=cube, b=cube)
        fixed = ("a", "#fff", (0, 0, 0))
        check_assembly(parts, [fixed, ("b", "#fff", (2, 0, 0))])
        with self.assertRaisesRegex(ValueError, "overlap"):
            check_assembly(parts, [fixed, ("b", "#fff", (1, 0, 0))])
