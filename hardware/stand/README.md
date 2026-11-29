# Desk stand for the 3.5" TFT informer

A 3D-printed desk stand for the MSP3520 3.5" SPI TFT (320×480, ILI9488), standing **upright (portrait)** and leaning back **20°**. The ESP32-S3-DevKitC-1 (N16R8) sits inside, behind the screen, and the USB-C cable plugs into the right-hand side.

![assembly](out/preview_assembly.png)

On the desk it is **74 mm wide, 81 mm deep and 115 mm tall**. The visible screen area runs from 34 to 103 mm above the desk.

The box behind the screen is 41.6 mm deep. That depth is set by the wiring: the boards are connected with Dupont jumper wires plugged onto their pre-soldered pins.

## Files

| File | What it is |
|---|---|
| `stand.py` | The design: a FreeCAD script with every dimension as a named parameter at the top |
| `render.py` | Draws the preview pictures (copied from the remote-case project) |
| `out/stand_front.stl` | **Front part**: screen bezel and box walls, with the wedge foot that sets the 20° angle. The display screws onto four standoffs inside it. |
| `out/stand_back.stl` | **Back cover**: a flat plate with a locating rim, vent slots, and a cradle that holds the ESP32 board |
| `out/*.step` | The same parts as STEP files, in print orientation |
| `out/stand_assembly.step` | Everything assembled on the desk, including simple board models, for viewing in CAD |
| `out/preview_*.png` | Preview pictures |

## Building the STL files

```bash
cd hardware/stand
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd stand.py
```

It takes a few seconds and prints these checks. Every line must say `OK`, and the last line must be `ALL CHECKS OK`:

- **Parts:** each part is valid and is one closed solid.
- **Interference:** every pair of parts, board models, Dupont plugs, the USB-C cable plug and an SD card is checked for overlap.
- **Gaps:** room for the wire bends, how firmly the ESP32 is held (ribs, pads, snap hooks reaching over the board, module stops), and the gap between the glass and the front.
- **Display drops in:** nothing in the front part sticks into the display's outline, so the display goes straight in through the open back, glass first.
- **Screwdriver access:** a free 7 mm column behind each display screw, so the screws can be put in and tightened after the display is in the front part.
- **Stability:** the centre of mass must sit well inside the foot.
- **Overhangs:** each part is checked in its print orientation for anything steeper than 45°, plus bridge lengths.

To render the preview pictures too (takes a minute or two):

```bash
PREVIEW=1 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd stand.py
```

## Printing (Bambu Lab, 0.4 mm nozzle, PLA or PETG)

**No supports are needed.**

| Part | Orientation | Notes |
|---|---|---|
| Front part | **front face down** (that's how the STL is oriented) | About 50 mm tall. The only bridge is the 27 mm roof of the SD-card slot. The four screw pillars on the side walls end in 45° tapers. The USB-C opening is a notch at the open edge of the wall, so it has no roof. A textured PEI plate gives the front a nice finish. |
| Back cover | **outside down** (as in the STL) | Flat plate. The rim, pads, fences and snap hooks grow straight up, The four screw holes have flat round recesses (Ø6.5 mm, 1 mm deep) for the screw heads. A 0.2 mm skin closes each screw hole at the bottom of its recess, so the recess roof prints as a clean bridge without supports. The screw pokes through the skin, or open it with a 3 mm drill or a hobby knife. If you'd rather print open holes with supports, set `cbore_skin=0` and turn on supports (on the build plate only). The hooks' 0.8 mm lips overhang 0.9 mm, which prints fine without support. PETG makes the hooks more forgiving than PLA. |

Use 0.2 mm layers, 3 walls (4 makes the screw pillars even stronger) and 15–20 % infill. The foot is a solid wedge in the model, so the slicer fills it with infill. A bit more infill (25 %) makes the stand heavier and steadier.

## Parts needed

| Qty | Part | For |
|---|---|---|
| 4 | **M3×6** pan-head screws (M2.5×6 also fits) | Display to the standoffs. They thread into printed 2.5 mm pilot holes. |
| 4 | **M3×12 pan-head** (or cheese/cap-head) screws, head up to Ø6 mm | Back cover. The heads sit in 1 mm recesses. The screws thread into printed 2.6 mm pilot holes and bite 11 mm. |
| ~9 | Dupont female-female jumper wires, 10–15 cm | Display to ESP32. Only the display pins you use are needed. The touch pins are not. |
| 4 | small adhesive rubber feet (optional) | Underside of the foot |

Self-tapping or ordinary machine screws both work in PLA or PETG. Don't overtighten.

## Assembly

1. **Display:** lay the front part face down. Peel off the screen protector film first. Lower the display straight in, glass first, past the four screw pillars beside it. The **14-pin header (J2) goes at the foot end**, and the SD-card socket towards the slot in the left wall. Screw the display to the four standoffs with the M3×6 screws. They are in the corners, and nothing in the box is in the way of the screwdriver.
2. **Display wires:** plug the Dupont wires onto the display's header pins, which point towards you. Which pin goes where is in [the wiring guide](../../docs/wiring.md).
3. **ESP32:** lay the board **components down** in the back cover's cradle, with the **USB-C end at the gap in the cover's rim**. Press the module end down until it clicks under the two snap hooks. The board is then held without the front part:
   - **Up and down:** the WROOM module rests on the large pad and the USB-C ports on the two small pads. The snap hooks hold the module end down. When the stand is closed, the front part's ribs also press both ends down.
   - **Sideways:** two fences along the long edges rise 1.5 mm above the board.
   - **Lengthwise:** the snap hooks stop the board sliding towards the module end, for example when you plug in a cable. Two small stops beside the module's inner end stop it sliding towards the USB end when you unplug.
   - **To take it out:** push the two hooks outwards and lift the module end.
4. **ESP32 wires:** plug the other wire ends onto the ESP32's pins, which now point up. Bend the wires over sideways. There is 5 mm between the plug ends and the back of the display.
5. **Close:** lower the cover onto the front part so its rim drops inside the walls. The USB-C ports line up with the opening in the right-hand wall. Two ribs inside the front part press the ESP32's ends down into the cradle, so the board can't move. Screw on the cover with the four M3×12 countersunk screws.

**What you can reach from outside:**

- **USB-C:** both ports of the DevKitC-1 are reachable through the opening in the right side.
- **SD card:** there is a slot in the left side. See the caveat under "Still to check".
- **BOOT/RESET:** the ESP32's buttons face the back cover and can't be reached. The S3's native USB normally flashes without them.

## Where the dimensions come from

**Display:** LCD Wiki's drawing [MSP3520_Size.pdf](https://www.lcdwiki.com/res/MSP3520/MSP3520_Size.pdf).

- PCB 56.34 × 98.00 × 1.6 mm.
- Mounting holes **Ø3.2 mm** at 49.5 × 92.0 mm centre-to-centre, 3.42 / 3.00 mm from the edges. The Ø4.7 circle on the drawing is the pad around the hole.
- Glass stack in front of the PCB is 4.2 mm: touch panel 1.2 + LCD 2.5 + tape 0.5.
- Active area 48.96 × 73.44 mm, 3.69 / 9.95 mm from the PCB corner. The window is the active area plus 0.6 mm on each side.
- Parts on the back are at most 3.0 mm tall.
- The 14-pin header (J2) is 2.0 mm from the bottom edge, with pin 1 at 11.66 mm. Its pins point backwards and end 8.38 mm behind the PCB.

**ESP32-S3-DevKitC-1:** Espressif's PCB drawing gives 62.74 × 25.40 mm. The rest are typical values (see below).

## Still to check on your parts

These values are not on any drawing. Measure them and change the parameter at the top of `stand.py` if needed:

| Parameter | Value used | What it is |
|---|---|---|
| `esp_l`, `esp_w` | 62.74 × 25.4 | ESP32 PCB size. The ESP32 sits centred across the box. |
| `esp_rows`, `esp_pin0` | 22.86, 3.0 | Distance between the pin rows, and the first pin's distance from the USB end |
| `esp_usb_v`, `esp_usb_over` | ±6.0, 0.5 | Positions of the two USB-C ports across the board, and how far they stick out past the PCB edge |
| `esp_mod` | 18 × 25.5 × 3.1 | WROOM-1 module size. It sits at the end opposite the USB ports. |
| `stop_v`, `stop_up` | 8.5–9.9 mm from the centre line, 1.0 mm | Where the module stops sit, and how far they reach up along the module's inner end. Check that no part on your board sits there, 1–2 mm from the module. If one does, move `stop_v` or set `stop_l` smaller. |
| `lcd_sd`, `lcd_sd_card_y`, `sd_slot` | full-size SD, centre 32.15 mm from the top | The drawing only dimensions the socket's 32.15 mm; I took the rest from the drawing's scale. If a card doesn't line up with the slot, adjust these or set `sd_slot=False`. |
| `plug_l`, `wire_room` | 14, 5 | Dupont housing length, and the room for the wire bends at the plug ends |

## Main parameters

| Parameter | Default | Meaning |
|---|---|---|
| `tilt` | 20° | How far the screen leans back. The foot wedge follows from it. |
| `foot_extra` | 8 mm | How far the foot reaches behind the back cover. Longer is steadier. The check wants the centre of mass at least 8 mm inside the foot; it is 16 mm now. |
| `esp_y` | 30 mm | Height of the ESP32 inside the box, measured from the bottom edge of the display PCB |
| `usb_side` | +1 | +1 puts the USB-C opening on the right side (seen from the front), −1 on the left. If you change it, also check the SD slot: it is always in the left wall. |
| `boss_d` | 6.4 mm | Thickness of the back cover's screw pillars. They stand in the strip between the display's edge and the side wall, so they never block the display. Each is joined to the wall along its whole length. This strip sets the box width: 69 mm inside. |
| `boss_clear` | 0.3 mm | Gap between a pillar and the display's edge |
| `boss_top` | −25 mm | Where the pillars end. They are 14.6 mm long, from the back cover towards the screen. |
| `boss_y` | 11.5 mm | Pillar distance from the top and bottom walls |
| `fit` | 0.3 mm | Clearance around boards |
| `wall`, `face`, `floor` | 2.0, 2.0, 2.0 mm | Wall, front face and back plate thicknesses |
| `cbore_d`, `cbore_h` | 6.5, 1.0 mm | Recess for the cover screw heads: diameter and depth |
| `cbore_skin` | 0.2 mm | Sacrificial skin over each cover screw hole. 0 = open hole (print with supports). |
| `glass_gap` | 0.3 mm | Gap between the glass and the inside of the front face |
| `win_margin` | 0.6 mm | Extra window size around the active area |
| `vents` | 5 | Vent slots in the back cover. Set to 0 for none. |
| `hook_lip`, `hook_t` | 0.7, 1.0 mm | How far the snap hooks reach over the ESP32's end, and how thick their arms are. A thinner arm or a smaller lip makes the hooks easier to click in. |
| `fence_above` | 1.5 mm | How far the side fences rise above the ESP32 |
