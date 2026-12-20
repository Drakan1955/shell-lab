# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# Ornamenti del guscio (solo NumPy, nessun bpy).
#
# Ogni ornamento è un fattore che allarga o stringe la curva generatrice attorno al suo
# centro, in funzione di theta (angolo di avvolgimento, in radianti, crescente verso la
# bocca) e phi (angolo lungo la curva generatrice). factor() li somma tutti.
#
# Ornamenti presenti:
#   - coste assiali (ribs): rilievi trasversali che si ripetono a ogni giro;
#   - cordoni spirali (cords): rilievi che seguono la spirale, lungo la crescita;
#   - spine e varici (dalla 0.3): rilievi isolati, da costa appuntita (Ammonite) a
#     spina conica lunga (Murex), e varici, cioè coste più alte ripetute a intervalli
#     regolari (per esempio ogni 1/3 di giro). Dalla 0.3.1 le spine lunghe vengono
#     accorciate dove attraverserebbero la spira accanto (spine_limits).
# Spine e varici sono "agganciate" agli anelli della mesh: ogni cima cade esattamente
# su un anello (e su un punto della curva), così tutte hanno la stessa altezza anche
# quando i segmenti per giro non sono un multiplo del loro numero. L'ultima è finita
# proprio sul labbro (non tagliata a metà dalla bocca).
# Da fare: tubercoli, linee di crescita irregolari, nodi lungo la sutura.

import numpy as np


def ribs(theta, phi, count, height, sharpness):
    """Coste assiali: `count` rilievi per giro, alti `height` (frazione della curva).
    sharpness >= 1: valori alti danno coste più strette e nette."""
    wave = 0.5 + 0.5 * np.cos(count * theta)
    return height * wave ** max(1.0, sharpness) + 0.0 * phi


def cords(theta, phi, count, height):
    """Cordoni spirali: `count` rilievi lungo la curva generatrice."""
    wave = 0.5 + 0.5 * np.cos(count * phi)
    return height * wave * wave + 0.0 * theta


# --- spine e varici
# semilarghezza minima di una spina/varice lungo theta, in segmenti della mesh
# (più stretta non verrebbe disegnata bene: cime diverse fra un giro e l'altro)
MIN_HALF_SEGMENTS = 1.5
# varici: semilarghezza in frazione della distanza fra due varici, e minimo in segmenti
VARIX_WIDTH = 0.12
VARIX_MIN_SEGMENTS = 2.0
# file di spine attorno al lato esterno della curva generatrice: arco occupato (radianti)
ROW_SPAN = 0.6 * np.pi


def _hump(d):
    """Profilo arrotondato: 1 al centro, 0 da d = 1 in poi (coseno)."""
    return 0.5 + 0.5 * np.cos(np.pi * np.minimum(d, 1.0))


def _cone(d):
    """Profilo appuntito: cima a punta e fianchi concavi, 0 da d = 1 in poi."""
    x = np.maximum(0.0, 1.0 - d)
    return x * x


def _profile(d, shape):
    """Da arrotondato (shape 0) ad appuntito (shape >= 0.3)."""
    c = min(1.0, shape / 0.3)
    if c <= 0.0:
        return _hump(d)
    if c >= 1.0:
        return _cone(d)
    return (1.0 - c) * _hump(d) + c * _cone(d)


def _snap(x, step):
    return np.round(x / step) * step


def _theta_nearest(theta, count, grid, offset):
    """Distanza (radianti) di ogni theta dalla cima più vicina e numero di quella cima
    (0 = l'ultima, sul labbro; poi indietro verso l'apice): `count` cime per giro,
    l'ultima a `offset` prima della bocca, ognuna spostata sull'anello più vicino."""
    spacing = 2.0 * np.pi / count
    t_end, dt = grid["theta_end"], grid["dtheta"]
    k = np.round((t_end - offset - theta) / spacing)
    best = None
    best_k = None
    for dk in (-1.0, 0.0, 1.0):
        kk = np.maximum(0.0, k + dk)          # nessuna cima oltre la bocca
        peak = t_end - _snap(offset + kk * spacing, dt)
        d = np.abs(theta - peak)
        if best is None:
            best, best_k = d, kk
        else:
            best_k = np.where(d < best, kk, best_k)
            best = np.minimum(best, d)
    return best, best_k


def _theta_distance(theta, count, grid, offset):
    """Distanza (radianti) di ogni theta dalla cima più vicina (vedi _theta_nearest)."""
    return _theta_nearest(theta, count, grid, offset)[0]


def _phi_distance(phi, rows, grid):
    """Distanza (radianti, normalizzata a 1 = metà spaziatura) dalla fila di spine più
    vicina; le file stanno sul lato esterno della curva, attorno al punto più lontano
    dall'asse, e cadono esattamente su punti della curva."""
    return _phi_nearest(phi, rows, grid)[0]


def _phi_nearest(phi, rows, grid):
    """Come _phi_distance, e in più il numero della fila più vicina."""
    n_c = phi.shape[0]
    step = 2.0 * np.pi / n_c
    phi0 = grid["phi_outer"]
    if rows <= 1:
        centres = np.array([phi0])
        half = 0.25 * np.pi
    else:
        gap = ROW_SPAN / (rows - 1)
        centres = phi0 + (np.arange(rows) - 0.5 * (rows - 1)) * gap
        half = 0.5 * gap
    centres = _snap(centres, step)
    d = np.abs((phi[None, :] - centres[:, None] + np.pi) % (2.0 * np.pi) - np.pi)
    return d.min(axis=0) / half, d.argmin(axis=0)


def spine_offset(p, grid):
    """Distanza (radianti) fra l'ultima cima e la bocca: la cima più larga fra spine e
    varici finisce proprio sul labbro; le spine restano allineate alle varici."""
    dt = grid["dtheta"]
    off = 0.0
    if p.get("spine_count", 0) > 0 and p.get("spine_height", 0.0) > 0.0:
        off = max(off, _spine_half(p, dt))
    if p.get("varix_count", 0) > 0 and p.get("varix_height", 0.0) > 0.0:
        off = max(off, _varix_half(p, dt))
    return off


def _spine_half(p, dt):
    shape = p.get("spine_shape", 0.5)
    frac = 0.9 + (0.3 - 0.9) * shape          # frazione della metà spaziatura
    return max(MIN_HALF_SEGMENTS * dt, frac * np.pi / p["spine_count"])


def _varix_half(p, dt):
    return max(VARIX_MIN_SEGMENTS * dt, VARIX_WIDTH * 2.0 * np.pi / p["varix_count"])


def spines(theta, phi, p, grid):
    """Spine: `spine_count` per giro, alte `spine_height` (frazione della curva).
    spine_shape 0 = costa arrotondata su tutta la curva, 0.3 = costa appuntita
    (Ammonite), 1 = spina conica lunga, raccolta in `spine_rows` file (Murex)."""
    shape = float(p.get("spine_shape", 0.5))
    half = _spine_half(p, grid["dtheta"])
    a, peak = _theta_nearest(theta, p["spine_count"], grid, grid["offset"])
    a = a / half                                   # (R, 1)
    g = min(1.0, max(0.0, (shape - 0.25) / 0.5))   # quanto la spina si stringe attorno
    if g > 0.0:
        b = _phi_distance(phi, int(p.get("spine_rows", 1)), grid) / (1.0 - 0.5 * g)
        d = np.sqrt(a * a + (g * b)[None, :] ** 2)
    else:
        d = a + 0.0 * phi
    out = p["spine_height"] * _profile(d, shape)
    scale = grid.get("spine_scale")
    if scale is not None:
        # dalla 0.3.1: spine accorciate dove attraverserebbero la spira accanto
        out = out * _lookup(scale, peak)
    return out


def _spine_ids(theta, phi, p, grid):
    """Numero della cima (R, 1) e della fila (C,) della spina di ogni vertice; None come
    fila per le coste e le spine larghe (forma sotto SPINE_CONE)."""
    _a, peak = _theta_nearest(theta, p["spine_count"], grid, grid["offset"])
    if float(p.get("spine_shape", 0.5)) >= SPINE_CONE:
        return peak, _phi_nearest(phi, int(p.get("spine_rows", 1)), grid)[1]
    return peak, None


def _lookup(scale, peak):
    """Fattore di ogni vertice dalla tabella (cima, punto della curva); 1 per le cime
    oltre la tabella (che finisce prima della punta, dove le spine sono minuscole)."""
    pk = peak[:, 0].astype(int)
    out = np.ones((pk.shape[0], scale.shape[1]))
    inside = pk < scale.shape[0]
    out[inside] = scale[pk[inside]]
    return out


# --- limite delle spine lunghe (dalla 0.3.1)
# Nel modello di Raup la spira accanto (un giro dopo o un giro prima) passa per lo stesso
# semipiano della curva generatrice, ingrandita (o rimpicciolita) di W (di W^2 la spira
# ancora dopo, e così via; mezzo giro dopo, dall'altra parte dell'asse): il confronto si fa
# esattamente lì, in due dimensioni (vedi SPINE_TURNS). Una spina si allunga lungo il raggio che va dal
# centro della curva al suo punto; se questo raggio incontra il contorno della spira
# accanto prima della cima, la spina viene accorciata in proporzione, fino a SPINE_GAP
# della distanza libera. Le spine che non arrivano alla spira accanto
# restano identiche.
SPINE_GAP = 0.8
# passate del calcolo (vedi spine_limits) e vertici provati insieme
SPINE_PASSES = 4
SPINE_CHUNK = 4096
# spire confrontate (in giri rispetto a quella della spina): le tre prima e le tre dopo, e
# anche quelle dall'altra parte dell'asse (mezzi giri), che le spine molto lunghe rivolte
# verso l'asse possono raggiungere
SPINE_TURNS = (1.0, -1.0, 0.5, -0.5, 1.5, -1.5, 2.0, -2.0, 2.5, -2.5, 3.0, -3.0)
# vertici considerati per le spine coniche: la parte alta della spina (oltre questa
# frazione dell'altezza); la base, vicino alla sutura fra le spire, si sovrappone già
# senza spine. Per coste e spine larghe (accorciate punto per punto) quasi tutti i vertici
SPINE_TIP = 0.25
SPINE_TIP_RIB = 0.02
# le spine minuscole verso la punta (crescita sotto questa frazione della bocca) restano
# come sono: lì gli anelli della coda sono radi e il confronto non serve
SPINE_MIN_GROWTH = 0.01
# spine coniche strette (forma da SPINE_CONE in su): ogni spina (cima e fila) viene
# accorciata tutta dello stesso fattore. Coste e spine larghe (forma sotto SPINE_CONE),
# che coprono gran parte della curva fino alla sutura: l'altezza può cambiare lungo la
# curva, ma al più di SPINE_RAMP volte da un punto al successivo
SPINE_CONE = 0.5
SPINE_RAMP = 1.5


def spine_limits(theta, phi, ex, ez, rc, T, W, envelope, p, grid):
    """Generatore (come raup.generate: a ogni passo restituisce la frazione completata,
    0..1); il valore finale (StopIteration) è la tabella (cima, punto della curva) dei
    fattori di accorciamento delle spine (<= 1), o None se nessuna spina attraversa
    un'altra spira.
    theta: angoli degli anelli (R,); phi, ex, ez: curva generatrice (C,), già scalata;
    rc, T, W: parametri del modello; envelope(th): fattore di labbro e punta per gli
    angoli th (R,) (1 fuori dal labbro); p, grid: come in factor().
    Più passate: nella prima le altre spire sono senza spine; nelle successive hanno le
    loro spine, accorciate come nella passata prima (una spina lunga che poi viene
    accorciata non deve bloccare le altre; e una spina nascosta dentro un'altra spira
    può restare scoperta quando le spine di quella vengono accorciate)."""
    if not (p.get("spine_count", 0) > 0 and p.get("spine_height", 0.0) > 0.0):
        return None
    yield 0.0
    H = float(p["spine_height"])
    th = theta[:, None]
    sp = spines(th, phi, p, dict(grid, spine_scale=None))           # (R, C) senza limite
    growth = W ** ((theta - grid["theta_end"]) / (2.0 * np.pi))
    peak, row = _spine_ids(th, phi, p, grid)
    tip = (sp >= (SPINE_TIP if row is not None else SPINE_TIP_RIB) * H) & \
        (growth >= SPINE_MIN_GROWTH)[:, None]
    if not tip.any():
        return None
    rest = dict(p, spine_height=0.0)                                # superficie senza spine
    env = envelope(theta)
    s0 = factor(th, phi, rest, grid) * env[:, None]                 # punto senza spina
    n_c = phi.shape[0]
    n_peaks = int(peak[tip.any(axis=1), 0].max()) + 1
    ctx = (theta, phi, ex, ez, rc, T, W, envelope, env, sp, s0, tip, peak, row, n_peaks)
    total = SPINE_PASSES + 1
    scale = yield from _limits(ctx, rest, grid, 0.0, 1.0 / total)
    for k in range(SPINE_PASSES):
        nxt = yield from _limits(ctx, p, dict(grid, spine_scale=scale),
                                 (k + 1.0) / total, 1.0 / total)
        if nxt is None:
            break
        nxt = nxt if scale is None else np.minimum(scale, nxt)
        if scale is not None and np.allclose(nxt, scale, rtol=0.0, atol=1e-3):
            scale = nxt
            break
        scale = nxt
    return scale


def _limits(ctx, p_other, grid_other, done, share):
    """Una passata di spine_limits (generatore): le altre spire hanno gli ornamenti di
    p_other; done e share: avanzamento già fatto e parte di questa passata."""
    (theta, phi, ex, ez, rc, T, W, envelope, env, sp, s0, tip, peak, row, n_peaks) = ctx
    n_c = phi.shape[0]
    scale = np.ones((n_peaks, n_c))                 # per cima e punto della curva
    t0, t1 = float(theta[0]), float(theta[-1])
    d = np.stack([ex, ez], axis=-1)                                 # direzioni (C, 2)
    o = np.array([rc, -T * rc])
    for n_m, m in enumerate(SPINE_TURNS):
        yield done + share * n_m / len(SPINE_TURNS)
        thn = theta + 2.0 * np.pi * m
        ok = (thn >= t0) & (thn <= t1)
        sel = tip & ok[:, None]
        if not sel.any():
            continue
        rings = np.nonzero(sel.any(axis=1))[0]
        fn = factor(thn[rings, None], phi, p_other, grid_other) * \
            envelope(thn[rings])[:, None]
        # contorno dell'altra spira nello stesso semipiano, in unità della crescita
        side = -1.0 if m % 1.0 else 1.0           # mezzo giro: dall'altra parte dell'asse
        qx = side * W ** m * (rc + ex[None, :] * fn)
        qz = W ** m * (ez[None, :] * fn - T * rc)
        Q = np.stack([qx, qz], axis=-1)                             # (r, C, 2)
        E = np.roll(Q, -1, axis=1) - Q                              # lati del contorno
        where = np.full(len(theta), -1)
        where[rings] = np.arange(len(rings))
        ii, jj = np.nonzero(sel)                                    # vertici da provare
        # scarta subito i vertici il cui tratto (punto senza spina - cima) non arriva al
        # rettangolo che contiene l'altra spira
        lo, hi = Q.min(axis=1)[where[ii]], Q.max(axis=1)[where[ii]]   # (M, 2)
        a0 = o + d[jj] * s0[ii, jj][:, None]
        a1 = o + d[jj] * (s0[ii, jj] + sp[ii, jj] * env[ii])[:, None]
        near = ((np.minimum(a0, a1) <= hi) & (np.maximum(a0, a1) >= lo)).all(axis=1)
        ii, jj = ii[near], jj[near]
        for c0 in range(0, len(ii), SPINE_CHUNK):
            i, j = ii[c0:c0 + SPINE_CHUNK], jj[c0:c0 + SPINE_CHUNK]
            dj = d[j][:, None, :]                                   # (M, 1, 2)
            A = Q[where[i]] - o                                     # (M, C, 2)
            e = E[where[i]]
            den = dj[..., 0] * e[..., 1] - dj[..., 1] * e[..., 0]
            with np.errstate(divide="ignore", invalid="ignore"):
                sv = (A[..., 0] * e[..., 1] - A[..., 1] * e[..., 0]) / den
                u = (A[..., 0] * dj[..., 1] - A[..., 1] * dj[..., 0]) / den
            base = s0[i, j]
            hit = (np.abs(den) > 1e-15) & (u >= 0.0) & (u < 1.0) & \
                (sv > (base * (1.0 + 1e-9))[:, None])
            s_first = np.where(hit, sv, np.inf).min(axis=1)
            allowed = SPINE_GAP * (s_first - base) / env[i]
            ratio = allowed / sp[i, j]
            lim = ratio < 1.0
            if lim.any():
                np.minimum.at(scale, (peak[i[lim], 0].astype(int), j[lim]),
                              np.maximum(0.0, ratio[lim]))
    if scale.min() >= 1.0:
        return None
    if row is not None:
        # spine coniche: tutta la spina (cima e fila) accorciata dello stesso fattore
        for r in range(int(row.max()) + 1):
            on = row == r
            scale[:, on] = scale[:, on].min(axis=1)[:, None]
    else:
        # coste e spine larghe: altezza che cambia dolcemente lungo la curva
        step = np.log(SPINE_RAMP)
        L = np.log(np.maximum(scale, 1e-6))
        for _turn in range(2):
            for j in range(n_c):
                np.minimum(L[:, j], L[:, j - 1] + step, out=L[:, j])
            for j in range(n_c - 1, -1, -1):
                np.minimum(L[:, j], L[:, (j + 1) % n_c] + step, out=L[:, j])
        scale = np.exp(L)
    return scale


def varices(theta, phi, p, grid):
    """Varici: `varix_count` coste più alte per giro (`varix_height`) su tutta la curva,
    con la cima appuntita quanto quella delle spine."""
    half = _varix_half(p, grid["dtheta"])
    a = _theta_distance(theta, p["varix_count"], grid, grid["offset"]) / half
    shape = float(p.get("spine_shape", 0.5))
    return p["varix_height"] * _profile(a, 0.5 * shape) + 0.0 * phi


def has_spines(p):
    """True se spine o varici sono attive."""
    return (p.get("spine_count", 0) > 0 and p.get("spine_height", 0.0) > 0.0) or \
           (p.get("varix_count", 0) > 0 and p.get("varix_height", 0.0) > 0.0)


def factor(theta, phi, p, grid=None):
    """Fattore complessivo degli ornamenti, forma (len(theta), len(phi)).
    theta: colonna (R, 1); phi: riga (C,).
    grid (solo per spine e varici): theta_end, dtheta (passo degli anelli), phi_outer
    (angolo del punto della curva più lontano dall'asse), offset (spine_offset)."""
    f = np.ones((theta.shape[0], phi.shape[0]))
    if p.get("rib_count", 0) > 0 and p.get("rib_height", 0.0) > 0.0:
        f = f + ribs(theta, phi, p["rib_count"], p["rib_height"], p.get("rib_sharpness", 2.0))
    if p.get("cord_count", 0) > 0 and p.get("cord_height", 0.0) > 0.0:
        f = f + cords(theta, phi, p["cord_count"], p["cord_height"])
    if grid is not None:
        if p.get("spine_count", 0) > 0 and p.get("spine_height", 0.0) > 0.0:
            f = f + spines(theta, phi, p, grid)
        if p.get("varix_count", 0) > 0 and p.get("varix_height", 0.0) > 0.0:
            f = f + varices(theta, phi, p, grid)
    return f
