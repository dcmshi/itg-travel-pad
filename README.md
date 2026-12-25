# ITG travel pad

A travel-size four-panel dance pad (ITG / DDR) with a bolted aluminium frame and one force sensor per
arrow. No glue, no paint and no duct tape: every part can be unbolted and replaced.

![The assembled pad](images/assembled.png)

> **Status: designed, not built.** The model passes its checks, but nobody has made this pad yet.
> Build one arrow and test it before buying everything.

- **Size:** 485 mm (19.1 in) square, 37 mm high. About 7.1 kg by calculation, without cable or handle.
- **Tools:** Allen keys, a file, and a drill press for the arrow panels unless the shop drills them.
- **Electronics:** Teensy 4.0 on a breadboard and four Interlink FSR 406 sensors, running
  [teejusb's `fsr.ino`](https://github.com/teejusb/fsr). Set the thresholds with
  [pad-tuner](https://github.com/dcmshi/pad-tuner).

## How an arrow works

![Section through an arrow panel](images/section.png)

Two bolts hold each panel at its outer edge. They tighten onto a metal sleeve, not onto the plastic,
and an O-ring keeps the panel from rattling. The inner edge rests on the sensor and is free to press
down. In theory, tightening the bolts shouldn't change the sensor's resting reading. **That is the
first thing to test.**

![Exploded view](images/exploded.png)

## Parts

**Frame:** 20 x 20 mm slotted rail, 6 mm slot, 3.42 m in total. Modelled on
[Phidgets PG20](https://www.phidgets.com/?prodid=882).

| Rail | Length | Count |
|---|---|---|
| Front and back | 467 mm | 2 |
| Sides and inner rails | 427 mm | 4 |
| Cross rails | 236 mm | 2 |
| Stubs | 75.5 mm | 4 |

Phidgets cuts to ±2 mm. Lengths within each group must match, so file them to suit.

**Cut from sheet** (`cut-files/`, DXF in mm)

| Part | Material | Count |
|---|---|---|
| Centre plate | 5052 aluminium, 0.125 in, 4 holes countersunk for M5 | 1 |
| Corner plate | 5052 aluminium, 0.125 in, 3 holes countersunk for M5 | 4 |
| Base sheet | 5052 aluminium, 0.063 in | 1 |
| Centre spacer | Baltic birch, 0.354 in (9 mm) | 1 |
| Corner spacer | Baltic birch, 0.354 in (9 mm) | 3 |
| Corner spacer with USB channel | Baltic birch, 0.354 in (9 mm) | 1 |
| Arrow panel | Polycarbonate, 3/8 in, 9 mm holes, 14 mm counterbores 4.4 mm deep from the top | 4 |

[SendCutSend](https://sendcutsend.com/) lists all of these except the arrow panels: its polycarbonate
stops at 0.220 in. The counterbores are on their own layer in the DXF. Countersinks are chosen when
ordering, not drawn.

**3D printed** (`print-files/`, STL): 4 sensor blocks, 2 corner posts, 2 mirrored corner posts. PETG suggested.

**Hardware**

| Part | Count | For |
|---|---|---|
| M5 x 14 flanged button head (ISO 7380-2) | 8 | Arrow panels. **Not 16 mm: it would hit the bottom of the slot** |
| Sleeve, M5 clearance, 8 mm outside, 8 mm long | 8 | Arrow panels |
| M5 flat washer, 10 mm outside, 1 mm thick | 8 | Under the sleeves |
| O-ring AS568-011 | 8 | Arrow panels |
| M5 x 16 countersunk | 16 | Centre and corner plates |
| M5 x 10 button head | 12 | Sensor blocks and corner posts |
| M5 x 6 button head | 8 | Base sheet |
| M5 slot nut for the 6 mm slot | 44 | Everything above |
| Hidden inner bracket for the 6 mm slot | 20 | Rail joints. Check type A or B against the datasheet |

Also: 3/32 in rubber strip (20 mm wide) under the outer edge of each panel, soft foam pads at the inner
corners, a 1/8 in rubber sheet underneath, threadlocker, and a handle. The handle in the pictures is a
placeholder.

## Working on the model

Needs [uv](https://docs.astral.sh/uv/). All sizes are at the top of `cad/pad_frame.py`.

```sh
cd cad
uv run --no-project --python 3.12 --with cadquery python check_frame.py          # fit checks
uv run --no-project --python 3.12 --with cadquery python export_frame.py ../build # DXF, STL and STEP
```

`check_frame.py` tests that no two parts overlap, bolts reach their nuts without bottoming out, a
pressed panel touches only soft parts, the Teensy fits, and part sizes suit the suppliers. Copy new
DXF and STL files into `cut-files/` and `print-files/` only when it passes.

Pictures: `render_frame.py mesh DIR` (as above), `blender -b -P render_frame.py -- VIEW DIR` for
`hero`, `inside`, `exploded` and `section`, then `label_frame.py DIR ../images` (needs Pillow).

## Not settled yet

- How much force the sensor really gets, and how thick the foam and strips should be.
- Whether the slot nuts work loose in play.
- The handle, and how the USB cable is held where it leaves the pad.
- Bare plywood shows at the edges of the corner spacers: oil it, stain it or leave it.

## Where the ideas come from

No files were copied from these pads.

- [teejusb's travel pad](https://github.com/teejusb/teejusb-pad): sensors, electronics, panel sizes
- [FSR Mini Pad](https://ddrexp.nl/fsrminipad/): two outer bolts with O-rings, metal covers
- [metalTravelPad](https://github.com/Natologic/metalTravelPad): the slotted aluminium frame
- [widgetpad](https://github.com/widget-/widgetpad): short rails that support every panel at both ends
- HendoPad: flat corner plates, and a spacer that lifts the centre level with the arrows

## License

[MIT](LICENSE). It covers the CAD, cut files, print files and pictures in this repo.
