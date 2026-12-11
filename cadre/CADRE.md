# Cadre — sobriété du site et de l'application d'Orvane

Orvane (logiciel de gestion pour artisans et PME, entreprise fictive) veut réduire l'empreinte de son service numérique : beaucoup de ses clients travaillent sur chantier, avec des téléphones anciens et un réseau mobile faible. Le site actuel est lourd. Votre mission : **rendre le même service avec beaucoup moins**, mesurer, et estimer l'empreinte.

## Le laboratoire
- `site/` : les pages servies par le conteneur `web` (nginx), configuration dans `nginx/default.conf`.
- `outils/preparer.py` crée les fichiers lourds d'origine (images, bibliothèque JS, polices) ; le vérificateur le lance au besoin.
- `outils/mesurer.py` mesure les trois pages : éléments DOM, requêtes, octets transférés (compression comprise), indice simplifié **inspiré d'EcoIndex** (ce n'est pas l'EcoIndex officiel : utilisez aussi l'outil officiel sur un vrai site).
- L'image `outils` contient Pillow : vous pouvez y convertir les images (WebP, AVIF).

## Ce qui ne doit pas disparaître (service rendu)
- Accueil : sections `offre` et `temoignages` (avec les portraits).
- Tarifs : tableau `grille-tarifs` avec les trois offres (`offre-solo`, `offre-atelier`, `offre-pme`) et leurs prix.
- Tableau de bord : `indicateurs`, `k-factures`, `k-devis`, `k-ca`, chargés depuis `/api/stats`.
- Toute image garde un texte alternatif. Le détail des fonctions peut aller sur une autre page.

## Hypothèses d'empreinte (fictives, ordres de grandeur)
| Paramètre | Valeur |
|---|---|
| Serveurs équivalents (part d'Orvane chez son hébergeur) | 6 |
| Puissance moyenne par serveur | 350 W |
| PUE du centre de données | 1,4 |
| Intensité carbone de l'électricité | 0,052 kgCO2e/kWh |
| Fabrication d'un serveur | 1 300 kgCO2e |
| Durée de vie actuelle / envisagée | 4 ans / 6 ans |
| Visites mensuelles (première visite, sans cache) | accueil 300 000 ; tarifs 80 000 ; tableau de bord 900 000 |
| Poids d'origine mesuré | accueil 22 083 Ko ; tarifs 2 455 Ko ; tableau de bord 3 016 Ko |

Formules : énergie = n × kW × 8 760 × PUE ; usage = énergie × intensité ; fabrication annuelle = n × fabrication / durée de vie ; transfert (Go/mois) = Σ visites × Ko / 10⁶.

## Format de `analyse/empreinte.yaml`
```yaml
serveurs: {energie_kwh_an, usage_kgco2e_an, fabrication_kgco2e_an, total_kgco2e_an, part_fabrication}
allongement: {duree_vie_ans: 6, total_kgco2e_an, gain_pct}
transfert: {avant_go_mois, apres_go_mois}   # après : avec VOS pages mesurées
```
