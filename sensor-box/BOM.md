# Sensor box · bill of materials

| Qty | Part | Selection and placement |
| ---: | --- | --- |
| 1 | ESP32-WROOM-32 DevKit, USB powered | Up to 55 × 29 mm, low-profile headers. Place flat with USB pointing toward the rear slot |
| 1 | SHT31-D I²C breakout | 3.3 V operation, address 0x44. Mount in the path between front and lid vents |
| 1 | BH1750 light breakout | 3.3 V, ADDR low for 0x23. Align the sensing die with the smaller round window |
| 1 | AM312 PIR | 3.3 V supply and active-high logic, lens under 11.6 mm diameter |
| 2 | 4.7 kΩ resistors | Fit one pull-up on each bus line only if missing from both breakouts |
| 1 each | USB power supply and cable | 5 V, 1 A or greater. Check plug moulding against the 14 × 8 mm slot |
| 1 set | Stranded hookup wire, insulating tape, nylon spacers and electronics-grade adhesive | Keep I²C leads short. Use spacers to set window height |
| 1 each | [Case and lid](cad/export/) | PETG, see [print notes](README.md#print-and-assemble) |
