# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# This program is free software: you can redistribute it and/or modify it under the terms
# of the GNU General Public License as published by the Free Software Foundation, either
# version 3 of the License, or (at your option) any later version.
# This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY;
# without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details: <https://www.gnu.org/licenses/>.

bl_info = {
    "name": "Shell Lab",
    "author": "Drakan",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Add > Mesh > Shell, View3D > Sidebar (N) > Shell Lab",
    "description": "Seashells with the Raup model: whorl expansion, distance from the "
                   "axis, translation, open aperture with lip, spines and varices, "
                   "banded material",
    "category": "Add Mesh",
}

import bpy

from . import live, operators, panel, props, shell_lab_i18n

classes = (
    props.SHELLLAB_PG_settings,
    operators.SHELLLAB_OT_preset,
    operators.SHELLLAB_OT_generate,
    operators.SHELLLAB_OT_cancel,
) + panel.classes


def register():
    bpy.app.translations.register(__name__, shell_lab_i18n.translations())
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.shell_lab = bpy.props.PointerProperty(type=props.SHELLLAB_PG_settings)
    bpy.types.VIEW3D_MT_mesh_add.append(operators.menu_add)


def unregister():
    operators.STATE.update(cancel=True, token=None)
    live.shutdown()
    bpy.types.VIEW3D_MT_mesh_add.remove(operators.menu_add)
    del bpy.types.Scene.shell_lab
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
    bpy.app.translations.unregister(__name__)
