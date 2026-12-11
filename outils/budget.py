#!/usr/bin/env python3
"""Contrôle de budget de poids (exigence P1), à lancer dans la chaîne d'intégration continue.

    docker compose run --rm outils python outils/budget.py              # site allégé (conteneur web)
    docker compose -f compose.yaml -f compose.avant.yaml run --rm outils python outils/budget.py web-avant   # site d'origine

Code de sortie 1 si une page dépasse une limite : l'étape échoue et la demande de fusion est bloquée.
Le budget est une limite à ne pas dépasser, pas un objectif à atteindre.
"""
import sys
sys.path.insert(0, "outils")
import mesure as M

BUDGET = {"ko": 500, "requetes": 20, "dom": 800}        # exigence P1
BUDGET_JS_KO = 100                                       # JavaScript transféré par page (limite que nous ajoutons)
RAFRAICHISSEMENT_MIN_MS = 60000                          # exigence R2
PAGES = M.PAGES + ["/fonctions.html", "/ecoconception.html"]   # les pages ajoutées respectent le même budget

if len(sys.argv) > 1:
    M.HOTE = sys.argv[1]

echec = False
print(f"Budget par page : {BUDGET['ko']} Ko, {BUDGET['requetes']} requêtes, {BUDGET['dom']} éléments DOM, "
      f"{BUDGET_JS_KO} Ko de JavaScript, indice B au moins, aucune ressource tierce   (serveur : {M.HOTE})")
for page in PAGES:
    try:
        m = M.mesurer(page)
    except Exception as ex:
        print(f"{page:<22} ÉCHEC : page inaccessible ({ex})"); echec = True; continue
    if m["statut"] != 200:
        if page in M.PAGES:
            print(f"{page:<22} ÉCHEC : statut {m['statut']}"); echec = True
        else:
            print(f"{page:<22} absente de ce site (statut {m['statut']}), non contrôlée")
        continue
    score, note = M.indice(m["dom"], m["requetes"], m["ko"])
    js_ko = sum(r["octets"] for r in m["ressources"] if r["url"].endswith(".js")) / 1000
    tiers = [r["url"] for r in m["ressources"] if r["tiers"]]
    iv = M.intervalle_min_ms(m["js"])
    ecarts = [f"{k} {round(v)} > {BUDGET[k]}" for k, v in (("ko", m["ko"]), ("requetes", m["requetes"]), ("dom", m["dom"])) if v > BUDGET[k]]
    if js_ko > BUDGET_JS_KO:
        ecarts.append(f"JavaScript {js_ko:.0f} Ko > {BUDGET_JS_KO}")
    if note not in "AB":
        ecarts.append(f"indice {score} ({note})")
    if tiers:
        ecarts.append(f"{len(tiers)} ressource(s) tierce(s)")
    if iv is not None and iv < RAFRAICHISSEMENT_MIN_MS:
        ecarts.append(f"rafraîchissement toutes les {iv / 1000:g} s")
    echec = echec or bool(ecarts)
    print(f"{page:<22}{m['ko']:>8.0f} Ko{m['requetes']:>4} requêtes{m['dom']:>6} éléments{js_ko:>6.0f} Ko JS  indice {score:>5} {note}  → "
          + ("BUDGET RESPECTÉ" if not ecarts else "ÉCHEC : " + ", ".join(ecarts)))
print("code de sortie", 1 if echec else 0)
sys.exit(1 if echec else 0)
