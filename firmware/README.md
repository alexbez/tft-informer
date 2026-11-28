# Firmware (ESPHome)

[ESPHome](https://esphome.io) firmware for the ESP32-S3-DevKitC-1 (N16R8) and the MSP3520 3.5" display. It connects to Home Assistant over the native ESPHome API and shows:

- **Date and time:** from Home Assistant's clock and time zone, at the top.
- **Outside:** the temperature, the weather condition (as text and a coloured icon) and the air pressure. All of these come from a Home Assistant `weather.*` entity.
- **Bedroom:** temperature, humidity and CO₂. The CO₂ value turns green below 800 ppm, yellow below 1200 ppm and red above.

The screen redraws every 15 seconds, which keeps the clock current. It also redraws as soon as a value changes in Home Assistant. A small **red dot** in the top-right corner means it is not connected to Home Assistant.

The backlight shows up in Home Assistant as a dimmable light called **TFT Informer Backlight**, so an automation can dim it at night.

Wiring: see [docs/wiring.md](../docs/wiring.md).

## Weather conditions

Home Assistant's standard weather states map to these labels and [Material Design](https://pictogrammers.com/library/mdi/) icons:

| HA state | Shown as | Icon |
|---|---|---|
| `sunny` | Sunny | weather-sunny |
| `clear-night` | Clear night | weather-night |
| `partlycloudy` | Partly cloudy | weather-partly-cloudy |
| `cloudy` | Cloudy | weather-cloudy |
| `fog` | Fog | weather-fog |
| `rainy` | Rainy | weather-rainy |
| `pouring` | Pouring | weather-pouring |
| `snowy` | Snowy | weather-snowy |
| `snowy-rainy` | Sleet | weather-snowy-rainy |
| `hail` | Hail | weather-hail |
| `lightning` | Lightning | weather-lightning |
| `lightning-rainy` | Thunderstorm | weather-lightning-rainy |
| `windy` | Windy | weather-windy |
| `windy-variant` | Windy, cloudy | weather-windy-variant |
| `exceptional` / anything else | Exceptional / No data | help-circle-outline |

## Setup

### 1. Install ESPHome

Either:
- `pipx install esphome` on your computer (the commands below assume this), or
- use the **ESPHome Device Builder** add-on in Home Assistant: create a new device there and paste in `tft-informer.yaml`.

### 2. Secrets

```bash
cd firmware
cp secrets.example.yaml secrets.yaml
```

Fill in your Wi-Fi name and password. For `api_key`, paste the output of `openssl rand -base64 32`. `secrets.yaml` is in `.gitignore`, so it never gets committed.

### 3. Your Home Assistant entities

Edit the `substitutions:` at the top of `tft-informer.yaml`:

| Setting | Default | What to put there |
|---|---|---|
| `weather_entity` | `weather.homegismeteo` | Your weather entity (Gismeteo here; Met.no is `weather.forecast_home_2`). The condition is its state; the outside temperature is its `temperature` attribute. |
| `bedroom_temp_entity` | `sensor.tz3210_ncw88jfq_ts0201_temperature` | Bedroom temperature sensor |
| `bedroom_humidity_entity` | `sensor.tz3210_ncw88jfq_ts0201_humidity` | Bedroom humidity sensor |
| `bedroom_co2_entity` | `sensor.co2_sensor_carbon_dioxide` | Bedroom CO₂ sensor (ppm) |
| `pressure_unit` | `mmHg` | Unit printed after the pressure. It must match the weather entity's `pressure_unit` attribute (hPa for most weather services). |
| `co2_ok`, `co2_high` | 800, 1200 | CO₂ colour thresholds |

To find an entity ID, go to **Settings → Devices & services → Entities**, open the entity, and look under the cog icon.

**Real outdoor sensor:** if you have one, show its temperature instead of the weather service's. In the `outside_temp` sensor, replace `entity_id: ${weather_entity}` and `attribute: temperature` with `entity_id: sensor.your_outdoor_temperature`.

### 4. First flash (USB)

Plug the board in with either USB-C port, then:

```bash
esphome run tft-informer.yaml
```

Pick the serial port when it asks. If the upload doesn't start, hold **BOOT**, press **RESET**, release BOOT and try again. Do this before the board goes into the stand, because the buttons can't be reached once it's closed.

After the first flash, later updates go over Wi-Fi: run the same command and choose the network address.

### 5. Add it to Home Assistant

Home Assistant should discover the device: go to **Settings → Devices & services**. When it asks for the encryption key, enter the `api_key` from `secrets.yaml`.

If it isn't discovered, add the **ESPHome** integration by hand with host `tft-informer.local`.

Once the device is added, the screen fills in within a few seconds.

## If the picture looks wrong

ILI9488 modules differ a little. In the `display:` block of `tft-informer.yaml`, uncomment and change:

| Symptom | Fix |
|---|---|
| Colours look like a negative | `invert_colors: true` |
| Red and blue swapped (sunny icon is blue) | `color_order: bgr` |
| Picture mirrored | `transform: {mirror_x: true, ...}`; try `mirror_x` / `mirror_y` |
| Upside down | `transform: {mirror_x: true, mirror_y: true}` |
| Garbled, noisy or shifted | `data_rate: 20MHz`, then check the wiring |
| White screen, backlight on | SPI wiring or `model:`. Check CS, DC, SCK, MOSI, RESET against the wiring guide. |

## Dim the screen at night (optional)

An example Home Assistant automation:

```yaml
automation:
  - alias: "TFT informer: dim at night"
    triggers:
      - trigger: time
        at: "22:30:00"
    actions:
      - action: light.turn_on
        target: {entity_id: light.tft_informer_backlight}
        data: {brightness_pct: 10}
  - alias: "TFT informer: bright in the morning"
    triggers:
      - trigger: time
        at: "07:00:00"
    actions:
      - action: light.turn_on
        target: {entity_id: light.tft_informer_backlight}
        data: {brightness_pct: 100}
```

## Screen layout (320 × 480, portrait)

```
┌──────────────────────────────┐
│ 14:35             Sat 28 Nov │
│ ──────────────────────────── │
│ OUTSIDE                    ● │  ● red = not connected to HA
│ ┌────────┐                   │
│ │  icon  │            -3°    │
│ │112×112 │                   │
│ └────────┘     Partly cloudy │
│                     778 mmHg │
│ ──────────────────────────── │
│ BEDROOM                      │
│ 🌡   21.4                 °C │
│ 💧   45                    % │
│ CO₂  620                 ppm │  colour: green / yellow / red
└──────────────────────────────┘
```
