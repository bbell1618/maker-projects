# Maker projects · Brandon Bell

Five hardware projects Brandon Bell has worked on, from a phone-controlled light to a dice tower that closes like a book. Each project includes editable CadQuery geometry, printable STL files and STEP solids in millimetres.

| Preview | Project | Inside |
| :---: | :--- | :--- |
| [<img src="smart-candle/cad/iso.png" width="215" alt="Candle on its Qi dock">](smart-candle/) | [Smart candle](smart-candle/) | Two LED channels, a rechargeable cell and an ESP32 serving its own phone controls |
| [<img src="sensor-box/cad/iso.png" width="215" alt="Vented two-tone enclosure">](sensor-box/) | [Sensor box](sensor-box/) | A snap-fit MQTT node with Home Assistant discovery for four room readings |
| [<img src="keycaps/cad/iso.png" width="215" alt="Four tapered keycaps">](keycaps/) | [MX keycaps](keycaps/) | Three widths, stabilizer sockets and a raised pixel heart |
| [<img src="cookie-cutters/cad/iso.png" width="215" alt="Cat, gear and d20 cutters">](cookie-cutters/) | [Cookie cutters](cookie-cutters/) | A closed SVG outline becomes a cutting wall with a broad pressing rim |
| [<img src="book-dice-box/cad/iso.png" width="215" alt="Open dice tower and rolling tray">](book-dice-box/) | [Book dice box](book-dice-box/) | A magnetic folio with a three-baffle tower, rolling well and fitted storage |

## Build the collection

Use Python 3.12, Make and a machine with the Linux x86-64 wheels for CadQuery and Embreex. From the repository root, run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make all
```

Each `cad/model.py` defines parts and camera layouts. Change its parameters, then use the folder name as a Make target for a shorter iteration, e.g. `make keycaps`. The build writes each part to `cad/export/` and ray traces the PNG views in `cad/` on the CPU. No display or GPU is required. Use `make -j2 all` to run two targets concurrently if memory permits.

### What the build checks

- [Geometry tests](tests/test_geometry.py) exercise the rejection paths. The [exporter](workshop.py) requires one valid closed solid, positive volume and an XY footprint within 220 × 220 mm in print orientation. It reads STEP back, compares volumes and checks the STL for one watertight, consistently wound body.
- A 1.2 mm wall limit applies to design dimensions and measured STL walls. The checker subdivides every triangle to a maximum edge of 0.55 mm, then shoots an inward normal from each subtriangle centre. It checks the first opposing surface (normal dot product below −0.80), allowing 0.00003 mm for floating-point roundoff. Sub-grid defects and sharply angled features can escape these probes. Inspect the slicer preview after changing geometry.
- CAD intersections catch overlapping parts in the illustrated poses. These static checks cannot verify spring life, switch travel, wireless power transfer or dice motion. The images are CAD renders. Check fits and electrical limits on the bench.

## Firmware

Install PlatformIO Core with `python -m pip install platformio==6.1.18`, then run `make firmware`. [GitHub Actions](.github/workflows/build.yml) compiles each ESP32 project separately without flashing hardware or requiring private credentials. See the two device guides for initial setup, wiring and parts lists.

[MIT license](LICENSE)
