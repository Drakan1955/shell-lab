# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# Aggiornamento in tempo reale ("Live update"): quando cambia un'impostazione la
# conchiglia attiva viene ricostruita subito. Nessun gestore globale: la richiesta
# arriva dalle funzioni di aggiornamento delle proprietà. Una conchiglia grande viene
# ricostruita a risoluzione ridotta mentre si trascina un cursore, e a piena
# risoluzione appena ci si ferma (un solo timer a scatto singolo, che si ferma da solo).

import math
import time

import bpy

from . import builder, raup
from .props import read_params

# quando è True le modifiche alle proprietà non fanno ricostruire (uso: preset)
SUSPEND = {"on": False}
# pausa dopo l'ultima modifica prima della ricostruzione a piena risoluzione (secondi)
IDLE = 0.25
# oltre questo numero di vertici, durante il trascinamento si riduce la risoluzione
LIVE_MAX_VERTS = 20000

STATE = {"due": 0.0, "need_final": False, "ob": "", "scene": "", "busy": False}


def _settings(scene):
    return getattr(scene, "shell_lab", None)


def _modal_running():
    from . import operators
    return operators.STATE["active"]


def _rebuild(context, s, ob, preview):
    """Ricostruisce la mesh di ob. Restituisce True se la risoluzione è stata ridotta."""
    p = read_params(s)
    try:
        n = raup.estimate_vertices(p)
        reduced = False
        if preview and n > LIVE_MAX_VERTS:
            f = math.sqrt(LIVE_MAX_VERTS / n)
            p["segments"] = max(8, int(p["segments"] * f))
            p["ring_points"] = max(8, int(p["ring_points"] * f))
            reduced = True
        result = raup.compute(p)
    except ValueError:
        return False                    # valori non validi: si lascia la conchiglia com'è
    from . import operators
    STATE["busy"] = True
    try:
        builder.rebuild_object(context, ob, s, result, operators.active_preset(s))
        if not reduced:
            s.info = "%d|%d" % (len(ob.data.vertices), len(ob.data.polygons))
    finally:
        STATE["busy"] = False
    return reduced


def request(context):
    """Chiamata dalle proprietà: ricostruisce la conchiglia attiva se Live update è acceso."""
    if SUSPEND["on"] or STATE["busy"]:
        return
    s = _settings(context.scene)
    ob = context.active_object
    if s is None or not s.live_update or not builder.is_shell(ob):
        return
    if context.mode != 'OBJECT' or _modal_running():
        return
    STATE.update(ob=ob.name, scene=context.scene.name)
    STATE["need_final"] = _rebuild(context, s, ob, preview=True)
    if STATE["need_final"]:
        STATE["due"] = time.monotonic() + IDLE
        if not bpy.app.timers.is_registered(_final):
            bpy.app.timers.register(_final, first_interval=IDLE)


def _final():
    """Timer a scatto singolo: a piena risoluzione dopo una pausa nelle modifiche."""
    wait = STATE["due"] - time.monotonic()
    if wait > 0.0:
        return wait
    if not STATE["need_final"]:
        return None
    STATE["need_final"] = False
    scene = bpy.data.scenes.get(STATE["scene"])
    ob = bpy.data.objects.get(STATE["ob"])
    if (scene is None or ob is None or not builder.is_shell(ob)
            or not _settings(scene).live_update or _modal_running()):
        return None
    if bpy.context.mode != 'OBJECT':
        return None
    _rebuild(bpy.context, _settings(scene), ob, preview=False)
    return None


def shutdown():
    if bpy.app.timers.is_registered(_final):
        bpy.app.timers.unregister(_final)
    STATE.update(need_final=False, busy=False)
