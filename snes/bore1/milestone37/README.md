# BORE 1 SNES M37

M37 adds placement feedback to the live land editor. Open the editor with **Y**
from the neighborhood atlas. Move with the D-pad, change brushes with **L/R**,
and press **A** to apply the current brush. The **Build Home** and **Build Park**
brushes highlight the 3×3 footprint in gold when it fits and red when it is
blocked. The editor reports the town lot limit, town edge, an occupied lot,
water, or a road. Pressing **A** on a clear footprint builds the selected lot.
Press **X** to visit a lot or **B**, **Y**, or **START** to return to the previous
atlas selection and view.

Construction updates the nine changed map cells. Terrain, lot and residence
data use the existing save format. M37 includes M36's menu visibility fix and
the six native songs and 30 voice clips from M35. The 4 MiB stock LoROM is the
primary cartridge. The separate 8 MiB SA-1 cartridge remains experimental.

## Build and verify

From the repository root, install Python dependencies with
`python -m pip install Pillow numpy scipy`, then run:

```sh
python tools/build_bore1_release.py --output build/bore1-release
```

For focused development:

```sh
python snes/bore1/milestone37/build_milestone37.py --out-dir build/bore1-m37
python snes/bore1/milestone37/test_milestone37.py -v
python snes/bore1/milestone37/verify_m37.py all --out-dir build/m37-model-reports
```

The focused model test executes the emitted SNES instructions on both
cartridges. Adding `--red` to the test command runs the same expectations
against M36 and reproduces the missing preview, context reset and complete
editor redraw. The inherited suites cover gameplay, geometry, the SA-1
worker, saves, audio and both atlas scales. Physical-console timing and play
remain to be tested.
