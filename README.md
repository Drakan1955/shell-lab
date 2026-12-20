# Shell Lab

Seashells for Blender, built with the Raup model: parametric, with open aperture, spines and banded material.

The shell is the surface swept by a generating curve (an ellipse or a teardrop) that rotates around the shell axis while growing. Three numbers describe the whole shape: **W** (whorl expansion), **D** (distance from the axis) and **T** (translation along the axis). Shell Lab builds a smooth mesh from them, with an open aperture and a flared lip, a wall (Solidify), ornaments and a procedural banded material.

## Features

- 8 presets: Snail, Nautilus, Turritella, Conus, Ammonite, Cypraea, Murex, Helix.
- Shape: whorl expansion (W), distance from axis (D), translation (T), turns, dextral or sinistral coiling, horizontal axis.
- Aperture: shape, *Teardrop / slit*, tilt, lip flare and length.
- Wall thickness (Solidify, without Even Thickness) and rounded lip (Bevel), with panel warnings where the wall would fold.
- Ornaments: ribs, spiral cords, spines (with shape and rows) and varices.
- Procedural material (nodes only): spiral or axial bands, blotches, base and pattern colours.
- UV map and a thickness vertex group on every shell.
- *Live update*: every change rebuilds the active shell in real time (reduced resolution on large meshes, full resolution after a pause).
- Open boundary only at the aperture, ready for Solidify or 3D printing.
- English interface with Italian translation.

## Requirements

Blender 4.2 LTS or later (also works in Blender 5.x). No external dependencies.

## Installation

- **Blender Extensions:** *Preferences → Get Extensions*, search for *Shell Lab*.
- **From a zip:** download `shell_lab_vX_Y_Z.zip` from the [Releases](../../releases) page, then *Preferences → Add-ons → Install from Disk…* and enable the addon.

The panel appears in the 3D Viewport sidebar (N), tab **Shell Lab**; shells can also be added from *Add → Mesh → Shell*.

## Documentation

User manuals (Italian and English, PDF) are in [`docs/`](docs) and attached to each release.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

By Drakan.
