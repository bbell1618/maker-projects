# Book dice box

Brandon Bell has worked on this tabletop RPG dice box. Its magnetic front cover lifts off and stands upright at the back of the open book. Drop a die into the top opening and three alternating baffles guide it toward a ramp facing the rolling tray.

![Tower seated at the back of the tray beside the storage wells](cad/iso.png)

| Part | Print | Edit | Size in mm |
| --- | --- | --- | --- |
| Lower board and tray | [STL](cad/export/tray.stl) | [STEP](cad/export/tray.step) | 196 × 208 × 29 |
| Front board and tower | [STL](cad/export/tower.stl) | [STEP](cad/export/tower.step) | 196 × 208 × 37 |
| Chamber guard | [STL](cad/export/guard.stl) | [STEP](cad/export/guard.step) | 171.3 × 183.3 × 2.6 |

## Inside the cover

![Cutaway with the guard removed to expose the baffles and exit ramp](cad/chute.png)

The chamber is 30.4 mm deep. The baffles leave 40 mm at each free end. The recessed guard keeps dice in the chamber and leaves an outlet above the foot of the ramp. A [clearance test](../tests/test_chute.py) checks a continuous path for a 25 mm sphere through the exported parts. Friction, corners and bounce still matter. Feed one die at a time, starting with an ordinary 16 mm d6. Check larger dice for clearance before bonding the guard.

The lower board has a 105 × 140 mm rolling well and seven Ø26.6 × 25 mm display wells for d4, d6, d8, d10, percentile, d12 and d20. Measure the widest span of each die. The adjacent 30 × 55 × 25 mm bay takes a miniature lying down. A thumb relief opens into the 11 × 140 × 12 mm channel for a short pencil.

## Print and assemble

1. Print in PLA or PETG at 0.20 mm layers with three or four perimeters. Lay the cover engraving and tray exterior against the bed and print the guard flat, all as exported. A 5 mm brim on the large pieces fits a 220 × 220 mm bed. Check usable area near clips and purge lines. The narrow engraved lines bridge and the baffles grow from the cover. Start with supports off.
2. Dry-fit the guard flush with the baffle tops, with its large cutout over the ramp. Allow 0.35 mm per side. Tape it temporarily, seat the tower in the 6 mm deep rear slot with the guard toward the well and test the path. Smooth seams, then bond the guard to the baffles and centre divider. Keep adhesive clear of the exit.
3. Fit **eight 6 × 2 mm disc magnets** into the Ø6.3 × 2.2 mm corner recesses using epoxy. Mark four mating pairs first. The top flips end for end around the horizontal edge when closing, so match front to back on each side. Keep the magnets flush and let the adhesive cure separately. Keep loose magnets away from children and pets.
4. Stand the lid in the rear slot, leaving 0.35 mm clearance on each face. Use on a level table. For storage, remove the tower, lay the contents below the rim and close with the engraving up.

![Closed book with recessed cover ornament and spine bands](cad/closed.png)

Adjust the fit constants in [model.py](cad/model.py) and run `make book-dice-box` from the [repository root](../). The slot width follows tower thickness. Check your dice, miniature and pencil against the pocket sizes before committing to a long print.
