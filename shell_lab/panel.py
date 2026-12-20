# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# Pannello nella barra laterale (N) della vista 3D, scheda "Shell Lab".

import bpy
from bpy.app.translations import pgettext_iface as iface_

from . import builder, presets
from .operators import STATE, active_preset, check_state
from .props import CTX

# avviso delle spine accorciate (dalla 0.3.1) solo se lo sono di almeno l'1%
SPINES_NOTICE = 0.99


class SHELLLAB_PT_main(bpy.types.Panel):
    bl_label = "Shell Lab"
    bl_idname = "SHELLLAB_PT_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Shell Lab"
    bl_translation_context = CTX

    def draw(self, context):
        s = context.scene.shell_lab
        lay = self.layout
        check_state()

        box = lay.box()
        box.label(text="Presets", text_ctxt=CTX, icon='PRESET')
        grid = box.grid_flow(row_major=True, columns=3, even_columns=True, align=True)
        current = active_preset(s)
        for key, (label, _v) in presets.PRESETS.items():
            grid.operator("shell_lab.preset", text=label, text_ctxt=CTX,
                          depress=(key == current)).key = key

        box = lay.box()
        box.label(text="Shape", text_ctxt=CTX, icon='MOD_SCREW')
        col = box.column(align=True)
        col.prop(s, "W")
        col.prop(s, "D")
        col.prop(s, "T")
        col.prop(s, "turns")
        box.row().prop(s, "coiling", expand=True)
        box.prop(s, "upright")
        box.prop(s, "size")

        box = lay.box()
        box.label(text="Aperture", text_ctxt=CTX, icon='MESH_CIRCLE')
        col = box.column(align=True)
        col.prop(s, "ratio")
        col.prop(s, "slit")
        col.prop(s, "rotation")
        col = box.column(align=True)
        col.prop(s, "lip_flare")
        col.prop(s, "lip_length")

        box = lay.box()
        row = box.row()
        row.prop(s, "use_thickness")
        sub = box.column(align=True)
        sub.active = s.use_thickness
        sub.prop(s, "thickness")
        ob = context.active_object
        warn = builder.wall_warning(ob, s) if builder.is_shell(ob) else ""
        if warn == 'TUBE':
            sub.label(text="Wall too thick for this tube: the inner surface may fold",
                      text_ctxt=CTX, icon='ERROR')
        elif warn == 'FOLD':
            sub.label(text="Wall too thick for a sharp fold: thinned there",
                      text_ctxt=CTX, icon='ERROR')
        sub.prop(s, "round_lip")

        box = lay.box()
        box.label(text="Resolution", text_ctxt=CTX, icon='MESH_GRID')
        col = box.column(align=True)
        col.prop(s, "segments")
        col.prop(s, "ring_points")

        lay.prop(s, "live_update")

        col = lay.column(align=True)
        if STATE["active"]:
            col.progress(factor=STATE["x"], type='BAR',
                         text="%d%%" % round(100 * STATE["x"]))
            col.operator("shell_lab.cancel", text="Cancel", text_ctxt=CTX, icon='CANCEL')
            col.label(text="Esc in the 3D view also cancels", text_ctxt=CTX)
        else:
            col.scale_y = 1.4
            col.operator("shell_lab.generate", text="Add shell", text_ctxt=CTX,
                         icon='ADD').mode = 'NEW'
            row = lay.row()
            row.enabled = builder.is_shell(context.active_object)
            row.operator("shell_lab.generate", text="Rebuild active shell", text_ctxt=CTX,
                         icon='FILE_REFRESH').mode = 'REBUILD'
        if s.info:
            v, _, f = s.info.partition("|")
            lay.label(text=iface_("%s vertices, %s faces", CTX) % (v, f), icon='INFO')


class SHELLLAB_PT_ornaments(bpy.types.Panel):
    bl_label = "Ornaments"
    bl_idname = "SHELLLAB_PT_ornaments"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Shell Lab"
    bl_parent_id = "SHELLLAB_PT_main"
    bl_options = {'DEFAULT_CLOSED'}
    bl_translation_context = CTX

    def draw(self, context):
        s = context.scene.shell_lab
        col = self.layout.column(align=True)
        col.prop(s, "rib_count")
        col.prop(s, "rib_height")
        col.prop(s, "rib_sharpness")
        col = self.layout.column(align=True)
        col.prop(s, "cord_count")
        col.prop(s, "cord_height")
        box = self.layout.box()
        box.label(text="Spines & varices", text_ctxt=CTX)
        col = box.column(align=True)
        col.prop(s, "spine_count")
        col.prop(s, "spine_height")
        col.prop(s, "spine_shape")
        sub = col.row(align=True)
        sub.active = s.spine_shape > 0.25           # le file contano solo per le spine coniche
        sub.prop(s, "spine_rows")
        col = box.column(align=True)
        col.prop(s, "varix_count")
        col.prop(s, "varix_height")
        ob = context.active_object
        if builder.is_shell(ob) and float(ob.get("shell_lab_spines", 1.0)) < SPINES_NOTICE:
            box.label(text="Spines shortened where they would cross another whorl",
                      text_ctxt=CTX, icon='INFO')


class SHELLLAB_PT_material(bpy.types.Panel):
    bl_label = "Colors"
    bl_idname = "SHELLLAB_PT_material"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Shell Lab"
    bl_parent_id = "SHELLLAB_PT_main"
    bl_options = {'DEFAULT_CLOSED'}
    bl_translation_context = CTX

    def draw(self, context):
        s = context.scene.shell_lab
        lay = self.layout
        lay.prop(s, "pattern", text="")
        row = lay.row(align=True)
        row.prop(s, "color_a", text="")
        row.prop(s, "color_b", text="")
        col = lay.column(align=True)
        if s.pattern in {'SPIRAL', 'BOTH'}:
            col.prop(s, "spiral_count")
        if s.pattern in {'AXIAL', 'BOTH'}:
            col.prop(s, "axial_count")
        col = lay.column(align=True)
        col.prop(s, "balance")
        col.prop(s, "softness")
        col.prop(s, "wobble")
        lay.label(text="Changes apply to the active shell", text_ctxt=CTX, icon='INFO')


classes = (SHELLLAB_PT_main, SHELLLAB_PT_ornaments, SHELLLAB_PT_material)
