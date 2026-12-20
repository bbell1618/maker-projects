# Smart candle · bill of materials

| Qty | Part | Specification |
| ---: | --- | --- |
| 1 | ESP32-WROOM-32 DevKit | Compact board up to 55 × 29 mm that accepts regulated 3.3 V at 3V3 |
| 1 pair | Qi transmitter and receiver modules with shielded coils | Matched 5 W set with foreign object and thermal protection, 5 V regulated receiver output. Transmitter assembly within Ø84 × 11 mm, receiver within Ø72 mm. Check operation through at least 3.2 mm plus adhesive |
| 1 | USB supply and lead | Regulated 5 V, 2 A for transmitter. Route the cable through the 12 mm slot |
| 1 | BQ24074 single-cell power-path board | 4.2 V termination, exposed TS and configurable input and charge currents. Choose a board with documented NTC support |
| 1 | Protected 1S LiPo pack with matched thermistor | 3.7 V nominal, 4.2 V full, around 1200 mAh, charge rating ≥250 mA, discharge ≥1 A. Allow expansion space. Suggested envelope 50 × 35 × 9 mm |
| 1 | TPS63070 buck-boost module | Fixed or preset 3.3 V, ≥1 A output across the full pack and charger SYS range |
| 1 each | Diffused 3 mm LEDs | Warm white (about 2.8 V forward) and amber (about 2.0 V), rated ≥15 mA |
| 2 | AO3400A N-channel MOSFET on breakout | Logic level, specified at 2.5 V gate drive |
| 1 each | 82 Ω and 180 Ω resistors | White and amber LED series resistors respectively, ⅛ W or higher |
| 2 | 100 Ω resistors | Series gate resistors |
| 4 | 100 kΩ resistors | Two gate pull-downs and two matched 1% divider resistors |
| 1 each | 100 nF ceramic, 100 µF low-ESR capacitor | ADC filter and local 3V3 bulk decoupling, rated ≥6.3 V |
| 1 set | Insulated wire, small perfboard, strain relief, nonconductive tape, standoffs, thin adhesive | Keep metal away from the coil gap. Use a removable insulated carrier for the pack |
| 1 each | [Six printed pieces](cad/export/) | Shell, diffuser, flame, dock, collar and foot |
