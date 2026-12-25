# ITG travel pad (hardware)

Parametric CAD (CadQuery, mm) for a bolted aluminium dance pad. See `README.md`.

- `cad/pad_frame.py` is the single source of sizes. Never edit the DXF or STL files by hand.
- After any change: run `check_frame.py`, then `export_frame.py`, then update `cut-files/`,
  `print-files/`, the pictures and the counts in `README.md`.
- Bought-part sizes come from datasheets. Say so in a comment when one is estimated.
- Nothing here has been built yet. Don't describe it as tested until it has been.
