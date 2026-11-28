# tft-informer

A desk "informer": a 3.5" SPI TFT (MSP3520, 320×480, ILI9488) driven by an ESP32-S3-DevKitC-1 (N16R8).

- [`firmware/`](firmware/): ESPHome firmware that shows the outside weather and the bedroom temperature, humidity and CO₂ from Home Assistant
- [`docs/wiring.md`](docs/wiring.md): how to wire the display to the ESP32-S3, plus the matching TFT_eSPI settings
- [`hardware/stand/`](hardware/stand/): the 3D-printed desk stand, with STL/STEP files, print and assembly instructions, and the screws needed

![stand](hardware/stand/out/preview_assembly.png)
