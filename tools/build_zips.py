"""Builds the two release zips of Shell Lab from the package folder.

  python tools/build_zips.py [output folder]

- shell_lab_vX_Y_Z.zip            classic zip (folder + bl_info), for Edit > Preferences
                                         > Add-ons > Install from Disk
- shell_lab_vX_Y_Z-extension.zip  Blender Extensions zip (files at the root + manifest,
                                         without bl_info)
The version is read from the manifest in tools/.
"""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "shell_lab"
MANIFEST = ROOT / "tools" / "blender_manifest.toml"


def version():
    m = re.search(r'^version\s*=\s*"(\d+)\.(\d+)\.(\d+)"', MANIFEST.read_text(), re.M)
    return "_".join(m.groups())


def sources():
    return sorted(p for p in PKG.glob("*.py"))


def without_bl_info(text):
    """Removes the bl_info dictionary (Blender Extensions use the manifest instead)."""
    i = text.index("bl_info = {")
    j = text.index("\n}\n", i) + 3
    return text[:i].rstrip("\n") + "\n\n" + text[j:].lstrip("\n")


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist"
    out.mkdir(parents=True, exist_ok=True)
    v = version()
    classic = out / f"shell_lab_v{v}.zip"
    ext = out / f"shell_lab_v{v}-extension.zip"
    with zipfile.ZipFile(classic, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sources():
            z.write(p, f"shell_lab/{p.name}")
    with zipfile.ZipFile(ext, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sources():
            data = p.read_text(encoding="utf-8")
            if p.name == "__init__.py":
                data = without_bl_info(data)
            z.writestr(p.name, data)
        z.write(MANIFEST, "blender_manifest.toml")
        z.write(ROOT / "LICENSE", "LICENSE.txt")
    print(classic)
    print(ext)


if __name__ == "__main__":
    main()
