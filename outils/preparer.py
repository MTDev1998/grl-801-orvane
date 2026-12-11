"""Crée les fichiers lourds du site d'origine (images, bibliothèque JS, polices) s'ils sont absents. Graine fixe."""
import os, random
from PIL import Image, ImageFilter
rng = random.Random(801)
for _d in ("img", "fonts", "js"):
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site", _d), exist_ok=True)
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site"))


def photo(chemin, l, h):
    if os.path.exists(chemin):
        return
    base = Image.new("RGB", (l // 40, h // 40))
    base.putdata([(rng.randint(40, 220), rng.randint(40, 220), rng.randint(40, 220)) for _ in range(base.width * base.height)])
    img = base.resize((l, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    grain = Image.effect_noise((l, h), 18).convert("RGB")
    Image.blend(img, grain, 0.08).save(chemin, "PNG")


photo("img/accueil.png", 1920, 1080)
for i in range(1, 5):
    photo(f"img/carrousel-{i}.png", 1600, 900)
for i in range(1, 7):
    photo(f"img/temoin-{i}.png", 1200, 1200)
photo("img/tarifs-banniere.png", 1920, 600)
photo("img/graphique.png", 1600, 1000)
if not os.path.exists("js/vendor.js"):
    with open("js/vendor.js", "w") as f:
        f.write("/* bibliothèque « tout-en-un » : carrousel, dates, animations, graphiques, 400 modules */\n")
        for i in range(4000):
            f.write(f"function module_{i}(a,b){{var x{i}=a*{rng.randint(1, 999)}+b;return x{i}.toString({rng.choice([2, 8, 16, 36])})+'{rng.getrandbits(64):x}';}}\n")
        f.write("window.Orvane={carrousel:function(){},formaterDate:function(d){return new Date(d).toLocaleDateString('fr-FR')}};\n")
for n in ("orvane-regular", "orvane-bold", "orvane-italic", "orvane-light"):
    if not os.path.exists(f"fonts/{n}.woff2"):
        open(f"fonts/{n}.woff2", "wb").write(rng.randbytes(120_000))
print("site prêt")
