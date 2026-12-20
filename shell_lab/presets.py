# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# Preset delle conchiglie (nessun bpy). Ogni preset imposta i parametri di forma,
# ornamenti e materiale; i parametri non elencati tornano al valore di BASE.
# Gli angoli sono in gradi (convertiti in radianti da operators.py).
# Snail = valori di BASE (la forma iniziale): serve anche per tornare al punto di partenza.
# Dalla 0.3: Ammonite, Cypraea, Murex, Helix.

BASE = {
    "W": 2.0, "D": 0.2, "T": 1.5, "turns": 5.0,
    "ratio": 1.0, "rotation": 0.0,
    "coiling": 'DEXTRAL', "upright": False,
    "lip_flare": 0.12, "lip_length": 0.08,
    "rib_count": 0, "rib_height": 0.0, "rib_sharpness": 2.0,
    "cord_count": 0, "cord_height": 0.0,
    "slit": 0.0,
    "spine_count": 0, "spine_height": 0.0, "spine_shape": 0.5, "spine_rows": 1,
    "varix_count": 0, "varix_height": 0.0,
    "pattern": 'SPIRAL', "spiral_count": 8, "axial_count": 12,
    "color_a": (0.85, 0.78, 0.66), "color_b": (0.45, 0.22, 0.10),
    "balance": 0.4, "softness": 0.5, "wobble": 1.0,
}

# chiave: (etichetta nel pannello, valori diversi da BASE)
PRESETS = {
    "SNAIL": ("Snail", {}),
    "NAUTILUS": ("Nautilus", {
        "W": 3.2, "D": 0.02, "T": 0.0, "turns": 3.0,
        "ratio": 1.2, "rotation": 0.0, "upright": True,
        "lip_flare": 0.06, "lip_length": 0.06,
        "pattern": 'AXIAL', "axial_count": 9,
        "color_a": (0.80, 0.70, 0.55), "color_b": (0.35, 0.08, 0.02),
        "balance": 0.35, "softness": 0.4, "wobble": 2.5,
    }),
    "TURRITELLA": ("Turritella", {
        "W": 1.2, "D": 0.05, "T": 10.0, "turns": 12.0,
        "ratio": 1.2, "rotation": 0.0,
        "lip_flare": 0.08, "lip_length": 0.06,
        "cord_count": 4, "cord_height": 0.05,
        "pattern": 'SPIRAL', "spiral_count": 8,
        "color_a": (0.60, 0.42, 0.25), "color_b": (0.20, 0.08, 0.03),
        "balance": 0.45, "softness": 0.6, "wobble": 0.5,
    }),
    "CONUS": ("Conus", {
        "W": 3.5, "D": 0.05, "T": 0.5, "turns": 5.0,
        "ratio": 2.5, "rotation": -15.0,
        "lip_flare": 0.03, "lip_length": 0.05,
        "pattern": 'BOTH', "spiral_count": 12, "axial_count": 16,
        "color_a": (0.85, 0.80, 0.65), "color_b": (0.12, 0.05, 0.02),
        "balance": 0.35, "softness": 0.25, "wobble": 4.0,
    }),
    # dalla 0.3
    "AMMONITE": ("Ammonite", {
        # spira piana (T = 0) con ombelico largo e coste appuntite fitte
        "W": 1.8, "D": 0.45, "T": 0.0, "turns": 6.0,
        "ratio": 0.7, "rotation": 0.0, "upright": True,
        "lip_flare": 0.02, "lip_length": 0.04,
        "spine_count": 22, "spine_height": 0.12, "spine_shape": 0.35,
        "pattern": 'SPIRAL', "spiral_count": 3,
        "color_a": (0.70, 0.63, 0.52), "color_b": (0.45, 0.36, 0.26),
        "balance": 0.3, "softness": 1.0, "wobble": 6.0,
    }),
    "CYPRAEA": ("Cypraea", {
        # curva a mezzaluna (slit = 1) che abbraccia la spira precedente: dorso a cupola,
        # spira nascosta, apertura lunga e stretta sul lato inferiore
        "W": 2.5, "D": 0.0, "T": 0.0, "turns": 3.0,
        "ratio": 1.2, "rotation": 0.0, "upright": True, "slit": 1.0,
        "lip_flare": 0.0, "lip_length": 0.0,
        "pattern": 'BOTH', "spiral_count": 10, "axial_count": 14,
        "color_a": (0.88, 0.82, 0.70), "color_b": (0.20, 0.10, 0.05),
        "balance": 0.3, "softness": 0.3, "wobble": 3.0,
    }),
    "MUREX": ("Murex", {
        # torre con tre varici per giro e tre file di spine coniche sulle varici
        "W": 1.9, "D": 0.06, "T": 2.6, "turns": 7.0,
        "ratio": 1.15, "rotation": 0.0,
        "lip_flare": 0.05, "lip_length": 0.08,
        "cord_count": 8, "cord_height": 0.03,
        "spine_count": 3, "spine_height": 1.0, "spine_shape": 0.9, "spine_rows": 3,
        "varix_count": 3, "varix_height": 0.3,
        "pattern": 'SPIRAL', "spiral_count": 9,
        "color_a": (0.90, 0.86, 0.78), "color_b": (0.45, 0.28, 0.18),
        "balance": 0.25, "softness": 0.7, "wobble": 2.0,
    }),
    "HELIX": ("Helix", {
        # chiocciola di giardino: globosa, spira bassa, labbro svasato, bande screziate
        "W": 2.8, "D": 0.03, "T": 1.6, "turns": 4.5,
        "ratio": 0.9, "rotation": 0.0,
        "lip_flare": 0.15, "lip_length": 0.05,
        "pattern": 'BOTH', "spiral_count": 5, "axial_count": 30,
        "color_a": (0.55, 0.42, 0.25), "color_b": (0.22, 0.12, 0.05),
        "balance": 0.6, "softness": 0.7, "wobble": 5.0,
    }),
}


# descrizione di ogni preset (suggerimento del pulsante nel pannello)
DESCRIPTIONS = {
    "SNAIL": "Simple snail shell: the starting shape",
    "NAUTILUS": "Flat spiral with a very large last whorl",
    "TURRITELLA": "Tall slender tower with spiral cords",
    "CONUS": "Cone with a long narrow aperture",
    "AMMONITE": "Flat fossil spiral with a wide umbilicus and sharp ribs",
    "CYPRAEA": "Cowrie: domed back, hidden spire and a long narrow slit",
    "MUREX": "Tall spire with three varices per turn and long conical spines",
    "HELIX": "Garden snail: globose shell with a low spire and mottled bands",
}


def values(key):
    """Tutti i valori del preset (BASE completata con quelli del preset)."""
    v = dict(BASE)
    v.update(PRESETS[key][1])
    return v
