"""Clearance check against the exported solids in their playing position."""
import unittest
from itertools import pairwise

import cadquery as cq


def read(part):
    return cq.importers.importStep(f"book-dice-box/cad/export/{part}.step").solids().val()


class ChuteTests(unittest.TestCase):
    def test_25mm_clearance(self):
        tower = read("tower")
        guard = read("guard")
        tray = read("tray")
        # Work in the tower's print coordinates. The front of the tray
        # points along +Z and the open end of the chute is at Y=208.
        depth = tower.BoundingBox().zlen
        guard = guard.translate((0, 0, depth-guard.BoundingBox().zlen))
        tray = tray.translate((0, -194.35, -23)).rotate((0, 0, 0), (1, 0, 0), -90)
        # A clearance gauge follows a continuous polyline around the free
        # ends, down the ramp and into the well. This is a geometric test.
        route = [(39, 225, 19.2), (39, 153, 19.2), (87, 134, 19.2),
                 (87, 105, 19.2), (38, 85, 19.2), (38, 44.6, 19.2),
                 (38, 20.3, 50), (38, 20.3, 70), (38, -6, 70)]
        for a, b in pairwise(route):
            axis = cq.Edge.makeLine(a, b)
            for part in [tower, guard, tray]:
                self.assertGreaterEqual(axis.distance(part), 12.5, (a, b))
