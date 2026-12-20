# Sensor box

Brandon Bell has worked on this ESP32 room sensor. A shared I²C bus carries temperature, humidity and light readings. A separate motion input lets the node publish a change between scheduled readings.

![Vented sensor enclosure with two optical ports](cad/iso.png)

[Bill of materials](BOM.md) · [Firmware](firmware/src/) · [Parametric enclosure](cad/model.py) · [STL and STEP files](cad/export/)

## Wire the node

![Wiring for the ESP32, SHT31, BH1750 and AM312](wiring.svg)

Bring 5 V in through the DevKit USB port. Share 3V3 and ground with all three modules. Tie SHT31 ADDR and BH1750 ADDR low. Check breakout pull-ups before adding more. With power disconnected, check continuity from GPIO21 to both SDA pads, GPIO22 to both SCL pads and GPIO27 to PIR OUT.

## Connect Home Assistant

1. Configure an MQTT broker and Home Assistant's MQTT integration with discovery enabled at `homeassistant`. Use a trusted local network. The supplied client uses plain MQTT, so use dedicated broker credentials and keep port 1883 off the public internet.
2. Copy the six `constexpr` definitions from [config.h](firmware/src/config.h) to `firmware/src/secrets.h`. Set the 2.4 GHz Wi-Fi SSID and password, broker host, port and credentials. This file is ignored by Git. An unconfigured build stays offline.
3. From this folder with [PlatformIO installed](../#firmware), run `pio run -d firmware` to compile. With a board connected use `pio run -d firmware -t upload`. Allow the PIR to stabilize.
4. Look for **Sensor Box** followed by the station MAC in Home Assistant. Inspect `maker/box_<MAC>/#` on the broker. The MAC uses uppercase hexadecimal without separators.

The node sends retained discovery records for three sensors and a binary sensor on each broker connection. The last will marks availability offline. Expect temperature (°C), relative humidity (%), light (lx) and motion (ON/OFF) every 30 seconds, plus motion changes. Numeric readings expire after 100 seconds if a sensor stops responding. A missing reading calls for checking the bus addresses and 3.3 V supply first.

## Print and assemble

![Lid lifted above case with access to the clip slots](cad/exploded.png)

Print the case floor down and the lid exterior down as exported. Use PETG at 0.20 mm layers, three perimeters and bridge cooling across the cable and release windows. Start without supports. The 1.6 mm cantilevers have 0.35 mm side clearance and flex about 1.05 mm to latch. Adjust `GAP` in [model.py](cad/model.py) and run `make sensor-box` at the repository root if necessary.

With front vents toward you, locate the PIR centre 26 mm from the left and 34 mm from the front. The light port is at (51, 24) mm. Secure the modules beneath the lid with insulated spacers. Keep the SHT31 at the right vents away from ESP32 heat. Use slack wire loops for opening. Fix the board near the rear cable port, check lens alignment, then press evenly to latch. Push the two tabs inward through the side slots to release.
