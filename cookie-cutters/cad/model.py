"""Generate open-backed cutters from one closed SVG path per file."""
from pathlib import Path
from xml.etree import ElementTree

import cadquery as cq
from shapely import Polygon, LineString, union_all
from svgpathtools import parse_path, Line
from workshop import walls

SIZE, EDGE, HEIGHT, GRIP, FLANGE = 78, 1.6, 16, 5, 3.2


def outline(file, size):
    root = ElementTree.parse(file).getroot()
    paths = root.findall("./{*}path")
    if len(paths) != 1 or any("transform" in el.attrib for el in root.iter()):
        raise ValueError("flatten transforms and supply one SVG path")
    path = parse_path(paths[0].attrib["d"])
    if not path.iscontinuous() or not path.isclosed():
        raise ValueError("outline must be closed and continuous")
    left, right, top, bottom = path.bbox()
    scale = size/max(right-left, bottom-top)
    points = []
    for segment in path:
        count = 1 if isinstance(segment, Line) else max(8, int(segment.length()*scale))
        for i in range(count):
            p = segment.point(i/count)
            points.append(((p.real-(left+right)/2)*scale, ((top+bottom)/2-p.imag)*scale))
    polygon = Polygon(points).simplify(.08)
    if not polygon.is_valid or polygon.area <= 0:
        raise ValueError("invalid SVG polygon")
    return polygon


def extrude(poly, height):
    if poly.geom_type != "Polygon" or poly.is_empty:
        raise ValueError("offset split the contour")
    face = cq.Workplane()
    for ring in [poly.exterior, *poly.interiors]:
        face = face.polyline(list(ring.coords)[:-1]).close()
    return face.extrude(height)


def cutter(file, size=SIZE, edge=EDGE, height=HEIGHT, grip=GRIP, flange=FLANGE):
    walls(edge=edge, grip=grip-edge, flange=flange)
    shape = outline(file, size)
    blade = extrude(shape.buffer(edge, quad_segs=4).difference(shape), height)
    lip = extrude(shape.buffer(grip, quad_segs=4).difference(shape), flange)
    body = blade.union(lip)
    if file.stem == "d20":
        # Shallow score lines tie the central triangle to the six corners.
        vertices = list(shape.exterior.coords)[:-1]
        a, b, c = [(x*size, y*size) for x, y in [(0, .29), (.25, -.144), (-.25, -.144)]]
        ribs = [[a, b, c, a], [a, vertices[0]], [a, vertices[1], b, vertices[2]],
                [b, vertices[3], c], [c, vertices[4]], [c, vertices[5], a]]
        stamp = union_all([LineString(line).buffer(edge/2, quad_segs=3) for line in ribs])
        body = body.union(extrude(stamp, height-2.8))
    return body


parts = {file.stem: cutter(file) for file in sorted(Path(__file__).with_name("outlines").glob("*.svg"))}
colors = ["#f08065", "#585ea1", "#1fae96"]
layout = [(key, colors[i % 3], ((i % 2)*102, (i//2)*106, 0)) for i, key in enumerate(parts)]
views = {"iso": ((.65, -1, 1.65), layout)}
