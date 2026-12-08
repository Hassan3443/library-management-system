# DFD level 1 - generator

The drawing is not laid out automatically. Every box, store, entity and arrow
route is a hand-written millimetre coordinate on a 420 x 297 mm page, so the
result is reproducible and stays byte-identical between runs.

## Files

| file | what it does |
| --- | --- |
| `build.py` | geometry, the flow list, the checker, and the SVG writer |
| `render.py` | wraps `dfd1.svg` in a 4961 x 3508 px page for the screenshot |
| `run.sh` | runs all three steps in order |
| `dfd1.png` | the rendered drawing, A3 landscape at 300 dpi |

## Run

```sh
./run.sh
```

or by hand:

```sh
python3 build.py     # verifies the layout, writes dfd1.svg
python3 render.py    # writes render.html
google-chrome --headless --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=4961,3508 \
  --screenshot=dfd1.png file://$PWD/render.html
```

## Requirements

- Python 3 and Pillow (`pip install pillow`) - Pillow measures the text so that
  labels can be wrapped and collision-tested before rendering.
- Liberation Sans (or DejaVu Sans) installed. `build.py` resolves the font path
  itself; text metrics and rendering must use the same font.
- Chrome or Chromium on the path for the headless screenshot. On a machine with
  no desktop session it prints a page of `dbus` warnings; they are harmless and
  do not affect the PNG.

## What `build.py` checks before it writes anything

It prints one line, `flows: 47 problems: 0`, followed by a problem list if the
count is not zero. It tests:

- no two flow segments cross, including shared endpoints;
- no flow passes through a process, store or entity box it does not belong to;
- no label touches a line, another label, or a box;
- every arrowhead has a clear straight run before it (12 mm minimum).

If a coordinate changes, run it again: a non-zero problem count names the flows
involved.

## Conventions used on the drawing

- Three bands, processes numbered in reading order 1.0 to 8.0.
- One arrow per flow, named once and defined in the accompanying flow list.
- D2, D3, D4 and both external entities appear in more than one band; every
  repeat carries a small orange stroke at its top left corner.
- Store arrows attach at the store ends; where an arrow arrives at the open end,
  the open mouth runs a little past the arrow tip so the head sits inside it.
