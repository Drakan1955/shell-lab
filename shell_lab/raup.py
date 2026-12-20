# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# Matematica pura del modello di Raup (solo NumPy, nessun bpy).
#
# Il guscio nasce da una curva generatrice (un'ellisse, o una goccia/fessura
# con il cursore slit) che ruota attorno all'asse
# della conchiglia e intanto cresce in modo esponenziale:
#   W  espansione della spira: a ogni giro la curva generatrice diventa W volte più grande
#   D  distanza dall'asse: rapporto fra il bordo interno e il bordo esterno della curva
#      (0 = la curva tocca l'asse, valori alti = ombelico largo)
#   T  traslazione lungo l'asse: quanto scende il centro della curva rispetto alla sua
#      distanza dall'asse (0 = conchiglia piana come il Nautilus, valori alti = torre)
# La scala è riferita all'ultima sezione (la bocca), così il numero di giri non cambia
# la grandezza della conchiglia: aggiungere giri aggiunge spire verso l'apice.
#
# Il calcolo è un generatore: a ogni next() avanza di un blocco di anelli e restituisce
# la frazione completata (0..1); alla fine (StopIteration) il valore è il risultato.
# compute() lo porta a termine in una volta sola (uso da script).

import math

import numpy as np

from . import ornaments

TWO_PI = 2.0 * math.pi

# anelli calcolati a ogni passo del generatore
RINGS_PER_STEP = 24
# scala minima di una spira rispetto alla bocca: le spire più piccole verso l'apice
# vengono tralasciate (sarebbero punti quasi coincidenti, cioè vertici doppi)
MIN_GROWTH = 1.0e-3
# coda dell'apice: oltre i giri richiesti la spirale continua, con pochi anelli per giro,
# fino a MIN_GROWTH, così la punta si chiude e non resta un foro lungo l'asse.
# Di norma TAIL_SEGMENTS anelli per giro; quando W è basso (spire che si rimpiccioliscono
# lentamente) servono molti giri: gli anelli per giro scendono fino a MIN_TAIL_SEGMENTS
# per non superare MAX_TAIL_RINGS anelli, e solo oltre la coda viene troncata
TAIL_SEGMENTS = 16
MIN_TAIL_SEGMENTS = 8
MAX_TAIL_TURNS = 20.0                     # giri della coda con TAIL_SEGMENTS per giro
MAX_TAIL_RINGS = 640
# con la coda lunga (W basso) la curva generatrice si stringe verso il suo centro nei
# primi TAPER_TURNS giri della coda: la punta finisce appuntita invece che tagliata
# (il ventaglio dell'apice resta piccolissimo); TAPER_MIN è la grandezza del primo anello
TAPER_TURNS = 1.0
TAPER_MIN = 0.05


class ShellError(ValueError):
    """Errore nei parametri (testo in inglese, tradotto dall'operatore)."""


def check(p):
    if p["W"] <= 1.0:
        raise ShellError("Whorl expansion must be greater than 1")
    if not 0.0 <= p["D"] < 1.0:
        raise ShellError("Distance from the axis must be between 0 and 1")
    if p["turns"] <= 0.0:
        raise ShellError("The number of turns must be greater than 0")


def estimate_vertices(p):
    """Numero di vertici che darebbe generate(p) (senza costruire nulla)."""
    check(p)
    W = p["W"]
    turns = min(p["turns"], math.log(1.0 / MIN_GROWTH) / math.log(W))
    _tail_turns, n_tail = tail_rings(W, turns)
    rings = max(2, int(round(p["segments"] * turns))) + 1 + n_tail
    return rings * max(3, int(p["ring_points"])) + 1


def _long_tail(W, turns):
    return math.log(1.0 / MIN_GROWTH) / math.log(W) - turns > MAX_TAIL_TURNS


def tail_rings(W, turns):
    """Giri e anelli della coda dell'apice. Fino a MAX_TAIL_TURNS giri resta come
    prima (TAIL_SEGMENTS anelli per giro); oltre, gli anelli per giro diminuiscono
    (non meno di MIN_TAIL_SEGMENTS) così la coda arriva comunque fino a MIN_GROWTH."""
    need = max(0.0, math.log(1.0 / MIN_GROWTH) / math.log(W) - turns)
    if not _long_tail(W, turns):
        return need, int(round(TAIL_SEGMENTS * need))
    per_turn = max(float(MIN_TAIL_SEGMENTS), min(float(TAIL_SEGMENTS), MAX_TAIL_RINGS / need))
    tail_turns = min(need, MAX_TAIL_RINGS / per_turn)
    return tail_turns, int(round(per_turn * tail_turns))


# goccia / fessura: punti della curva fine usata per distribuirne i punti lungo l'arco
TEAR_FINE = 16
# larghezza della punta della goccia (frazione) quando slit = 1: piccola ma non nulla,
# così la punta resta arrotondata e la parete interna non si accartoccia subito
TEAR_TIP = 0.15
# curvatura della fessura quando slit = 1: il lato verso l'asse si incava e si avvicina
# al lato esterno (mezzaluna stretta); deve restare < 2, altrimenti la curva si incrocia
TEAR_BEND = 1.7


def _tear_xy(phi, ratio, slit):
    """Curva a goccia/fessura non ruotata, in (radiale, assiale): l'ellisse
    (cos, ratio*sin) si stringe verso l'alto (punta della goccia, verso l'apice) e, con
    slit alto, il lato interno si incava (mezzaluna): la sezione diventa una fessura
    lunga e stretta che abbraccia la spira precedente, come in Cypraea e Conus."""
    c = np.cos(phi)
    t = 0.5 * (1.0 + np.sin(phi))                         # 0 in basso, 1 in alto (punta)
    width = 1.0 - (1.0 - TEAR_TIP) * slit * t
    bend = TEAR_BEND * slit * slit
    return width * (c + bend * c * c * (1.0 - c) * 0.5), ratio * np.sin(phi)


def teardrop(phi, ratio, psi, slit, half):
    """Curva generatrice a goccia o fessura (slit 0..1), ruotata di psi e scalata in modo
    che la sua estensione radiale vada da D a 1, centrata come l'ellisse.
    I punti vengono ridistribuiti lungo l'arco (in proporzione a slit), così la punta
    stretta non ha punti quasi coincidenti; slit -> 0 tende all'ellisse."""
    n_c = phi.shape[0]
    fine = np.linspace(0.0, TWO_PI, n_c * TEAR_FINE + 1)
    fx, fz = _tear_xy(fine, ratio, slit)
    seg = np.hypot(np.diff(fx), np.diff(fz))
    arc = np.concatenate([[0.0], np.cumsum(seg)])
    target = phi / TWO_PI * arc[-1]
    phi_arc = np.interp(target, arc, fine)                # angoli a passo d'arco costante
    q = (1.0 - slit) * phi + slit * phi_arc
    lx, lz = _tear_xy(q, ratio, slit)
    ex = lx * math.cos(psi) - lz * math.sin(psi)
    ez = lx * math.sin(psi) + lz * math.cos(psi)
    # estensione radiale esatta, misurata sulla curva fine (ruotata)
    fex = fx * math.cos(psi) - fz * math.sin(psi)
    fez = fx * math.sin(psi) + fz * math.cos(psi)
    lo, hi = float(fex.min()), float(fex.max())
    k = 2.0 * half / (hi - lo)
    cx = 0.5 * (lo + hi)
    cz = 0.5 * (float(fez.min()) + float(fez.max()))
    return (ex - cx) * k, (ez - cz) * k


def generate(p):
    """Generatore del guscio. p: dizionario dei parametri (vedi props.read_params).

    Risultato (dict):
      verts   (N, 3) float64 coordinate dei vertici
      quads   (Q, 4) int     facce a quattro lati (normali verso l'esterno)
      tris    (K, 3) int     triangoli della chiusura dell'apice
      uv_quads (Q, 4, 2) / uv_tris (K, 3, 2) coordinate UV per angolo di faccia
      growth  (N,)   float   scala di crescita di ogni vertice (1 = bocca)
      wall    (N,)   float   spessore relativo (crescita per assottigliamento della punta)
      rings, ring_points     anelli e punti per anello
      turns                  giri davvero usati (meno di quelli chiesti se W è molto alto)
    """
    check(p)
    W, D, T = p["W"], p["D"], p["T"]
    turns = min(p["turns"], math.log(1.0 / MIN_GROWTH) / math.log(W))
    n_c = max(3, int(p["ring_points"]))
    n_main = max(2, int(round(p["segments"] * turns))) + 1
    tail_turns, n_tail = tail_rings(W, turns)
    hand = -1.0 if p["coiling"] == 'DEXTRAL' else 1.0

    theta_end = TWO_PI * turns
    theta = np.linspace(0.0, theta_end, n_main)
    if n_tail > 0:
        tail = np.linspace(-TWO_PI * tail_turns, 0.0, n_tail + 1)[:-1]
        theta = np.concatenate([tail, theta])
    n_r = len(theta)
    # avanzamento 0 (apice) .. 1 (bocca) lungo l'angolo, per le UV
    adv = (theta - theta[0]) / (theta[-1] - theta[0])
    growth = W ** ((theta - theta_end) / TWO_PI)          # 1 sulla bocca

    # curva generatrice: ellisse nel piano (radiale, assiale), con altezza/larghezza
    # = ratio, ruotata di psi; poi scalata in modo che la sua estensione radiale vada
    # esattamente da D (bordo interno) a 1 (bordo esterno), come nella definizione di
    # Raup, qualunque siano forma e inclinazione
    phi = np.linspace(0.0, TWO_PI, n_c, endpoint=False)
    psi = p["rotation"]
    half = (1.0 - D) * 0.5                                # semiestensione radiale
    rc = (1.0 + D) * 0.5                                  # distanza del centro dall'asse
    slit = float(p.get("slit", 0.0))
    if slit <= 0.0:
        # ellisse (come nella 0.2: risultato identico)
        lx, lz = np.cos(phi), p["ratio"] * np.sin(phi)
        ex = lx * math.cos(psi) - lz * math.sin(psi)
        ez = lx * math.sin(psi) + lz * math.cos(psi)
        k = half / math.hypot(math.cos(psi), p["ratio"] * math.sin(psi))
        ex, ez = ex * k, ez * k
    else:
        ex, ez = teardrop(phi, p["ratio"], psi, slit, half)
    # punto della curva più lontano dall'asse (dove stanno le file di spine)
    grid = {"theta_end": TWO_PI * turns, "phi_outer": float(phi[int(np.argmax(ex))]),
            "dtheta": TWO_PI * turns / (n_main - 1)}
    grid["offset"] = ornaments.spine_offset(p, grid)

    # labbro della bocca: nell'ultimo tratto la curva si allarga (svasatura)
    lip_len = TWO_PI * max(0.0, p["lip_length"])
    long_tail = n_tail > 0 and _long_tail(W, turns)
    theta0 = theta[0]

    def lip_of(th):
        if lip_len > 0.0 and p["lip_flare"] > 0.0:
            s = np.clip((th - (theta_end - lip_len)) / lip_len, 0.0, 1.0)
            s = s * s * (3.0 - 2.0 * s)                   # smoothstep
            return 1.0 + p["lip_flare"] * s * s
        return np.ones(len(th))

    # punta appuntita, solo con la coda lunga (gli altri casi restano come prima)
    def taper_of(th):
        if long_tail:
            s = np.clip((th - theta0) / (TWO_PI * min(TAPER_TURNS, tail_turns)), 0.0, 1.0)
            return TAPER_MIN + (1.0 - TAPER_MIN) * (s * s * (3.0 - 2.0 * s))
        return np.ones(len(th))

    lip = lip_of(theta)
    taper = taper_of(theta)

    # spine lunghe: accorciate dove attraverserebbero la spira accanto (dalla 0.3.1)
    # (con le spine il primo 20% della barra di avanzamento è per questo controllo)
    share = 0.0
    steps = ornaments.spine_limits(theta, phi, ex, ez, rc, T, W,
                                   lambda th: lip_of(th) * taper_of(th), p, grid)
    try:
        while True:
            x = next(steps)
            share = 0.2
            yield share * x
    except StopIteration as end:
        grid["spine_scale"] = end.value

    verts = np.empty((n_r, n_c, 3))
    for i0 in range(0, n_r, RINGS_PER_STEP):
        i1 = min(n_r, i0 + RINGS_PER_STEP)
        th = theta[i0:i1, None]
        g = growth[i0:i1, None]
        f = ornaments.factor(th, phi, p, grid) * (lip[i0:i1, None] * taper[i0:i1, None])
        radial = g * (rc + ex * f)
        z = g * (ez * f - T * rc)
        verts[i0:i1, :, 0] = radial * np.cos(th)
        verts[i0:i1, :, 1] = hand * radial * np.sin(th)
        verts[i0:i1, :, 2] = z
        yield share + (0.8 - share) * i1 / n_r

    # --- facce (anello i, punto j)
    i = np.arange(n_r - 1)[:, None]
    j = np.arange(n_c)[None, :]
    jn = (j + 1) % n_c
    v00 = i * n_c + j
    v01 = i * n_c + jn
    v11 = (i + 1) * n_c + jn
    v10 = (i + 1) * n_c + j
    quads = np.stack([v00, v01, v11, v10], axis=-1).reshape(-1, 4)

    # UV: u attorno alla curva generatrice (le linee a u costante sono spirali),
    # v lungo la crescita, da 0 (apice) a 1 (bocca)
    u0 = np.broadcast_to(j / n_c, (n_r - 1, n_c))
    u1 = np.broadcast_to((j + 1) / n_c, (n_r - 1, n_c))
    w0 = np.broadcast_to(adv[:-1, None], (n_r - 1, n_c))
    w1 = np.broadcast_to(adv[1:, None], (n_r - 1, n_c))
    uv_quads = np.stack([np.stack([u0, w0], -1), np.stack([u1, w0], -1),
                         np.stack([u1, w1], -1), np.stack([u0, w1], -1)],
                        axis=2).reshape(-1, 4, 2)

    # chiusura dell'apice: un vertice al centro del primo anello e un ventaglio
    flat = verts.reshape(-1, 3)
    apex = flat[:n_c].mean(axis=0)
    c = n_r * n_c
    jj = np.arange(n_c)
    tris = np.stack([np.full(n_c, c), (jj + 1) % n_c, jj], axis=-1)
    uv_tris = np.stack([np.stack([(jj + 0.5) / n_c, np.zeros(n_c)], -1),
                        np.stack([(jj + 1) / n_c, np.zeros(n_c)], -1),
                        np.stack([jj / n_c, np.zeros(n_c)], -1)], axis=1)
    flat = np.vstack([flat, apex])
    growth_v = np.concatenate([np.repeat(growth, n_c), [growth[0]]])
    # spessore relativo: segue la crescita e, nella punta appuntita, anche il tubo
    wall = growth * taper
    wall_v = np.concatenate([np.repeat(wall, n_c), [wall[0]]])
    yield 0.9

    # --- normali verso l'esterno: controllo su una faccia del lato esterno della bocca
    last = verts[n_r - 2]
    centre = last.mean(axis=0)
    jo = int(np.argmax(np.linalg.norm(last[:, :2], axis=1)))
    p00 = verts[n_r - 2, jo]
    p01 = verts[n_r - 2, (jo + 1) % n_c]
    p10 = verts[n_r - 1, jo]
    normal = np.cross(p01 - p00, p10 - p00)
    if np.dot(normal, p00 - centre) < 0.0:
        quads = quads[:, ::-1].copy()
        uv_quads = uv_quads[:, ::-1].copy()
        tris = tris[:, ::-1].copy()
        uv_tris = uv_tris[:, ::-1].copy()

    # --- orientamento, centratura e grandezza
    if p["upright"]:
        # asse di avvolgimento orizzontale (lungo Y): adatto alle conchiglie piane
        flat = np.column_stack([flat[:, 0], -flat[:, 2], flat[:, 1]])
    lo, hi = flat.min(axis=0), flat.max(axis=0)
    flat -= (lo + hi) * 0.5
    extent = float((hi - lo).max())
    if not math.isfinite(extent) or extent <= 0.0:
        raise ShellError("The shell has no size: check the parameters")
    flat *= p["size"] / extent
    if not np.isfinite(flat).all():
        raise ShellError("The shell has no size: check the parameters")
    # raggio minimo del tubo dove comincia il labbro (unità della scena): serve al
    # pannello per avvisare quando la parete è troppo spessa per il tubo
    i_lip = min(n_r - 1, int(np.searchsorted(theta, theta_end - lip_len)))
    ring = flat[i_lip * n_c:(i_lip + 1) * n_c]
    tube_radius = float(np.linalg.norm(ring - ring.mean(axis=0), axis=1).min())
    yield 1.0

    return {
        "verts": flat,
        "quads": quads,
        "tris": tris,
        "uv_quads": uv_quads,
        "uv_tris": uv_tris,
        "growth": growth_v,
        "wall": wall_v,
        "rings": n_r,
        "turns": turns,
        "turns_total": turns + tail_turns,
        "ring_points": n_c,
        "tube_radius": tube_radius,
        # forme con punte (goccia/fessura, spine, varici): builder limita lo spessore
        # della parete dove la superficie è molto curva (vedi builder.clamp_wall)
        "sharp": slit > 0.0 or ornaments.has_spines(p),
        # spine accorciate (dalla 0.3.1): fattore minimo applicato, 1 = nessuna
        "spine_scale": 1.0 if grid["spine_scale"] is None
                       else float(grid["spine_scale"].min()),
    }


def compute(p):
    """Porta a termine il generatore e restituisce il risultato."""
    gen = generate(p)
    try:
        while True:
            next(gen)
    except StopIteration as end:
        return end.value
