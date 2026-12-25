# ITG travel pad

A travel-size four-panel dance pad (ITG / DDR) with a bolted aluminium frame and one force sensor per
arrow. No glue, no paint and no duct tape: every part can be unbolted and replaced.

![The assembled pad](images/assembled.png)

> **Status: designed, not built.** The model passes its checks, but nobody has made this pad yet.
> Build one arrow and test it before buying everything.

- **Size:** 485 mm (19.1 in) square, 39 mm high. About 7.8 kg by calculation, without cable or handle.
- **Tools:** Allen keys, a file, calipers, hole punches, a multimeter, a soldering iron, and a drill press for the arrow panels unless the shop drills them.
- **Electronics:** Teensy 4.0 on a breadboard and four Interlink FSR 406 sensors, running
  [teejusb's `fsr.ino`](https://github.com/teejusb/fsr). Set the thresholds with
  [pad-tuner](https://github.com/dcmshi/pad-tuner).

## How an arrow works

![Section through an arrow panel](images/section.png)

Two bolts hold each panel at its outer edge. They tighten onto a metal sleeve, not onto the plastic,
and a soft sponge ring keeps the panel from rattling. The inner edge rests on the sensor and is free to press
down. By calculation, tight bolts leave about 3 N on the sensor, against 16 N on the panel for a light press. **That is the
first thing to test.**

![Exploded view](images/exploded.png)

## Build it

**[BUILD.md](BUILD.md)** covers what to send for cutting and 3D printing, what to buy, what to do yourself, and the
assembly step by step with pictures. [build-guide.pdf](build-guide.pdf) is the same guide for printing.

- `cut-files/`: DXF files in mm for the metal, plywood and arrow panels
- `print-files/`: STL files for the 9 printed parts

## Working on the model

Needs [uv](https://docs.astral.sh/uv/). All sizes are at the top of `cad/pad_frame.py`.

```sh
cd cad
uv run --no-project --python 3.12 --with cadquery python check_frame.py          # fit checks
uv run --no-project --python 3.12 --with cadquery python build_steps.py          # assembly order
uv run --no-project --python 3.12 --with cadquery python fit_sim.py             # real-world tolerances
uv run --no-project --python 3.12 --with cadquery --with scipy python load_test.py # hard landings
uv run --no-project --python 3.12 --with cadquery --with ezdxf python test_hardware.py # files and guide
uv run --no-project --python 3.12 --with cadquery python export_frame.py ../build # DXF, STL and STEP
```

`check_frame.py` tests that no two parts overlap, bolts reach their nuts without bottoming out, a
pressed panel touches only soft parts, the electronics fit, and part sizes suit the suppliers.
`build_steps.py` holds the assembly order. It tests that every part can still reach its place in that order and
that a hex key reaches every bracket screw and has room to turn. `fit_sim.py` builds the pad thousands of times with parts as inexact
as shops deliver them. `load_test.py` bends the arrow panel and the centre under a hard landing. Copy new DXF and STL files into
`cut-files/` and `print-files/` only when these pass, then run `test_hardware.py`. It compares those files, and the counts and sizes in
BUILD.md, with the model.

Pictures: `render_frame.py mesh DIR` (as above), `blender -b -P render_frame.py -- VIEW DIR` for
`hero`, `inside`, `exploded` and `section`, then `label_frame.py DIR ../images` (needs Pillow).
Step pictures: `blender -b -P render_steps.py -- DIR VIEW ...`, then `guide_pictures.py DIR ../cut-files ../images/steps`
(needs Pillow and ezdxf). PDF: `guide_pdf.py` (needs Markdown and Chrome).

## Not settled yet

- How much force the sensor really gets. The simulation uses estimated stiffness for the soft parts.
- Whether the slot nuts work loose in play. The stronger slide-in kind is used under everything you step on.
- One hidden bracket per joint. Phidgets advises two, but the type that pairs with it is discontinued there. The base
  sheet is screwed to every rail to make up for it.
- The handle, and whether a cable tie is enough to protect the USB cable.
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
