"""Two-piece PETG case with opposed, releasable cantilever clips."""
import cadquery as cq
from workshop import block, disc, walls

W, D, H, T, R = 98, 66, 33, 2.6, 8
GAP, BEAM, REACH, HOOK = .35, 1.6, 17, 1.4
VENT, PITCH = 2.8, 5.5
walls(case=T, finger=BEAM, vent_web=PITCH-VENT, rail=2, hook=HOOK)
if HOOK <= GAP or HOOK-GAP >= T:
    raise ValueError("clip won't seat")

case = block(0, 0, 0, W, D, H, R).cut(block(T, T, T, W-2*T, D-2*T, H, R-T))
# Slots are accessible from outside to release the lid.
for x in (-1, W-T-1):
    case = case.cut(block(x, D/2-7, H-REACH-.6, T+2, 14, 5.2))
for i in range(13):
    case = case.cut(block(W/2+(i-6)*PITCH-VENT/2, -1, 10, VENT, T+2, 15))
case = case.cut(block(W/2-7, D-T-1, 4.5, 14, T+2, 8))

# Lid prints exterior down. Reflect the Y coordinates on assembly.
lid = block(0, 0, 0, W, D, T, R)
for x, y, r in [(26, D-34, 5.8), (51, D-24, 4.4)]:
    lid = lid.cut(disc(x, y, -1, r, T+2))
for i in range(5):
    lid = lid.cut(block(64+PITCH*i-VENT/2, 13, -1, VENT, 40, T+2, 1.3))
for y in (T+GAP, D-T-GAP-2):
    lid = lid.union(block(12, y, T, W-24, 2, 4))
# Trapezoidal hooks with a lead-in and a retaining shoulder.
a = T+GAP
z = T+REACH
profile = [(a, T), (a+BEAM, T), (a+BEAM, z), (a, z),
           (a-HOOK, z-1.8), (a-HOOK, z-3.4), (a, z-4)]
for sign in (1, -1):
    pts = [(x if sign == 1 else W-x, h) for x, h in profile]
    clip = cq.Workplane("XZ").polyline(pts).close().extrude(12).translate((0, D/2+6, 0))
    lid = lid.union(clip)

parts = dict(case=case, lid=lid)
body = ("case", "#216476", (0, 0, 0))
views = {"iso": ((1, -1.5, 1.38), [body, ("lid", "#ece4cc", (0, D, H+T), 180)]),
         "exploded": ((1, -1.5, 1.2), [body, ("lid", "#ece4cc", (0, D, H+T+33), 180)])}
