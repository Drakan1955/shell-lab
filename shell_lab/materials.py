# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# Materiale a bande della conchiglia ("SHELLLAB_Shell"), con nodi shader.
#
# Le coordinate UV della mesh seguono la spirale: U gira attorno alla curva generatrice
# (le linee a U costante sono spirali), V va dall'apice (0) alla bocca (1).
#   - bande spirali: seno di U (numero di bande attorno al tubo)
#   - strisce assiali: seno di V (numero per giro x giri)
# Il valore scelto (o il prodotto dei due, "Blotches") passa in una Color Ramp a due
# colori e poi nel Principled BSDF. I nodi hanno nomi con prefisso SHELLLAB_ e vengono
# aggiornati dalle proprietà del pannello (callback update, nessun gestore globale).

import math

import bpy

MATERIAL_NAME = "SHELLLAB_Shell"
MARKER = "shell_lab_material"
OBJECT_MARKER = "shell_lab_shell"

# messo a True dall'operatore dei preset: cambiare preset non deve ricolorare la
# conchiglia attiva (ne cambierebbe i colori ma non la forma)
SUSPEND = {"on": False}


TWO_PI = 2.0 * math.pi


def _node(nt, kind, name, loc):
    n = nt.nodes.new(kind)
    n.name = name
    n.label = name.replace("SHELLLAB_", "")
    n.location = loc
    return n


def _math(nt, op, name, loc, a=None, b=None, c=None):
    """Nodo Math; a, b, c sono socket da collegare o numeri."""
    n = _node(nt, "ShaderNodeMath", name, loc)
    n.operation = op
    for k, x in enumerate((a, b, c)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[k].default_value = x
        else:
            nt.links.new(x, n.inputs[k])
    return n


def create(s, turns):
    """Nuovo materiale a bande con i valori delle proprietà s.

    Le bande sono calcolate con nodi Math (seno della fase), e l'irregolarità viene da
    un Noise Texture letto su un cilindro (cos U, sin U, V): così non c'è nessuna
    cucitura visibile dove U passa da 1 a 0."""
    mat = bpy.data.materials.new(MATERIAL_NAME)
    mat[MARKER] = True
    try:
        mat.use_nodes = True        # in Blender 5.x è sempre attivo (proprietà deprecata)
    except (AttributeError, TypeError):
        pass
    nt = mat.node_tree
    nt.nodes.clear()
    coord = _node(nt, "ShaderNodeTexCoord", "SHELLLAB_coord", (-1500, 0))
    sep = _node(nt, "ShaderNodeSeparateXYZ", "SHELLLAB_uv", (-1300, 0))
    nt.links.new(coord.outputs["UV"], sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    ang = _math(nt, 'MULTIPLY', "SHELLLAB_angle", (-1100, 250), u, TWO_PI)
    cu = _math(nt, 'COSINE', "SHELLLAB_cos", (-900, 350), ang.outputs[0])
    su = _math(nt, 'SINE', "SHELLLAB_sin", (-900, 200), ang.outputs[0])
    vl = _math(nt, 'MULTIPLY', "SHELLLAB_noise_len", (-900, 50), v, 4.0)
    comb = _node(nt, "ShaderNodeCombineXYZ", "SHELLLAB_cylinder", (-700, 200))
    nt.links.new(cu.outputs[0], comb.inputs[0])
    nt.links.new(su.outputs[0], comb.inputs[1])
    nt.links.new(vl.outputs[0], comb.inputs[2])
    noise = _node(nt, "ShaderNodeTexNoise", "SHELLLAB_noise", (-500, 200))
    nt.links.new(comb.outputs[0], noise.inputs["Vector"])
    noise.inputs["Scale"].default_value = 1.5
    noise.inputs["Detail"].default_value = 3.0
    wob = _math(nt, 'MULTIPLY_ADD', "SHELLLAB_wobble", (-300, 200),
                noise.outputs["Fac"], 1.0, -0.5)
    ps = _math(nt, 'MULTIPLY_ADD', "SHELLLAB_spiral_freq", (-100, 250),
               u, TWO_PI * 8, wob.outputs[0])
    pa = _math(nt, 'MULTIPLY_ADD', "SHELLLAB_axial_freq", (-100, -50),
               v, TWO_PI * 12, wob.outputs[0])
    ss = _math(nt, 'SINE', "SHELLLAB_spiral_sin", (100, 250), ps.outputs[0])
    sa = _math(nt, 'SINE', "SHELLLAB_axial_sin", (100, -50), pa.outputs[0])
    s01 = _math(nt, 'MULTIPLY_ADD', "SHELLLAB_spiral", (300, 250), ss.outputs[0], 0.5, 0.5)
    a01 = _math(nt, 'MULTIPLY_ADD', "SHELLLAB_axial", (300, -50), sa.outputs[0], 0.5, 0.5)
    _math(nt, 'MULTIPLY', "SHELLLAB_blotches", (500, 100), s01.outputs[0], a01.outputs[0])
    ramp = _node(nt, "ShaderNodeValToRGB", "SHELLLAB_ramp", (700, 100))
    bsdf = _node(nt, "ShaderNodeBsdfPrincipled", "SHELLLAB_bsdf", (1000, 100))
    out = _node(nt, "ShaderNodeOutputMaterial", "SHELLLAB_output", (1300, 100))
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Roughness"].default_value = 0.35
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.3
    apply(mat, s, turns)
    return mat


def apply(mat, s, turns):
    """Scrive nel materiale i valori delle proprietà (colori, bande, motivo)."""
    nt = mat.node_tree
    if nt is None:
        return
    get = nt.nodes.get
    names = ("SHELLLAB_spiral_freq", "SHELLLAB_axial_freq", "SHELLLAB_wobble",
             "SHELLLAB_noise_len", "SHELLLAB_spiral", "SHELLLAB_axial",
             "SHELLLAB_blotches", "SHELLLAB_ramp")
    n = {k: get(k) for k in names}
    if not all(n.values()):
        return                      # nodi cambiati a mano: non toccare
    turns = max(float(turns), 0.25)
    n["SHELLLAB_spiral_freq"].inputs[1].default_value = TWO_PI * s.spiral_count
    n["SHELLLAB_axial_freq"].inputs[1].default_value = TWO_PI * s.axial_count * turns
    n["SHELLLAB_wobble"].inputs[1].default_value = s.wobble
    n["SHELLLAB_wobble"].inputs[2].default_value = -0.5 * s.wobble
    n["SHELLLAB_noise_len"].inputs[1].default_value = 1.5 * turns
    src = {'SPIRAL': n["SHELLLAB_spiral"], 'AXIAL': n["SHELLLAB_axial"],
           'BOTH': n["SHELLLAB_blotches"]}[s.pattern].outputs[0]
    ramp = n["SHELLLAB_ramp"]
    fac = ramp.inputs["Fac"]
    for link in list(fac.links):
        nt.links.remove(link)
    nt.links.new(src, fac)
    els = ramp.color_ramp.elements
    while len(els) > 2:
        els.remove(els[-1])
    if len(els) < 2:
        els.new(1.0)
    edge = 1.0 - s.balance
    half = 0.02 + 0.25 * s.softness
    lo = min(max(edge - half, 0.0), 0.998)
    hi = min(max(edge + half, lo + 0.002), 1.0)
    els[0].position, els[1].position = lo, hi
    els[0].color = (*s.color_a, 1.0)
    els[1].color = (*s.color_b, 1.0)


def update_active(context, s):
    """Aggiorna il materiale della conchiglia attiva, se è una di Shell Lab."""
    if SUSPEND["on"]:
        return
    ob = getattr(context, "active_object", None)
    if ob is None or not ob.get(OBJECT_MARKER):
        return
    turns = ob.get("shell_lab_turns", s.turns)
    for slot in ob.material_slots:
        mat = slot.material
        if mat is not None and mat.get(MARKER):
            apply(mat, s, turns)
