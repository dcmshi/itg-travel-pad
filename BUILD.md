# Build guide

What to send out, what to buy, what to do yourself, then the assembly step by step.

> **Nobody has built this pad yet.** The assembly order is tested in the model only.
> [Test one arrow](#5-test-one-arrow-first) before ordering everything.

## 1. Who makes what

![Every part, coloured by where it comes from](images/steps/sources.png)

| Job | Who | What |
|---|---|---|
| Metal and plywood cutting | Online cutting shop | 6 aluminium and 5 plywood parts, in one order |
| Arrow panels | Plastics shop | 4 polycarbonate panels, drilled |
| 3D printing | Library, print service or your own printer | 8 parts |
| Rails | Rail supplier | 12 pieces, cut to length |
| Everything else | You | File the rails, cut the rubber and foam, wire, assemble, tune |

## 2. What to send out

### Metal and plywood

Files are in `cut-files/`, drawn in mm. [SendCutSend](https://sendcutsend.com/) lists all of these materials.

| File | Material | Count | Extra |
|---|---|---|---|
| `base_sheet` | 5052 aluminium, 0.063 in | 1 | Deburr |
| `centre_plate` | 5052 aluminium, 0.125 in | 1 | Deburr, countersink all 4 holes for M5 flat heads (90°) |
| `corner_plate` | 5052 aluminium, 0.125 in | 4 | Deburr, countersink all 3 holes for M5 flat heads (90°) |
| `centre_spacer` | Baltic birch, 0.354 in (9 mm) | 1 | |
| `corner_spacer_x3` | Baltic birch, 0.354 in (9 mm) | 3 | |
| `corner_spacer_usb` | Baltic birch, 0.354 in (9 mm) | 1 | |

- The countersinks aren't in the files. Choose them when ordering. Either face works.
- After uploading, compare the sizes with this picture. If they're wrong, the units are wrong.
- Plywood arrives with small tabs on the edges. Sand them off.

![Cut parts with their sizes](images/steps/cut-parts.png)

### Arrow panels

SendCutSend's polycarbonate stops at 0.220 in, so these go to a plastics shop. Send
`arrow_panel_x4_polycarbonate_0.375in.dxf` with this text:

> Four pieces of clear polycarbonate (not acrylic), 3/8 in thick, 273 x 100 mm, corners rounded to 2 mm.
> Each has two 9 mm through holes, 230 mm apart, centred 18.9 mm from one long edge.
> Each hole has a flat-bottomed 14 mm counterbore from the top, leaving 5.1 mm (± 0.2 mm) of plastic below it.

The 5.1 mm matters more than the depth, because sheet thickness varies. It sets how hard the O-ring is
squeezed. If the shop only cuts to size, drill the holes yourself (section 4).

### 3D prints

Files are in `print-files/`. PETG is a good choice. Print them as they sit in the file, without supports,
with 4 walls and about 40% infill.

| File | Count | Size | Weight if solid |
|---|---|---|---|
| `sensor_block_x4` | 4 | 78 x 44.5 x 21.4 mm | 58 g each |
| `corner_post_x2` | 2 | 42 x 26 x 20 mm | 19 g each |
| `corner_post_mirrored_x2` | 2 | 42 x 26 x 20 mm | 19 g each |

The 21.4 mm height of the sensor block matters most. Measure it when it's printed.

### Rails

20 x 20 mm slotted rail with a 6 mm slot. The sizes here are for
[Phidgets PG20](https://www.phidgets.com/?prodid=882), which is sold cut to length.

| Rail | Length | Count |
|---|---|---|
| End rails (front and back) | 467 mm | 2 |
| Side and inner rails | 427 mm | 4 |
| Cross rails | 236 mm | 2 |
| Short rails | 75.5 mm | 4 |

## 3. What to buy

**From the rail supplier**

| Part | Phidgets number | Count |
|---|---|---|
| Hidden inner bracket, **type B**, with set screws | TSL4110 (pack of 8) | 20, so 3 packs |
| M5 slide-in nut ("pre-set nut") | TSL4201 | 24 |
| M5 T-nut, drops in anywhere | TSL4208 | 30, plus a few spares |

With the cut rails, that came to about US$65 before shipping in December 2026.

**Screws and small parts**

| Part | Count | For |
|---|---|---|
| M5 x 14 flanged button head (ISO 7380-2) | 8 | Arrow panels. **Not 16 mm: it would hit the bottom of the slot** |
| M5 x 16 countersunk | 16 | Centre and corner plates |
| M5 x 10 button head | 12 | Sensor blocks and corner posts |
| M5 x 6 button head | 18 | Base sheet |
| Sleeve (unthreaded spacer) for M5, 8 mm outside, 8 mm long | 8 | Arrow panels |
| M5 flat washer, 10 mm outside, 1 mm thick | 8 | Under the sleeves |
| O-ring AS568-011 | 8 | Arrow panels |
| Handle, with 2 M5 bolts and 2 more T-nuts | 1 | Back rail, optional |

**Soft parts:** adhesive-backed rubber strip 3/32 in (2.4 mm) thick, soft foam about 1/8 in (3 mm) thick, a
rubber sheet 1/8 in (3 mm) thick and at least 470 x 470 mm.

**Electronics:** Teensy 4.0 with pins, half-size breadboard, 4 Interlink FSR 406 sensors plus a spare, 4 resistors of
330 Ω (get some 220 and 470 Ω too), flat jumper wires, thin two-core wire, crimp-on connectors for the
sensor tails, micro-USB data cable, one cable tie, electrical tape.

## 4. What to do yourself

| Job | Tools |
|---|---|
| Check the rails. Rails of the same length must match. File down any that are too long; up to 2 mm short is fine | Ruler, flat file |
| Cut 4 rubber strips, 272 x 20 mm, each with two 11 mm holes 230 mm apart | Knife, hole punch |
| Cut 8 foam pads, 17 x 22 mm | Knife |
| Cut the rubber sheet. Trace the base sheet and its holes, then punch the holes 13 mm (1/2 in) wide | Knife, hole punch |
| Sand the plywood tabs, then oil or stain the edges if you like: they show at the corners | Sandpaper |
| Only if the shop didn't: drill the panels. Counterbore 14 mm first, then the 9 mm hole. Clamp the panel on scrap wood and go slowly | Drill press, 14 mm Forstner bit, 9 mm bit |
| Wire the sensors | Crimp tool, wire cutters |
| Assemble | 2.5 and 3 mm hex keys |

## 5. Test one arrow first

It costs little and every part goes into the finished pad. It answers the biggest open question: do the
bolts leave the sensor alone?

**You need:** one end rail, one cross rail, one arrow panel, one sensor block, one sensor, the Teensy with its breadboard and
one resistor, a rubber strip, 2 slide-in nuts, 6 T-nuts, 6 of the M5 x 14 bolts, 2 M5 x 10 bolts, 2 each of
sleeve, washer and O-ring, and a flat 9 mm board.

1. Load [the firmware](#7-firmware-and-tuning) and wire one sensor (step 7).
2. Screw both rails to the board from below with four M5 x 14 bolts. Their centre lines are 95.5 mm apart.
3. Fit the sensor block, sensor, strip and panel as in steps 5, 6 and 10. Put foam on two 20 mm high blocks
   under the panel's inner corners.
4. Check three things:
    - The reading at rest is the same with the bolts tight as with them out.
    - After a hundred hard steps it still returns to that reading and never sticks.
    - The bolts are still tight.

If the reading shifts, stop and fix that before ordering the rest.

## 6. Assembly

Blue parts are new in each step. Orange parts are the new hardware.

### How the brackets work

![A bracket between two rails](images/steps/bracket.png)

1. Slide the bracket's **short leg** into the slot from the rail's end.
2. Push the next rail onto the long leg and line it up with your mark. Pull it off again.
3. Snug the short leg's screw. **You can't reach it once the next rail is on.**
4. Push the next rail back on. Leave the long leg's screw loose until step 4.

The screw in every long leg faces the middle of the pad.

### Where the nuts go

The slide-in nuts can't be added once a slot is closed, so put them in early. They slide, so roughly is
fine. If you forget one, use a T-nut there.

| Rail | Slide-in nuts in the top slot | Distance from each end |
|---|---|---|
| Inner rail | 2 | 113.5 mm |
| Side rail | 4 | 48.5 and 98.5 mm |
| End rail | 6 | 10, 68.5 and 118.5 mm |

### Step 1: middle frame

![Step 1](images/steps/1-middle.png)

1. Mark both inner rails 85.5 mm from each end.
2. Slide 2 nuts into each top slot.
3. Fit 4 brackets to each inner rail at the marks: 2 facing in, 2 facing out.
4. Push the cross rails on between them.

### Step 2: sides

![Step 2](images/steps/2-sides.png)

1. Mark both side rails 85.5 mm from each end.
2. Slide 4 nuts into each top slot.
3. Fit 2 brackets to each side rail, facing in.
4. Push the short rails onto the middle frame, then the side rails onto the short rails.

### Step 3: front and back

![Step 3](images/steps/3-ends.png)

1. Mark both end rails 10 mm and 105.5 mm from each end.
2. Fit 4 brackets to each, facing in.
3. Push them onto the four long rails. Their nuts go in later.

### Step 4: base sheet

![Step 4](images/steps/4-base.png)

The base sheet is cut accurately, so it squares the frame for you.

1. Turn the frame upside down.
2. Put the 18 screws through the sheet. Start a T-nut on each, one or two turns.
3. Turn the nuts in line with the slots and lower the sheet, so they all drop in.
4. Start all 18 screws, then tighten them. Each nut turns and grips. Pull on a screw to check.
5. Now tighten the 20 long-leg bracket screws from the side.

If a hole doesn't line up, tap the rail across. If a rail is too long, file it.

### Step 5: printed parts

![Step 5](images/steps/5-prints.png)

1. Turn the frame the right way up.
2. Slide 6 nuts into each end rail, 3 from each end.
3. Bolt a sensor block to the middle of each arrow bay, on the inner side.
4. Bolt the corner posts in. The plain ones go back right and front left, the mirrored ones back left and front right.

### Step 6: rubber, foam and sensors

![Step 6](images/steps/6-soft.png)

1. Stick a rubber strip on each outer rail, with its holes over the panel nuts.
2. Stick the 8 foam pads on the rails under the panels' inner corners, 5 mm outside each crossing.
3. Stick a sensor flat on each block, with its tail pointing to the middle. Don't fold or crease the tail.
4. Put a round dot of firm tape on each sensor, up to 25 mm wide and about 0.5 mm thick. The panel presses on it.
5. Put electrical tape on the rail under each tail.

### Step 7: wiring

![Step 7](images/steps/7-electronics.png)

![Wiring diagram](images/steps/wiring.svg)

1. Stick the breadboard to the base sheet. **Leave its foam backing on: the base is bare metal.**
2. Crimp a connector onto each sensor tail. Don't solder to the tail: heat can melt the sensor.
3. Wire each sensor as in the diagram. **Use 3.3 V, never 5 V:** the Teensy 4.0's pins can't take it.
4. Keep everything below the top of the rails, and wrap any bare metal in electrical tape.
5. Lay the USB cable to the back right corner. Put a tight cable tie on it inside the corner bay, so a tug
   can't reach the Teensy.
6. Plug it in and check that all four sensors react **before closing the pad**.

### Step 8: spacers

![Step 8](images/steps/8-spacers.png)

1. Lay the centre spacer with its diagonal slot toward the back right, over the USB cable.
2. Check that each sensor tail lies in its slot and nothing is pinched.
3. Lay the corner spacers. The one with the USB channel goes back right, rounded corner outward.

### Step 9: plates

![Step 9](images/steps/9-plates.png)

1. Lay the centre and corner plates on their spacers, countersinks up.
2. Line up each nut under its hole with a hex key.
3. Start all 16 screws, then tighten them until the heads are flush. Stop there: more only crushes the plywood.

### Step 10: arrows

![Step 10](images/steps/10-arrows.png)

![One arrow bolt, cut in half](images/steps/stack.png)

1. Peel the film off the panels.
2. Drop a washer into each hole in the strip and stand a sleeve on it.
3. Lower the panel over the sleeves, wide side of the holes up.
4. Put an O-ring in each hole, then the bolt.
5. Tighten the bolt onto the sleeve. The panel should be held but not clamped, and the head sits just below
   the surface.
6. Press the inner edge. It should move slightly and spring back.

**Keep liquid threadlocker away from the panels and the printed parts.** It can crack plastics
([Loctite 243 datasheet](https://datasheets.tdx.henkel.com/LOCTITE-243-en_GL.pdf)). If those bolts work
loose, use bolts with a dry nylon patch instead. Threadlocker is fine on the base sheet's screws.

### Step 11: finish

![Step 11](images/steps/11-finish.png)

1. Set the pad on the rubber sheet, so the screw heads drop into its holes. It isn't glued.
2. Bolt the handle to the back rail's outer slot.

## 7. Firmware and tuning

1. Install the Arduino IDE and Teensyduino.
2. Download the current [`fsr.ino`](https://github.com/teejusb/fsr). Older copies can't save your settings.
3. Set the board to **Teensy 4.0** and the USB type to **Serial + Keyboard + Mouse + Joystick**, then upload.
4. Open [pad-tuner](https://github.com/dcmshi/pad-tuner), connect, set each arrow's threshold and save.
5. Map the arrows in your game. The pad shows up as a joystick.

Readings too weak? Try 470 Ω. Too sensitive? Try 220 Ω.

After the first few sessions, check every bolt you can reach.
