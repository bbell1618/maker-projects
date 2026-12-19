"""Common CAD, export validation and orthographic studio rendering (mm)."""
from itertools import combinations

import cadquery as cq
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np
from PIL import Image, ImageColor
import trimesh


def block(x, y, z, w, d, h, radius=0):
    part = cq.Workplane().box(w, d, h, centered=False)
    if radius:
        part = part.edges("|Z").fillet(radius)
    return part.translate((x, y, z))


def disc(x, y, z, r, h):
    return cq.Workplane().circle(r).extrude(h).translate((x, y, z))


def walls(**features):
    for feature, thickness in features.items():
        if not np.isfinite(thickness) or thickness < 1.2 - 1e-9:
            raise ValueError(f"{feature} is only {thickness:g} mm thick")


def scene_for(mesh):
    scene = EmbreeScene()
    TriangleMesh(scene, np.array(mesh.vertices, 'f'), np.array(mesh.faces, 'i'))
    return scene


def thickness(mesh):
    """Test inward normal chords on every facet, including tiny facets.

    Split long triangles along their longest edge until the probe spacing
    is bounded. Keep near-opposite exits to exclude cuts across corners.
    """
    scene = scene_for(mesh)
    minimum = np.inf
    queue = [(mesh.triangles, mesh.face_normals)]
    while queue:
        tri, norm = queue.pop()
        edges = tri - np.roll(tri, -1, axis=1)
        sides = np.einsum('ijk,ijk->ij', edges, edges)
        split = sides.max(axis=1) > 0.55**2
        if (~split).any():
            p = tri[~split].mean(axis=1)
            n = norm[~split]
            hit = scene.run((p - n * .0002).astype('f'), (-n).astype('f'), output=1)
            idx = hit['primID']
            opposed = (idx >= 0) & ((mesh.face_normals[idx] * n).sum(axis=1) < -.80)
            lengths = np.where(opposed, hit['tfar'] + .0002, np.inf)
            i = lengths.argmin()
            minimum = min(minimum, lengths[i])
            # Allow float32 roundoff at bed scale.
            if minimum < 1.2 - .00003:
                raise ValueError(f"thin wall {minimum:.4f} mm at {p[i]} along {-n[i]}")
        if split.any():
            rows = np.arange(split.sum())
            j = sides[split].argmax(axis=1)
            a, b, c = tri[split][rows[:, None], (j[:, None] + np.arange(3)) % 3].transpose(1, 0, 2)
            mid = (a + b) / 2
            children = np.concatenate([np.stack([a, mid, c], 1), np.stack([mid, b, c], 1)])
            normals = np.tile(norm[split], (2, 1))
            for i in range(0, len(children), 60000):
                queue.append((children[i:i+60000], normals[i:i+60000]))
    if not np.isfinite(minimum):
        raise ValueError("no measurable wall")
    return minimum


def check_solid(part):
    if len(part.solids().vals()) != 1 or not part.val().isValid():
        raise ValueError("expected one valid CAD solid")
    shape = part.solids().val()
    if not all(s.wrapped.Closed() for s in shape.Shells()) or shape.Volume() <= 0:
        raise ValueError("open shell or empty solid")
    bb = shape.BoundingBox()
    if max(bb.xlen, bb.ylen) > 220.000001:
        raise ValueError("exceeds 220 mm bed")
    return shape.Volume()


def export(part, path):
    print(path, end="  ", flush=True)
    volume = check_solid(part)
    step, stl = (str(path) + ext for ext in (".step", ".stl"))
    cq.exporters.export(part, step)
    restored = check_solid(cq.importers.importStep(step))
    if not np.isclose(volume, restored, rtol=1e-5):
        raise ValueError("STEP volume changed")
    part.val().exportStl(stl, tolerance=.018, angularTolerance=.09, relative=False)
    mesh = trimesh.load_mesh(stl)
    if not (mesh.is_volume and mesh.body_count == 1 and mesh.is_watertight
            and mesh.nondegenerate_faces().all()):
        raise ValueError("STL must be a single closed, consistently wound volume")
    if max(mesh.extents[:2]) > 220.00001 or not np.isclose(mesh.volume, volume, rtol=.005):
        raise ValueError("STL size or volume mismatch")
    print(f"{mesh.extents.round(2)} mm, shortest wall probe {thickness(mesh):.3f} mm", flush=True)
    return mesh


def check_assembly(parts, layout):
    """Use exact CAD booleans to reject overlapping volumes in posed views."""
    placed = {}
    for key, color, offset, *angle in layout:
        shape = parts[key].solids().val()
        if angle:
            shape = shape.rotate((0, 0, 0), (1, 0, 0), angle[0])
        placed[key] = shape.translate(offset)
    for a, b in combinations(placed, 2):
        overlap = placed[a].intersect(placed[b]).Volume()
        if overlap > 1e-5:
            raise ValueError(f"{a} and {b} overlap by {overlap:.3f} mm³")


def unit(v):
    return np.asarray(v) / np.linalg.norm(v, axis=-1, keepdims=True)


def render(filename, items, eye=(.75, -1, .86)):
    """CPU ray tracer. Items are (mesh, sRGB hex, xyz, optional x rotation)."""
    objects, colors = [], []
    for mesh, color, offset, *angle in items:
        obj = mesh.copy()
        if angle:
            obj.apply_transform(trimesh.transformations.rotation_matrix(np.radians(angle[0]), [1, 0, 0]))
        obj.apply_translation(offset)
        objects.append(obj)
        colors.extend([ImageColor.getrgb(color)] * len(obj.faces))
    mesh = trimesh.util.concatenate(objects)
    scene = scene_for(mesh)
    eye = unit(eye)
    right = unit(np.cross([0, 0, 1], eye))
    up = np.cross(eye, right)
    uv = mesh.vertices @ np.array([right, up, eye]).T
    center = (uv.min(0) + uv.max(0)) / 2
    w, h = 1440, 1080
    scale = 1.16 * max(np.ptp(uv, axis=0)[:2] / (w, h))
    y, x = np.mgrid[:h, :w].reshape(2, -1)
    origins = ((center[0] + (x[:, None]-w/2)*scale)*right +
               (center[1] + (h/2-y[:, None])*scale)*up + (uv[:, 2].max()+1)*eye).astype('f')
    ray = scene.run(origins, np.tile(-eye, (len(x), 1)).astype('f'), output=1)
    ids = ray['primID']
    floor = ids < 0
    t = np.where(floor, (origins[:, 2] - mesh.bounds[0, 2])/eye[2], ray['tfar'])
    p = (origins - t[:, None] * eye).astype('f')
    n = mesh.face_normals[ids].astype('f')
    n[floor] = [0, 0, 1]
    p += n * .006
    base = np.array(colors, 'f')[ids]
    base[floor] = [237, 240, 242]
    light = unit([-.55, -.65, 1.45])
    rng = np.random.default_rng(19)
    shade = np.zeros(len(p), 'f')
    # Cosine-weighted ambient occlusion and soft shadows from an area light.
    for _ in range(9):
        direction = unit(rng.standard_normal(p.shape, dtype='f')) + n
        depth = scene.run(p, unit(direction), output=1)['tfar']
        shade += .46 * np.exp(-depth/(scale*112))
        sun = unit(light + rng.standard_normal(p.shape, dtype='f') * .32).astype('f')
        shade += .25 * (scene.run(p, sun) >= 0) * np.maximum(0, (sun*n).sum(1))
    value = .68 + .34 * np.maximum(0, n @ light) + .09 * np.maximum(0, n @ right)
    value[floor] = 1
    pixels = base * (value - shade/9)[:, None] + 8 * np.maximum(0, n @ -right)[:, None]
    im = Image.fromarray(np.clip(pixels, 0, 255).astype('uint8').reshape(h, w, 3))
    im.resize((1200, 900), Image.Resampling.LANCZOS).save(filename)
