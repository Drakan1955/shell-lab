# SPDX-License-Identifier: GPL-3.0-or-later
# Shell Lab - Copyright (C) 2026 Drakan
#
# Traduzione italiana dell'interfaccia (bpy.app.translations).
# L'interfaccia dell'addon è scritta in inglese; qui ci sono le traduzioni italiane.
# Ogni testo viene registrato nel contesto proprio dell'addon "ShellLab" (usato da
# pannello, proprietà, operatori e messaggi, così le traduzioni di Blender per parole
# comuni non prendono il posto delle nostre) e anche nei contesti "*" e "Operator".
# Lettere accentate vere (è, à, più, può), mai l'apostrofo al posto dell'accento.

IT = {
    # --- pannello
    "Shell Lab": "Shell Lab",
    "Presets": "Preset",
    "Shape": "Forma",
    "Aperture": "Apertura",
    "Resolution": "Risoluzione",
    "Ornaments": "Ornamenti",
    "Colors": "Colori",
    "Add shell": "Aggiungi conchiglia",
    "Rebuild active shell": "Ricostruisci la conchiglia attiva",
    "Live update": "Aggiornamento in tempo reale",
    "Rebuild the active shell as soon as a setting changes (reduced resolution while "
    "dragging a large shell, full resolution when you stop)":
        "Ricostruisce la conchiglia attiva appena cambia un'impostazione (a risoluzione "
        "ridotta durante il trascinamento di una conchiglia grande, a piena risoluzione "
        "quando ci si ferma)",
    "Esc in the 3D view also cancels": "Anche Esc nella vista 3D annulla",
    "Changes apply to the active shell": "Le modifiche valgono per la conchiglia attiva",
    "%s vertices, %s faces": "%s vertici, %s facce",
    "Shell": "Conchiglia",
    "Esc to cancel": "Esc per annullare",

    # --- preset
    "Snail": "Chiocciola",
    "Nautilus": "Nautilus",
    "Turritella": "Turritella",
    "Conus": "Conus",
    "Ammonite": "Ammonite",
    "Cypraea": "Cypraea",
    "Murex": "Murex",
    "Helix": "Helix",
    "Simple snail shell: the starting shape": "Chiocciola semplice: la forma di partenza",
    "Flat spiral with a very large last whorl": "Spirale piana con l'ultimo giro molto grande",
    "Tall slender tower with spiral cords": "Torre alta e sottile con cordoni spirali",
    "Cone with a long narrow aperture": "Cono con un'apertura lunga e stretta",
    "Flat fossil spiral with a wide umbilicus and sharp ribs":
        "Spirale fossile piana con ombelico largo e coste appuntite",
    "Cowrie: domed back, hidden spire and a long narrow slit":
        "Ciprea: dorso a cupola, spira nascosta e una fessura lunga e stretta",
    "Tall spire with three varices per turn and long conical spines":
        "Spira alta con tre varici per giro e lunghe spine coniche",
    "Garden snail: globose shell with a low spire and mottled bands":
        "Chiocciola di giardino: guscio globoso con spira bassa e bande screziate",

    # --- operatori
    "Preset": "Preset",
    "Sets the parameters of the shell": "Imposta i parametri della conchiglia",
    "Builds a shell with the Raup model from the Shell Lab settings "
    "(Esc cancels a long computation)":
        "Costruisce una conchiglia con il modello di Raup dalle impostazioni di Shell Lab "
        "(Esc annulla un calcolo lungo)",
    "Cancel": "Annulla",
    "Stops the computation in progress": "Ferma il calcolo in corso",
    "New": "Nuova",
    "Add a new shell": "Aggiunge una nuova conchiglia",
    "Rebuild": "Ricostruisci",
    "Replace the mesh of the active shell": "Sostituisce la mesh della conchiglia attiva",

    # --- proprietà
    "Whorl expansion (W)": "Espansione della spira (W)",
    "How much the generating curve grows at each turn: low values give tall slender "
    "spires, high values a large last whorl":
        "Quanto cresce la curva generatrice a ogni giro: valori bassi danno spire alte e "
        "sottili, valori alti un ultimo giro molto grande",
    "Distance from axis (D)": "Distanza dall'asse (D)",
    "Ratio between the inner and outer edge of the generating curve: 0 touches the "
    "axis, higher values open a wide umbilicus":
        "Rapporto fra il bordo interno e quello esterno della curva generatrice: 0 tocca "
        "l'asse, valori più alti aprono un ombelico largo",
    "Translation (T)": "Traslazione (T)",
    "How fast the whorls move down the axis: 0 gives a flat shell (Nautilus), high "
    "values a tall tower (Turritella)":
        "Quanto scendono le spire lungo l'asse: 0 dà una conchiglia piana (Nautilus), "
        "valori alti una torre slanciata (Turritella)",
    "Turns": "Giri",
    "Number of whorls, counted back from the aperture to the apex":
        "Numero di spire, contate dall'apertura verso l'apice",
    "Aperture shape": "Forma dell'apertura",
    "Height to width ratio of the elliptical generating curve (1 = circle, high values "
    "= narrow slit as in Conus)":
        "Rapporto fra altezza e larghezza della curva generatrice ellittica (1 = cerchio, "
        "valori alti = fessura stretta come nel Conus)",
    "Teardrop / slit": "Goccia / fessura",
    "Shape of the generating curve: 0 = ellipse, higher values taper it into a teardrop "
    "and then into a long narrow slit (Conus, Cypraea)":
        "Forma della curva generatrice: 0 = ellisse, valori più alti la stringono a goccia "
        "e poi in una fessura lunga e stretta (Conus, Cypraea)",
    "Aperture tilt": "Inclinazione dell'apertura",
    "Rotation of the generating curve in its own plane":
        "Rotazione della curva generatrice nel suo piano",
    "Coiling": "Avvolgimento",
    "Dextral": "Destrorso",
    "Right-handed coiling, as in most shells":
        "Avvolgimento verso destra, come nella maggior parte delle conchiglie",
    "Sinistral": "Sinistrorso",
    "Left-handed coiling (mirror image)": "Avvolgimento verso sinistra (immagine speculare)",
    "Coil axis horizontal": "Asse di avvolgimento orizzontale",
    "Lay the coiling axis horizontally, so flat shells such as the Nautilus stand upright":
        "Mette orizzontale l'asse di avvolgimento, così le conchiglie piane come il "
        "Nautilus stanno in piedi",
    "Size": "Dimensione",
    "Largest dimension of the shell": "Dimensione massima della conchiglia",
    "Lip flare": "Svasatura del labbro",
    "How much the aperture widens at the lip": "Quanto si allarga l'apertura sul labbro",
    "Lip length": "Lunghezza del labbro",
    "Length of the flared lip, as a fraction of a turn":
        "Lunghezza del labbro svasato, in frazione di giro",
    "Segments per turn": "Segmenti per giro",
    "Rings of the mesh for each whorl": "Anelli della mesh per ogni spira",
    "Curve points": "Punti della curva",
    "Points on the generating curve (around the tube)":
        "Punti sulla curva generatrice (attorno al tubo)",
    "Thickness": "Spessore",
    "Add a Solidify modifier: the wall grows thicker with the shell":
        "Aggiunge un modificatore Solidify: la parete si ispessisce con la crescita",
    "Wall": "Parete",
    "Wall thickness at the aperture; towards the apex it becomes proportionally thinner":
        "Spessore della parete sull'apertura; verso l'apice diventa proporzionalmente "
        "più sottile",
    "Wall too thick for this tube: the inner surface may fold":
        "Parete troppo spessa per questo tubo: la superficie interna può ripiegarsi",
    "Wall too thick for a sharp fold: thinned there":
        "Parete troppo spessa per una piega stretta: lì è stata assottigliata",
    "Spines shortened where they would cross another whorl":
        "Spine accorciate dove attraverserebbero un'altra spira",
    "Rounded lip": "Labbro arrotondato",
    "Round off the edge of the aperture with a Bevel modifier":
        "Arrotonda il bordo dell'apertura con un modificatore Bevel",
    "Ribs per turn": "Coste per giro",
    "Axial ribs across the whorls (0 = none)": "Coste assiali sulle spire (0 = nessuna)",
    "Rib height": "Altezza delle coste",
    "Height of the ribs, as a fraction of the tube":
        "Altezza delle coste, in frazione del tubo",
    "Rib sharpness": "Nitidezza delle coste",
    "High values give narrow, crisp ribs": "Valori alti danno coste strette e nette",
    "Spiral cords": "Cordoni spirali",
    "Cords following the spiral (0 = none)": "Cordoni che seguono la spirale (0 = nessuno)",
    "Cord height": "Altezza dei cordoni",
    "Height of the spiral cords, as a fraction of the tube":
        "Altezza dei cordoni spirali, in frazione del tubo",
    "Spines & varices": "Spine e varici",
    "Spines per turn": "Spine per giro",
    "Spines or pointed ribs on each whorl (0 = none)":
        "Spine o coste appuntite su ogni spira (0 = nessuna)",
    "Spine height": "Altezza delle spine",
    "Length of the spines, as a fraction of the tube":
        "Lunghezza delle spine, in frazione del tubo",
    "Spine shape": "Forma delle spine",
    "0 = rounded rib, 0.3 = sharp rib (Ammonite), 1 = long conical spine (Murex)":
        "0 = costa arrotondata, 0.3 = costa appuntita (Ammonite), 1 = spina conica lunga "
        "(Murex)",
    "Spine rows": "File di spine",
    "Rows of spines on the outer side of the whorl (used when the spines are conical)":
        "File di spine sul lato esterno della spira (contano quando le spine sono coniche)",
    "Varices per turn": "Varici per giro",
    "Varices, taller ribs repeated at regular intervals (3 = every third of a turn, as in "
    "Murex; 0 = none)":
        "Varici, coste più alte ripetute a intervalli regolari (3 = ogni terzo di giro, "
        "come nel Murex; 0 = nessuna)",
    "Varix height": "Altezza delle varici",
    "Height of the varices, as a fraction of the tube":
        "Altezza delle varici, in frazione del tubo",
    "Pattern": "Motivo",
    "Spiral bands": "Bande spirali",
    "Bands that follow the spiral": "Bande che seguono la spirale",
    "Axial stripes": "Strisce assiali",
    "Stripes across the whorls, along the growth lines":
        "Strisce trasversali alle spire, lungo le linee di crescita",
    "Blotches": "Macchie",
    "Spiral bands and axial stripes together": "Bande spirali e strisce assiali insieme",
    "Number of color bands around the tube": "Numero di bande colorate attorno al tubo",
    "Stripes per turn": "Strisce per giro",
    "Number of axial stripes for each whorl": "Numero di strisce assiali per ogni spira",
    "Base color": "Colore di fondo",
    "Background color of the shell": "Colore di fondo della conchiglia",
    "Pattern color": "Colore del motivo",
    "Color of the bands and stripes": "Colore delle bande e delle strisce",
    "Pattern amount": "Quantità del motivo",
    "Share of the surface covered by the pattern":
        "Parte della superficie coperta dal motivo",
    "Softness": "Morbidezza",
    "Soft or crisp edges between the colors": "Passaggi morbidi o netti fra i colori",
    "Wobble": "Irregolarità",
    "Irregularity of the bands, for a more natural look":
        "Irregolarità delle bande, per un aspetto più naturale",

    # --- messaggi
    "The active object is not a Shell Lab shell":
        "L'oggetto attivo non è una conchiglia di Shell Lab",
    "Switch to Object Mode first": "Passare prima in Object Mode",
    "Too many vertices (%d): lower the resolution":
        "Troppi vertici (%d): ridurre la risoluzione",
    "Computation cancelled": "Calcolo annullato",
    "Turns limited to %.1f: the inner whorls would be too small to see":
        "Giri limitati a %.1f: le spire interne sarebbero troppo piccole per vederle",
    "Whorl expansion must be greater than 1":
        "L'espansione della spira deve essere maggiore di 1",
    "Distance from the axis must be between 0 and 1":
        "La distanza dall'asse deve essere compresa fra 0 e 1",
    "The number of turns must be greater than 0":
        "Il numero di giri deve essere maggiore di 0",
    "The shell has no size: check the parameters":
        "La conchiglia non ha dimensione: controllare i parametri",
}


def translations():
    """Dizionario per bpy.app.translations.register."""
    entries = {}
    for en, it in IT.items():
        for ctx in ("ShellLab", "*", "Operator"):
            entries[(ctx, en)] = it
    return {"it_IT": entries, "it": entries}
