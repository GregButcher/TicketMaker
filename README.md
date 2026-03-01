# TicketMaker

A small **portable command‑line tool** for laying out text labels as square
stickers suitable for printing. Designed for electrical panels, server racks,
or any situation where you need a grid of identical square labels with
clean, deterministic spacing.

The generator reads a simple text file (one label per line) and a JSON
configuration containing all layout parameters. It performs an automatic
wrap/fit algorithm to determine how many squares a phrase needs, then writes a
print‑ready PDF using **ReportLab**. Finally, the project can be bundled into a
single Windows executable with PyInstaller for offline use.

---

## Features

- Pure Python implementation (no HTML/CSS)
- Accurate physical dimensions (mm → points conversion)
- Word wrapping with multi‑square expansion
- Horizontal growth only, rectangles may span multiple squares
- Centered text both horizontally and vertically
- Configurable page size, margins, gaps, font, and more
- Single‑file EXE build for Windows — no Python required

## Getting Started

1. Create a Python virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Edit `config.json` if you need custom sizes, fonts, or paper format.
3. Prepare your labels in `labels.txt` (one per line, blank lines ignored).
4. Run the generator:

   ```powershell
   .\venv\Scripts\python.exe main.py labels.txt
   ```

   Optionally supply an alternate config file:

   ```powershell
   .\venv\Scripts\python.exe main.py labels.txt custom_config.json
   ```

   A PDF named `labels_YYYYMMDD_HHMM.pdf` will appear beside the label file.

## Example `config.json`

```json
{
  "paperSize": "A4",
  "squareSize_mm": 18,
  "fontName": "Helvetica",
  "fontSize_pt": 7,
  "margin_mm": 10,
  "horizontalGap_mm": 2,
  "verticalGap_mm": 2,
  "maxSquaresPerRow": 12,
  "drawCutLines": true
}
```

## Sample Labels (`labels.txt`)

```
MAIN INCOMER
LIGHTING GF
SOCKETS OFFICE
HVAC UNIT 03
SPARE
UPS SUPPLY ROOM 2
EMERGENCY LIGHTS
FIRE ALARM SYSTEM
BACKUP GENERATOR
DATA CENTER RACK A
NETWORK CABINET 1
RESERVED
```

## Building the Standalone EXE

Run the provided batch script:

```powershell
build_exe.bat
```

This installs dependencies and uses PyInstaller to produce
`dist\sticker-generator.exe`. Copy the EXE to any Windows machine and run it
without requiring Python.

## Troubleshooting

- **Text overflows a square:** increase `fontSize_pt` or allow more squares by
  raising `maxSquaresPerRow`.
- **Font not found:** fallback to Helvetica automatically; ensure the name is
  correct in config.
- **Configuration errors:** invalid values (negative sizes, unknown paper) will
  be reported at startup.

---

Feel free to extend the project with additional features such as CSV input,
PNG preview generation, or a simple GUI wrapper. The core layout engine is
isolated in `layout.py` for easy reuse.
