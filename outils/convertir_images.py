#!/usr/bin/env python3
"""Convertit les images d'origine (PNG) en WebP, à la taille d'affichage (exigence S3).

    docker compose run --rm --no-deps outils python outils/convertir_images.py

Chaque image est redimensionnée à la largeur indiquée ci-dessous, jamais plus de deux fois sa largeur
d'affichage dans la page. Les PNG d'origine ne sont pas modifiés : outils/preparer.py les régénère au besoin.
"""
import os
import sys
from PIL import Image

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site", "img")
QUALITE = int(sys.argv[1]) if len(sys.argv) > 1 else 60

# source PNG -> [(fichier WebP, largeur en pixels)]
CIBLES = {
    "accueil": [("accueil", 1280), ("accueil-640", 640)],            # affichée à 1280 px ; 640 px pour les téléphones
    "tarifs-banniere": [("tarifs-banniere", 1280), ("tarifs-banniere-640", 640)],
    "graphique": [("graphique", 800)],                                # affichée à 800 px
    **{f"carrousel-{i}": [(f"carrousel-{i}", 800)] for i in range(1, 5)},   # affichées à 800 px
    **{f"temoin-{i}": [(f"temoin-{i}", 192)] for i in range(1, 7)},         # affichées à 96 px : 2× pour les écrans denses
}

total_avant = total_apres = 0
for source, sorties in CIBLES.items():
    png = os.path.join(SITE, source + ".png")
    img = Image.open(png).convert("RGB")
    total_avant += os.path.getsize(png)
    for nom, largeur in sorties:
        hauteur = round(img.height * largeur / img.width)
        dest = os.path.join(SITE, nom + ".webp")
        img.resize((largeur, hauteur), Image.LANCZOS).save(dest, "WEBP", quality=QUALITE, method=6)
        total_apres += os.path.getsize(dest)
        print(f"{source + '.png':<22}{img.width:>5}x{img.height:<5}{os.path.getsize(png) / 1000:>8.0f} Ko  ->  "
              f"{nom + '.webp':<26}{largeur:>5}x{hauteur:<5}{os.path.getsize(dest) / 1000:>7.1f} Ko")
print(f"\nTotal : {total_avant / 1000:.0f} Ko de PNG -> {total_apres / 1000:.0f} Ko de WebP (qualité {QUALITE})")
