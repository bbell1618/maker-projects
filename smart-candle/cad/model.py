"""Round dock, candle cup, inset diffuser and luminous flame. All Z-up for printing."""
import cadquery as cq
from workshop import block, disc, walls

R, HEIGHT, SIDE, SKIN, GAP = 40, 88, 3, 1.6, .35
DOCK, DEPTH, RIM = R+6, 14, 3.5
FLAME_SOCKET = 6
walls(floor=SKIN, groove=SIDE-.85, seat=RIM, register=2, dock=DOCK-R-GAP)


def turn(points):
    return cq.Workplane("XZ").polyline(points).close().revolve()


# Three turned grooves around the foot. The inside floor faces the receiver coil.
profile = [(0, 0), (R-1.5, 0), (R, 1.5)]
for z in (5, 9, 13):
    profile.extend([(R, z-1.4), (R-.85, z-.55), (R-.85, z+.55), (R, z+1.4)])
shell = turn(profile + [(R, HEIGHT-1), (R-1, HEIGHT), (R-SIDE, HEIGHT),
                        (R-SIDE, SKIN), (0, SKIN)])

# Print the cap face down. The inner annular lip locates it on the cup.
lip = R-SIDE-GAP
cap = turn([(FLAME_SOCKET, 0), (R-1, 0), (R, 1), (R, RIM), (lip, RIM),
            (lip, RIM+6), (lip-2, RIM+6), (lip-2, RIM), (FLAME_SOCKET, RIM)])
# A blind hole accepts a pair of 3 mm LEDs and their insulated leads.
neck = FLAME_SOCKET-GAP
flame = turn([(3.6, 0), (neck, 0), (neck, 7), (8, 10), (9.2, 14),
              (8.8, 17), (7, 21), (1.4, 33), (0, 33), (0, 14), (1.6, 14), (3.6, 12)])
walls(neck=neck-3.6)

# The transmitter mounts from underneath. A separate alignment ring on the
# charging surface leaves the coil pair separated only by the two skins.
base = turn([(0, 0), (DOCK-1, 0), (DOCK, 1), (DOCK, DEPTH), (DOCK-3, DEPTH),
             (DOCK-3, SKIN), (0, SKIN)])
base = base.cut(block(-6, DOCK-6, 4, 12, 10, DEPTH))
ring = turn([(R+GAP, 0), (DOCK-1, 0), (DOCK-1, 2), (DOCK-2, 3), (R+GAP, 3)])
foot = disc(0, 0, 0, DOCK, 2.4)
parts = dict(shell=shell, diffuser=cap, flame=flame, dock=base, collar=ring, foot=foot)


def layout(g):
    top = DEPTH+2.4+g
    cup = top+g*1.5
    lid = cup+HEIGHT+RIM+g
    return [("foot", "#254353", (0, 0, 0)), ("dock", "#385567", (0, 0, top), 180),
            ("collar", "#e19546", (0, 0, top+g*.4)), ("shell", "#ffe4b7", (0, 0, cup)),
            ("diffuser", "#fff5db", (0, 0, lid), 180),
            ("flame", "#ff9721", (0, 0, lid-7+g))]


views = {"iso": ((.7, -1, .64), layout(0)), "exploded": ((.7, -1, .52), layout(21))}
