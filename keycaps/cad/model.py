"""Flat-top tapered caps. X is the long axis, Z points toward the typist."""
import cadquery as cq
from workshop import block, disc, walls

PITCH, GAP, HEIGHT = 19.05, 1.15, 10
WALL, ROOF, TAPER = 1.8, 2, 1.6
STEM_TOLERANCE = .10  # total increase of each socket dimension
BOSS, RECESS, DEPTH = 3.5, .7, 4.6


def skirt(w, d, z, h):
    # A common draft angle keeps the inner and outer walls parallel.
    return (cq.Workplane().rect(w, d).workplane(offset=h)
            .rect(w-2*TAPER*h/HEIGHT, d-2*TAPER*h/HEIGHT).loft(ruled=True)
            .edges("not (>Z or <Z)").fillet(1.4).translate((0, 0, z)))


def cap(units, novelty=False):
    w, d = units*PITCH-GAP, PITCH-GAP
    span, arm = 4.05+STEM_TOLERANCE, 1.22+STEM_TOLERANCE
    walls(skirt=WALL/(1+(TAPER/HEIGHT)**2)**.5, roof=ROOF,
          hub=BOSS-(span**2+arm**2)**.5/2, ceiling=HEIGHT-DEPTH-RECESS)
    inset = WALL - TAPER/HEIGHT
    body = skirt(w, d, 0, HEIGHT).cut(skirt(w-2*inset, d-2*inset, -1, HEIGHT-ROOF+1))
    for x in ([0, -11.9, 11.9] if units == 2 else [0]):
        hub = disc(x, 0, RECESS, BOSS, HEIGHT-ROOF-RECESS+.2)
        for a, b in [(span, arm), (arm, span)]:
            hub = hub.cut(block(x-a/2, -b/2, 0, a, b, RECESS+DEPTH))
        body = body.union(hub)
    if novelty:
        # Raised pixel heart built from scan lines, 1.6 mm per pixel.
        for i, width in enumerate([1, 3, 5, 7, 7]):
            body = body.union(block(-.8*width, -4.8+i*1.6, HEIGHT, 1.6*width, 1.6, 1.4))
        for x in (-4, .8):
            body = body.union(block(x, 3.2, HEIGHT, 3.2, 1.6, 1.4))
    return body


parts = {"1u": cap(1), "1_25u": cap(1.25), "2u": cap(2), "heart": cap(1, True)}
layout = [("1u", "#62bdb4", (-24, 12, 0)), ("1_25u", "#ffbb5a", (1, 12, 0)),
          ("heart", "#fa735f", (26, 12, 0)), ("2u", "#42638e", (0, -12, 0))]
views = {"iso": ((.55, -1, 1.1), layout),
         "sockets": ((.25, -1, 1.7), [(k, c, pos, 180) for k, c, pos in layout])}
