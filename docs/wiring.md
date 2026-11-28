# Wiring: MSP3520 display → ESP32-S3-DevKitC-1

You need **8 female–female Dupont wires**, 10–15 cm long. Every ESP32 pin used is on **one header row (J1)**, and six of them sit next to each other (GPIO 9–14).

## Connections

| Display J2 pin | Name | ESP32-S3 pin | DevKitC-1 header | Notes |
|---|---|---|---|---|
| 1 | VCC | **3V3** | J1 pin 1 (or 2) | See "Power" below |
| 2 | GND | **G** | J1 pin 22 | |
| 3 | CS | **GPIO10** | J1 pin 16 | SPI chip select (FSPICS0) |
| 4 | RESET | **GPIO14** | J1 pin 20 | |
| 5 | DC | **GPIO9** | J1 pin 15 | Data/command select |
| 6 | SDI (MOSI) | **GPIO11** | J1 pin 17 | SPI data out of the ESP32 (FSPID) |
| 7 | SCK | **GPIO12** | J1 pin 18 | SPI clock (FSPICLK) |
| 8 | LED | **GPIO8** | J1 pin 12 | Backlight: high = on, PWM dims it |
| 9 | SDO (MISO) | *not connected* | (GPIO13, J1 pin 19, if you need it) | Only needed to read data back from the display |
| 10–14 | T_CLK, T_CS, T_DIN, T_DO, T_IRQ | *not connected* | | Touch controller, not used |

Display pin 1 (VCC) has a square pad. It is at the **left-hand end** of the header seen from the front, so it's at the **right-hand end** seen from the back, where the pins stick out. The pin names are also printed on the back of the display, next to the header.

On the ESP32, the GPIO numbers are printed next to the pins. **J1** is the row that starts with `3V3 3V3 RST` and ends with `5V G`.

```
 ESP32-S3-DevKitC-1, J1 row                     MSP3520, J2 header
 ──────────────────────────                     ──────────────────
  1  3V3 ●──────────────────────────────────────● 1 VCC
 12  GPIO8 ●────────────────────────────────────● 8 LED
 15  GPIO9 ●────────────────────────────────────● 5 DC
 16  GPIO10 ●───────────────────────────────────● 3 CS
 17  GPIO11 ●───────────────────────────────────● 6 SDI (MOSI)
 18  GPIO12 ●───────────────────────────────────● 7 SCK
 19  GPIO13     (optional) ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ● 9 SDO (MISO)
 20  GPIO14 ●───────────────────────────────────● 4 RESET
 22  G ●────────────────────────────────────────● 2 GND
```

## Why these pins

- **GPIO 10, 11, 12 (and 13)** are the ESP32-S3's FSPI pins: CS, MOSI, clock (and MISO). They connect straight to the SPI hardware, which gives the fastest and cleanest clock. DC, RESET and the backlight go on the free pins next to them.
- **Avoided on purpose:**
  - **GPIO 35, 36, 37:** the N16R8 module's octal PSRAM uses them internally. They are on the header, but don't use them.
  - **GPIO 0, 3, 45, 46:** strapping pins. They decide how the chip boots, so a display pulling them the wrong way can stop it booting.
  - **GPIO 19, 20:** the native USB port.
  - **GPIO 43, 44:** the USB-to-UART port (TX/RX).
  - **GPIO 38** (board v1.1) and **GPIO 48** (v1.0): the on-board RGB LED.

## Power

- **VCC → 3V3** is the safe choice: the display's logic runs at 3.3 V. The DevKitC-1's regulator also has plenty of current to spare for the backlight, which draws roughly 50–100 mA.
- Don't use the board's **5V** pin unless you've checked on the module's LCD Wiki page or with the seller that your module takes 5 V on VCC. The ESP32's data pins are 3.3 V either way.
- **Always-on backlight:** connect LED to 3V3 instead of GPIO8 and leave GPIO8 free.

## Why MISO is left off

The display's SDO pin doesn't let go of the line when the display isn't selected. That can disturb other devices on the same SPI bus, such as the touch controller or an SD card. The firmware only writes to the display, so leave SDO unconnected. Set MISO to `-1` in the software, or to GPIO13 if you do connect it.

## Software settings

The display controller is an **ILI9488**. Over SPI it takes 18-bit colour (RGB666); the libraries handle that for you.

**TFT_eSPI** (`User_Setup.h`, or as `-D` build flags in PlatformIO):

```cpp
#define ILI9488_DRIVER
#define TFT_WIDTH  320
#define TFT_HEIGHT 480

#define TFT_MISO -1     // 13 if SDO is connected
#define TFT_MOSI 11
#define TFT_SCLK 12
#define TFT_CS   10
#define TFT_DC    9
#define TFT_RST  14
#define TFT_BL    8
#define TFT_BACKLIGHT_ON HIGH

#define SPI_FREQUENCY 27000000   // try 40000000 once it works
```

**LovyanGFX / Arduino_GFX / ESPHome:** use the same pins: SCLK 12, MOSI 11, MISO −1, CS 10, DC 9, RST 14, backlight 8, driver ILI9488.

**Orientation:** in the stand the display stands in portrait with its header at the bottom. Start with `setRotation(0)`. If the picture is upside down, use `setRotation(2)`.

## Fitting the wires in the stand

- Plug all the wires onto the display first, while it is screwed into the front part. Then plug the other ends onto the ESP32 while it lies in the back cover's cradle (see [the stand's README](../hardware/stand/README.md#assembly)).
- Lead the wires along the back of the display, not over the ESP32's USB end. The USB-C opening is on that side.
- **Before closing:** check that no plug sits crooked and none touch the screw bosses in the corners.
- **Spare wire length:** fold it into the space below the ESP32, above the display's header.

## First power-up checklist

1. **Before powering:** check VCC ↔ 3V3 and GND ↔ G once more. Swapping them is the one mistake that can damage the display.
2. **Backlight:** it stays off until the firmware sets GPIO8 high, unless you wired LED to 3V3. If the backlight is on but the screen stays white, the SPI wiring or the driver settings are wrong. Check CS, DC, SCK, MOSI and RESET.
3. **Garbled or shifted picture:** lower `SPI_FREQUENCY`, and check that the driver is set to ILI9488 (not ILI9486 / ST7796).
