"""Vérificateur GRL-801 (dans le conteneur outils, le site étant servi par le conteneur web)."""
import io, os, re, sys
sys.path.insert(0, "outils")
import yaml
from PIL import Image
import mesure as M

E = {}
e = lambda s, c, t: E.setdefault(s, []).append(f"[{c}] {t}")
TITRES = {"F": "Fonctionnel (rien n'a été retiré)", "P": "Pages", "S": "Service des ressources", "R": "Requêtes évitables", "E": "Empreinte", "N": "Note"}
REQUIS = {"/index.html": ["offre", "temoignages"], "/tarifs.html": ["grille-tarifs", "offre-solo", "offre-atelier", "offre-pme"],
          "/app/tableau.html": ["indicateurs", "k-factures", "k-devis", "k-ca"]}
VISITES = {"/index.html": 300_000, "/tarifs.html": 80_000, "/app/tableau.html": 900_000}
KO_ORIGINE = {"/index.html": 22083.0, "/tarifs.html": 2455.0, "/app/tableau.html": 3016.0}
SRV = dict(n=6, w=350, pue=1.4, ci=0.052, fab=1300, vie=4, vie2=6)


def proche(v, attendu, tol):
    return isinstance(v, (int, float)) and abs(v - attendu) <= tol * max(abs(attendu), 1e-9)


def main():
    print("Vérification GRL-801 — sobriété du site et de l'application d'Orvane")
    mes = {}; deja = set()
    for p in M.PAGES:
        try:
            m = mes[p] = M.mesurer(p)
        except Exception as ex:
            e("F", "F1", f"{p} : page inaccessible ({ex})"); continue
        if m["statut"] != 200:
            e("F", "F1", f"{p} : statut {m['statut']}"); continue
        manquants = [i for i in REQUIS[p] if i not in m["ids"]]
        if manquants:
            e("F", "F1", f"{p} : éléments retirés {manquants} (la sobriété ne supprime pas le service rendu)")
        if p == "/tarifs.html" and not all(x in m["html"] for x in ("19 €", "29 €", "59 €")):
            e("F", "F1", f"{p} : les prix des trois offres doivent rester affichés")
        if p == "/app/tableau.html" and not any("/api/stats" in t for t in m["js"]):
            e("F", "F1", f"{p} : les indicateurs ne sont plus chargés depuis /api/stats")
        for r in m["ressources"]:
            if not r["tiers"] and r["statut"] != 200:
                e("F", "F2", f"{p} : ressource {r['url']} introuvable ({r['statut']})")
        sans_alt = [i.get("src") for i in m["images"] if not (i.get("alt") or "").strip()]
        if sans_alt:
            e("F", "F3", f"{p} : images sans texte alternatif {sans_alt}")
        s, note = M.indice(m["dom"], m["requetes"], m["ko"])
        for cond, txt in ((m["ko"] > 500, f"{m['ko']:.0f} Ko transférés (500 au plus)"), (m["requetes"] > 20, f"{m['requetes']} requêtes (20 au plus)"),
                          (m["dom"] > 800, f"{m['dom']} éléments DOM (800 au plus)"), (note not in "AB", f"indice {s} ({note}), B au moins")):
            if cond:
                e("P", "P1", f"{p} : {txt}")
        imgs = [i for i in m["images"]]
        for k, i in enumerate(imgs):
            if k > 0 and i.get("loading") != "lazy":
                e("S", "S4", f"{p} : {i['src']} sans loading=\"lazy\" (seule la première image se charge d'emblée)")
        for r in m["ressources"]:
            if r["tiers"]:
                e("R", "R1", f"{p} : ressource tierce {r['url']} (traceur : poids, requêtes, et consentement RGPD)"); continue
            u, h = r["url"], r["entetes"]; ct = h.get("content-type", "")
            if u in deja:
                continue
            deja.add(u)
            if any(t in ct for t in ("text/", "javascript", "json")) and r["octets"] > 1000 and h.get("content-encoding") != "gzip":
                e("S", "S1", f"{u} servi sans compression ({ct.split(';')[0]})")
            if re.match(r"/(img|css|js|fonts)/", u):
                ma = re.search(r"max-age=(\d+)", h.get("cache-control", ""))
                if not ma or int(ma.group(1)) < 2592000:
                    e("S", "S2", f"{u} : Cache-Control « {h.get('cache-control', 'absent')} » (30 jours au moins pour une ressource statique)")
            if ct.startswith("image/"):
                if ct not in ("image/webp", "image/avif", "image/svg+xml"):
                    e("S", "S3", f"{u} : format {ct} (WebP ou AVIF attendu)")
                else:
                    try:
                        larg = Image.open(io.BytesIO(r["corps"])).width
                        aff = next((int(i["width"]) for i in imgs if u.endswith(i["src"].split("/")[-1]) and str(i.get("width", "")).isdigit()), None)
                        if aff and larg > 2 * aff:
                            e("S", "S3", f"{u} : {larg} px de large pour un affichage à {aff} px (2× au plus)")
                    except Exception:
                        pass
        iv = M.intervalle_min_ms(m["js"])
        if iv is not None and iv < 60000:
            e("R", "R2", f"{p} : rafraîchissement automatique toutes les {iv / 1000:g} s ({3600000 // iv} requêtes/heure/onglet ; 60 s au moins, ou à la demande)")
    if "/index.html" in mes:
        h = mes["/index.html"]["entetes"].get("cache-control", "")
        ma = re.search(r"max-age=(\d+)", h)
        if ma and int(ma.group(1)) > 3600:
            e("S", "S2", f"pages HTML en cache {ma.group(1)} s : une mise à jour ne serait pas vue (1 h au plus, ou no-cache)")
    # Empreinte
    y = yaml.safe_load(open("analyse/empreinte.yaml")) if os.path.exists("analyse/empreinte.yaml") else {}
    y = y or {}
    kwh = SRV["n"] * SRV["w"] / 1000 * 8760 * SRV["pue"]; us = kwh * SRV["ci"]; fab = SRV["n"] * SRV["fab"] / SRV["vie"]; tot = us + fab
    fab2 = SRV["n"] * SRV["fab"] / SRV["vie2"]; tot2 = us + fab2
    s = y.get("serveurs") or {}
    for k, v in (("energie_kwh_an", kwh), ("usage_kgco2e_an", us), ("fabrication_kgco2e_an", fab), ("total_kgco2e_an", tot), ("part_fabrication", fab / tot)):
        if not proche(s.get(k), v, 0.02):
            e("E", "E1", f"serveurs.{k} : {s.get(k)}, recalculé {v:.6g}")
    a = y.get("allongement") or {}
    if not proche(a.get("total_kgco2e_an"), tot2, 0.02) or not proche(a.get("gain_pct"), (tot - tot2) / tot * 100, 0.03):
        e("E", "E2", f"allongement à {SRV['vie2']} ans : total {a.get('total_kgco2e_an')} (recalculé {tot2:.4g}), gain {a.get('gain_pct')} % (recalculé {(tot - tot2) / tot * 100:.3g})")
    t = y.get("transfert") or {}
    av = sum(VISITES[p] * KO_ORIGINE[p] for p in VISITES) / 1e6
    ap = sum(VISITES[p] * mes[p]["ko"] for p in VISITES if p in mes) / 1e6
    if not proche(t.get("avant_go_mois"), av, 0.03):
        e("E", "E3", f"transfert.avant_go_mois : {t.get('avant_go_mois')}, recalculé {av:.5g}")
    if not proche(t.get("apres_go_mois"), ap, 0.10):
        e("E", "E3", f"transfert.apres_go_mois : {t.get('apres_go_mois')}, recalculé sur vos pages {ap:.4g}")
    pth = "analyse/note.md"
    if not os.path.exists(pth):
        e("N", "N1", f"{pth} absent")
    else:
        corps, ti = {}, None
        for l in open(pth, encoding="utf-8").read().splitlines():
            if l.startswith("## "):
                ti = l[3:].strip(); corps[ti] = ""
            elif ti:
                corps[ti] += l + " "
        for x in ("Mesures", "Pages", "Serveur", "Empreinte", "Fabrication", "Démarche"):
            k = [c for c in corps if x.lower() in c.lower()]
            if not k or len(corps[k[0]].strip()) < 100:
                e("N", "N1", f"{pth} : section « {x} » absente ou trop succincte (100 caractères)")
    total = 0
    for sct, titre in TITRES.items():
        l = E.get(sct, []); total += len(l)
        print(f"\n== {titre} : {len(l)} écart(s)")
        for x in l:
            print("  " + x)
    print(f"\nTOTAL : {total} écart(s)" + ("  — le même service, avec beaucoup moins" if total == 0 else ""))
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
