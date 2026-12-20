# SVG cookie cutters

Brandon Bell has worked on this parametric cutter generator. A broad flange gives fingers a place to press. On the d20, recessed ribs score the facets before the outer wall cuts through.

![Cat, gear and faceted d20 from the cutting side](cad/iso.png)

| Shape | Outline | Print | Edit |
| --- | --- | --- | --- |
| Cat | [SVG](cad/outlines/cat.svg) | [STL](cad/export/cat.stl) | [STEP](cad/export/cat.step) |
| Gear | [SVG](cad/outlines/gear.svg) | [STL](cad/export/gear.stl) | [STEP](cad/export/gear.step) |
| d20 | [SVG](cad/outlines/d20.svg) | [STL](cad/export/d20.stl) | [STEP](cad/export/d20.step) |

## Add an outline

1. Convert the silhouette to one simple, closed SVG path. Apply transforms and remove other paths, holes and self-intersections. The generator reads path coordinates, ignoring stroke width and document units. Curves and straight segments both work.
2. Put the file in [cad/outlines](cad/outlines/) with a unique basename. Reserve `d20.svg` for the supplied six vertices in their original order, which also locate its scoring ribs.
3. Run `make cookie-cutters` from the [repository root](../). The new STL and STEP take the SVG name. Inspect the result for narrow notches that close when offset.

[model.py](cad/model.py) scales the longest inside dimension to 78 mm, flips SVG Y and offsets outward. Adjust `SIZE`, `EDGE` (1.6 mm wall), `HEIGHT` (16 mm), `GRIP` (5 mm total rim width) and `FLANGE` (3.2 mm thick). The d20 ribs sit 2.8 mm below the edge.

## Print and use

Print flange down in PETG at 0.16–0.20 mm layers with a 0.4 mm nozzle. No supports are needed. Allow roughly ±0.3 mm for perimeter variation and leave room for twice the wall thickness across narrow gaps. Check that the slicer preserves the entire outline.

Ordinary filament and layer lines can introduce contaminants and trap residue. Use a clean food-safe barrier between print and dough or reserve the prints for craft materials. Avoid heat and dishwashers.
