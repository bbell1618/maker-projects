# MX keycaps

Brandon Bell has worked on this set of flat-top Cherry MX compatible caps. The flanks taper toward a common top height, so adjacent keys can share a row. A raised pixel heart distinguishes the novelty key by touch.

![The four cap profiles](cad/iso.png)

| Cap | STL | STEP | Socket positions along X |
| --- | --- | --- | --- |
| 1u | [Print](cad/export/1u.stl) | [Edit](cad/export/1u.step) | Centre |
| 1.25u | [Print](cad/export/1_25u.stl) | [Edit](cad/export/1_25u.step) | Centre |
| 2u | [Print](cad/export/2u.stl) | [Edit](cad/export/2u.step) | Centre and ±11.9 mm for stabilizers |
| Heart · 1u | [Print](cad/export/heart.stl) | [Edit](cad/export/heart.step) | Centre |

![Undersides showing the cross sockets](cad/sockets.png)

## Tune the fit

In [model.py](cad/model.py), width is pitch × units minus a 1.15 mm gap. Pitch is 19.05 mm. The nominal socket cross spans 4.05 mm with 1.22 mm arms. `STEM_TOLERANCE` adds 0.10 mm **in total** to both dimensions, for 4.15 × 1.32 mm slots. The socket is 4.6 mm deep. Change clearance in 0.05 mm increments and run `make keycaps` at the [repository root](../).

Print the 1u first. Check insertion by hand on a loose switch, full travel past the 7 mm boss and return without rubbing. Stop if the stem binds. A thick boss can foul some switch housings. Check stabilizer spacing before printing the 2u.

## Print

Use PLA or PETG at 0.10–0.12 mm layers with a finely tuned 0.25 or 0.4 mm nozzle. Flip the plain caps onto their flat tops for support-free sockets. For the heart, print skirt down with selective support under the roof and recessed bosses, keeping the cross holes clear. Deburr the slot entrances and compensate for elephant foot in the slicer.
