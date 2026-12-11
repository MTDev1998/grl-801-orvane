"""Mesure des pages servies par le conteneur web : éléments du DOM, requêtes, octets transférés, en-têtes, images."""
import gzip, http.client, re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

HOTE = "web"
PAGES = ["/index.html", "/tarifs.html", "/app/tableau.html"]
TIERS_KO = 90   # poids supposé d'un script tiers (non téléchargé)


def get(chemin):
    c = http.client.HTTPConnection(HOTE, 80, timeout=10)
    c.request("GET", chemin, headers={"Accept-Encoding": "gzip"})
    r = c.getresponse(); brut = r.read(); h = {k.lower(): v for k, v in r.getheaders()}
    corps = gzip.decompress(brut) if h.get("content-encoding") == "gzip" else brut
    return r.status, h, brut, corps


class Analyse(HTMLParser):
    def __init__(self):
        super().__init__(); self.dom = 0; self.ress = []; self.images = []; self.ids = set(); self.scripts_inline = []
        self._in_script = False

    def handle_starttag(self, tag, a):
        a = dict(a); self.dom += 1
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "img" and a.get("src"):
            self.ress.append(a["src"]); self.images.append(a)
        elif tag == "script":
            self._in_script = not a.get("src")
            if a.get("src"):
                self.ress.append(a["src"])
        elif tag == "link" and "stylesheet" in (a.get("rel") or "") and a.get("href"):
            self.ress.append(a["href"])

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_script = False

    def handle_data(self, d):
        if self._in_script:
            self.scripts_inline.append(d)


def indice(dom, req, ko):
    """Indice simplifié inspiré d'EcoIndex (pondération DOM 3, requêtes 2, poids 1) — PAS l'EcoIndex officiel."""
    p = (3 * min(1, dom / 2000) + 2 * min(1, req / 100) + min(1, ko / 4000)) * 100 / 6
    s = round(100 - p, 1)
    note = next(n for n, seuil in (("A", 80), ("B", 70), ("C", 55), ("D", 40), ("E", 25), ("F", 10), ("G", -1)) if s >= seuil)
    return s, note


def mesurer(page):
    st, h, brut, corps = get(page)
    an = Analyse(); an.feed(corps.decode("utf-8", "replace"))
    base = f"http://{HOTE}{page}"
    vus, ress, js = [], [], list(an.scripts_inline)
    file = list(an.ress)
    while file:
        u = urljoin(base, file.pop(0))
        if u in vus:
            continue
        vus.append(u); p = urlparse(u)
        if p.hostname != HOTE:
            ress.append({"url": u, "tiers": True, "octets": TIERS_KO * 1000, "entetes": {}, "statut": None}); continue
        s, hh, b, c = get(p.path)
        ress.append({"url": p.path, "tiers": False, "octets": len(b) + 250, "entetes": hh, "statut": s, "corps": c})
        if p.path.endswith(".css"):
            file += [urljoin(u, x.strip("'\" ")) for x in re.findall(r"url\(([^)]+)\)", c.decode("utf-8", "replace"))]
        if p.path.endswith(".js"):
            js.append(c.decode("utf-8", "replace"))
    octets = len(brut) + 250 + sum(r["octets"] for r in ress)
    return {"page": page, "statut": st, "entetes": h, "dom": an.dom, "requetes": 1 + len(ress), "ko": round(octets / 1000, 1),
            "ressources": ress, "images": an.images, "ids": an.ids, "js": js, "html": corps.decode("utf-8", "replace")}


def intervalle_min_ms(js):
    v = [int(x) for t in js for x in re.findall(r"setInterval\([^,]+,\s*(\d+)\s*\)", t)]
    return min(v) if v else None
