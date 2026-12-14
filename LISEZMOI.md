# Kit GRL-801 — sobriété du site et de l'application d'Orvane

Prérequis : Docker, Python 3.10+, 200 Mo libres.

    docker compose build
    docker compose run --rm --no-deps outils python outils/preparer.py   # fichiers lourds d'origine
    docker compose up -d web                                             # http://localhost:8088
    docker compose run --rm outils python outils/mesurer.py
    python3 verifier_grl.py

Après une modification de `nginx/default.conf` : `docker compose up -d --force-recreate web`.
Lisez `cadre/CADRE.md` puis `exigences/EXIGENCES.md`. Vous modifiez `site/`, `nginx/` et `analyse/`.

---

## Notre travail (MOUSSAOUI Tarek, OUDJANE Aldjia)

Dépôt : https://github.com/MTDev1998/grl-801-orvane — intégration continue : https://github.com/MTDev1998/grl-801-orvane/actions

| Où | Quoi |
|---|---|
| `site/` | Les pages allégées. Deux pages ajoutées : `fonctions.html` (le détail des fonctions, sorti du menu) et `ecoconception.html` (la déclaration d'écoconception). |
| `nginx/default.conf` | Compression gzip, cache 30 jours des ressources statiques, revalidation des pages et de `/api/stats`. |
| `analyse/empreinte.yaml`, `analyse/note.md` | L'empreinte estimée (chaque calcul en commentaire) et la note en six sections. |
| `outils/convertir_images.py` | Conversion des PNG d'origine en WebP, à la taille d'affichage. |
| `outils/budget.py` | Contrôle de budget de poids ; code de sortie 1 si une page dépasse. |
| `.github/workflows/sobriete.yml` | L'étape d'intégration continue : budget, puis vérificateur. |
| `avant/`, `nginx/avant.conf`, `compose.avant.yaml` | Le site d'origine, servi à côté du nouveau pour comparer. |

Vérifier :

    python3 verifier_grl.py                                    # 0 écart attendu
    docker compose up -d web
    docker compose run --rm outils python outils/budget.py     # BUDGET RESPECTÉ, code de sortie 0

Comparer avant et après (avant : http://localhost:8087, après : http://localhost:8088) :

    docker compose -f compose.yaml -f compose.avant.yaml up -d
    docker compose -f compose.yaml -f compose.avant.yaml run --rm outils python outils/budget.py web-avant   # ÉCHEC, code de sortie 1

Refaire les images (les PNG d'origine sont régénérés par `outils/preparer.py`) :

    docker compose run --rm --no-deps outils python outils/convertir_images.py

Les fichiers lourds d'origine (`site/img/*.png`, `site/fonts/`, `site/js/vendor.js`) ne sont plus référencés par aucune page.
Le vérificateur les recrée à chaque lancement ; ils sont exclus du dépôt par `.gitignore`.
