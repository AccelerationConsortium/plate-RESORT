# Step pictures from the CAD

How the step pictures in `../<assembly>/pictures/` were made. Fusion runs `inv.py` and `capture.py`;
the rest run in plain Python. Set `SP` at the top of `inv.py` and `capture.py` to a work folder
first; everything is written there until `post.py` copies it into the build-document sources.

1. Open the assembly in Fusion (base, tower or top). Run `inv.py`'s `inv('<name>')` from a
   Fusion script: it lists every part occurrence with its bounding box.
2. `python spec_<name>.py`: says, per step, which occurrences are shown, which carry a callout
   (keyed by the BOM part number) and the view direction.
3. Run `capture.py`'s `capture('<name>', [ids])` in Fusion, a few steps per call (big
   assemblies hang Fusion otherwise). It hides and shows parts, fits an orthographic view,
   saves the picture and projects each callout point. Close the design without saving.
4. `python sheet.py <name>`: a contact sheet to check the pictures.
5. `python post.py <path to 02_design/build_document>`: crops each picture, moves the points into
   the crop (Fusion's view coordinates are display-scaled by 1.25 on this computer) and writes
   `img`, `w`, `h` and `callouts` into each step of `steps.json`.

Also in `capture.py`: `thumbs(name, [[pn, path], ...])` saves one picture per part for the parts
list (`post.py` crops them into `pictures/parts/`; a sub-assembly line uses that assembly's cover),
and `explode(name, ids)` shifts parts along z before capturing (`spec_explode.json`: the bearing
stack, captured in the base design). Close the design without saving afterwards: the shifts are
for the picture only. `hidej.py` hides every joint and joint origin before a save.

Ghost parts have no geometry, so their callouts point at the part they belong to (for example
the thermal protector at the motor case).

## Version 2 (2026-12-12): several views per step

- `capture2.py`: `views(name, ids)` captures each view in `spec2_<name>.json`: shown parts, callout parts,
  view direction and up vector (top-down views use up = +y), optional close-up `target` and `extent` (mm
  of model across the picture height), and `moves` (mm, per part) for exploded views. Moves are undone after
  each view; close the design without saving anyway. `thumbs()` also records each part picture's scale.
- `spec2_*.py` write the view lists; `spec2_topinbase.json` is the bearing stack, captured in the base.
- `schematics.py`: to-scale sketches (approximate sizes) for parts with no CAD model.
- `post2.py`: crops the views into `pictures/stepNNx.png`, writes `views` into steps.json and the part
  pictures with their size in mm into `pictures/parts.json`.
- `build_document.py` shows part pictures at a stated scale (1:1, 1:2, 1:4 ...), one leader per part with a
  dot on each instance, small views beside the main one, and a diagram for each built wire.
