# Build guide

What to send out, what to buy, what to do yourself, then the assembly step by step.

> **Nobody has built this pad yet.** The assembly order is tested in the model only.
> [Test one arrow](#5-test-one-arrow-first) before ordering everything.

## 1. Who makes what

![Every part, coloured by where it comes from](images/steps/sources.png)

| Job | Who | What |
|---|---|---|
| Metal and plywood cutting | Online cutting shop | 6 aluminium and 5 plywood parts, in one order |
| Arrow panels | Plastics shop | 4 polycarbonate panels, drilled if the shop can hold the depth |
| 3D printing | Library, print service or your own printer | 9 parts |
| Rails | Rail supplier | 12 pieces, cut to length |
| Everything else | You | Mark the rails, cut the rubber and foam, solder the sensor wires, assemble, tune |

## 2. What to send out

### Metal and plywood

Files are in `cut-files/`, drawn in mm.

| File | Material | Count | Extra |
|---|---|---|---|
| `base_sheet` | 5052 aluminium, 1.6 mm (0.063 in) | 1 | Deburr |
| `centre_plate` | 5052 aluminium, 3.2 mm (0.125 in) | 1 | Deburr, countersink all 4 holes for M5 flat heads (90°) |
| `corner_plate` | 5052 aluminium, 3.2 mm (0.125 in) | 4 | Deburr, countersink all 3 holes for M5 flat heads (90°) |
| `centre_spacer` | Baltic birch, 9 mm (0.354 in) | 1 | |
| `corner_spacer_x3` | Baltic birch, 9 mm (0.354 in) | 3 | |
| `corner_spacer_usb` | Baltic birch, 9 mm (0.354 in) | 1 | |

**In Canada, use a Canadian shop.** [uMake](https://www.umake.ca/) in Montreal lists 5052 aluminium, 9 mm Baltic birch and
countersinking, with a CA$45 minimum. Since September 8, 2026, Canada adds a 50% surtax to
[US aluminium and plywood](https://www.canada.ca/en/department-finance/programs/international-trade-finance-policy/canadas-response-us-tariffs/complete-list-us-products-subject-to-counter-tariffs.html),
personal orders included. In the US, [SendCutSend](https://sendcutsend.com/) lists all of these materials.

The countersinks aren't in the files, so put this in the order notes:

> All drawings are in mm. Please countersink every hole in the centre plate and the corner plates for M5 flat-head screws:
> 90°, about 10 mm wide at the top, on one face only. If that is too deep for a 3.2 mm plate, please tell me before cutting.
> Deburr all edges and break the sharp corners by about 0.5 mm. The holes in the plywood are 7 mm. Some sit close to the edge,
> which is fine: the wood is only squeezed. Router-bit radii in the inside corners are fine too.

- If a shop won't countersink, use a 90° countersink bit in a drill press.
- After uploading, compare the sizes with this picture. If they're wrong, the units are wrong.
- The small V notches in the base sheet's edges are on purpose. You mark the rails with them.
- Plywood may arrive with small tabs on the edges. Sand them off.

![Cut parts with their sizes](images/steps/cut-parts.png)

### Arrow panels

Send a plastics shop `arrow_panel_x4_polycarbonate_9mm.dxf` with this text:

> Four pieces of clear polycarbonate (not acrylic), 9 mm nominal, 273 x 100 mm, corners rounded to 2 mm.
> Each has two 9 mm through holes, 230 mm apart, centred 18.9 mm from one long edge.
> Around each hole, please cut a flat-bottomed pocket, 14 mm wide, from the top. It is not a through cut. It must leave
> 4 mm (± 0.3 mm) of plastic below it, with a 0.5 to 1 mm radius in the bottom corner. The pockets aren't in the drawing.
> Smooth edges with a 0.5 mm chamfer. Air or water only, no cutting oil: it cracks polycarbonate.

**Get the pocket depth confirmed in writing.** [Plastic World](https://plasticworld.ca/products/clear-polycarbonate) in Toronto
sells 9 mm polycarbonate and does CNC routing, but its online order form shows no pockets and only promises ± 1.6 mm. If a shop
can't hold the depth, order plain rectangles (cheaper) and drill them yourself (section 4).

### 3D prints

Files are in `print-files/`. PETG is a good choice. Print them as they sit in the file, without supports,
with 4 walls and about 40% infill.

| File | Count | Size | Weight if solid |
|---|---|---|---|
| `sensor_block_x4` | 4 | 162 x 44.5 x 22.2 mm | 100 g each |
| `centre_support_x1` | 1 | 98 x 104 x 19.8 mm | 44 g |
| `corner_post_x2` | 2 | 42 x 26 x 20 mm | 19 g each |
| `corner_post_mirrored_x2` | 2 | 42 x 26 x 20 mm | 19 g each |

[Toronto Public Library](https://tpl.ca/using-the-library/computer-services/digital-innovation-services/3d-printers/) prints for
CA$0.15 a gram. Most jobs are limited to two hours and a sensor block probably takes longer, so ask for the long-print
printer, and whether they have PETG.

### Rails

20 x 20 mm slotted rail with a 6 mm slot. The sizes here are for
[Phidgets PG20](https://www.phidgets.com/?prodid=882), cut to length in Calgary.

| Rail | Order this length | Space it goes into | Count |
|---|---|---|---|
| End rails (front and back) | 467 mm | | 2 |
| Side and inner rails | 425 mm | 427 mm | 4 |
| Cross rails | 231 mm | 233 mm | 2 |
| Short rails | 75 mm | 77 mm | 4 |

**The short lengths are on purpose.** Phidgets cuts to 2 mm, so a rail ordered at the exact size could be too long. A gap of up
to 2 mm at each end of a rail is fine: the base sheet holds every rail in place.

## 3. What to buy

Sellers and prices were checked on December 25, 2026. Prices are in CA$ unless marked.

**From Phidgets**

| Part | Phidgets number | Count |
|---|---|---|
| Hidden inner bracket, **type B**, with set screws | TSL4110 (pack of 8) | 20, so 3 packs |
| M5 slide-in nut ("pre-set nut") | TSL4201 | 24 |
| M5 T-nut, drops in anywhere | TSL4208 | 30, plus a few spares |

With the cut rails, that came to about US$68 (CA$98) before shipping and tax. **Order it all at once:** each order adds
handling fees and shipping.

**Screws and small parts**

| Part | Count | For | Where |
|---|---|---|---|
| M5 x 14 flanged button head (ISO 7380-2), head 2.75 mm high | 8 | Arrow panels. **Not 16 mm: it would hit the bottom of the slot** | Amazon.ca |
| M5 x 16 countersunk | 16 | Centre and corner plates | [Spool3D](https://spool3d.ca/m5-flat-head-cap-screw-din7991-stainless-steel/) (Calgary) |
| M5 x 10 button head | 12 | Sensor blocks and corner posts | [Spool3D](https://spool3d.ca/m5-iso7380-button-head-cap-screw-stainless-steel/) |
| M5 x 6 button head | 18 | Base sheet | Spool3D, same page |
| Sleeve (unthreaded spacer) for M5, 8 mm outside, 8 mm long | 8 | Arrow panels | [DigiKey.ca 1772-1024-ND](https://www.digikey.ca/en/products/result?keywords=1772-1024-ND), aluminium |
| M5 flat washer, **steel**, 10 mm outside, 1 mm thick | 8, plus a few spares | Under the sleeves | Amazon.ca |
| Handle, with 2 M5 bolts and 2 more T-nuts | 1 | Back rail, optional | Amazon.ca |

**Soft parts**

- Solid EPDM or neoprene strip with adhesive, 1/8 in (3.2 mm) thick, at least 20 mm wide, 1.2 m in total. Amazon.ca has it 1 in
  wide. Those two rubbers are safe on polycarbonate
- Soft **closed-cell** sponge rubber (EPDM or neoprene), 1/8 in (3 mm) thick, for the 8 rings that hold the panels. Amazon.ca has a
  [1 in wide strip](https://www.amazon.ca/dp/B0089FMXN0) for $17. It must be soft sponge: solid rubber or O-rings would press on the sensors
- Soft **open-cell** foam, 1/8 in (3 mm) thick, and thin double-sided tape for it. A fingertip should squash the foam to half.
  Craft foam is far too stiff
- Solid rubber sheet, **5 mm or 1/4 in thick**, at least 470 x 470 mm. Amazon.ca has
  [500 x 500 x 5 mm](https://www.amazon.ca/dp/B0DBLH2WD2) for $66. Thinner sheet lets the screw heads touch the floor

**Electronics**

- Teensy 4.0. [SparkFun](https://www.sparkfun.com/teensy-4-0-headers.html) has it with pins (US$26.80).
  [CanaKit](https://www.canakit.com/teensy.html) in BC has it without, so you'd solder two 14-pin strips on (CA$41.95)
- 5 Interlink FSR 406 sensors, one of them a spare:
  [DigiKey.ca 30-73258](https://www.digikey.ca/en/products/detail/interlink-electronics/30-73258/2476470), $14.77 each. They have two metal tabs for soldering
- Half-size breadboard, 4 resistors of 330 Ω (get some 220 and 470 Ω too), flat jumper wires, thin two-core wire, a 2 m
  micro-USB data cable, one cable tie, electrical tape, clear office tape, heat-shrink tube.
  DigiKey.ca charges $15 delivery under $100, so get the breadboard, resistors and wire there too

**Total:** about CA$900 to 1,600 with tax. The metal and plywood are the biggest unknown, because uMake only quotes after an
upload. The low end means drilling the panels yourself and printing at the library.

## 4. What to do yourself

| Job | Tools |
|---|---|
| Smooth the rail ends, so the nuts and brackets slide in | Flat file |
| Mark the rails with the base sheet (below) | Pencil or fine marker |
| Cut 4 rubber strips, 272 x 20 mm, each with two 11 mm holes 230 mm apart | Knife, hole punch |
| Punch 8 sponge rings, 12 mm wide with an 8 or 9 mm hole | Hole punches: [this set](https://www.amazon.ca/dp/B09323JR4Y) ($30) has 8, 9, 11, 12 and 14 mm |
| Cut 16 foam pads, 17 x 22 mm, and some scraps to wedge beside the nuts | Knife |
| Cut the rubber sheet to size. Trace the base sheet and its holes, then punch the holes 14 mm wide | Knife, hole punch |
| Sand the plywood tabs, then oil or stain the edges if you like: they show at the corners | Sandpaper |
| Only if the shop didn't: drill the panels. Cut the 14 mm pocket first, then the 9 mm hole. Clamp the panel on scrap wood, go slowly, no oil. Practise on an offcut | Drill press with a depth stop, 14 mm flat end mill (or a Forstner bit), 9 mm bit |
| Smooth the panel edges and round every sharp corner | Fine sandpaper |
| Wire the sensors | Soldering iron, wire cutters |
| Check the wiring | Multimeter |
| Assemble | 2.5 and 3 mm hex keys |

**Check these with calipers when they arrive.** Side and inner rails: no longer than 427 mm. Cross rails: 233 mm. Short rails: 77 mm. Panel pockets: 3.7 to 4.3 mm of
plastic left under them.

**Mark the rails with the base sheet, not a ruler.** Rails can be 2 mm off, so measuring from both ends puts the marks in the
wrong place.

1. Lay a rail along an edge of the base sheet, with the same overhang at both ends.
2. Copy the notches onto it. End rails need all 4 notches. Side and inner rails need the 2 middle ones.
3. Each mark shows where the **inner side** of the next rail goes, the side facing the middle of the pad.

## 5. Test one arrow first

It tells you whether the sensor works before you pay for the metal, plywood and other three panels. Every part goes into the
finished pad, apart from the board and blocks.

**You need:** one end rail, one cross rail, one arrow panel, one sensor block, one sensor, the Teensy with its breadboard and
one resistor, a rubber strip, 2 slide-in nuts, 6 T-nuts, 6 of the M5 x 14 bolts, 2 M5 x 10 bolts, 2 each of
sleeve, washer and sponge ring, 4 foam pads, a flat 9 mm board and two 20 mm high blocks.

1. Load [the firmware](#7-firmware-and-tuning) and wire one sensor (step 7).
2. Screw both rails to the board from below with four M5 x 14 bolts. Their centre lines are 97 mm apart.
3. Fit the sensor block, sensor, strip and panel as in steps 5, 6 and 10. Put foam on two 20 mm high blocks
   under the panel's inner corners.
4. Set the tape dot as in step 10, then check five things in the tuner:
    - **Tight bolts barely press on the sensor.** With the bolts tight and nothing on the panel, the reading stays under half of what
      a full 2-litre bottle in the middle of the arrow gives.
    - One threshold catches both that bottle and a 5 kg weight standing just inside the bolts.
    - After a hundred hard steps, the panel returns to its resting reading and never sticks.
    - The bolts are still tight.
    - There are no cracks around the bolt holes.

If one of these fails, stop and fix it before ordering the rest.

## 6. Assembly

Blue parts are new in each step. Orange parts are the new hardware.

### How the brackets work

![A bracket between two rails](images/steps/bracket.png)

1. Slide the bracket's **short leg** into the slot from the rail's end.
2. Push the next rail onto the long leg and line its inner side up with your mark. Pull it off again.
3. Snug the short leg's screw. **You can't reach it once the next rail is on.**
4. Push the next rail back on. Leave the long leg's screw loose until step 4.

The screw in every long leg faces the middle of the pad.

### Where the nuts go

The slide-in nuts can't be added once a slot is closed, so put them in early. **Wedge a scrap of soft foam in the slot on
each side of a nut**, or it slides away when you turn the frame over. If you forget one, use a T-nut there.

| Rail | Slide-in nuts in the top slot | Distance from each end, roughly |
|---|---|---|
| Inner rail | 2 | 112.5 mm |
| Side rail | 4 | 47.5 and 97.5 mm |
| End rail | 6 | 10, 68.5 and 118.5 mm |

### Step 1: middle frame

![Step 1](images/steps/1-middle.png)

1. Slide 2 nuts into the top slot of each inner rail.
2. Fit 4 brackets to each inner rail at the marks: 2 facing in, 2 facing out.
3. Push the cross rails on between them. A small gap at each end is normal.

### Step 2: sides

![Step 2](images/steps/2-sides.png)

1. Slide 4 nuts into the top slot of each side rail.
2. Fit 2 brackets to each side rail, facing in.
3. Push the short rails onto the middle frame, then the side rails onto the short rails.

### Step 3: front and back

![Step 3](images/steps/3-ends.png)

1. Fit 4 brackets to each end rail, facing in.
2. Push them onto the four long rails. Their nuts go in later.
3. Snug all 20 long-leg screws from the side, so the frame holds together when you turn it over.

### Step 4: base sheet

![Step 4](images/steps/4-base.png)

The base sheet is cut accurately, so it squares the frame for you.

1. Turn the frame upside down and loosen the 20 bracket screws again.
2. Drop the 18 T-nuts into the slots: 2 in each of the six longest rails, 1 in the middle of each cross rail and short rail.
3. Lay the sheet on top. If its holes miss the rails, turn it a quarter turn.
4. Look through each hole and nudge the nut with a hex key until its thread is centred.
5. Start all 18 screws. Centre each rail between its neighbours, then tighten them. Each nut turns and grips. Pull on a screw
   to check.
6. Now tighten the 20 bracket screws from the side.

### Step 5: printed parts

![Step 5](images/steps/5-prints.png)

1. Turn the frame the right way up.
2. Slide 6 nuts into each end rail, 3 from each end, with foam scraps beside them.
3. Bolt a sensor block to the middle of each arrow bay, on the inner side. Its two arms hold up the panel's inner edge.
4. Bolt the corner posts in. The plain ones go back right and front left, the mirrored ones back left and front right.

### Step 6: rubber, foam and sensors

![Step 6](images/steps/6-soft.png)

1. Stick a rubber strip on each outer rail, with its holes over the panel nuts.
2. Stick on the 16 foam pads with double-sided tape: 1 on each arm of the sensor blocks, and 8 on the rails under the panels'
   inner corners, 6 mm outside each crossing.
3. Stick a sensor flat on each block, with its tail pointing to the middle. Don't fold or crease the tail.
4. Put a round dot of electrical tape on each sensor, up to 25 mm wide. Start with four layers. You'll adjust it in step 10.
   Finish with one layer of clear office tape: soft PVC shouldn't touch polycarbonate for years.
5. Put electrical tape on the rail under each tail.

### Step 7: wiring

![Step 7](images/steps/7-electronics.png)

![Wiring diagram](images/steps/wiring.svg)

1. Set the centre support on the base sheet and stick the breadboard down inside it. **Leave the breadboard's foam backing on:
   the base is bare metal.** The four posts stop the centre from bending onto the electronics.
2. Solder a thin wire to each sensor's two metal tabs. Touch each tab for a second or two only: heat melts the plastic tail.
   Slide heat-shrink over each joint. The joints hang below the rails, inside the middle frame.
3. Wire each sensor as in the diagram. **Use 3.3 V, never 5 V:** the Teensy 4.0's pins can't take it.
4. Keep everything below the top of the rails, and wrap any bare metal in electrical tape.
5. Lay the USB cable to the back right corner. Put a tight cable tie on it inside the corner bay, so a tug
   can't reach the Teensy.
6. Check with a multimeter that the frame isn't connected to 3.3 V or to GND.
7. Plug it in and check that all four sensors react **before closing the pad**. Tug the cable ten times: it should stay connected.

### Step 8: spacers

![Step 8](images/steps/8-spacers.png)

1. Lay the centre spacer with its diagonal slot toward the back right, over the USB cable. Its small window goes over the USB plug.
2. Check that each sensor tail lies in its slot and nothing is pinched.
3. Lay the corner spacers. The one with the USB channel goes back right, rounded corner outward.

### Step 9: plates

![Step 9](images/steps/9-plates.png)

1. Lay the centre and corner plates on their spacers, countersinks up.
2. Line up each nut under its hole with a hex key.
3. Start all 16 screws, then tighten them until the heads are flush. Stop there: more only crushes the plywood.
4. If a head won't sit flush, loosen the base sheet's screws under that rail, tighten the plate, then tighten them again.

### Step 10: arrows

![Step 10](images/steps/10-arrows.png)

![One arrow bolt, cut in half](images/steps/stack.png)

1. Peel the film off the panels.
2. Drop a washer into each hole in the strip and stand a sleeve on it.
3. Lower the panel over the sleeves, wide side of the holes up.
4. Put a sponge ring around each sleeve, then the bolt.
5. Tighten the bolt onto the sleeve to **2 N·m, never over 3**: the sleeve is aluminium. Without a torque driver, hold the hex key
   by its long arm, turn with two fingers and stop when it's snug. The panel is held but not clamped, and the head sits just
   below the surface.
6. Plug the pad in and open the tuner. **With nothing on the pad, each arrow should read just above zero**, and jump with a light
   press. If it reads zero, take that panel off and add a layer of tape to the dot. One layer too many does no harm.
7. Draw a line across each bolt head and onto the panel with a marker. After an hour of play, no line should have turned.

**Keep liquid threadlocker away from the panels and the printed parts.** It can crack plastics
([Loctite 243 datasheet](https://datasheets.tdx.henkel.com/LOCTITE-243-en_GL.pdf)). If those bolts work
loose, use bolts with a dry nylon patch instead. Threadlocker is fine on the base sheet's screws.

### Step 11: finish

![Step 11](images/steps/11-finish.png)

1. Set the pad on the rubber sheet, so the screw heads drop into its holes. It isn't glued.
2. Bolt the handle to the back rail's outer slot. **Take it off before you play:** stepping on it can tip the pad.

## 7. Firmware and tuning

1. Install the Arduino IDE and Teensyduino.
2. Download the current [`fsr.ino`](https://github.com/teejusb/fsr). Older copies can't save your settings.
3. Set the board to **Teensy 4.0** and the USB type to **Serial + Keyboard + Mouse + Joystick**, then upload.
4. Open [pad-tuner](https://github.com/dcmshi/pad-tuner), connect, set each arrow's threshold and save.
5. Map the arrows in your game. The pad shows up as a joystick.

Readings too weak? Try 470 Ω. Too sensitive? Try 220 Ω.

After the first few sessions, check every bolt you can reach, look for fine cracks around the panels' bolt holes, and check that each
arrow still reads just above zero at rest. If one has dropped to zero, its tape dot has squashed: add a layer.
