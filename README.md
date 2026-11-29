# tft-informer

A desk "informer": a 3.5" SPI TFT (MSP3520, 320×480, ILI9488) driven by an ESP32-S3-DevKitC-1 (N16R8).

- [`firmware/`](firmware/): ESPHome firmware that shows the outside weather and the bedroom temperature, humidity and CO₂ from Home Assistant
- [`docs/wiring.md`](docs/wiring.md): how to wire the display to the ESP32-S3, plus the matching TFT_eSPI settings
- [`hardware/stand/`](hardware/stand/): the 3D-printed desk stand, with STL/STEP files, print and assembly instructions, and the screws needed

![stand](hardware/stand/out/preview_assembly.png)

## Screws for the case

| Qty | Screw | Where | Notes |
|---|---|---|---|
| 4 | **M3×6**, pan head (M2.5×6 also fits) | Display → the four standoffs in the front part | They go through the display's Ø3.2 mm mounting holes and thread into 2.5 mm printed pilot holes. |
| 4 | **M3×12**, pan head (or cheese / cap head) | Back cover → the four pillars on the side walls | Head diameter up to 6.0 mm, e.g. ISO 7045 / DIN 7985, ISO 1207 or DIN 912. The heads sit in flat 1 mm recesses. The screws thread into 2.6 mm printed pilot holes and bite 11 mm. M3×10 and M3×12 fit. |

Self-tapping screws or ordinary machine screws both work in PLA or PETG. Don't overtighten them. Optionally, put 4 small adhesive rubber feet under the foot. More detail is in the [stand's README](hardware/stand/README.md#parts-needed).
