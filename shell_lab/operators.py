# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# Operatori: preset, generazione (nuova conchiglia o ricostruzione di quella attiva)
# e annullamento.
#
# Dal pannello e dal menu Add > Mesh la generazione è un operatore modale: il calcolo
# (raup.generate, solo NumPy) è un generatore che l'operatore fa avanzare a piccoli
# passi a ogni battito del timer (circa 40 ms di lavoro per battito), così Blender resta
# reattivo; il timer aggiorna anche la barra nel pannello e nella barra di stato.
# Esc (nella vista 3D) o il pulsante "Cancel" interrompono il calcolo.
# Da script (bpy.ops.shell_lab.generate()) il calcolo è invece diretto (execute).

import math
import time

import bpy
from bpy.app.translations import pgettext_iface as iface_
from bpy.props import EnumProperty, StringProperty

from . import builder, live, materials, presets, raup
from .props import CTX, default_snapshot, read_params, snapshot, snapshot_matches

try:
    from bpy.app.translations import pgettext_rpt as _rpt
except ImportError:             # Blender più vecchi: stessi testi dell'interfaccia
    _rpt = iface_


def tr(text):
    return iface_(text, CTX)


def rpt_(text):
    return _rpt(text, CTX)


# stato della generazione in corso (letto dal pannello)
STATE = {"active": False, "x": 0.0, "cancel": False, "token": None, "beat": 0.0}

# se il battito del timer si ferma per tanto tempo, l'operatore modale è scomparso
# (per esempio aprendo un altro file): il calcolo viene considerato abbandonato
BEAT_TIMEOUT = 10.0
# tempo di calcolo concesso a ogni battito del timer (secondi)
STEP_BUDGET = 0.04
# oltre questo numero di vertici si chiede di ridurre la risoluzione
MAX_VERTS = 3_000_000


def check_state():
    """Chiude un calcolo abbandonato. True se l'ha chiuso."""
    if STATE["active"] and time.monotonic() - STATE["beat"] > BEAT_TIMEOUT:
        STATE.update(active=False, x=0.0, cancel=True, token=None)
        return True
    return False


def _redraw(context):
    for win in context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()


def preset_label(key):
    return presets.PRESETS[key][0] if key in presets.PRESETS else "Shell"


def active_preset(s):
    """Chiave del preset applicato, finché nessun parametro è stato cambiato."""
    key, _, values = s.preset_active.partition("|")
    if key and snapshot_matches(s, values):
        return key
    # all'avvio (o dopo aver riportato i valori a quelli iniziali) è la chiocciola
    return "SNAIL" if snapshot_matches(s, default_snapshot(s)) else ""


class SHELLLAB_OT_preset(bpy.types.Operator):
    bl_idname = "shell_lab.preset"
    bl_translation_context = CTX
    bl_label = "Preset"
    bl_description = "Sets the parameters of the shell"
    bl_options = {'INTERNAL', 'UNDO'}
    key: StringProperty(options={'HIDDEN'})

    @classmethod
    def description(cls, context, properties):
        # suggerimento proprio di ogni preset (tradotto come gli altri suggerimenti)
        text = presets.DESCRIPTIONS.get(properties.key, cls.bl_description)
        return bpy.app.translations.pgettext_tip(text, CTX)

    def execute(self, context):
        if self.key not in presets.PRESETS:
            return {'CANCELLED'}
        s = context.scene.shell_lab
        materials.SUSPEND["on"] = True
        live.SUSPEND["on"] = True
        try:
            for name, value in presets.values(self.key).items():
                if name == "rotation":
                    value = math.radians(value)
                setattr(s, name, value)
        finally:
            materials.SUSPEND["on"] = False
            live.SUSPEND["on"] = False
        s.preset_active = self.key + "|" + snapshot(s)
        live.request(context)           # con Live update acceso ricostruisce la conchiglia attiva
        return {'FINISHED'}


class SHELLLAB_OT_generate(bpy.types.Operator):
    bl_idname = "shell_lab.generate"
    bl_translation_context = CTX
    bl_label = "Add shell"
    bl_description = ("Builds a shell with the Raup model from the Shell Lab settings "
                      "(Esc cancels a long computation)")
    bl_options = {'REGISTER', 'UNDO'}

    mode: EnumProperty(
        items=[('NEW', "New", "Add a new shell"),
               ('REBUILD', "Rebuild", "Replace the mesh of the active shell")],
        default='NEW', options={'HIDDEN', 'SKIP_SAVE'})

    @classmethod
    def poll(cls, context):
        check_state()
        return context.scene is not None and not STATE["active"]

    # --- controlli comuni
    def _prepare(self, context):
        s = context.scene.shell_lab
        if self.mode == 'REBUILD' and not builder.is_shell(context.active_object):
            self.report({'ERROR'}, rpt_("The active object is not a Shell Lab shell"))
            return None
        if context.mode != 'OBJECT':
            self.report({'ERROR'}, rpt_("Switch to Object Mode first"))
            return None
        p = read_params(s)
        # anelli dei giri richiesti più (al massimo) quelli della coda che chiude l'apice
        n = (round(p["segments"] * p["turns"]) + 1
             + raup.MAX_TAIL_RINGS) * p["ring_points"]
        if n > MAX_VERTS:
            self.report({'ERROR'}, rpt_("Too many vertices (%d): lower the resolution") % n)
            return None
        return p

    def _finish(self, context, result):
        s = context.scene.shell_lab
        key = active_preset(s)
        if self.mode == 'REBUILD':
            ob = builder.rebuild_object(context, context.active_object, s, result, key)
        else:
            ob = builder.create_object(context, s, result,
                                       tr("Shell") + (" " + tr(preset_label(key)) if key else ""),
                                       key)
        s.info = "%d|%d" % (len(ob.data.vertices), len(ob.data.polygons))
        if result["turns"] < s.turns - 1e-6:
            self.report({'INFO'}, rpt_("Turns limited to %.1f: the inner whorls would be "
                                       "too small to see") % result["turns"])
        return {'FINISHED'}

    def _error(self, e):
        if isinstance(e, raup.ShellError):
            self.report({'ERROR'}, rpt_(str(e)))
        else:
            self.report({'ERROR'}, str(e))
        return {'CANCELLED'}

    # --- da script: calcolo diretto
    def execute(self, context):
        p = self._prepare(context)
        if p is None:
            return {'CANCELLED'}
        try:
            result = raup.compute(p)
        except ValueError as e:
            return self._error(e)
        return self._finish(context, result)

    # --- dal pannello o dal menu: calcolo a passi, con barra di avanzamento
    def invoke(self, context, event):
        if context.window is None:
            return self.execute(context)
        p = self._prepare(context)
        if p is None:
            return {'CANCELLED'}
        token = object()
        STATE.update(active=True, x=0.0, cancel=False, token=token, beat=time.monotonic())
        self._token = token
        self._gen = raup.generate(p)
        self._outcome = {}
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.05, window=context.window)
        wm.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        # chiamato da Blender se l'operatore modale viene rimosso
        try:
            context.window_manager.event_timer_remove(self._timer)
        except Exception:
            pass
        try:
            self._gen.close()
        except Exception:
            pass
        STATE.update(active=False, x=0.0, cancel=True, token=None)

    def _cleanup(self, context):
        context.window_manager.event_timer_remove(self._timer)
        STATE.update(active=False, x=0.0, cancel=False, token=None)
        if context.workspace:
            context.workspace.status_text_set(None)
        _redraw(context)

    def _advance(self):
        end = time.monotonic() + STEP_BUDGET
        try:
            while time.monotonic() < end:
                STATE["x"] = next(self._gen)
        except StopIteration as fin:
            self._outcome["result"] = fin.value
        except Exception as e:          # noqa: BLE001 - riportato all'utente
            self._outcome["error"] = e

    def modal(self, context, event):
        if event.type == 'ESC' and event.value == 'PRESS':
            STATE["cancel"] = True
            return {'RUNNING_MODAL'}
        if event.type != 'TIMER':
            return {'PASS_THROUGH'}
        STATE["beat"] = time.monotonic()
        if not self._outcome:
            if STATE["cancel"] or STATE["token"] is not self._token:
                self._gen.close()
                self._outcome["cancelled"] = True
            else:
                self._advance()
        if not self._outcome:
            if context.workspace:
                context.workspace.status_text_set(
                    "Shell Lab: %d%%  —  %s" % (round(100 * STATE["x"]), tr("Esc to cancel")))
            _redraw(context)
            return {'RUNNING_MODAL'}
        self._cleanup(context)
        if self._outcome.get("cancelled"):
            self.report({'INFO'}, rpt_("Computation cancelled"))
            return {'CANCELLED'}
        if "error" in self._outcome:
            return self._error(self._outcome["error"])
        return self._finish(context, self._outcome["result"])


class SHELLLAB_OT_cancel(bpy.types.Operator):
    bl_idname = "shell_lab.cancel"
    bl_translation_context = CTX
    bl_label = "Cancel"
    bl_description = "Stops the computation in progress"
    bl_options = {'INTERNAL'}

    def execute(self, context):
        STATE["cancel"] = True
        return {'FINISHED'}


def menu_add(self, context):
    """Voce del menu Add > Mesh."""
    self.layout.operator(SHELLLAB_OT_generate.bl_idname, text="Shell",
                         text_ctxt=CTX, icon='MESH_UVSPHERE')
