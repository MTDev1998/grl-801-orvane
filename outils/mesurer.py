#!/usr/bin/env python3
"""docker compose run --rm outils python outils/mesurer.py"""
import sys
sys.path.insert(0, "outils")
import mesure as M
print(f"{'page':<20}{'DOM':>6}{'requêtes':>10}{'transféré':>12}{'indice':>9}  note   (indice simplifié, inspiré d'EcoIndex)")
for p in M.PAGES:
    m = M.mesurer(p); s, n = M.indice(m["dom"], m["requetes"], m["ko"])
    print(f"{p:<20}{m['dom']:>6}{m['requetes']:>10}{m['ko']:>9.0f} Ko{s:>9}  {n}")
    gros = sorted(m["ressources"], key=lambda r: -r["octets"])[:3]
    print("    plus lourdes : " + ", ".join(f"{r['url'].split('/')[-1]} {r['octets'] / 1000:.0f} Ko" for r in gros))
    iv = M.intervalle_min_ms(m["js"])
    if iv:
        print(f"    rafraîchissement automatique toutes les {iv / 1000:g} s ({3600000 // iv} requêtes par heure et par onglet ouvert)")
