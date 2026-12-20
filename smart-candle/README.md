# Smart candle

Brandon Bell has worked on this flameless candle with a Qi charging dock. The ESP32 serves a small phone control page over its own Wi-Fi network. Two LEDs share a diffuser but vary in brightness independently, so the colour shifts as the flame flickers.

![Assembled candle and charging dock](cad/iso.png)

[Bill of materials](BOM.md) · [Firmware](firmware/src/main.cpp) · [Phone UI](firmware/src/ui.h) · [CAD source](cad/model.py) · [STL and STEP files](cad/export/)

## Power and wiring

![Qi charging path, divided battery sense and two LED drivers](wiring.svg)

- **Dock** — Feed the transmitter from its own USB supply. Centre the coils on opposite sides of the dock and shell floors. Keep the shielding behind each coil. Only the receiver's regulated 5 V output feeds the charger's input.
- **Power path** — Connect the protected pack to BAT and its thermistor to TS as specified by the board. Set 500 mA input limit and 250 mA charge current, or lower if required by the module or cell. Run SYS through the buck-boost converter to 3V3, with 100 µF across the rail at the ESP32. Confirm 3.3 V before attaching the board. Join all grounds on the candle side.
- **Battery sense** — Connect BAT+ through 100 kΩ to GPIO34, then 100 kΩ to ground. Place 100 nF from GPIO34 to ground. Verify the reported cell voltage against a meter and calibrate `readCell()` for the actual divider.
- **Light** — Wire each channel from 3V3 through its series resistor to the LED anode. Connect the cathode to the MOSFET drain and the source to ground. Use GPIO25 for warm white and GPIO26 for amber, each via 100 Ω to its gate with a 100 kΩ gate pull-down.

Use the charger and pack protection even when firmware monitoring is active. Check polarity, thermal cutout, current limits and Qi alignment under load before closing the shell. Keep the pack insulated and away from the coils and regulator. Stop charging if any component overheats or the pack swells. Do not operate a damaged pack or leave a prototype charging unattended.

## Start the candle

1. With [PlatformIO](../#firmware) installed, run `pio run -d firmware` from this folder. For USB flashing, isolate the board from external power and the battery sense lead. Run `pio run -d firmware -t upload`.
2. Reconnect the circuitry with USB removed. On first battery boot, read the generated **Hearth** password at 115200 baud using a 3.3 V USB-UART adapter with only adapter RX to ESP32 TX0 and common ground. A USB-only boot with no valid battery reading may sleep immediately. The password persists in NVS and prints on each normal boot.
3. Join **Hearth** on the phone, stay connected without internet and open [192.168.4.1](http://192.168.4.1/). Anyone on this private network can operate the candle. Set brightness and flicker or tap the power button. Zero flicker gives a steady light.

The loop combines slow random drift, faster smoothed fluctuations and occasional gusts with a gradual recovery. The ESP32 drives two 4 kHz PWM channels with a squared brightness response. Turning off the light leaves Wi-Fi available. Eight consecutive one-second readings below 3.40 V trigger deep sleep. The device checks again every five minutes and looks for 3.65 V on a timed wake. DevKit regulators and USB bridges can still draw current during sleep.

## Print and assemble

![Exploded flame, diffuser, grooved shell, collar, transmitter housing and foot](cad/exploded.png)

Use PETG at 0.16–0.20 mm layers and three or more perimeters. Use translucent material for the flame and diffuser. Print all six pieces as exported, flat surfaces down, without supports. The shell and dock coil windows are each 1.6 mm thick. Check the 0.35 mm radial fits on the collar, diffuser lip and flame neck. Adjust `GAP` in [model.py](cad/model.py) and run `make smart-candle` from the repository root.

Mount the transmitter inside the inverted dock, strain-relieve its lead and fasten the foot with removable tape. Bond the collar concentrically on top. Secure the receiver flat in the cup, then fit the electronics above it on insulated spacers with room for airflow. Seat the LEDs in the flame's blind bore, insulate each lead and secure the neck in the diffuser with a small amount of translucent adhesive. Leave a service loop and slip the cap onto the shell.
