# ITG travel pad (hardware)

Parametric CAD (CadQuery, mm) for a bolted aluminium dance pad. See `README.md`; parts and assembly are in `BUILD.md`.

- `cad/pad_frame.py` is the single source of sizes. Never edit the DXF or STL files by hand.
- `cad/build_steps.py` is the assembly order. The steps in `BUILD.md` must match it.
- After any change: run `check_frame.py`, `build_steps.py`, `fit_sim.py` and `load_test.py`, then `export_frame.py`, then update `cut-files/`,
  `print-files/`, the pictures, the counts in `BUILD.md`, and rebuild `build-guide.pdf` with `guide_pdf.py`. Finish with `test_hardware.py`, which compares
  the files and the guide with the model.
- Bought-part sizes come from datasheets. Say so in a comment when one is estimated.
- Nothing here has been built yet. Don't describe it as tested until it has been.
