# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# Proprietà dell'addon, registrate come Scene.shell_lab (PointerProperty).
# I testi sono in inglese; la traduzione italiana è in shell_lab_i18n.py.
# Contesto di traduzione proprio, così le traduzioni di Blender per parole comuni
# ("Size", "Balance"...) non prendono il posto delle nostre.

import math

import bpy
from bpy.props import (BoolProperty, EnumProperty, FloatProperty,
                       FloatVectorProperty, IntProperty, StringProperty)

CTX = "ShellLab"

# parametri che decidono la forma (e il preset evidenziato)
SHAPE_PARAMS = ("W", "D", "T", "turns", "ratio", "rotation", "coiling", "upright",
                "lip_flare", "lip_length", "rib_count", "rib_height", "rib_sharpness",
                "cord_count", "cord_height", "slit", "spine_count", "spine_height",
                "spine_shape", "spine_rows", "varix_count", "varix_height")
MATERIAL_PARAMS = ("pattern", "spiral_count", "axial_count", "color_a", "color_b",
                   "balance", "softness", "wobble")


def _fmt(x):
    if isinstance(x, float):
        return "%.5g" % x
    if hasattr(x, "__len__") and not isinstance(x, str):
        return ",".join("%.4g" % c for c in x)
    return str(x)


# parametri salvati (in quest'ordine, solo i valori) dalle versioni 0.2.x e 0.3.0: servono
# a leggere il preset evidenziato dei file .blend salvati con quelle versioni
LEGACY_PARAMS = {
    23: ("W", "D", "T", "turns", "ratio", "rotation", "coiling", "upright",
         "lip_flare", "lip_length", "rib_count", "rib_height", "rib_sharpness",
         "cord_count", "cord_height",
         "pattern", "spiral_count", "axial_count", "color_a", "color_b",
         "balance", "softness", "wobble"),                          # 0.2.x
    30: SHAPE_PARAMS + MATERIAL_PARAMS,                              # 0.3.0
}


def snapshot(s):
    """Testo con i valori dei parametri (nome=valore): se cambia, il preset non è più
    evidenziato. Con i nomi, un parametro aggiunto in una versione futura non rende
    illeggibile il testo salvato (vedi snapshot_matches)."""
    return ";".join(n + "=" + _fmt(getattr(s, n)) for n in SHAPE_PARAMS + MATERIAL_PARAMS)


def default_value(s, name):
    """Valore iniziale (formattato come in snapshot) del parametro `name`."""
    p = s.bl_rna.properties[name]
    return _fmt(tuple(p.default_array) if getattr(p, "is_array", False) else p.default)


def default_snapshot(s):
    """Come snapshot(), ma con i valori iniziali dei parametri (quelli del preset Snail)."""
    return ";".join(n + "=" + default_value(s, n) for n in SHAPE_PARAMS + MATERIAL_PARAMS)


def parse_snapshot(text):
    """Dizionario nome -> valore (testo) di uno snapshot, anche nel formato delle versioni
    precedenti (solo valori, in un ordine fisso). None se il testo non si può leggere."""
    if not text:
        return None
    parts = text.split(";")
    if "=" in parts[0]:
        out = {}
        for part in parts:
            name, sep, value = part.partition("=")
            if not sep:
                return None
            out[name] = value
        return out
    names = LEGACY_PARAMS.get(len(parts))
    return dict(zip(names, parts)) if names else None


def snapshot_matches(s, text):
    """True se i valori attuali sono quelli salvati in `text`. Un parametro che manca nel
    testo (file salvato con una versione precedente) vale come se avesse il suo valore
    iniziale; un parametro sconosciuto (versione futura) viene ignorato."""
    saved = parse_snapshot(text)
    if saved is None:
        return False
    for n in SHAPE_PARAMS + MATERIAL_PARAMS:
        if _fmt(getattr(s, n)) != saved.get(n, default_value(s, n)):
            return False
    return True


def read_params(s):
    """Dizionario dei parametri per raup.generate."""
    p = {n: getattr(s, n) for n in SHAPE_PARAMS}
    p.update(segments=s.segments, ring_points=s.ring_points, size=s.size)
    return p


def _update_live(self, context):
    # ricostruisce la conchiglia attiva se "Live update" è acceso (nessun gestore globale)
    from . import live
    live.request(context)


def _update_material(self, context):
    # aggiorna il materiale della conchiglia attiva (nessun gestore globale)
    from . import materials
    materials.update_active(context, self)


class SHELLLAB_PG_settings(bpy.types.PropertyGroup):
    # --- forma (modello di Raup)
    W: FloatProperty(
        translation_context=CTX, update=_update_live, name="Whorl expansion (W)", default=2.0,
        min=1.001, max=100000.0, soft_min=1.01, soft_max=30.0, precision=3,
        description="How much the generating curve grows at each turn: low values give "
                    "tall slender spires, high values a large last whorl")
    D: FloatProperty(
        translation_context=CTX, update=_update_live, name="Distance from axis (D)", default=0.2,
        min=0.0, max=0.95, precision=3,
        description="Ratio between the inner and outer edge of the generating curve: "
                    "0 touches the axis, higher values open a wide umbilicus")
    T: FloatProperty(
        translation_context=CTX, update=_update_live, name="Translation (T)", default=1.5,
        min=0.0, max=50.0, soft_max=15.0, precision=3,
        description="How fast the whorls move down the axis: 0 gives a flat shell "
                    "(Nautilus), high values a tall tower (Turritella)")
    turns: FloatProperty(
        translation_context=CTX, update=_update_live, name="Turns", default=5.0, min=0.25, max=40.0,
        soft_max=20.0, precision=2,
        description="Number of whorls, counted back from the aperture to the apex")
    ratio: FloatProperty(
        translation_context=CTX, update=_update_live, name="Aperture shape", default=1.0,
        min=0.1, max=10.0, soft_max=6.0, precision=3,
        description="Height to width ratio of the elliptical generating curve "
                    "(1 = circle, high values = narrow slit as in Conus)")
    rotation: FloatProperty(
        translation_context=CTX, update=_update_live, name="Aperture tilt", default=0.0, subtype='ANGLE',
        min=-math.pi / 2, max=math.pi / 2,
        description="Rotation of the generating curve in its own plane")
    slit: FloatProperty(
        translation_context=CTX, update=_update_live, name="Teardrop / slit", default=0.0,
        min=0.0, max=1.0, precision=3,
        description="Shape of the generating curve: 0 = ellipse, higher values taper it "
                    "into a teardrop and then into a long narrow slit (Conus, Cypraea)")
    coiling: EnumProperty(
        translation_context=CTX, update=_update_live, name="Coiling",
        items=[('DEXTRAL', "Dextral", "Right-handed coiling, as in most shells"),
               ('SINISTRAL', "Sinistral", "Left-handed coiling (mirror image)")],
        default='DEXTRAL')
    upright: BoolProperty(
        translation_context=CTX, update=_update_live, name="Coil axis horizontal", default=False,
        description="Lay the coiling axis horizontally, so flat shells such as the "
                    "Nautilus stand upright")
    size: FloatProperty(
        translation_context=CTX, update=_update_live, name="Size", default=1.0, min=0.001, max=1000.0,
        soft_max=10.0, subtype='DISTANCE', unit='LENGTH',
        description="Largest dimension of the shell")

    # --- bocca
    lip_flare: FloatProperty(
        translation_context=CTX, update=_update_live, name="Lip flare", default=0.12, min=0.0, max=1.0,
        description="How much the aperture widens at the lip")
    lip_length: FloatProperty(
        translation_context=CTX, update=_update_live, name="Lip length", default=0.08, min=0.0, max=0.5,
        description="Length of the flared lip, as a fraction of a turn")

    # --- risoluzione
    segments: IntProperty(
        translation_context=CTX, update=_update_live, name="Segments per turn", default=64, min=8, max=512,
        soft_max=256, description="Rings of the mesh for each whorl")
    ring_points: IntProperty(
        translation_context=CTX, update=_update_live, name="Curve points", default=48, min=8, max=512,
        soft_max=192, description="Points on the generating curve (around the tube)")

    # --- spessore
    use_thickness: BoolProperty(
        translation_context=CTX, update=_update_live, name="Thickness", default=True,
        description="Add a Solidify modifier: the wall grows thicker with the shell")
    thickness: FloatProperty(
        translation_context=CTX, update=_update_live, name="Wall", default=0.012, min=0.0, max=10.0,
        soft_max=0.2, subtype='DISTANCE', unit='LENGTH', precision=4,
        description="Wall thickness at the aperture; towards the apex it becomes "
                    "proportionally thinner")
    round_lip: BoolProperty(
        translation_context=CTX, update=_update_live, name="Rounded lip", default=True,
        description="Round off the edge of the aperture with a Bevel modifier")

    # --- ornamenti
    rib_count: IntProperty(
        translation_context=CTX, update=_update_live, name="Ribs per turn", default=0, min=0, max=120,
        soft_max=60, description="Axial ribs across the whorls (0 = none)")
    rib_height: FloatProperty(
        translation_context=CTX, update=_update_live, name="Rib height", default=0.0, min=0.0, max=1.0,
        soft_max=0.4, description="Height of the ribs, as a fraction of the tube")
    rib_sharpness: FloatProperty(
        translation_context=CTX, update=_update_live, name="Rib sharpness", default=2.0, min=1.0, max=20.0,
        soft_max=10.0, description="High values give narrow, crisp ribs")
    cord_count: IntProperty(
        translation_context=CTX, update=_update_live, name="Spiral cords", default=0, min=0, max=120,
        soft_max=40, description="Cords following the spiral (0 = none)")
    cord_height: FloatProperty(
        translation_context=CTX, update=_update_live, name="Cord height", default=0.0, min=0.0, max=1.0,
        soft_max=0.3, description="Height of the spiral cords, as a fraction of the tube")

    spine_count: IntProperty(
        translation_context=CTX, update=_update_live, name="Spines per turn", default=0,
        min=0, max=120, soft_max=48,
        description="Spines or pointed ribs on each whorl (0 = none)")
    spine_height: FloatProperty(
        translation_context=CTX, update=_update_live, name="Spine height", default=0.0,
        min=0.0, max=3.0, soft_max=1.5,
        description="Length of the spines, as a fraction of the tube")
    spine_shape: FloatProperty(
        translation_context=CTX, update=_update_live, name="Spine shape", default=0.5,
        min=0.0, max=1.0,
        description="0 = rounded rib, 0.3 = sharp rib (Ammonite), 1 = long conical "
                    "spine (Murex)")
    spine_rows: IntProperty(
        translation_context=CTX, update=_update_live, name="Spine rows", default=1,
        min=1, max=8,
        description="Rows of spines on the outer side of the whorl (used when the "
                    "spines are conical)")
    varix_count: IntProperty(
        translation_context=CTX, update=_update_live, name="Varices per turn", default=0,
        min=0, max=12,
        description="Varices, taller ribs repeated at regular intervals (3 = every third "
                    "of a turn, as in Murex; 0 = none)")
    varix_height: FloatProperty(
        translation_context=CTX, update=_update_live, name="Varix height", default=0.0,
        min=0.0, max=1.0, soft_max=0.5,
        description="Height of the varices, as a fraction of the tube")

    # --- materiale
    pattern: EnumProperty(
        translation_context=CTX, name="Pattern", update=_update_material,
        items=[('SPIRAL', "Spiral bands", "Bands that follow the spiral"),
               ('AXIAL', "Axial stripes", "Stripes across the whorls, along the growth lines"),
               ('BOTH', "Blotches", "Spiral bands and axial stripes together")],
        default='SPIRAL')
    spiral_count: IntProperty(
        translation_context=CTX, name="Spiral bands", default=8, min=1, max=200,
        soft_max=60, update=_update_material,
        description="Number of color bands around the tube")
    axial_count: IntProperty(
        translation_context=CTX, name="Stripes per turn", default=12, min=1, max=200,
        soft_max=60, update=_update_material,
        description="Number of axial stripes for each whorl")
    color_a: FloatVectorProperty(
        translation_context=CTX, name="Base color", subtype='COLOR', size=3,
        min=0.0, max=1.0, default=(0.85, 0.78, 0.66), update=_update_material,
        description="Background color of the shell")
    color_b: FloatVectorProperty(
        translation_context=CTX, name="Pattern color", subtype='COLOR', size=3,
        min=0.0, max=1.0, default=(0.45, 0.22, 0.10), update=_update_material,
        description="Color of the bands and stripes")
    balance: FloatProperty(
        translation_context=CTX, name="Pattern amount", default=0.4, min=0.0, max=1.0,
        update=_update_material, description="Share of the surface covered by the pattern")
    softness: FloatProperty(
        translation_context=CTX, name="Softness", default=0.5, min=0.0, max=1.0,
        update=_update_material, description="Soft or crisp edges between the colors")
    wobble: FloatProperty(
        translation_context=CTX, name="Wobble", default=1.0, min=0.0, max=20.0,
        soft_max=10.0, update=_update_material,
        description="Irregularity of the bands, for a more natural look")

    # --- tempo reale
    live_update: BoolProperty(
        translation_context=CTX, name="Live update", default=False,
        description="Rebuild the active shell as soon as a setting changes (reduced "
                    "resolution while dragging a large shell, full resolution when you stop)")

    # --- stato
    preset_active: StringProperty(options={'HIDDEN'})
    info: StringProperty(options={'HIDDEN'})
