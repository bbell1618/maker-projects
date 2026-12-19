"""A magnetic folio. The front cover lifts off and stands in the rear dado."""
import cadquery as cq
from workshop import block, disc, walls

W, L = 196, 208
BASE, BACK, PAGE, BORDER = 29, 4, 2, 12
TOWER, PANEL, GAP = 37, 2.6, .35
MAG_R, MAG_D, M = 3.15, 2.2, 7
LEFT, RIGHT = BORDER, 113
DECK = TOWER-PANEL
SLOT, SEAT = 157, 6
DIE_R = 13.3
walls(cover=BACK, panel=PANEL, magnet_wall=min(M-PAGE, BORDER-M)-MAG_R,
      socket_web=L-BORDER-SLOT-TOWER-2*GAP, divider=4, baffle=3,
      dice_web=29-2*DIE_R, groove_floor=BACK-1.5)


def binding(height):
    # Overhanging boards, square spine and inset page edges.
    board = block(0, 0, 0, W, L, BACK, 3)
    pages = block(0, PAGE, BACK, W-PAGE, L-2*PAGE, height-BACK, 2)
    board = board.union(pages).union(block(0, 0, 0, 15, L, height, 2))
    for x in (M, W-M):
        for y in (M, L-M):
            board = board.cut(disc(x, y, height-MAG_D, MAG_R, MAG_D+1))
    return board


def bottom():
    base = binding(BASE)
    base = base.cut(block(0-1, SLOT, BASE-SEAT, W+2, TOWER+2*GAP, SEAT+1))
    # Main rolling well and seven individual wells. The short fourth row
    # leaves the right hand end of the miniature pocket easy to reach.
    base = base.cut(block(7, 13, BACK, 105, SLOT-17, BASE, 6))
    for i in range(7):
        x, y = 130+29*(i % 2), 23+29*(i//2)
        base = base.cut(disc(x, y, BACK, DIE_R, BASE))
    base = base.cut(block(146, 98, BACK, 30, 55, BASE, 4))
    base = base.cut(block(179, 13, BASE-12, 11, 140, 14, 4))
    # Thumb access into pencil channel from the miniature bay.
    return base.cut(block(172, 114, BASE-9, 14, 20, 10, 2))


def engraving():
    # Recessed gilt lines on the outside of the front board.
    art = block(23, 11, -1, W-34, L-22, 2.5, 5).cut(
        block(26, 14, -2, W-40, L-28, 5, 3))
    art = art.union(block(15, 4, -1, 3, L-8, 2.5, 1.4))
    for y in (22, 32, L-35, L-25):
        art = art.union(block(0, y, -1, 12, 3, 2.5))
    for r in (42, 32):
        art = art.union(disc(104, 104, -1, r, 2.5).cut(disc(104, 104, -2, r-3, 5)))
    for x, y in [(40, 28), (168, 28), (40, 180), (168, 180), (104, 104)]:
        size = 25 if x == 104 else 9
        diamond = (cq.Workplane().polygon(4, 2*size).extrude(2.5)
                   .cut(cq.Workplane().polygon(4, 2*(size-4)).extrude(3)))
        art = art.union(diamond.translate((x, y, -1)))
    return art


def front():
    top = binding(TOWER).cut(engraving())
    # Full depth chute and hollow space behind the storage side of the panel.
    top = top.cut(block(LEFT, BORDER, BACK, RIGHT-LEFT, L-2*BORDER, TOWER))
    top = top.cut(block(RIGHT+4, BORDER, BACK, W-BORDER-RIGHT-4, L-2*BORDER, TOWER))
    top = top.cut(block(LEFT, BORDER, DECK, W-2*BORDER, L-2*BORDER, PANEL+1))
    top = top.cut(block(24, L-BORDER-1, BACK, 43, BORDER+2, DECK-BACK))
    for anchor, tip, low in [(RIGHT, 52, 167), (LEFT, 73, 119), (RIGHT, 52, 71)]:
        slope = 25
        if min(abs(tip-LEFT) if anchor == RIGHT else abs(RIGHT-tip), DECK-BACK) < 28:
            raise ValueError("chute too tight")
        strip = [(anchor, low+slope), (tip, low), (tip, low+3.5), (anchor, low+slope+3.5)]
        top = top.union(cq.Workplane().polyline(strip).close().extrude(DECK-BACK)
                        .translate((0, 0, BACK)))
    # Wedge faces the catch well when the assembly rotates +90 degrees.
    wedge = (cq.Workplane("YZ").polyline([(BORDER, BACK), (40, BACK),
                                         (BORDER+2, TOWER), (BORDER, TOWER)])
             .close().extrude(RIGHT-LEFT).translate((LEFT, 0, 0)))
    return top.union(wedge)


def guard():
    panel = block(LEFT+GAP, BORDER+GAP, 0, W-2*(BORDER+GAP), L-2*(BORDER+GAP), PANEL)
    return panel.cut(block(LEFT, BORDER, -1, RIGHT-LEFT+GAP, 38, PANEL+2))


parts = {"tray": bottom(), "tower": front(), "guard": guard()}
red, gold, teal = "#aa4940", "#edb75b", "#23666b"
tray = ("tray", teal, (0, 0, 0))
pos = SLOT+GAP+TOWER
upright = ("tower", red, (0, pos, BASE-SEAT), 90)
views = {
    "iso": ((.63, -1, .93), [tray, upright, ("guard", gold, (0, pos-DECK, BASE-SEAT), 90)]),
    "chute": ((-.38, -1, .83), [tray, upright]),
    "closed": ((-.65, -1, 1.1), [tray, ("tower", red, (0, L, BASE+TOWER), 180),
                                  ("guard", gold, (0, L, BASE+PANEL), 180)]),
}
