# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# Costruzione della mesh e dell'oggetto a partire dal risultato di raup.generate:
# vertici e facce, UV "SHELLLAB_UV", gruppo di vertici dello spessore, modificatori
# (Solidify senza Even Thickness, Bevel del labbro) e materiale a bande.

import math

import bpy

from . import materials

MESH_NAME = "SHELLLAB_Shell"
UV_NAME = "SHELLLAB_UV"
GROUP_NAME = "SHELLLAB_thickness"
MOD_SOLIDIFY = "SHELLLAB_Thickness"
MOD_BEVEL = "SHELLLAB_Lip"
BEVEL_ATTR = "bevel_weight_edge"      # attributo standard dei pesi di smusso (Blender 4.0+)
OBJECT_MARKER = materials.OBJECT_MARKER

# spessore per i vertici di peso 0 (frazione di quello della bocca): 0 = spessore
# esattamente proporzionale alla crescita fino all'apice. Un minimo maggiore di 0
# rende la parete troppo spessa per le spire piccolissime della coda e con W basso
# la punta si accartoccia (Solidify verso l'interno più largo del tubo)
MIN_THICKNESS_FACTOR = 0.0
# avviso nel pannello: parete oltre questa frazione del raggio minimo del tubo
# (con coste, cordoni, spine o varici il Solidify si ripiega prima, nei solchi)
WALL_WARN = 0.35
WALL_WARN_ORNAMENTS = 0.15
# forme con punte: spessore al massimo CLAMP_WALL volte il raggio di curvatura locale
CLAMP_WALL = 0.8
# forme con punte (dalla 0.3.1): dove la copia interna del Solidify si capovolgerebbe, la
# parete scende a FOLD_SAFETY volte lo spessore limite (al massimo FOLD_ITER passi);
# l'avviso considera solo le facce con crescita oltre FOLD_VISIBLE (non la punta)
FOLD_SAFETY = 0.85
FOLD_ITER = 8
FOLD_RAMP = 1.25
FOLD_VISIBLE = 0.1


def make_mesh(result, name=MESH_NAME):
    """Nuova mesh con facce, UV e ombreggiatura liscia."""
    verts = result["verts"]
    quads = result["quads"]
    tris = result["tris"]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], quads.tolist() + tris.tolist())
    uv = me.uv_layers.new(name=UV_NAME)
    # from_pydata mantiene l'ordine di facce e angoli: le UV si scrivono in blocco
    import numpy as np
    flat_uv = np.concatenate([result["uv_quads"].reshape(-1, 2),
                              result["uv_tris"].reshape(-1, 2)]).ravel()
    uv.data.foreach_set("uv", flat_uv.astype(np.float32))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    _mark_lip(me, result)
    me.validate(clean_customdata=False)
    me.update()
    return me


def _mark_lip(me, result):
    """Peso di smusso 1 sui bordi della bocca (l'unico bordo aperto della mesh).
    Solidify copia il peso sui due spigoli del bordo, che il Bevel arrotonda."""
    import numpy as np
    n_r, n_c = result["rings"], result["ring_points"]
    first = (n_r - 1) * n_c
    ev = np.empty(len(me.edges) * 2, dtype=np.int64)
    me.edges.foreach_get("vertices", ev)
    ev = ev.reshape(-1, 2)
    lip = (ev[:, 0] >= first) & (ev[:, 0] < first + n_c) & \
          (ev[:, 1] >= first) & (ev[:, 1] < first + n_c)
    attr = me.attributes.get(BEVEL_ATTR)
    if attr is None:
        attr = me.attributes.new(BEVEL_ATTR, 'FLOAT', 'EDGE')
    attr.data.foreach_set("value", lip.astype(np.float32))


def _circum_radius(a, b, c):
    """Raggio del cerchio per tre punti (array (..., 3)); molto grande se allineati."""
    import numpy as np
    ab = np.linalg.norm(b - a, axis=-1)
    bc = np.linalg.norm(c - b, axis=-1)
    ca = np.linalg.norm(a - c, axis=-1)
    area2 = np.linalg.norm(np.cross(b - a, c - b), axis=-1)
    return ab * bc * ca / np.maximum(area2, 1e-30)


def clamp_wall(result, w, thickness):
    """Solo per le forme con punte (goccia/fessura, spine, varici): dove la superficie è
    molto curva (raggio di curvatura minore dello spessore) la parete viene assottigliata,
    così il Solidify non ripiega la superficie interna nelle punte. w: pesi 0..1 dei
    vertici; restituisce i pesi limitati (gli altri casi restano come nella 0.2)."""
    import numpy as np
    if not result.get("sharp") or thickness <= 0.0:
        return w
    n_r, n_c = result["rings"], result["ring_points"]
    v = result["verts"][:n_r * n_c].reshape(n_r, n_c, 3)
    # attorno alla curva generatrice (chiusa) ...
    r = _circum_radius(np.roll(v, 1, axis=1), v, np.roll(v, -1, axis=1))
    # ... e lungo la crescita (spine e varici)
    if n_r >= 3:
        rt = np.full((n_r, n_c), np.inf)
        rt[1:-1] = _circum_radius(v[:-2], v[1:-1], v[2:])
        r = np.minimum(r, rt)
    limit = CLAMP_WALL * r.reshape(-1) / thickness
    out = w.copy()
    out[:n_r * n_c] = np.minimum(w[:n_r * n_c], limit)
    # dalla 0.3.1: pieghe strette che il raggio di curvatura dei soli anelli non vede
    # (vedi fold_limit)
    out, result["fold"] = fold_limit(result, out, thickness)
    return out


def vertex_normals(verts, faces_list):
    """Normali dei vertici pesate con gli angoli delle facce, come quelle di Blender
    (che il Solidify senza Even Thickness usa per spostare la superficie interna)."""
    import numpy as np
    n = len(verts)
    acc = np.zeros((n, 3))
    for faces in faces_list:
        if len(faces) == 0:
            continue
        P = verts[faces]
        k = faces.shape[1]
        fn = np.zeros((len(faces), 3))
        for a in range(k):                               # normale di Newell
            fn += np.cross(P[:, a], P[:, (a + 1) % k])
        fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-30)[:, None]
        for a in range(k):
            e1 = P[:, (a + 1) % k] - P[:, a]
            e2 = P[:, (a - 1) % k] - P[:, a]
            c = (e1 * e2).sum(1) / np.maximum(
                np.linalg.norm(e1, axis=1) * np.linalg.norm(e2, axis=1), 1e-30)
            contrib = fn * np.arccos(np.clip(c, -1.0, 1.0))[:, None]
            for ax in range(3):
                acc[:, ax] += np.bincount(faces[:, a], contrib[:, ax], minlength=n)
    return acc / np.maximum(np.linalg.norm(acc, axis=1), 1e-30)[:, None]


def fold_thickness(verts, quads, normals, offset):
    """Per ogni faccia a quattro lati, il fattore k per cui la sua copia interna del
    Solidify, v - k * offset * n (offset: spessore di ogni vertice), si capovolge: il segno
    della normale della copia (prodotto delle diagonali) è un polinomio di secondo grado
    in k, e il limite è la sua radice positiva più piccola (k < 1: la parete chiesta
    capovolge la faccia). inf dove la faccia non si capovolge mai."""
    import numpy as np
    a = verts[quads[:, 2]] - verts[quads[:, 0]]
    c = verts[quads[:, 3]] - verts[quads[:, 1]]
    m = normals * offset[:, None]
    b = m[quads[:, 2]] - m[quads[:, 0]]
    d = m[quads[:, 3]] - m[quads[:, 1]]
    n0 = np.cross(a, c)
    A = (n0 * n0).sum(1)                                  # > 0 (faccia non degenere)
    B = (n0 * (np.cross(a, d) + np.cross(b, c))).sum(1)
    C = (n0 * np.cross(b, d)).sum(1)
    # radici di C k^2 - B k + A = 0 nella forma stabile (vale anche per C quasi 0)
    disc = B * B - 4.0 * A * C
    real = disc >= 0.0
    q = 0.5 * (B + np.where(B >= 0.0, 1.0, -1.0) * np.sqrt(np.where(real, disc, 0.0)))
    with np.errstate(divide="ignore", invalid="ignore"):
        k1 = np.where(q != 0.0, A / q, np.inf)
        k2 = np.where(C != 0.0, q / C, np.inf)
    k1 = np.where(real & (k1 > 0.0), k1, np.inf)
    k2 = np.where(real & (k2 > 0.0), k2, np.inf)
    out = np.minimum(k1, k2)
    out[~(A > 0.0)] = np.inf
    return out


def fold_limit(result, w, thickness):
    """Forme con punte: dove la copia interna del Solidify si capovolgerebbe (piega
    stretta, per esempio nell'angolo della fessura vicino all'asse, dove la crescita
    scorre quasi lungo la curva generatrice) la parete viene assottigliata solo lì,
    quanto basta (FOLD_SAFETY). Restituisce i pesi e lo spessore (della bocca, unità
    della scena) oltre il quale la parte visibile (crescita > FOLD_VISIBLE) si sarebbe
    capovolta, o 0 se con lo spessore chiesto non si capovolge nulla."""
    import numpy as np
    verts, quads = result["verts"], result["quads"]
    normals = vertex_normals(verts, (quads, result["tris"]))
    growth = result["growth"]
    visible = growth[quads].min(axis=1) > FOLD_VISIBLE
    h = fold_thickness(verts, quads, normals, w * thickness)
    vis = h[visible]
    first = float(vis.min()) if vis.size and np.isfinite(vis.min()) else 0.0
    fold = first * thickness if 0.0 < first < 1.0 else 0.0
    n_r, n_c = result["rings"], result["ring_points"]
    per_turn = max(8.0, (n_r - 1) / max(1e-9, float(result.get("turns_total", 1.0))))
    out = w
    for _ in range(FOLD_ITER):
        bad = h < 1.0                        # spessore relativo: 1 = quello chiesto
        if not bad.any():
            break
        if out is w:
            out = w.copy()
        scale = np.ones(len(out))
        lam = np.repeat(h[bad] * FOLD_SAFETY, 4)
        np.minimum.at(scale, quads[bad].reshape(-1), lam)
        # la riduzione sfuma sui vertici vicini: attorno alla curva al più FOLD_RAMP volte
        # per lato di faccia, lungo la crescita al più FOLD_RAMP volte per giro (un
        # salto brusco del peso capovolgerebbe le facce accanto, che lì sono strettissime)
        scale[:n_r * n_c] = _ramp(scale[:n_r * n_c].reshape(n_r, n_c),
                                  math.log(FOLD_RAMP),
                                  math.log(FOLD_RAMP) / per_turn).reshape(-1)
        out = out * scale
        h = fold_thickness(verts, quads, normals, out * thickness)
    return out, fold


def _ramp(scale, step_around, step_along):
    """Fattori di riduzione (rings, punti) sfumati: ogni fattore è al più quello di un
    vicino moltiplicato per exp(passo) per ogni lato di distanza (somma minima nei
    logaritmi, a passate avanti e indietro; attorno alla curva la griglia è chiusa)."""
    import numpy as np
    L = np.log(np.maximum(scale, 1e-12))
    n_r, n_c = L.shape
    for _rep in range(2):
        for i in range(1, n_r):
            np.minimum(L[i], L[i - 1] + step_along, out=L[i])
        for i in range(n_r - 2, -1, -1):
            np.minimum(L[i], L[i + 1] + step_along, out=L[i])
        for _turn in range(2):
            for j in range(n_c):
                np.minimum(L[:, j], L[:, j - 1] + step_around, out=L[:, j])
            for j in range(n_c - 1, -1, -1):
                np.minimum(L[:, j], L[:, (j + 1) % n_c] + step_around, out=L[:, j])
    return np.exp(L)


def _thickness_group(ob, result, thickness=0.0):
    vg = ob.vertex_groups.get(GROUP_NAME)
    if vg is None:
        vg = ob.vertex_groups.new(name=GROUP_NAME)
    growth = result.get("wall", result["growth"])
    top = float(growth.max()) or 1.0
    # pesi raggruppati per valore (gli anelli hanno lo stesso peso): poche chiamate add
    import numpy as np
    w = np.round(clamp_wall(result, growth / top, thickness), 4)
    for value in np.unique(w):
        idx = np.nonzero(w == value)[0].tolist()
        vg.add(idx, float(value), 'REPLACE')
    return vg


def apply_modifiers(ob, s):
    """Crea o aggiorna Solidify (sempre senza Even Thickness) e Bevel del labbro."""
    sol = ob.modifiers.get(MOD_SOLIDIFY)
    bev = ob.modifiers.get(MOD_BEVEL)
    if not s.use_thickness:
        if sol is not None:
            sol.show_viewport = sol.show_render = False
        if bev is not None:
            bev.show_viewport = bev.show_render = False
        return
    if sol is None:
        sol = ob.modifiers.new(MOD_SOLIDIFY, 'SOLIDIFY')
    sol.show_viewport = sol.show_render = True
    sol.thickness = s.thickness
    sol.offset = -1.0                    # la parete cresce verso l'interno
    sol.use_even_offset = False          # regola: mai Even Thickness
    sol.use_rim = True
    sol.use_rim_only = False
    sol.vertex_group = GROUP_NAME
    sol.thickness_vertex_group = MIN_THICKNESS_FACTOR
    sol.bevel_convex = 0.0               # i pesi del bordo vengono dalla mesh (_mark_lip)
    if s.round_lip:
        if bev is None:
            bev = ob.modifiers.new(MOD_BEVEL, 'BEVEL')
        bev.show_viewport = bev.show_render = True
        bev.limit_method = 'WEIGHT'
        bev.width = s.thickness * 0.45
        bev.segments = 3
        bev.harden_normals = False
        bev.use_clamp_overlap = True
    elif bev is not None:
        bev.show_viewport = bev.show_render = False


def _store(ob, s, result, preset_key):
    ob[OBJECT_MARKER] = True
    ob["shell_lab_turns"] = float(result["turns_total"])
    ob["shell_lab_tube"] = float(result.get("tube_radius", 0.0))
    ob["shell_lab_preset"] = preset_key


def create_object(context, s, result, label, preset_key=""):
    """Nuovo oggetto conchiglia nella collezione attiva, sul cursore 3D."""
    me = make_mesh(result)
    ob = bpy.data.objects.new(label, me)
    context.collection.objects.link(ob)
    ob.location = context.scene.cursor.location
    _store(ob, s, result, preset_key)
    _thickness_group(ob, result, s.thickness)
    ob["shell_lab_fold"] = float(result.get("fold", 0.0))
    ob["shell_lab_spines"] = float(result.get("spine_scale", 1.0))
    apply_modifiers(ob, s)
    me.materials.append(materials.create(s, result["turns_total"]))
    for o in context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    context.view_layer.objects.active = ob
    return ob


def rebuild_object(context, ob, s, result, preset_key=""):
    """Sostituisce la mesh di una conchiglia esistente, tenendo modificatori e materiali."""
    old = ob.data
    me = make_mesh(result)
    for mat in old.materials:
        me.materials.append(mat)
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    vg = ob.vertex_groups.get(GROUP_NAME)
    if vg is not None:
        ob.vertex_groups.remove(vg)
    _store(ob, s, result, preset_key)
    _thickness_group(ob, result, s.thickness)
    ob["shell_lab_fold"] = float(result.get("fold", 0.0))
    ob["shell_lab_spines"] = float(result.get("spine_scale", 1.0))
    apply_modifiers(ob, s)
    for mat in me.materials:
        if mat is not None and mat.get(materials.MARKER):
            materials.apply(mat, s, result["turns_total"])
    if not me.materials:
        me.materials.append(materials.create(s, result["turns_total"]))
    return ob


def wall_warning(ob, s):
    """Avviso sulla parete della conchiglia ob: 'TUBE' se è troppo spessa per il tubo,
    'FOLD' (dalla 0.3.1) se in una piega stretta della parte visibile la copia interna
    del Solidify si sarebbe capovolta e la parete è stata assottigliata lì; '' se nessuno."""
    if ob is None or not s.use_thickness:
        return ""
    tube = float(ob.get("shell_lab_tube", 0.0))
    if tube > 0.0:
        ornate = (s.rib_count > 0 and s.rib_height > 0.0) or \
                 (s.cord_count > 0 and s.cord_height > 0.0) or \
                 (s.spine_count > 0 and s.spine_height > 0.0) or \
                 (s.varix_count > 0 and s.varix_height > 0.0)
        if s.thickness > tube * (WALL_WARN_ORNAMENTS if ornate else WALL_WARN):
            return 'TUBE'
    fold = float(ob.get("shell_lab_fold", 0.0))
    if 0.0 < fold < s.thickness:
        return 'FOLD'
    return ""


def wall_too_thick(ob, s):
    """True se la parete chiesta è troppo spessa per la conchiglia ob (vedi wall_warning)."""
    return bool(wall_warning(ob, s))


def is_shell(ob):
    return ob is not None and ob.type == 'MESH' and bool(ob.get(OBJECT_MARKER))
